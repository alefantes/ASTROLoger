// ASTROLoger/frontend/src/plugins/pluginManager.js

import { defineComponent, h, shallowRef } from 'vue'
import axios from 'axios'
import { FRONTEND_VERSION } from '../version'

export const pluginModulesByZone = shallowRef({})
export const pluginFrontendIssues = shallowRef({})
const loadedPluginStyles = new Map()
const loadedPluginScripts = new Map()
const customElementAdapters = new Map()

//const pluginComponentModules = import.meta.glob('../../../plugins/backup/frontend/**/*.vue', { eager: true })
const pluginComponentModules = import.meta.glob('../../../plugins/**/frontend/**/*.vue', { eager: true })

function versionParts(value) {
  const match = String(value || '').trim().match(/^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?/i)
  return match ? match.slice(1, 4).map((part) => Number(part || 0)) : null
}

function meetsMinimumVersion(currentVersion, minimumVersion) {
  if (minimumVersion == null || String(minimumVersion).trim() === '') return true

  const current = versionParts(currentVersion)
  const minimum = versionParts(minimumVersion)
  if (!current || !minimum) return false

  for (let index = 0; index < 3; index += 1) {
    if (current[index] > minimum[index]) return true
    if (current[index] < minimum[index]) return false
  }
  return true
}

function supportsPluginVersions(plugin, currentAstrologerVersion) {
  const requirements = [
    ['ASTROLoger', plugin.minimum_astrologer_version, currentAstrologerVersion],
    ['frontend', plugin.minimum_frontend_version, FRONTEND_VERSION]
  ]

  for (const [label, minimumVersion, currentVersion] of requirements) {
    if (meetsMinimumVersion(currentVersion, minimumVersion)) continue
    console.warn(
      `Plugin ${plugin.name} is hidden: requires ${label} >= ${minimumVersion}, current version is ${currentVersion || 'unknown'}`
    )
    return false
  }

  return true
}


function buildModuleMatchCandidates(moduleConfig) {
  const candidates = []
  const folderName = (moduleConfig.folder_name || '').trim().toLowerCase()
  const moduleName = (moduleConfig.name || '').trim().toLowerCase()

  if (moduleName) candidates.push(moduleName)
  if (folderName && folderName !== moduleName) candidates.push(folderName)

  return [...new Set(candidates)]
}

function normalizePath(pathValue) {
  return pathValue.replace(/\\/g, '/').toLowerCase()
}

function isZone(value) {
  return typeof value === 'string' && value.trim() !== ''
}

function normalizeZone(rawZone) {
  if (isZone(rawZone)) return rawZone.trim().toLowerCase()
  if (rawZone && typeof rawZone === 'object' && isZone(rawZone.zone)) {
    return rawZone.zone.trim().toLowerCase()
  }
  return 'settings'
}

function normalizeOrder(value) {
  return typeof value === 'number' ? value : Number.MAX_SAFE_INTEGER
}

function loadPluginStyle(url) {
  if (loadedPluginStyles.has(url)) return loadedPluginStyles.get(url)

  const normalizedUrl = new URL(url, document.baseURI).href
  const existing = Array.from(document.querySelectorAll('link[data-astrologer-plugin-style]'))
    .find((link) => link.href === normalizedUrl)
  if (existing) {
    loadedPluginStyles.set(url, Promise.resolve())
    return loadedPluginStyles.get(url)
  }

  const loadPromise = new Promise((resolve, reject) => {
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = url
    link.dataset.astrologerPluginStyle = url
    link.onload = () => resolve()
    link.onerror = () => reject(new Error(`Could not load plugin stylesheet: ${url}`))
    document.head.appendChild(link)
  })
  loadedPluginStyles.set(url, loadPromise)
  return loadPromise
}

function loadPluginScript(url) {
  if (loadedPluginScripts.has(url)) return loadedPluginScripts.get(url)

  const loadPromise = new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = url
    script.async = true
    script.dataset.astrologerPluginBundle = url
    script.onload = () => resolve()
    script.onerror = () => reject(new Error(`Could not load plugin bundle: ${url}`))
    document.head.appendChild(script)
  })
  loadedPluginScripts.set(url, loadPromise)
  loadPromise.catch(() => loadedPluginScripts.delete(url))
  return loadPromise
}

