import { defineStore } from 'pinia'
import { effectScope, onScopeDispose, reactive, watch } from 'vue'
import { ApiError, projectPath, type Api } from '../../../shared/api'
import { isModel, sameModel, type Model, type Validation } from './model'
import { matchesPublication, type PublicationRequest, type PublicationReceipt } from './publication'
export interface Revision { revision: number; yaml: string; sha256: string }
export interface Draft {
  yaml: string; baseline: string; base: number; version: number; initialized: boolean; loading: boolean; validating: boolean; validationToken: number
  validation?: { yaml: string; base: number; value: Validation }
  lastValid?: { yaml: string; base: number; model: Model }
  pending?: PublicationRequest; receipt?: PublicationReceipt; busy: boolean; conflict: boolean; message: string; remote?: Revision
}
export const useDrafts = defineStore('drafts', () => {
  const entries = reactive<Record<string, Draft>>(Object.create(null))
  // Drafts outlive individual route components; their guards must do so too.
  const scope = effectScope(true)
  onScopeDispose(() => scope.stop())
  const stops = new Map<string, () => void>()
  let generation = 0
  let validationSequence = 0
  function open(project: string): Draft {
    if (!Object.hasOwn(entries, project)) {
      entries[project] = { yaml: '', baseline: '', base: 0, version: 0, validationToken: 0, initialized: false, loading: false, validating: false, busy: false, conflict: false, message: '' }
      const d = entries[project]
      // A monotonic version rejects A → B → A responses, including direct editor writes.
      stops.set(project, scope.run(() => watch(() => [d.yaml, d.base], () => {
        d.version++; d.validationToken = ++validationSequence; d.validation = undefined; d.validating = false
      }, { flush: 'sync' }))!)
    }
    return entries[project]
  }
  function clear() { generation++; for (const stop of stops.values()) stop(); stops.clear(); for (const k of Object.keys(entries)) delete entries[k] }
  function live(project: string, draft: Draft, n: number) { return n === generation && entries[project] === draft }
  async function initialize(api: Api, project: string, revision: number) {
    const d = open(project), n = generation
    if (d.initialized || d.loading) return
    d.loading = true; d.message = ''
    try {
      const value = revision ? await api<Revision>(projectPath(project) + '/revisions/' + revision) : { revision: 0, yaml: '', sha256: '' }
      if (!live(project, d, n)) return
      if (value.revision !== revision || typeof value.yaml !== 'string') throw new Error('revision')
      d.yaml = value.yaml; d.baseline = value.yaml; d.base = revision; d.initialized = true
    } catch { if (live(project, d, n)) d.message = 'Não foi possível carregar a revisão. Tente novamente.' }
    finally { if (live(project, d, n)) d.loading = false }
  }
  async function validate(api: Api, project: string) {
    const d = open(project), n = generation, yaml = d.yaml, base = d.base, version = d.version
    if (d.validating || !d.initialized) return
    const token = ++validationSequence; d.validationToken = token
    d.validating = true; d.validation = undefined; d.message = ''
    const current = () => live(project, d, n) && d.version === version && d.validationToken === token
    try {
      const value = await api<Validation>(projectPath(project) + '/validation', { yaml })
      if (current()) rememberValidation(d, yaml, base, value)
    } catch { if (current()) d.message = 'Não foi possível validar o YAML. Tente novamente.' }
    finally { if (current()) d.validating = false }
  }
  function rememberValidation(d: Draft, yaml: string, base: number, value: Validation) {
    d.validation = { yaml, base, value }
    if (value.valid && isModel(value.projection)) d.lastValid = { yaml, base, model: { ...value.projection } }
  }
  function applyCandidate(project: string, source: Draft, version: number, yaml: string, expected: Model, value: Validation) {
    const d = open(project)
    if (d !== source || d.version !== version || !d.initialized || !value.valid || !sameModel(expected, value.projection)) return false
    d.yaml = yaml
    rememberValidation(d, yaml, d.base, value)
    return true
  }
  function isValid(d: Draft) { return d.validation?.yaml === d.yaml && d.validation.base === d.base && d.validation.value.valid === true }
  async function publish(api: Api, project: string, allowed: boolean, mode: 'new' | 'receipt' | 'replay' = 'new') {
    const d = open(project), n = generation
    if (!allowed || d.busy || d.conflict) return false
    if (mode === 'new') {
      if (d.pending || !isValid(d)) return false
      d.pending = Object.freeze({ requestId: crypto.randomUUID(), baseRevision: d.base, yaml: d.yaml })
    }
    const request = d.pending
    if (!request) return false
    d.busy = true; d.message = 'Confirmação de publicação pendente.'
    try {
      const path = projectPath(project)
      const receipt = mode === 'receipt' ? await api<PublicationReceipt>(path + '/receipts/' + encodeURIComponent(request.requestId)) : await api<PublicationReceipt>(path + '/publications', request)
      const compatible = await matchesPublication(receipt, request)
      if (!live(project, d, n)) return false
      if (!compatible) throw new Error('receipt_mismatch')
      d.receipt = receipt; d.base = receipt.revision; d.baseline = request.yaml; d.pending = undefined; d.validation = undefined
      d.message = 'Publicação confirmada: r' + receipt.revision + '. Consulte os ponteiros publicada e efetiva.'
      return true
    } catch (cause) {
      if (!live(project, d, n)) return false
      if (cause instanceof ApiError && cause.status === 409) { d.conflict = true; d.message = 'Conflito de publicação. Rascunho preservado; compare a revisão remota antes de resolver a base.' }
      else if (cause instanceof ApiError && cause.status >= 400 && cause.status < 500 && !(mode === 'receipt' && cause.status === 404)) {
        d.pending = undefined; d.message = 'Publicação recusada pelo Server: ' + cause.code + '. Rascunho preservado.'
      } else d.message = 'Confirmação de publicação pendente. ' + (cause instanceof ApiError && cause.status === 404 ? 'Recibo ainda não encontrado. Reenvie o mesmo pedido.' : 'Consulte o recibo ou reenvie o mesmo pedido.')
      return false
    } finally { if (live(project, d, n)) d.busy = false }
  }
  async function compare(api: Api, project: string) {
    const d = open(project), n = generation
    try {
      const current = await api<{published:number}>(projectPath(project))
      const remote = current.published ? await api<Revision>(projectPath(project) + '/revisions/' + current.published) : { revision: 0, yaml: '', sha256: '' }
      if (live(project, d, n)) d.remote = remote
    } catch { if (live(project, d, n)) d.message = 'Não foi possível consultar a revisão remota. Rascunho preservado.' }
  }
  function resolve(project: string) {
    const d = open(project)
    if (!d.remote || d.busy) return
    d.base = d.remote.revision; d.baseline = d.remote.yaml; d.remote = undefined; d.pending = undefined; d.validation = undefined; d.conflict = false
    d.message = 'Base remota selecionada. Rascunho preservado; valide novamente antes de publicar.'
  }
  return { open, clear, initialize, validate, isValid, applyCandidate, publish, compare, resolve }
})
