# Plugin Modules

This project keeps extension modules inside the root `plugins/` folder.

Current structure:

- `plugins/core/<module_name>/manifest.json`
- `plugins/core/<module_name>/backend/plugin.py`
- `plugins/core/<module_name>/frontend/PluginComponent.vue`

`plugins/public/<module_name>` is used for user-installed modules.

If you prefer a simpler layout, module folder can also be placed directly in `plugins/<module_name>`.

## Installed macOS production packages

The packaged macOS app reads ready-to-use external plugins from the `plugins/`
folder beside `ASTROLoger.app`. Each plugin is a subfolder containing its
manifest, backend entry point, and plain JavaScript/CSS frontend files. The app
does not compile or load Vue source from this directory.

The frontend manifest uses `js`, `css`, and `component_tag` to identify the
production assets and the browser custom element registered by the JavaScript:

```json
{
  "name": "weather",
  "version": "1.0.0",
  "frontend": {
    "js": "frontend/plugin.js",
    "css": "frontend/plugin.css",
    "component_tag": "astro-weather",
    "mounts": [
      { "zone": "routes", "path": "/weather", "name": "PluginWeather" },
      { "zone": "main_menu", "path": "/weather", "title": "Weather" }
    ]
  }
}
```

The JavaScript registers the named custom element using browser APIs; it must
not depend on Vue. The stylesheet is loaded before the script. The package can
also contain `backend/plugin.py` for its API routes.

## Licensing and dependencies

Plugins submitted for inclusion in the official ASTROLoger project are
accepted only from a natural person under the ASTROLoger Contributor License
Agreement version 1.3.

The contributor's original backend code, frontend components, manifest,
tests, documentation, and other original plugin materials are the
Contribution covered by the CLA. Runtimes, frameworks, libraries, packages,
fonts, build tools, data sources, services, and vendor components used through
imports, public APIs, dependency manifests, package managers, or approved
build tooling remain Third-Party Dependencies under their own licenses.

Current approved frontend examples include Vue, Vuetify, Pinia, Vue Router,
Vue I18n, Axios, FullCalendar, Vue Leaflet, Leaflet, Vue Quill, DOMPurify, LocalForage,
Material Design Icons, Vite, D3-Celestial, and D3. Current approved backend
examples are declared in `backend/requirements.txt`. The authoritative lists
are the project manifests, lockfiles, vendor notices, and
`../Licenses/THIRD_PARTY_NOTICES.md`.

Every introduced or changed dependency must be listed in the pull request
with its name, version, source URL, license, intended use, build inclusion,
and required notices.

Approved package managers and build tooling may install, compile, transform,
minify, link, and bundle approved dependencies when their licenses permit it
and required notices are preserved. Outside that process, do not manually
copy, vendor, embed, modify, or redistribute third-party code, snippets,
images, fonts, data, catalogs, or binaries without prior written approval from
Alefantes.

An approved Third-Party Dependency is not relicensed under the CLA. Alefantes
may relicense the original plugin Contribution without further
approval from its contributor, while each dependency remains under its own
license.

GPL, AGPL, SSPL, copyleft, source-available, and similarly restrictive
dependencies require prior written approval before submission.

## Manifest format

`manifest.json` must include at least:

- `name` - unique module identifier
- `version` - module version

Optional fields used by frontend integration:

- `display_name` - text for lists
- `description` - module description
- `frontend`:
  - `component` - component filename in `frontend/` folder, default `PluginComponent.vue`
  - `zones` - where to mount module UI

`zones` can be one object or array:

```json
{
  "name": "my_module",
  "version": "1.0.0",
  "display_name": "My Module",
  "description": "Description",
  "frontend": {
    "component": "PluginComponent.vue",
    "zones": [
      {
        "zone": "settings",
        "order": 10,
        "title": "My Module",
        "id": "settings-main",
        "anchor": "system"
      }
    ]
  }
}
```

Supported zone key:

- `zone`: target area in frontend (for now implemented: `settings`)
- `order`: numeric order inside same zone
- `title`: caption in the container
- `id`: optional stable id inside zone
- `anchor`: optional name for future placement hints

## Load behavior

- On backend startup `load_plugins` reads manifests and registers backend routers from `backend/plugin.py`.
- `/api/v1/plugins/` returns manifest metadata and enabled state.
- Frontend `loadModules()` reads this list and resolves component from
  `plugins/**/frontend/**/*.vue` and mounts by zone.