async function loadCompiledPlugin(frontendConfig, pluginName) {
  if (!frontendConfig?.bundle || !frontendConfig?.component_url) {
    return null
  }

  try {
    for (const styleUrl of frontendConfig.style_urls || []) {
      await loadPluginStyle(styleUrl)
    }

    if (frontendConfig.component_global) {
      const globalName = frontendConfig.component_global
      if (!window[globalName]) await loadPluginScript(frontendConfig.component_url)
      const component = window[globalName]
      if (!component) {
        throw new Error(`Plugin bundle did not expose ${globalName}`)
      }
      return component
    }

    if (frontendConfig.component_tag) {
      if (!customElements.get(frontendConfig.component_tag)) {
        await import(/* @vite-ignore */ frontendConfig.component_url)
      }
      if (!customElements.get(frontendConfig.component_tag)) {
        throw new Error(`Plugin bundle did not register <${frontendConfig.component_tag}>`)
      }
      return getCustomElementAdapter(frontendConfig.component_tag)
    }

    throw new Error('Compiled plugin manifest must define component_global or component_tag')
  } catch (err) {
    console.error(`Failed to load compiled plugin ${pluginName}`, err)
    return null
  }
}

function getCustomElementAdapter(tagName) {
  if (!tagName) return null
  if (customElementAdapters.has(tagName)) return customElementAdapters.get(tagName)

  const adapter = defineComponent({
    name: `PluginElement_${tagName.replace(/[^a-zA-Z0-9]/g, '_')}`,
    props: {
      context: { type: Object, default: () => ({}) },
      plugin: { type: Object, default: () => ({}) }
    },
    setup(props) {
      return () => h(tagName, {
        ref: (element) => {
          if (element) {
            element.context = props.context
            element.plugin = props.plugin
          }
        }
      })
    }
  })

  customElementAdapters.set(tagName, adapter)
  return adapter
}

function resolvePluginComponent(moduleConfig, componentFile) {
  const target = String(componentFile || 'PluginComponent.vue').replace(/^\/+/, '')
  const targetLower = target.toLowerCase()
  const candidateKeys = buildModuleMatchCandidates(moduleConfig)
  const keys = Object.keys(pluginComponentModules)

  for (const key of keys) {
    const normalizedPath = normalizePath(key)

    if (!normalizedPath.endsWith(`/${targetLower}`)) {
      continue
    }

    const matchByFolder = candidateKeys.some((candidate) =>
      normalizedPath.includes(`/${candidate}/frontend/`)
    )

    if (matchByFolder) {
      return pluginComponentModules[key].default || pluginComponentModules[key]
    }
  }

  return null
}

function normalizeMounts(frontendConfig) {
  if (Array.isArray(frontendConfig?.mounts) && frontendConfig.mounts.length > 0) {
    return frontendConfig.mounts
      .filter((mount) => mount && typeof mount === 'object' && isZone(mount.zone))
      .map((mount) => ({
        ...mount,
        zone: normalizeZone(mount.zone),
        order: normalizeOrder(mount.order)
      }))
  }

  // Совместимость со старым frontend.zones
  const zones = frontendConfig?.zones

  if (!zones) {
    return [{
      id: 'settings',
      zone: 'settings',
      component: frontendConfig?.component || 'PluginComponent.vue',
      title: frontendConfig?.title,
      order: 100
    }]
  }

  if (Array.isArray(zones)) {
    return zones
      .map((item) => {
        if (isZone(item)) {
          return {
            id: `zone-${item}`,
            zone: normalizeZone(item),
            component: frontendConfig?.component || 'PluginComponent.vue',
            title: frontendConfig?.title,
            order: 100
          }
        }

        if (!item || typeof item !== 'object' || !isZone(item.zone)) {
          return null
        }

        return {
          ...item,
          zone: normalizeZone(item.zone),
          component: item.component || frontendConfig?.component || 'PluginComponent.vue',
          order: normalizeOrder(item.order)
        }
      })
      .filter(Boolean)
  }

  if (typeof zones === 'object' && isZone(zones.zone)) {
    return [{
      ...zones,
      zone: normalizeZone(zones.zone),
      component: zones.component || frontendConfig?.component || 'PluginComponent.vue',
      order: normalizeOrder(zones.order)
    }]
  }

  return []
}

