import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { effectScope, reactive, type EffectScope } from 'vue'
import { deferred } from '../../../../test-support/renderer'
import type { Api } from '../../../shared/api'
import { useDrafts } from './drafts'
import { usePipelineForm } from './form'
import { emptyModel, fields, serialize, type Model, type Validation } from './model'
import { yamlHash } from './publication'

const model: Model = {apiVersion:'ec/v1alpha1', kind:'ProjectPipeline', project:'ec', pipeline:'build', repository:'/local/repo', commit:'a'.repeat(40), script:'printf "ação"\\\t\n\r\u0000\u0001\u0085\u009f\ufeff😀', timeoutSeconds:'0030', artifact:'result.txt'}
const original = '# conservar comentário\r\n' + serialize(model).replaceAll('\n', '\r\n')
let scope: EffectScope
beforeEach(() => { setActivePinia(createPinia()); scope = effectScope() })
afterEach(() => scope.stop())
async function setup(published = 2) {
  const store = useDrafts()
  const api = vi.fn().mockResolvedValue({revision:published,yaml:original,sha256:''})
  await store.initialize(api, 'ec', published)
  if (published) { api.mockResolvedValueOnce({valid:true,projection:{...model}}); await store.validate(api, 'ec') }
  const context = reactive({ project:'ec', api: api as Api, draft:store.open('ec') })
  const form = scope.run(() => usePipelineForm(store, () => context))!
  return {store,api,context,form,d:context.draft}
}

test('cópia conserva os nove campos, no-op e identidade; somente aplicar candidato confirmado troca bytes', async () => {
  const {form,api,d} = await setup()
  expect(form.state.model).toEqual(model)
  form.edit('project','outro'); expect(form.state.model!.project).toBe('ec')
  const calls = api.mock.calls.length
  await form.review(); expect(api.mock.calls).toHaveLength(calls)
  form.reset(); expect(d.yaml).toBe(original); expect(d.base).toBe(2)
  form.edit('pipeline','release')
  const expected = {...model,pipeline:'release'}
  api.mockResolvedValueOnce({valid:true,projection:expected})
  await form.review()
  expect(api.mock.calls.at(-1)).toEqual(['/projects/ec/validation',{yaml:serialize(expected)}])
  expect(form.state.candidate?.original).toBe(original); expect(d.yaml).toBe(original)
  form.cancel(); expect(form.state.candidate).toBeUndefined(); expect(d.yaml).toBe(original); expect(d.base).toBe(2)
  form.edit('pipeline','release'); api.mockResolvedValueOnce({valid:true,projection:expected}); await form.review()
  expect(form.apply()).toBe(true); expect(d.yaml).toBe(serialize(expected)); expect(d.base).toBe(2)
  expect(d.validation?.value.projection).toEqual(expected); expect(d.lastValid?.model.script).toBe(model.script)
  expect(form.state.model!.timeoutSeconds).toBe('0030')
})

test('primeiro rascunho preenche só identidade e permanece vazio após validação, cancelamento ou recusa', async () => {
  const {form,api,d} = await setup(0)
  expect(form.state.model).toEqual(emptyModel('ec')); expect(form.initial.value).toBe(true)
  form.edit('pipeline','first'); api.mockResolvedValueOnce({valid:false,diagnostic:{code:'schema',field:'repository',message:'Obrigatório'}})
  await form.review(); expect(form.state.message).toContain('repository'); expect(form.apply()).toBe(false); expect(d.yaml).toBe('')
  for (const field of fields) form.edit(field,model[field])
  api.mockResolvedValueOnce({valid:true,projection:model}); await form.review(); expect(d.yaml).toBe('')
  form.cancel(); expect(d.yaml).toBe(''); expect(d.base).toBe(0)
  for (const field of fields) form.edit(field,model[field])
  api.mockResolvedValueOnce({valid:true,projection:model}); await form.review(); expect(form.apply()).toBe(true)
  expect(d.yaml).toBe(serialize(model)); expect(d.base).toBe(0)
})

test.each(fields)('recusa candidato cuja projeção diverge em %s, inclusive strings numéricas', async field => {
  const {form,api,d} = await setup()
  form.edit('pipeline','release')
  const expected = {...model,pipeline:'release'}
  api.mockResolvedValueOnce({valid:true,projection:{...expected,[field]: field === 'timeoutSeconds' ? '30' : 'diverge'}})
  await form.review(); expect(form.state.message).toContain('difere'); expect(form.state.candidate).toBeUndefined()
  expect(form.apply()).toBe(false); expect(d.yaml).toBe(original)
})

