<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { ApiError, projectPath, type Api } from '../../../shared/api'
import { projectHref } from '../../../shared/navigation'
import { useSubmissions } from './submission'
import { activeRun, artifact, outputLogs, type Run, type Output } from './output'
const props = defineProps<{api:Api;project:string;published:number;allowed:boolean;runId?:number}>()
const store = useSubmissions()
const submission = computed(() => store.open(props.project))
const runs = ref<Run[]>([])
const run = ref<Run>()
const selectedAttempt = ref<number>()
const attempt = computed(() => run.value?.attempts.find(a => a.attemptId === selectedAttempt.value) ?? run.value?.attempts.at(-1))
const output = ref<Output>()
const logs = ref<ReturnType<typeof outputLogs>>([])
const outputError = ref('')
const error = ref('')
const loading = ref(false)
const observed = ref('')
const download = ref('')
const artifactMessage = ref('')
let epoch = 0
let timer: ReturnType<typeof setTimeout> | undefined
let controller: AbortController | undefined
let refreshCurrent: (()=>Promise<void>) | undefined
let mounted = true
function revoke() { if (download.value) { URL.revokeObjectURL(download.value); download.value = '' } }
watch(() => [props.api, props.project, props.runId, selectedAttempt.value], (_, __, cleanup) => {
  const n = ++epoch, api = props.api, path = projectPath(props.project), id = props.runId
  let busy = false
  const current = () => n === epoch
  runs.value = []; run.value = undefined; output.value = undefined; logs.value = []; error.value = ''; outputError.value = ''; observed.value = ''; revoke()
  async function refresh() {
    if (!current() || busy) return
    clearTimeout(timer); busy = true; loading.value = true
    const pending = new AbortController(); controller = pending
    try {
      const list = await api<{runs:Run[]}>(path + '/runs', undefined, pending.signal)
      const detail = id ? await api<Run>(path + '/runs/' + id, undefined, pending.signal) : undefined
      if (!current() || pending.signal.aborted) return
      runs.value = list.runs; run.value = detail; error.value = ''; observed.value = new Date().toLocaleTimeString()
      const chosen = attempt.value
      if (detail && chosen) {
        try {
          const value = await api<Output>(path + '/runs/' + detail.runId + '/attempts/' + chosen.attemptId + '/output', undefined, pending.signal)
          const decoded = outputLogs(value)
          let bytes: Uint8Array<ArrayBuffer> | undefined
          let artifactFailure = ''
          try { bytes = await artifact(value) } catch (cause) { artifactFailure = cause instanceof Error ? cause.message : 'Download bloqueado por integridade.' }
          if (!current() || pending.signal.aborted) return
          revoke(); output.value = value; logs.value = decoded; outputError.value = ''
          artifactMessage.value = artifactFailure || (!value.upload ? 'Nenhum artefato recebido.' : !value.upload.receipt ? 'Artefato em staging: upload ainda não confirmado.' : 'Artefato verificado: sequência, tamanho e SHA-256 conferidos.')
          if (bytes && !artifactFailure) download.value = URL.createObjectURL(new Blob([bytes], {type:'application/octet-stream'}))
        } catch {
          if (!current() || pending.signal.aborted) return
          revoke(); output.value = undefined; logs.value = []; outputError.value = 'Falha ao consultar a saída da tentativa. Tente atualizar; não é uma saída vazia confirmada.'
        }
      }
    } catch (cause) {
      if (!current() || pending.signal.aborted) return
      revoke(); output.value = undefined; logs.value = []
      error.value = cause instanceof ApiError && [403,404].includes(cause.status) ? 'Execução indisponível ou sem acesso.' : 'Observação desatualizada. Não foi possível consultar execuções. Tente atualizar.'
    } finally {
      if (current()) {
        busy = false; loading.value = false
        if (error.value || (run.value ? activeRun(run.value) : runs.value.some(activeRun))) timer = setTimeout(() => { void refresh() }, 2000)
      }
    }
  }
  refreshCurrent = refresh; void refresh()
  cleanup(() => { epoch++; clearTimeout(timer); controller?.abort(); if (refreshCurrent === refresh) refreshCurrent = undefined; revoke() })
}, { immediate: true })
onBeforeUnmount(() => { mounted = false; epoch++; clearTimeout(timer); controller?.abort(); revoke() })
async function submit(mode: 'new' | 'receipt' | 'replay') {
  const receipt = await store.submit(props.api, props.project, props.published, props.allowed, mode)
  if (receipt && mounted && typeof window !== 'undefined' && window.location) window.location.hash = projectHref(props.project, 'runs', receipt.runId)
}
</script>
<template>
  <section class="operation-section" aria-labelledby="runs-heading">
    <div class="operation-heading"><h2 id="runs-heading">Execuções</h2><button class="secondary" :disabled="loading" @click="refreshCurrent?.()">Atualizar execuções</button></div>
    <p>Nova execução usa a revisão publicada confirmada r{{ published }}. Edições posteriores não alteram a revisão de uma execução.</p>
    <button v-if="allowed" class="primary run-submit" :disabled="!published || submission.busy || !!submission.pending" @click="submit('new')">Executar revisão publicada</button>
    <p v-else class="field-help">Acesso de consulta. Execução exige operação ou administração.</p>
    <p v-if="!published">Publique uma configuração antes de executar.</p>
    <p v-if="submission.message" class="operation-notice" role="status">{{ submission.message }}</p>
    <div v-if="submission.pending" class="pending-operation"><p>Pedido <code>{{ submission.pending.requestId }}</code> · revisão fixa r{{ submission.pending.revisionId }}.</p><div class="operation-actions"><button class="secondary" :disabled="submission.busy" @click="submit('receipt')">Consultar recibo de execução</button><button class="secondary" :disabled="submission.busy" @click="submit('replay')">Reenviar execução</button></div></div>
    <p v-if="submission.receipt">Recibo confirmado: execução #{{ submission.receipt.runId }}, revisão r{{ submission.receipt.revisionId }}, SHA-256 <code>{{ submission.receipt.configHash }}</code>, commit <code>{{ submission.receipt.commit }}</code>.</p>
    <p v-if="loading" role="status">Consultando execuções…</p><p v-if="error" class="operation-error" role="alert">{{ error }}</p><p v-if="observed" class="field-help">Última observação do Server: {{ observed }}. {{ run && activeRun(run) ? 'Atualização automática ativa.' : '' }}</p>
    <ul v-if="runs.length" class="run-list"><li v-for="item in runs" :key="item.runId"><a :href="projectHref(project, 'runs', item.runId)">Execução #{{ item.runId }}</a><span>r{{ item.revisionId }} · {{ item.state }}</span></li></ul><p v-else-if="!loading && !error">Nenhuma execução registrada neste projeto.</p>
    <article v-if="run" class="run-detail" aria-labelledby="run-heading"><h3 id="run-heading">Execução #{{ run.runId }}</h3><dl class="technical-details"><div><dt>Estado observado</dt><dd>{{ run.state }}</dd></div><div><dt>Revisão imutável</dt><dd>r{{ run.revisionId }}</dd></div><div><dt>Configuração SHA-256</dt><dd>{{ run.configHash }}</dd></div><div><dt>Commit</dt><dd>{{ run.commit }}</dd></div><div><dt>Cancelamento solicitado</dt><dd>{{ run.cancelRequested ? 'Sim' : 'Não' }}</dd></div></dl><p v-if="run.result">Resultado do Server: <code>{{ JSON.stringify(run.result) }}</code></p>
      <h3>Tentativas</h3><p v-if="!run.attempts.length">Aguardando tentativa. Ainda não há logs ou artefato.</p><div class="operation-actions"><button v-for="item in run.attempts" :key="item.attemptId" class="secondary" :aria-pressed="attempt?.attemptId === item.attemptId" @click="selectedAttempt = item.attemptId">Tentativa {{ item.ordinal }}</button></div>
      <section v-if="attempt" aria-label="Saída da tentativa"><h4>Tentativa {{ attempt.ordinal }} · {{ attempt.state }}</h4><dl class="technical-details"><div><dt>Agente</dt><dd>{{ attempt.agentId }}</dd></div><div><dt>Lease informado</dt><dd>{{ attempt.leaseUntil }}</dd></div><div><dt>Exit code</dt><dd>{{ attempt.resultReceipt?.exitCode ?? 'Ainda não informado' }}</dd></div></dl><p v-if="attempt.resultReceipt?.output?.truncated" class="operation-notice">Logs truncados pelo limite de saída.</p><p v-if="attempt.resultReceipt?.output?.artifactError" class="operation-error">Falha de artefato informada pelo Agent: {{ attempt.resultReceipt.output.artifactError }}</p><p v-if="outputError" class="operation-error" role="alert">{{ outputError }}</p>
        <template v-if="output"><h4>Logs · etapa 1</h4><p v-if="!logs.length">Nenhum log recebido nesta tentativa.</p><div v-for="log in logs" :key="log.sequence" class="log-chunk"><p>Etapa 1 · sequência {{ log.sequence }} · {{ log.stream }}</p><pre class="code-panel">{{ log.text }}</pre></div><p>{{ artifactMessage }}</p><a v-if="download" class="secondary artifact-download" :href="download" :download="'run-' + run.runId + '-attempt-' + attempt.attemptId + '.bin'">Baixar artefato</a></template>
      </section>
    </article>
  </section>
</template>
