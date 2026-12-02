import { useDrafts } from './drafts'
export { useDrafts as configurationWorkspace } from './drafts'
export { default as Configuration } from './Configuration.vue'
export function clearConfigurationSession() { useDrafts().clear() }
