import { computed, reactive, watch } from 'vue'
import { projectPath, type Api } from '../../../shared/api'
import { type Draft, useDrafts } from './drafts'
import { emptyModel, identityFields, isModel, sameModel, serialize, type Field, type Model, type Validation } from './model'

interface Context { project: string; api: Api; draft: Draft }
interface Origin extends Context { version: number }
interface Candidate { original: string; yaml: string; expected: Model; validation: Validation; token: number; origin: Origin }

// The form is a disposable view over a specific textual draft, never a second source.
export function usePipelineForm(store: ReturnType<typeof useDrafts>, context: () => Context) {
  const state = reactive<{ model?: Model; original?: Model; candidate?: Candidate; reviewing: boolean; message: string }>({ reviewing: false, message: '' })
  let token = 0
  let origin: Origin
  const currentValidation = () => {
    const d = context().draft
    return d.validation?.yaml === d.yaml && d.validation.base === d.base ? d.validation.value : undefined
  }
  const initial = computed(() => {
    const d = context().draft
    return d.initialized && d.base === 0 && d.baseline === '' && d.yaml === '' && !d.lastValid
  })
  const editable = computed(() => {
    const d = context().draft, value = currentValidation()
    return d.initialized && (initial.value || (value?.valid === true && isModel(value.projection)))
  })
  function invalidate() { token++; state.candidate = undefined; state.reviewing = false }
  function sync() {
    invalidate(); state.message = ''
    const c = context(), value = currentValidation()
    origin = { ...c, version: c.draft.version }
    const model = initial.value ? emptyModel(c.project) : value?.valid && isModel(value.projection) ? value.projection : c.draft.lastValid?.model
    state.model = model ? { ...model } : undefined
    state.original = model ? { ...model } : undefined
  }
  function refresh() {
    const c = context(), value = currentValidation()
    const model = initial.value ? emptyModel(c.project) : value?.valid && isModel(value.projection) ? value.projection : c.draft.lastValid?.model
    // Revalidating the same bytes is not an instruction to discard field edits.
    if (origin && c.project === origin.project && c.api === origin.api && c.draft === origin.draft && c.draft.version === origin.version && state.original && model && sameModel(state.original, model)) return
    sync()
  }
  const stop = watch(() => {
    const c = context()
    return [c.project, c.api, c.draft, c.draft.version, c.draft.initialized, c.draft.validation]
  }, refresh, { immediate: true, flush: 'sync' })
  function live(binding: Origin, requestToken: number) {
    const c = context()
    return token === requestToken && c.project === binding.project && c.api === binding.api && c.draft === binding.draft && c.draft.version === binding.version
  }
  function edit(field: Field, value: string) {
    if (!editable.value || !state.model || identityFields.includes(field)) return
    invalidate(); state.message = ''; state.model[field] = value
  }
  const changed = computed(() => !!state.model && !!state.original && !sameModel(state.model, state.original))
  async function review() {
    if (!editable.value || !state.model || !state.original || state.reviewing) return
    invalidate(); state.message = ''
    if (!changed.value) { state.message = 'Nenhuma alteração de campos. O YAML original foi preservado.'; return }
    const binding = origin, requestToken = token, expected = { ...state.model }, yaml = serialize(expected), original = binding.draft.yaml
    state.reviewing = true
    try {
      const value = await binding.api<Validation>(projectPath(binding.project) + '/validation', { yaml })
      if (!live(binding, requestToken)) return
      if (!value.valid) {
        const d = value.diagnostic
        state.message = 'Alteração não aplicada: ' + (d ? d.message + (d.field ? ' · campo ' + d.field : '') + ' (' + d.code + ').' : 'o Server recusou o candidato.')
      } else if (!sameModel(expected, value.projection)) {
        state.message = 'Alteração não aplicada: a projeção do Server difere dos campos pretendidos. Revise o YAML.'
      } else state.candidate = Object.freeze({ original, yaml, expected: Object.freeze(expected), validation: {valid: true, projection: Object.freeze({...value.projection})}, token: requestToken, origin: binding })
    } catch { if (live(binding, requestToken)) state.message = 'Não foi possível validar a alteração do Formulário. Tente novamente; o YAML foi preservado.' }
    finally { if (live(binding, requestToken)) state.reviewing = false }
  }
  function apply() {
    const candidate = state.candidate
    if (!candidate || !editable.value || !live(candidate.origin, candidate.token)) return false
    const applied = store.applyCandidate(candidate.origin.project, candidate.origin.draft, candidate.origin.version, candidate.yaml, candidate.expected, candidate.validation)
    if (applied) state.message = 'Alteração aplicada ao rascunho. Publicação ainda não confirmada.'
    return applied
  }
  function cancel() { sync(); state.message = 'Alteração cancelada. O YAML original foi preservado.' }
  function dispose() { invalidate(); stop() }
  return { state, initial, editable, changed, review, edit, apply, cancel, reset: sync, dispose }
}
