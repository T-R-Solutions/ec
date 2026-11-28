export class ApiError extends Error {
  constructor(public status: number, public code: string) { super(`${status}: ${code}`) }
}
export type Api = <T>(path: string, body?: unknown, signal?: AbortSignal, method?: string) => Promise<T>
export async function signIn(login: string, password: string): Promise<{token:string;identity:string;expires:string}> {
  const response = await fetch('/api/v1/session', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ login, password }), cache: 'no-store', credentials: 'omit',
  })
  const value = await response.json()
  if (!response.ok) throw new ApiError(response.status, value.code)
  if (!value || typeof value.token !== 'string' || !value.token || /\s/.test(value.token)
    || typeof value.identity !== 'string' || !value.identity
    || typeof value.expires !== 'string' || !Number.isFinite(Date.parse(value.expires))) {
    throw new ApiError(502, 'invalid_session_response')
  }
  return value
}
export function client(token: string, expired: () => void): Api {
  return async <T>(path: string, body?: unknown, signal?: AbortSignal, method?: string): Promise<T> => {
    const r = await fetch('/api/v1' + path, { method: method ?? (body === undefined ? 'GET' : 'POST'), signal,
      headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body), cache: 'no-store' })
    const value = await r.json()
    if (!r.ok) { if (r.status === 401) expired(); throw new ApiError(r.status, value.code) }
    return value as T
  }
}
export const projectPath = (project: string) => '/projects/' + encodeURIComponent(project)
