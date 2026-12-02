import { onBeforeUnmount, ref } from 'vue'
export type Route = { view: 'home' } | { view: 'missing' } | { view: 'project' | 'configuration' | 'runs'; project: string; runId?: number }
export function parseRoute(hash: string): Route | undefined {
  if (['#workspace-content', '#access-content'].includes(hash)) return undefined
  if (!hash || hash === '#' || hash === '#/') return { view: 'home' }
  const match = /^#\/projects\/([^/]+)(?:\/(configuration|runs)(?:\/([1-9][0-9]*))?)?$/.exec(hash)
  if (!match || (match[3] && match[2] !== 'runs')) return { view: 'missing' }
  try {
    const project = decodeURIComponent(match[1])
    if (!project || /[\/\x00-\x1f]/.test(project) || (match[3] && !Number.isSafeInteger(Number(match[3])))) return { view: 'missing' }
    return { view: match[2] as 'configuration' | 'runs' ?? 'project', project, ...(match[3] ? { runId: Number(match[3]) } : {}) }
  } catch { return { view: 'missing' } }
}
export { projectHref } from '../shared/navigation'
export function useNavigation() {
  const current = () => typeof window === 'undefined' ? '' : window.location?.hash ?? ''
  const route = ref<Route>(parseRoute(current()) ?? { view: 'home' })
  const update = () => { const value = parseRoute(current()); if (value) route.value = value }
  if (typeof window !== 'undefined') window.addEventListener('hashchange', update)
  onBeforeUnmount(() => { if (typeof window !== 'undefined') window.removeEventListener('hashchange', update) })
  return route
}
