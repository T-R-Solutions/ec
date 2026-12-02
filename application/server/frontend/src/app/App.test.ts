import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from './App.vue'
import { useSession } from '../domains/access/src'
import { configurationWorkspace } from '../domains/configuration/src'
import { useSubmissions } from '../domains/runs/src/submission'
import { yamlHash } from '../domains/configuration/src/publication'
import { all, button, deferred, event, input, mount, settle } from '../../test-support/renderer'

let cleanup: (() => void) | undefined
beforeEach(() => {
  vi.useFakeTimers()
  vi.stubGlobal('Document', class {})
  vi.stubGlobal('ShadowRoot', class {})
  vi.stubGlobal('window', new EventTarget())
})
afterEach(() => { cleanup?.(); cleanup = undefined; vi.useRealTimers(); vi.unstubAllGlobals() })

const response = (value: unknown, status = 200) => ({ ok: status < 400, status, json: async () => value })
function setup(fetch = vi.fn().mockResolvedValue(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' }))) {
  vi.stubGlobal('fetch', vi.fn((url: string, ...args: unknown[]) => url === '/api/v1/projects' ? Promise.resolve(response({ projects: [] })) : fetch(url, ...args)))
  const wrapper = mount(App)
  cleanup = wrapper.unmount
  return { ...wrapper, fetch }
}
const field = (root: ReturnType<typeof mount>['root']) => all(root, 'input')[0]
const feedback = (root: ReturnType<typeof mount>['root']) => all(root, 'div').find(node => node.props.class === 'feedback-content')?.text ?? ''
async function enter(root: ReturnType<typeof mount>['root'], credential = 'viewer') {
  await input(field(root), credential)
  await input(all(root, 'input')[1], 'private-password')
  await event(all(root, 'form')[0], 'submit')
  const user = all(root, 'button').find(node => node.props['aria-label'] === 'Opções do usuário')
  if (user) await event(user, 'click')
}

test('entrada expõe apenas login e confirma sessão retornada pela API, com revogação', async () => {
  const { root, fetch } = setup()
  expect(root.text).toContain('Acessar sua conta')
  expect(all(root, 'nav')).toHaveLength(0)
  expect(root.text).not.toContain('demonstração')
  expect(root.text).not.toContain('Galeria')
  expect(root.text).not.toContain('Sua sessão permanece apenas nesta aba')
  expect(root.text).not.toContain('Seu próximo trabalho')
  expect(fetch).not.toHaveBeenCalled()
  await enter(root)
  expect(root.text).toContain('Projetos')
  expect(root.text).toContain('viewer')
  expect(root.text).toContain('2030-01-01')
  expect(all(root, 'input')).toHaveLength(1)
  expect(fetch).toHaveBeenCalledWith('/api/v1/session', expect.objectContaining({ method: 'POST', body: JSON.stringify({ login: 'viewer', password: 'private-password' }) }))
  await event(button(root, 'Revogar e sair'), 'click')
  expect(root.text).toContain('Acessar sua conta')
  expect(feedback(root)).toContain('Sessão encerrada')
  expect(root.text).not.toContain('viewer')
  expect(fetch).toHaveBeenCalledWith('/api/v1/session', expect.objectContaining({ method: 'DELETE' }))
})

test('usuário vazio ou apenas espaços não consulta API e orienta preenchimento', async () => {
  const { root, fetch } = setup()
  await enter(root, '   ')
  expect(feedback(root)).toContain('Informe seu usuário')
  expect(field(root).props['aria-invalid']).toBe('true')
  expect(field(root).focused).toBe(true)
  expect(fetch).not.toHaveBeenCalled()
  await input(field(root), 'nova-sessao')
  expect(feedback(root)).not.toContain('Informe seu usuário')
})

test.each([401, 403])('sessão recusada (%i) conserva tela pública e limpa credencial', async status => {
  const { root } = setup(vi.fn().mockResolvedValue(response({ code: 'invalid_session' }, status)))
  await enter(root)
  expect(feedback(root)).toContain('Usuário ou senha incorretos')
  expect(root.text).not.toContain('Projetos')
  expect(all(root, 'input')[1].value).toBe('')
  expect(field(root).props['aria-describedby']).toContain('signin-error')
})

test('erro de conexão permite nova tentativa sem guardar token', async () => {
  const fetch = vi.fn().mockRejectedValueOnce(new Error('offline')).mockResolvedValue(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' }))
  const { root } = setup(fetch)
  await enter(root)
  expect(feedback(root)).toContain('Confira a conexão')
  expect(all(root, 'input')[1].value).toBe('')
  expect(field(root).props['aria-invalid']).toBeUndefined()
  await enter(root, 'outro-token')
  expect(root.text).toContain('Projetos')
})

test('envio pendente bloqueia duplicação até a confirmação', async () => {
  const pending = deferred<ReturnType<typeof response>>()
  const fetch = vi.fn().mockReturnValue(pending.promise)
  const { root } = setup(fetch)
  await input(field(root), 'viewer')
  await input(all(root, 'input')[1], 'private-password')
  const form = all(root, 'form')[0]
  const first = event(form, 'submit')
  await settle()
  expect(all(root, 'input')[1].value).toBe('')
  expect(field(root).props.disabled).toBe(true)
  expect(feedback(root)).toContain('Verificando suas credenciais')
  await event(form, 'submit')
  expect(fetch).toHaveBeenCalledTimes(1)
  pending.resolve(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' }))
  await first
  expect(root.text).toContain('Projetos')
})

test('falha de revogação encerra acesso local e comunica confirmação remota ausente', async () => {
  const fetch = vi.fn().mockResolvedValueOnce(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' })).mockRejectedValue(new Error('offline'))
  const { root } = setup(fetch)
  await enter(root)
  await event(button(root, 'Revogar e sair'), 'click')
  expect(feedback(root)).toContain('não foi possível confirmar a revogação')
  expect(root.text).toContain('Acessar sua conta')
  expect(root.text).not.toContain('viewer')
})

test('revalida a cada 30s sem sobreposição; 401 retorna à entrada e encerra os timers', async () => {
  const pending = deferred<ReturnType<typeof response>>()
  const fetch = vi.fn().mockResolvedValueOnce(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' })).mockReturnValue(pending.promise)
  const { root } = setup(fetch)
  await enter(root)
  await vi.advanceTimersByTimeAsync(30_000)
  expect(root.text).toContain('Verificando sessão')
  expect(root.text).not.toContain('Você está conectado')
  window.dispatchEvent(new Event('focus'))
  await vi.advanceTimersByTimeAsync(30_000)
  expect(fetch).toHaveBeenCalledTimes(2)
  pending.resolve(response({ code: 'invalid_session' }, 401))
  await settle()
  expect(root.text).toContain('Acessar sua conta')
  expect(root.text).not.toContain('viewer')
  expect(vi.getTimerCount()).toBe(0)
  window.dispatchEvent(new Event('focus'))
  await settle()
  expect(fetch).toHaveBeenCalledTimes(2)
})

test('erro de transporte informa confirmação desatualizada e retomar foco tenta novamente', async () => {
  const fetch = vi.fn()
    .mockResolvedValueOnce(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' }))
    .mockRejectedValueOnce(new Error('offline'))
    .mockResolvedValue(response({ token: 'opaque', identity: 'identidade confirmada novamente', expires: '2031-01-01' }))
  const { root } = setup(fetch)
  await enter(root)
  await vi.advanceTimersByTimeAsync(30_000)
  expect(root.text).toContain('Não foi possível confirmar a sessão')
  expect(root.text).toContain('Última identidade confirmada')
  expect(root.text).not.toContain('Você está conectado')
  expect(root.text).not.toContain('Acesso confirmado')
  window.dispatchEvent(new Event('focus'))
  await settle()
  expect(root.text).toContain('Projetos')
  expect(root.text).toContain('identidade confirmada novamente')
  expect(root.text).toContain('2031-01-01')
})

test('expiração informada pelo servidor encerra sessão mesmo com verificação pendente', async () => {
  const fetch = vi.fn().mockResolvedValueOnce(response({ token: 'opaque', identity: 'viewer', expires: new Date(Date.now() + 1_000).toISOString() }))
    .mockReturnValue(deferred().promise)
  const { root } = setup(fetch)
  await enter(root)
  window.dispatchEvent(new Event('focus'))
  await settle()
  expect(root.text).toContain('Verificando sessão')
  await vi.advanceTimersByTimeAsync(1_000)
  expect(root.text).toContain('Acessar sua conta')
  expect(root.text).not.toContain('viewer')
  expect(vi.getTimerCount()).toBe(0)
})

test('desmontagem remove listener e timers e aborta consulta em andamento', async () => {
  const remove = vi.spyOn(window, 'removeEventListener')
  const pending = deferred<ReturnType<typeof response>>()
  const fetch = vi.fn().mockResolvedValueOnce(response({ token: 'opaque', identity: 'viewer', expires: '2030-01-01' })).mockReturnValue(pending.promise)
  const { root } = setup(fetch)
  await enter(root)
  window.dispatchEvent(new Event('focus'))
  await settle()
  const signal = fetch.mock.calls[1][1].signal as AbortSignal
  expect(signal.aborted).toBe(false)
  cleanup!(); cleanup = undefined
  expect(signal.aborted).toBe(true)
  expect(remove).toHaveBeenCalledWith('focus', expect.any(Function))
  expect(vi.getTimerCount()).toBe(0)
  window.dispatchEvent(new Event('focus'))
  pending.resolve(response({ token: 'opaque', identity: 'resposta tardia', expires: '2031-01-01' }))
  await settle()
  expect(fetch).toHaveBeenCalledTimes(2)
})


test('senha ausente não envia; controle de visibilidade preserva valor e semântica', async () => {
  const { root, fetch } = setup()
  await input(field(root), 'viewer')
  await event(all(root, 'form')[0], 'submit')
  expect(feedback(root)).toContain('Informe sua senha')
  const password = all(root, 'input')[1]
  expect(password.focused).toBe(true)
  expect(fetch).not.toHaveBeenCalled()
  await input(password, 'private-password')
  const toggle = all(root, 'button').find(node => node.props['aria-label'] === 'Mostrar senha')!
  expect(password.props.autocomplete).toBe('current-password')
  await event(toggle, 'click')
  expect(password.props.type).toBe('text')
  expect(password.value).toBe('private-password')
  expect(toggle.props['aria-label']).toBe('Ocultar senha')
  await event(toggle, 'click')
  expect(password.props.type).toBe('password')
})

test('limite de tentativas orienta espera e permite recuperação', async () => {
  const { root } = setup(vi.fn().mockResolvedValue(response({ code: 'rate_limit' }, 429)))
  await enter(root)
  expect(feedback(root)).toContain('Muitas tentativas')
  expect(feedback(root)).not.toContain('alguns minutos')
  expect(field(root).props['aria-invalid']).toBeUndefined()
  expect(all(root, 'input')[1].value).toBe('')
  expect(all(root, 'input')[1].props.disabled).toBe(false)
})

test('401 ao carregar projetos limpa contexto privado e volta ao login', async () => {
  const fetch = vi.fn(async (url: string) => response(url === '/api/v1/session' ? { token: 'opaque', identity: 'viewer', expires: '2030-01-01' } : { code: 'invalid_session' }, url === '/api/v1/session' ? 200 : 401))
  vi.stubGlobal('fetch', fetch)
  const wrapper = mount(App)
  cleanup = wrapper.unmount
  await enter(wrapper.root)
  expect(wrapper.root.text).toContain('Acessar sua conta')
  expect(wrapper.root.text).not.toContain('viewer')
  expect(all(wrapper.root, 'nav')).toHaveLength(0)
  expect(vi.getTimerCount()).toBe(0)
})


test('URL de projeto dirige conteúdo autenticado; hash de skip não descarta contexto e hashchange volta à home', async () => {
  Object.assign(window, { location: { hash: '#/projects/ec' } })
  vi.stubGlobal('fetch',vi.fn(async(url:string)=>response(url==='/api/v1/session'?{token:'opaque',identity:'viewer',expires:'2030-01-01'}:url==='/api/v1/projects'?{projects:[{project:'ec',role:'viewer',published:2,effective:1}]}:{project:'ec',published:2,effective:1})))
  const wrapper=mount(App);cleanup=wrapper.unmount;await enter(wrapper.root)
  expect(wrapper.root.text).toContain('Publicada: r2 · Efetiva: r1');expect(wrapper.root.text).not.toContain('Buscar projetos pelo nome')
  window.location.hash='#workspace-content';window.dispatchEvent(new Event('hashchange'));await settle()
  expect(wrapper.root.text).toContain('Publicada: r2 · Efetiva: r1')
  window.location.hash='#/';window.dispatchEvent(new Event('hashchange'));await settle()
  expect(wrapper.root.text).toContain('Acompanhe os projetos aos quais você tem acesso');expect(all(wrapper.root,'h1')[0].focused).toBe(true)
})


test('composição limpa rascunho e pedidos no mesmo turno da sessão; respostas tardias não os restauram', async () => {
  const { root } = setup()
  await enter(root)
  const session = useSession(), drafts = configurationWorkspace(), submissions = useSubmissions()
  const d = drafts.open('ec'), original = '# privado\r\nproject: ec\r\n'
  d.initialized = true; d.yaml = original; d.baseline = original; d.base = 3
  d.validation = { yaml:original,base:3,value:{valid:true} }
  const publication = deferred(), submission = deferred()
  const published = drafts.publish(vi.fn().mockReturnValue(publication.promise),'ec',true)
  const submitted = submissions.submit(vi.fn().mockReturnValue(submission.promise),'ec',3,true)
  const publicationRequest = d.pending!, submissionRequest = submissions.open('ec').pending!
  session.clear()
  // Sem nextTick/settle: a geração invalida ambos os domínios sincronamente.
  expect(drafts.open('ec').yaml).toBe('')
  expect(drafts.open('ec').pending).toBeUndefined()
  expect(submissions.open('ec').pending).toBeUndefined()
  publication.resolve({requestId:publicationRequest.requestId,baseRevision:3,revision:4,sha256:await yamlHash(original)})
  submission.resolve({...submissionRequest,runId:7,configHash:'a'.repeat(64),commit:'b'.repeat(40)})
  await Promise.all([published,submitted]);await settle()
  expect(drafts.open('ec').receipt).toBeUndefined();expect(submissions.open('ec').receipt).toBeUndefined()
  expect(root.text).toContain('Acessar sua conta');expect(root.text).not.toContain('privado')
  drafts.open('ec').yaml='texto da sessão anterior';submissions.open('ec').message='recibo privado'
  await enter(root,'nova-identidade')
  expect(drafts.open('ec').yaml).toBe('');expect(submissions.open('ec').message).toBe('')
})

test('desmontagem da composição descarta pedidos e invalida suas respostas mesmo com sessão ainda ativa', async () => {
  const { root } = setup()
  await enter(root)
  const drafts=configurationWorkspace(),submissions=useSubmissions(),pending=deferred()
  drafts.open('ec').yaml='rascunho privado'
  const post=submissions.submit(vi.fn().mockReturnValue(pending.promise),'ec',3,true)
  const sent=submissions.open('ec').pending!
  cleanup!();cleanup=undefined
  expect(drafts.open('ec').yaml).toBe('');expect(submissions.open('ec').pending).toBeUndefined()
  pending.resolve({...sent,runId:7,configHash:'a'.repeat(64),commit:'b'.repeat(40)})
  await post
  expect(submissions.open('ec').receipt).toBeUndefined()
})


test('App compõe YAML e execuções somente depois do contexto autorizado de Project', async () => {
  Object.assign(window,{location:{hash:'#/projects/ec/configuration'}})
  const fetch=vi.fn(async(url:string)=>response(url==='/api/v1/session'?{token:'opaque',identity:'operator',expires:'2030-01-01'}:url==='/api/v1/projects'?{projects:[{project:'ec',role:'operator',published:2,effective:1}]}:url.endsWith('/revisions/2')?{revision:2,yaml:'# original\r\nproject: ec\r\n',sha256:'a'.repeat(64)}:url.endsWith('/runs')?{runs:[]}:{project:'ec',published:2,effective:1}))
  vi.stubGlobal('fetch',fetch)
  const wrapper=mount(App);cleanup=wrapper.unmount;await enter(wrapper.root)
  expect(all(wrapper.root,'textarea')[0].value).toBe('# original\r\nproject: ec\r\n')
  expect(wrapper.root.text).toContain('base r2 · publicada r2 · efetiva r1')
  expect(button(wrapper.root,'Publicar configuração')).toBeDefined()
  window.location.hash='#/projects/ec/runs';window.dispatchEvent(new Event('hashchange'));await settle()
  expect(wrapper.root.text).toContain('Nenhuma execução registrada');expect(button(wrapper.root,'Executar revisão publicada').props.disabled).toBe(false)
  expect(all(wrapper.root,'textarea')).toHaveLength(0)
  expect(fetch.mock.calls.some(([url])=>url==='/api/v1/projects/ec/runs')).toBe(true)
})