test('recusa projeção ausente, incompleta ou com campo não representado, mesmo valid:true', async () => {
  const {form,api,d} = await setup(); form.edit('pipeline','release')
  for (const projection of [undefined,{project:'ec'},{...model,pipeline:'release',unknown:'x'}]) {
    api.mockResolvedValueOnce({valid:true,projection}); await form.review(); expect(form.state.candidate).toBeUndefined()
  }
  expect(d.yaml).toBe(original)
})
test('revalidar o mesmo texto conserva campos e candidato, inclusive durante a espera', async () => {
  const {form,api,d,store} = await setup(); form.edit('pipeline','release')
  const expected={...model,pipeline:'release'}
  api.mockResolvedValueOnce({valid:true,projection:expected}); await form.review()
  const candidate=form.state.candidate, checking=deferred<Validation>()
  api.mockReturnValueOnce(checking.promise); const validation=store.validate(api,'ec')
  expect(form.state.candidate).toBe(candidate); expect(form.state.model!.pipeline).toBe('release')
  expect(form.editable.value).toBe(false)
  checking.resolve({valid:true,projection:model}); await validation
  expect(form.state.candidate).toBe(candidate); expect(form.state.model!.pipeline).toBe('release'); expect(d.yaml).toBe(original)
  expect(form.apply()).toBe(true); expect(d.yaml).toBe(serialize(expected))
})

test('inválido e documento apagado mantêm última projeção somente leitura; corrigido atualiza campos', async () => {
  const {form,api,d,store} = await setup()
  for (const invalid of ['script: [','']) {
    d.yaml = invalid
    api.mockResolvedValueOnce({valid:false,diagnostic:{code:'yaml',message:'Inválido'}}); await store.validate(api,'ec')
    expect(form.editable.value).toBe(false); expect(form.initial.value).toBe(false); expect(form.state.model).toEqual(model)
    form.edit('pipeline','perdido'); await form.review(); expect(form.apply()).toBe(false); expect(d.yaml).toBe(invalid)
    expect(d.validation?.value.diagnostic?.message).toBe('Inválido')
  }
  const corrected = {...model,pipeline:'corrected'}; d.yaml = serialize(corrected)
  api.mockResolvedValueOnce({valid:true,projection:corrected}); await store.validate(api,'ec')
  expect(form.editable.value).toBe(true); expect(form.state.model).toEqual(corrected)
})

test('edições de campos e YAML ABA, mudança de base e cancelamento invalidam respostas e confirmação', async () => {
  for (const change of ['field','yaml','base','cancel'] as const) {
    const {form,api,d} = await setup(); const pending = deferred<Validation>()
    form.edit('pipeline','release'); api.mockReturnValueOnce(pending.promise); const checking = form.review()
    if (change === 'field') { form.edit('pipeline','other'); form.edit('pipeline','release') }
    if (change === 'yaml') { d.yaml = 'B'; expect(d.yaml).toBe('B'); expect(form.state.reviewing).toBe(false); d.yaml = original }
    if (change === 'base') { d.base = 3; expect(d.base).toBe(3); expect(form.state.reviewing).toBe(false); d.base = 2 }
    if (change === 'cancel') form.cancel()
    pending.resolve({valid:true,projection:{...model,pipeline:'release'}}); await checking
    expect(form.state.candidate).toBeUndefined(); expect(form.apply()).toBe(false); expect(d.yaml).toBe(original)
  }
  const {form,api,d} = await setup(); form.edit('pipeline','release')
  api.mockResolvedValueOnce({valid:true,projection:{...model,pipeline:'release'}}); await form.review()
  expect(form.state.candidate).toBeDefined(); d.base = 9; expect(form.apply()).toBe(false)
})

test('projeto/API ABA, sessão limpa e desmontagem não ressuscitam resposta antiga', async () => {
  for (const change of ['project','api','session','dispose'] as const) {
    const {form,api,d,context,store} = await setup(); const pending = deferred<Validation>()
    form.edit('pipeline','release'); api.mockReturnValueOnce(pending.promise); const checking = form.review()
    if (change === 'project') { context.project = 'other'; expect(context.project).toBe('other'); expect(form.state.reviewing).toBe(false); context.project = 'ec' }
    if (change === 'api') { context.api = vi.fn(); expect(context.api).not.toBe(api); expect(form.state.reviewing).toBe(false); context.api = api }
    if (change === 'session') { store.clear(); context.draft = store.open('ec') }
    if (change === 'dispose') form.dispose()
    pending.resolve({valid:true,projection:{...model,pipeline:'release'}}); await checking
    expect(form.state.candidate).toBeUndefined(); expect(form.apply()).toBe(false); expect(d.yaml).toBe(original)
  }
})

test('editar/aplicar durante publicação mantém o snapshot enviado e invalida confirmação pela nova base', async () => {
  const {store,api,form,d} = await setup(); const publishing = deferred()
  const post = store.publish(vi.fn().mockReturnValue(publishing.promise),'ec',true), sent = d.pending!
  form.edit('pipeline','release'); const expected = {...model,pipeline:'release'}
  api.mockResolvedValueOnce({valid:true,projection:expected}); await form.review(); expect(form.apply()).toBe(true)
  expect(d.pending).toBe(sent); expect(sent.yaml).toBe(original); expect(sent.baseRevision).toBe(2)
  form.edit('pipeline','later'); api.mockResolvedValueOnce({valid:true,projection:{...expected,pipeline:'later'}}); await form.review()
  publishing.resolve({requestId:sent.requestId,baseRevision:2,revision:3,sha256:await yamlHash(sent.yaml)})
  expect(await post).toBe(true); expect(form.apply()).toBe(false); expect(d.yaml).toBe(serialize(expected)); expect(d.base).toBe(3); expect(d.baseline).toBe(original)
})