function createModuleEntry(moduleConfig, mountConfig, compiledComponent = null) {
  const componentFile = mountConfig.component || moduleConfig.frontend?.component || 'PluginComponent.vue'
  const frontendConfig = moduleConfig.frontend || {}
  const isCompiledPlugin = Boolean(frontendConfig.bundle)
  const legacyCustomElement = isCompiledPlugin && frontendConfig.component_tag && customElements.get(frontendConfig.component_tag)
    ? getCustomElementAdapter(frontendConfig.component_tag)
    : null
  const component = compiledComponent || legacyCustomElement || (isCompiledPlugin
    ? null
    : (componentFile ? resolvePluginComponent(moduleConfig, componentFile) : null))

  return {
    moduleId: moduleConfig.id || moduleConfig.name,
    id: `${moduleConfig.name}-${moduleConfig.version || '0'}-${mountConfig.id || mountConfig.zone}`,
    name: moduleConfig.name,
    displayName: moduleConfig.display_name || moduleConfig.displayName || moduleConfig.name,
    folderName: moduleConfig.folder_name,
    description: moduleConfig.description,
    version: moduleConfig.version,

    zone: mountConfig.zone,
    mount: mountConfig,
    order: mountConfig.order,

    component,

    label: mountConfig.title || moduleConfig.display_name || moduleConfig.name,
    title: mountConfig.title || moduleConfig.display_name || moduleConfig.name,
    icon: mountConfig.icon,
    path: mountConfig.path,
    routeName: mountConfig.name || mountConfig.route,

    raw: moduleConfig
  }
}


function createSettingsModuleEntry(moduleConfig, component) {
  const name = moduleConfig.name
  const mount = {
    id: `${name}-settings`,
    zone: 'plugin_settings',
    component: moduleConfig.settings?.component || null,
    order: normalizeOrder(moduleConfig.settings?.order)
  }

  return {
    moduleId: moduleConfig.id || name,
    id: `${name}-${moduleConfig.version || '0'}-settings`,
    name,
    displayName: moduleConfig.display_name || moduleConfig.displayName || name,
    folderName: moduleConfig.folder_name,
    description: moduleConfig.description,
    version: moduleConfig.version,
    zone: 'plugin_settings',
    mount,
    order: mount.order,
    component,
    label: moduleConfig.display_name || moduleConfig.displayName || name,
    title: moduleConfig.display_name || moduleConfig.displayName || name,
    raw: moduleConfig
  }
}

export async function loadModules() {
  try {
    const res = await axios.get('/api/v1/plugins/')
    const plugins = res.data || []
    let currentAstrologerVersion = null
    try {
      const versionRes = await axios.get('/api/v1/version/')
      currentAstrologerVersion = versionRes.data?.backend || null
    } catch (err) {
      console.warn('Could not determine ASTROLoger version for plugin compatibility checks', err)
    }
    const zones = {}
    let registrationOrder = 0

    for (const moduleConfig of plugins) {
      if (!supportsPluginVersions(moduleConfig, currentAstrologerVersion)) continue

      const frontendConfig = moduleConfig.frontend || {}
      const runtimeEnabled = moduleConfig?.runtime_enabled ?? moduleConfig?.enabled
      const hasSettings = Boolean(moduleConfig.settings)
      const primaryComponentFile = frontendConfig.mounts?.find(mount => typeof mount?.component === 'string')?.component
        || frontendConfig.component
        || 'PluginComponent.vue'
      const settingsComponentFile = moduleConfig.settings?.component || primaryComponentFile
      let compiledComponent = null
      if (frontendConfig.bundle && (runtimeEnabled || hasSettings)) {
        compiledComponent = await loadCompiledPlugin(frontendConfig, moduleConfig.name)
      }
      const settingsComponent = frontendConfig.bundle
        ? (hasSettings ? compiledComponent : null)
        : (hasSettings ? resolvePluginComponent(moduleConfig, settingsComponentFile) : null)
      if (settingsComponent) {
        zones.plugin_settings ||= []
        zones.plugin_settings.push(createSettingsModuleEntry(moduleConfig, settingsComponent))
      }
      if (!runtimeEnabled) continue

      compiledComponent ||= frontendConfig.bundle
        ? await loadCompiledPlugin(frontendConfig, moduleConfig.name)
        : null
      const mounts = normalizeMounts(frontendConfig)

      for (const mountConfig of mounts) {
        const zoneName = normalizeZone(mountConfig.zone)

        if (!zones[zoneName]) {
          zones[zoneName] = []
        }

        zones[zoneName].push({
          ...createModuleEntry(moduleConfig, mountConfig, compiledComponent),
          registrationOrder: registrationOrder++
        })
      }
    }

    // Equal priorities preserve the backend's persistent FIFO registration order.
    Object.keys(zones).forEach((zoneName) => {
      zones[zoneName] = zones[zoneName].sort(
        (a, b) => (a.order || Number.MAX_SAFE_INTEGER) - (b.order || Number.MAX_SAFE_INTEGER)
          || a.registrationOrder - b.registrationOrder
      )
    })

    const rejectedRoutes = registerPluginRoutes(window.__ASTROLOGER_ROUTER__, zones)
    if (rejectedRoutes.length) {
      zones.routes = (zones.routes || []).filter((route) => !rejectedRoutes.some((rejected) => (
        rejected.plugin === route
      )))
      zones.main_menu = (zones.main_menu || []).filter((menu) => !rejectedRoutes.some((rejected) => (
        rejected.plugin.moduleId === menu.moduleId && (
          (rejected.plugin.path && menu.path && normalizeRoutePath(rejected.plugin.path) === normalizeRoutePath(menu.path)) ||
          (rejected.plugin.routeName && rejected.plugin.routeName === menu.routeName)
        )
      )))
    }

    pluginFrontendIssues.value = Object.fromEntries(
      rejectedRoutes.map(({ plugin, issue }) => [plugin.name || plugin.moduleId, issue])
    )
    pluginModulesByZone.value = zones

  } catch (err) {
    console.error('Failed to load modules', err)
    pluginFrontendIssues.value = {}
    pluginModulesByZone.value = {}
  }
}

