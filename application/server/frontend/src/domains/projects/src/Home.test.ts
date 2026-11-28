import { afterEach, expect, test, vi } from 'vitest'
import Home from './Home.vue'
import { ApiError, type Api } from '../../../shared/api'
import { all, button, deferred, event, input, mount, settle } from '../../../../test-support/renderer'

let cleanup: (() => void) | undefined
afterEach(() => { cleanup?.(); cleanup = undefined; vi.unstubAllGlobals() })
const values = [
  { project: 'alpha', role: 'admin', published: 3, effective: 2, active: true },
  { project: 'archive', role: 'viewer', published: 0, effective: 0, active: false },
  { project: 'beta', role: 'operator', published: 1, effective: 1 },
]
function setup(api = vi.fn().mockResolvedValue({ projects: values })) {
  const wrapper = mount(Home, { api: api as Api, identity: 'viewer', expires: '2030-01-01', verification: 'current', leaving: false })
  cleanup = wrapper.unmount
  return { ...wrapper, api }
}
function named(root: ReturnType<typeof mount>['root'], label: string) { return all(root, 'button').find(node => node.props['aria-label'] === label)! }
function group(root: ReturnType<typeof mount>['root'], text: string) { return all(root, 'button').find(node => node.text.startsWith(text))! }

test('lista dados reais agrupados, pesquisa e expande detalhes sem confundir publicação e atividade', async () => {
  const { root, api } = setup()
  expect(root.text).toContain('Carregando seus projetos')
  await settle()
  expect(api).toHaveBeenCalledWith('/projects', undefined, expect.any(AbortSignal))
  expect(root.text.indexOf('Projetos ativos')).toBeLessThan(root.text.indexOf('Projetos inativos'))
  expect(root.text).toContain('3 projetos')
  expect(root.text).toContain('2 ativos')
  expect(root.text).toContain('Administração')
  expect(root.text).toContain('r3')
  await event(button(root, 'alpha'), 'click')
  expect(root.text).toContain('difere da revisão efetiva')
  await event(named(root, 'Ocultar detalhes de alpha'), 'click')
  expect(root.text).not.toContain('difere da revisão efetiva')
  await event(named(root, 'Ver detalhes de beta'), 'click')
  expect(root.text).toContain('publicada é a revisão efetiva')
  await event(button(root, 'beta'), 'click')
  await event(button(root, 'archive'), 'click')
  expect(root.text).toContain('ainda não tem uma configuração publicada')
  expect(root.text).toContain('O estado inativo')
  await input(all(root, 'input')[0], '  ALPHA ')
  expect(root.text).toContain('alpha')
  expect(root.text).not.toContain('archive')
  expect(root.text).toContain('Nenhum projeto nesta área corresponde')
  await input(all(root, 'input')[0], 'não existe')
  expect(root.text).toContain('Nenhum projeto encontrado')
})

test('acordeões independentes removem conteúdo recolhido e reabrem, preferências executam operações reais', async () => {
  const { root } = setup()
  await settle()
  await event(group(root, 'Projetos ativos'), 'click')
  expect(group(root, 'Projetos ativos').props['aria-expanded']).toBe(false)
  expect(root.text).not.toContain('alpha')
  expect(root.text).toContain('archive')
  await event(group(root, 'Projetos ativos'), 'click')
  await event(group(root, 'Projetos inativos'), 'click')
  expect(root.text).toContain('alpha')
  expect(root.text).not.toContain('archive')
  await event(named(root, 'Configurações'), 'click')
  await event(button(root, 'Recolher todas as áreas'), 'click')
  expect(root.text).not.toContain('alpha')
  await event(button(root, 'Expandir todas as áreas'), 'click')
  expect(root.text).toContain('archive')
  vi.stubGlobal('document', { documentElement: { dataset: {} } })
  await event(button(root, 'Escuro'), 'click')
  expect(document.documentElement.dataset.theme).toBe('dark')
  expect(button(root, 'Escuro').props['aria-pressed']).toBe(true)
  await event(button(root, 'Claro'), 'click')
  expect(document.documentElement.dataset.theme).toBe('light')
  await event(named(root, 'Fechar painel'), 'click')
  expect(named(root, 'Configurações').focused).toBe(true)
  await event(named(root, 'Opções do usuário'), 'click')
  expect(root.text).toContain('Sua sessão')
  expect(root.text).toContain('2030-01-01')
  await event(named(root, 'Fechar painel'), 'click')
  expect(named(root, 'Opções do usuário').focused).toBe(true)
  await event(named(root, 'Alternar navegação'), 'click')
  expect(named(root, 'Alternar navegação').props['aria-expanded']).toBe(true)
  await event(all(root, 'a')[1], 'click')
  expect(named(root, 'Alternar navegação').props['aria-expanded']).toBe(false)
})

test('erro não deixa dados antigos, retry recupera, resposta inválida não vira lista confiável', async () => {
  const api = vi.fn().mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce({ projects: values }).mockResolvedValueOnce({ projects: [{ project: 'invalid' }] })
  const { root } = setup(api)
  await settle()
  expect(root.text).toContain('Confira a conexão')
  await event(button(root, 'Tentar novamente'), 'click')
  expect(root.text).toContain('alpha')
  await event(button(root, 'Atualizar'), 'click')
  expect(root.text).not.toContain('alpha')
  expect(root.text).toContain('Projetos indisponíveis')
})

test('acesso negado e lista vazia explicam condição sem inventar projetos', async () => {
  const api = vi.fn().mockRejectedValueOnce(new ApiError(403, 'forbidden')).mockResolvedValue({ projects: [] })
  const { root } = setup(api)
  await settle()
  expect(root.text).toContain('Solicite acesso ao administrador')
  await event(button(root, 'Tentar novamente'), 'click')
  expect(root.text).toContain('Você ainda não tem projetos acessíveis')
  expect(root.text).toContain('Nenhum projeto ativo')
  expect(root.text).toContain('Nenhum projeto inativo')
})

test('desmontar aborta requisição e ignora resposta tardia; montagem preserva tema da aba', async () => {
  vi.stubGlobal('document', { documentElement: { dataset: { theme: 'dark' } } })
  const pending = deferred()
  const api = vi.fn().mockReturnValue(pending.promise)
  const { root } = setup(api)
  await settle()
  await event(named(root, 'Configurações'), 'click')
  expect(button(root, 'Escuro').props['aria-pressed']).toBe(true)
  const signal = api.mock.calls[0][2] as AbortSignal
  cleanup!(); cleanup = undefined
  expect(signal.aborted).toBe(true)
  pending.resolve({ projects: values })
  await settle()
  expect(root.text).not.toContain('alpha')
})

test('falha tardia de requisição abortada não modifica componente desmontado', async () => {
  const pending = deferred()
  const { root } = setup(vi.fn().mockReturnValue(pending.promise))
  cleanup!(); cleanup = undefined
  pending.reject(new Error('aborted'))
  await settle()
  expect(root.text).not.toContain('Projetos indisponíveis')
})
