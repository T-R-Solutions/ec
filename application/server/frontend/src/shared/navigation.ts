export function projectHref(project: string, section = '', runId?: number): string {
  return '#/projects/' + encodeURIComponent(project) + (section ? '/' + section : '') + (runId ? '/' + runId : '')
}