export function getZoneModules(zoneName) {
  return pluginModulesByZone.value[zoneName] || []
}

export function registerPluginRoutes(router, zones = pluginModulesByZone.value) {
  if (!router) return []

  const routeModules = zones.routes || []
  const rejectedRoutes = []
  const pathsInUse = new Map()
  const namesInUse = new Map()

  for (const route of router.getRoutes()) {
    const normalizedPath = normalizeRoutePath(route.path)
    if (normalizedPath && !pathsInUse.has(normalizedPath)) {
      pathsInUse.set(normalizedPath, {
        pluginName: null,
        label: route.name ? `application route "${String(route.name)}"` : 'application route'
      })
    }
    if (route.name && !namesInUse.has(route.name)) {
      namesInUse.set(route.name, { pluginName: null, path: route.path })
    }
  }

  for (const plugin of routeModules) {
    if (!plugin.path || !plugin.component) {
      console.warn('Plugin route skipped:', plugin)
      continue
    }

    const routeName = plugin.routeName || `plugin-${plugin.moduleId}`
    const normalizedPath = normalizeRoutePath(plugin.path)
    const pathOwner = pathsInUse.get(normalizedPath)
    const nameOwner = namesInUse.get(routeName)

    if (pathOwner || nameOwner) {
      let issue
      if (pathOwner) {
        const owner = pathOwner.pluginName
          ? `plugin "${pathOwner.pluginName}"`
          : pathOwner.label
        issue = {
          code: 'route_path_conflict',
          value: plugin.path,
          message: `path "${plugin.path}" is already used by ${owner}`
        }
      } else {
        const owner = nameOwner.pluginName
          ? `plugin "${nameOwner.pluginName}"`
          : `application route at "${nameOwner.path}"`
        issue = {
          code: 'route_name_conflict',
          value: routeName,
          message: `route name "${routeName}" is already used by ${owner}`
        }
      }
      reportPluginRouteConflict(plugin, issue.message)
      rejectedRoutes.push({ plugin, issue })
      continue
    }

    router.addRoute({
      path: plugin.path,
      name: routeName,
      component: plugin.component
    })
    const owner = { pluginName: plugin.name || plugin.moduleId }
    pathsInUse.set(normalizedPath, owner)
    namesInUse.set(routeName, { ...owner, path: plugin.path })
  }

  return rejectedRoutes
}

function normalizeRoutePath(path) {
  const normalized = String(path || '').trim().toLowerCase().replace(/\/+$/, '')
  return normalized || '/'
}

const reportedRouteConflicts = new Set()

function reportPluginRouteConflict(plugin, conflict) {
  const message = `Plugin "${plugin.name || plugin.moduleId}" was not added: ${conflict}`
  const issueKey = `${plugin.moduleId}:${conflict}`
  if (reportedRouteConflicts.has(issueKey)) return
  reportedRouteConflicts.add(issueKey)

  console.error(`[PLUGINS][ERROR] ${message}`)
  axios.post('/api/v1/plugins/diagnostics', { message }).catch((err) => {
    console.error('[PLUGINS][ERROR] Could not write route conflict to the application log', err)
  })
}
