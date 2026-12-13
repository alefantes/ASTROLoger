param(
    [Parameter(Position=0, ValueFromRemainingArguments=$true)]
    [string[]]$PluginNames,
    [string]$SourceDir,
    [string]$ReleaseDir
)

$ErrorActionPreference = 'Stop'
$exitCode = 0
$tempDir = $null

try {
    $rootDir = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
    $frontendDir = Join-Path $rootDir 'frontend'
    $builder = Join-Path $frontendDir 'scripts\build-external-plugin.mjs'
    if (-not $SourceDir) { $SourceDir = Join-Path $rootDir 'plugins_external' }
    if (-not $ReleaseDir) { $ReleaseDir = Join-Path $rootDir 'releases\plugins_external' }
    $SourceDir = [IO.Path]::GetFullPath($SourceDir)
    $ReleaseDir = [IO.Path]::GetFullPath($ReleaseDir)

    if (-not (Test-Path -LiteralPath $SourceDir -PathType Container)) {
        throw "External plugin source directory was not found: $SourceDir"
    }
    if (-not (Test-Path -LiteralPath (Join-Path $frontendDir 'node_modules') -PathType Container)) {
        throw 'Frontend dependencies were not found. Run npm --prefix frontend ci first.'
    }
    $node = Get-Command node -CommandType Application -ErrorAction Stop
    if ($PluginNames.Count -gt 0) {
        $plugins = @(
            foreach ($pluginName in $PluginNames) {
                if (-not $pluginName -or $pluginName -in @('.', '..') -or
                    $pluginName.Contains('/') -or $pluginName.Contains('\') -or
                    [IO.Path]::IsPathRooted($pluginName)) {
                    throw "Invalid external plugin folder name: $pluginName"
                }
                $pluginDir = Join-Path $SourceDir $pluginName
                if (-not (Test-Path -LiteralPath $pluginDir -PathType Container)) {
                    throw "Selected external plugin directory was not found: $pluginDir"
                }
                Get-Item -LiteralPath $pluginDir
            }
        )
    } else {
        $plugins = @(Get-ChildItem -LiteralPath $SourceDir -Directory | Where-Object { $_.Name -cne 'backup' })
    }

    if ($plugins.Count -eq 0) {
        Write-Host "No external plugins found in $SourceDir."
    } else {
        $tempDir = Join-Path $frontendDir ('.plugin-build.' + [guid]::NewGuid().ToString('N'))
        $frontendPrefix = [IO.Path]::GetFullPath($frontendDir).TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
        $tempDir = [IO.Path]::GetFullPath($tempDir)
        if (-not $tempDir.StartsWith($frontendPrefix, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Temporary build directory is outside frontend: $tempDir"
        }
        New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
        New-Item -ItemType Directory -Path $ReleaseDir -Force | Out-Null
        $tempPrefix = $tempDir.TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
        $releasePrefix = $ReleaseDir.TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar

        foreach ($plugin in $plugins) {
            $manifestPath = Join-Path $plugin.FullName 'manifest.json'
            $backendDir = Join-Path $plugin.FullName 'backend'
            $frontendComponent = Join-Path $plugin.FullName 'frontend\PluginComponent.vue'
            foreach ($requiredFile in @($manifestPath, (Join-Path $backendDir 'plugin.py'), $frontendComponent)) {
                if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
                    throw "Plugin $($plugin.Name) is missing required file: $requiredFile"
                }
            }

            $pluginBuildOutput = [IO.Path]::GetFullPath((Join-Path $tempDir ($plugin.Name + '.package')))
            $pluginOutput = [IO.Path]::GetFullPath((Join-Path $ReleaseDir $plugin.Name))
            if (-not $pluginBuildOutput.StartsWith($tempPrefix, [StringComparison]::OrdinalIgnoreCase) -or
                -not $pluginOutput.StartsWith($releasePrefix, [StringComparison]::OrdinalIgnoreCase)) {
                throw "Plugin output is outside the intended build directories: $($plugin.Name)"
            }

            $backendOutput = Join-Path $pluginBuildOutput 'backend'
            $frontendOutput = Join-Path $pluginBuildOutput 'frontend'
            New-Item -ItemType Directory -Path $backendOutput, $frontendOutput -Force | Out-Null
            Get-ChildItem -LiteralPath $backendDir -Force | ForEach-Object {
                Copy-Item -LiteralPath $_.FullName -Destination $backendOutput -Recurse -Force
            }
            Get-ChildItem -LiteralPath $backendOutput -Directory -Recurse -Filter '__pycache__' |
                Sort-Object { $_.FullName.Length } -Descending |
                ForEach-Object {
                    $cacheDir = [IO.Path]::GetFullPath($_.FullName)
                    if (-not $cacheDir.StartsWith($tempPrefix, [StringComparison]::OrdinalIgnoreCase)) {
                        throw "Cache directory is outside the temporary build directory: $cacheDir"
                    }
                    Remove-Item -LiteralPath $cacheDir -Recurse -Force
                }

            $env:PLUGIN_NAME = $plugin.Name
            $env:MANIFEST_PATH = $manifestPath
            $env:PLUGIN_SOURCE = $plugin.FullName
            $env:PLUGIN_OUTPUT = $pluginBuildOutput
            $env:TMP_DIR = $tempDir
            $env:FRONTEND_DIR = $frontendDir
            Push-Location $frontendDir
            try {
                & $node.Source $builder
                if ($LASTEXITCODE -ne 0) {
                    throw "Plugin $($plugin.Name) frontend build failed."
                }
            } finally {
                Pop-Location
            }

            if (Test-Path -LiteralPath $pluginOutput) {
                $outputItem = Get-Item -LiteralPath $pluginOutput -Force
                if (($outputItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                    throw "Plugin output cannot be a link: $pluginOutput"
                }
                Remove-Item -LiteralPath $pluginOutput -Recurse -Force
            }
            Move-Item -LiteralPath $pluginBuildOutput -Destination $pluginOutput
            Write-Host "Built $($plugin.Name) -> $pluginOutput"
        }

        Write-Host "External production plugins are ready in: $ReleaseDir"
    }
}
catch {
    Write-Error $_ -ErrorAction Continue
    $exitCode = 1
}
finally {
    if ($tempDir -and (Test-Path -LiteralPath $tempDir)) {
        try {
            $frontendPrefix = [IO.Path]::GetFullPath($frontendDir).TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
            $resolvedTempDir = [IO.Path]::GetFullPath($tempDir)
            if (-not $resolvedTempDir.StartsWith($frontendPrefix, [StringComparison]::OrdinalIgnoreCase)) {
                throw "Unsafe temporary cleanup target: $resolvedTempDir"
            }
            $tempItem = Get-Item -LiteralPath $resolvedTempDir -Force
            if (($tempItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                throw "Temporary build directory cannot be a link: $resolvedTempDir"
            }
            Remove-Item -LiteralPath $resolvedTempDir -Recurse -Force
        }
        catch {
            Write-Error $_ -ErrorAction Continue
            $exitCode = 1
        }
    }
}

exit $exitCode
