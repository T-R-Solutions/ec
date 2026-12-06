import { defineStore } from 'pinia'
import { reactive } from 'vue'
import { ApiError, projectPath, type Api } from '../../../shared/api'
export interface SubmissionRequest { readonly requestId: string; readonly revisionId: number }
export interface SubmissionReceipt { requestId: string; runId: number; revisionId: number; configHash: string; commit: string }
interface Submission { pending?: SubmissionRequest; receipt?: SubmissionReceipt; busy: boolean; message: string }
function isHex(value: unknown, length: number): value is string {
  return typeof value === 'string' && value.length === length &&
    [...value].every(char => (char >= '0' && char <= '9') || (char >= 'a' && char <= 'f'))
}
export function matchesSubmission(value: SubmissionReceipt, request: SubmissionRequest) {
  return !!value && value.requestId === request.requestId && value.revisionId === request.revisionId && Number.isSafeInteger(value.runId) && value.runId > 0 && isHex(value.configHash, 64) && isHex(value.commit, 40)
}
export const useSubmissions = defineStore('submissions', () => {
  const entries = reactive<Record<string, Submission>>(Object.create(null))
  let generation = 0
  function open(project: string) { if (!Object.hasOwn(entries, project)) entries[project] = { busy: false, message: '' }; return entries[project] }
  function clear() { generation++; for (const key of Object.keys(entries)) delete entries[key] }
  async function submit(api: Api, project: string, revision: number, allowed: boolean, mode: 'new' | 'receipt' | 'replay' = 'new') {
    const d = open(project), n = generation
    if (!allowed || d.busy) return
    if (mode === 'new') {
      if (d.pending || !Number.isSafeInteger(revision) || revision < 1) return
      d.pending = Object.freeze({ requestId: crypto.randomUUID(), revisionId: revision })
    }
    const request = d.pending
    if (!request) return
    d.busy = true; d.message = 'Confirmação de execução pendente.'
    const live = () => n === generation && entries[project] === d
    try {
      const path = projectPath(project)
      const receipt = mode === 'receipt' ? await api<SubmissionReceipt>(path + '/run-receipts/' + encodeURIComponent(request.requestId)) : await api<SubmissionReceipt>(path + '/runs', request)
      if (!live()) return
      if (!matchesSubmission(receipt, request)) throw new Error('receipt_mismatch')
      d.receipt = receipt; d.pending = undefined; d.message = 'Execução confirmada: #' + receipt.runId + ', revisão r' + receipt.revisionId + '.'
      return receipt
    } catch (cause) {
      if (!live()) return
      if (cause instanceof ApiError && cause.status >= 400 && cause.status < 500 && !(mode === 'receipt' && cause.status === 404)) {
        // Um request_conflict não prova ausência do pedido original: conservar sua identidade.
        if (cause.status !== 409) d.pending = undefined
        d.message = 'Execução recusada pelo Server: ' + cause.code + '. ' + (cause.status === 409 ? 'Consulte o recibo do pedido original.' : '')
      } else d.message = 'Confirmação de execução pendente. ' + (cause instanceof ApiError && cause.status === 404 ? 'Recibo ainda não encontrado. Reenvie o mesmo pedido.' : 'Consulte o recibo ou reenvie o mesmo pedido.')
    } finally { if (live()) d.busy = false }
  }
  return { open, clear, submit }
})
