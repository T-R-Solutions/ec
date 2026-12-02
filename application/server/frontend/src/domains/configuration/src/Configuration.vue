<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { projectPath, type Api } from '../../../shared/api'
import { useDrafts, type Revision } from './drafts'
import { apiVersion, resourceKind, fields, identityFields } from './model'
import { usePipelineForm } from './form'
const props = defineProps<{api:Api;project:string;published:number;effective:number;allowed:boolean;refresh:()=>Promise<void>}>()
const store = useDrafts()
const draft = computed(() => store.open(props.project))
const mode = ref<'yaml' | 'form'>('yaml')
const form = usePipelineForm(store, () => ({ api: props.api, project: props.project, draft: draft.value }))
const currentValidation = computed(() => draft.value.validation?.yaml === draft.value.yaml && draft.value.validation.base === draft.value.base ? draft.value.validation.value : undefined)
const lines = computed(() => draft.value.yaml.split(/\r?\n/))
const missingFields = computed(() => fields.filter(key => !new RegExp('^' + key + ':', 'm').test(draft.value.yaml)))
const suggestion = ref('')
const historyId = ref(1)
const history = ref<Revision>()
const historyMessage = ref('')
let historyController: AbortController | undefined
let active = true
watch(() => [props.project, props.api], () => {
  mode.value = 'yaml'; historyController?.abort(); history.value = undefined; historyMessage.value = ''
  void store.initialize(props.api, props.project, props.published)
}, { immediate: true })
onBeforeUnmount(() => { active = false; historyController?.abort(); form.dispose() })
async function setMode(next: 'yaml' | 'form') {
  if (mode.value === next) return
  mode.value = next
  if (next === 'form' && draft.value.yaml !== '' && !currentValidation.value) await store.validate(props.api, props.project)
}
function editField(field: string, event: Event) { form.edit(field, (event.target as HTMLInputElement | HTMLTextAreaElement).value) }
function edit(event: Event) { draft.value.yaml = (event.target as HTMLTextAreaElement).value }
function addField() {
  if (!missingFields.value.includes(suggestion.value as typeof fields[number])) return
  draft.value.yaml += (draft.value.yaml && !draft.value.yaml.endsWith('\n') ? '\n' : '') + suggestion.value + ': ""\n'
  suggestion.value = ''
}
async function publish(mode: 'new' | 'receipt' | 'replay') {
  if (mode === 'new' && form.changed.value) return
  const confirmed = await store.publish(props.api, props.project, props.allowed, mode)
  if (confirmed && active) {
    try { await props.refresh() }
    catch { if (active) draft.value.message += ' Não foi possível atualizar os ponteiros; observação desatualizada.' }
  }
}
async function readHistory() {
  historyController?.abort(); const controller = new AbortController(); historyController = controller
  history.value = undefined; historyMessage.value = 'Consultando revisão…'
  try {
    if (!Number.isSafeInteger(historyId.value) || historyId.value < 1 || historyId.value > props.published) throw new Error('revision')
    const value = await props.api<Revision>(projectPath(props.project) + '/revisions/' + historyId.value, undefined, controller.signal)
    if (active && !controller.signal.aborted) { history.value = value; historyMessage.value = '' }
  } catch { if (active && !controller.signal.aborted) historyMessage.value = 'Não foi possível consultar esta revisão.' }
}
// Comparação por posição: todos os bytes continuam no rascunho; não é um merge automático.
const comparison = computed(() => {
  const before = (draft.value.remote?.yaml ?? draft.value.baseline).split(/\r?\n/), after = lines.value
  return Array.from({ length: Math.max(before.length, after.length) }, (_, i) => ({ number: i + 1, before: before[i], after: after[i], changed: before[i] !== after[i] }))
})
function lexical(line: string) {
  const match = /^(\s*[^#:\s][^:]*:)(.*)$/.exec(line)
  return match ? { key: match[1], value: match[2], comment: false } : { key: '', value: line, comment: /^\s*#/.test(line) }
}
</script>
<template>
  <section class="configuration operation-section" aria-labelledby="configuration-heading">
    <h2 id="configuration-heading">Configuração {{ mode === 'yaml' ? 'YAML' : 'em Formulário' }}</h2>
    <p>Rascunho da sessão · base r{{ draft.base }} · publicada r{{ published }} · efetiva r{{ effective }}.</p>
    <p v-if="!published">Sem configuração publicada. O primeiro rascunho começa vazio.</p>
    <p v-if="!allowed" class="field-help">Acesso de consulta. Publicação exige operação ou administração.</p>
    <p v-if="draft.loading" role="status">Carregando revisão original…</p>
    <button v-if="!draft.initialized && !draft.loading" class="secondary" @click="store.initialize(api, project, published)">Carregar revisão novamente</button>
    <template v-if="draft.initialized">
      <p id="yaml-schema" class="field-help">Schema {{ apiVersion }} · {{ resourceKind }}. Campos: {{ fields.join(', ') }}. Validação de sintaxe e schema pelo Server; referências de repositório e permissão são verificadas na publicação.</p>
      <div class="configuration-modes" role="group" aria-label="Modo de configuração"><button id="configuration-mode-yaml" class="secondary" :aria-pressed="mode === 'yaml'" @click="setMode('yaml')">YAML</button><button id="configuration-mode-form" class="secondary" :aria-pressed="mode === 'form'" @click="setMode('form')">Formulário</button></div>
      <template v-if="mode === 'yaml'">
      <label for="yaml-editor">Configuração YAML</label>
      <textarea id="yaml-editor" :value="draft.yaml" spellcheck="false" autocapitalize="off" autocomplete="off" aria-describedby="yaml-schema yaml-validation" :aria-invalid="currentValidation?.valid === false ? 'true' : undefined" @input="edit"></textarea>
      <div class="field-suggestions"><label for="yaml-field">Completar campo ausente</label><select id="yaml-field" v-model="suggestion"><option value="">Selecionar campo</option><option v-for="field in missingFields" :key="field" :value="field">{{ field }}</option></select><button class="secondary" :disabled="!suggestion" @click="addField">Inserir campo</button></div>
      </template>
      <div v-else class="pipeline-form" aria-labelledby="pipeline-form-heading">
        <h3 id="pipeline-form-heading">Pipeline de uma etapa</h3>
        <p id="pipeline-form-help" class="field-help">A identidade do recurso é somente leitura. Revisar uma alteração valida o candidato no Server; aplicar altera o rascunho. Publicar é uma ação separada.</p>
        <p v-if="form.initial.value" class="field-help">Preencha os campos para iniciar o primeiro rascunho. O YAML permanece vazio até aplicar uma alteração validada.</p>
        <p v-else-if="!form.editable.value && draft.lastValid" class="operation-notice">Última projeção válida · base r{{ draft.lastValid.base }}. Estes campos são somente leitura e não representam o YAML atual. Corrija e valide o YAML para editar no Formulário.</p>
        <p v-else-if="!form.editable.value" class="field-help">O Formulário aguarda uma projeção válida do YAML atual. Valide o YAML ou corrija o diagnóstico abaixo.</p>
        <div v-if="form.state.model" class="pipeline-fields">
          <div v-for="field in fields" :key="field" class="pipeline-field" :class="{ 'pipeline-field-script': field === 'script' }">
            <label :for="'pipeline-field-' + field">{{ field }}<span v-if="identityFields.includes(field)" class="field-help"> · somente leitura</span></label>
            <textarea v-if="field === 'script'" :id="'pipeline-field-' + field" :value="form.state.model[field]" :readonly="!form.editable.value" spellcheck="false" autocapitalize="off" autocomplete="off" aria-describedby="pipeline-form-help" @input="editField(field, $event)"></textarea>
            <input v-else :id="'pipeline-field-' + field" type="text" :value="form.state.model[field]" :readonly="identityFields.includes(field) || !form.editable.value" :inputmode="field === 'timeoutSeconds' ? 'numeric' : undefined" spellcheck="false" autocapitalize="off" autocomplete="off" aria-describedby="pipeline-form-help" @input="editField(field, $event)" />
          </div>
        </div>
        <div class="operation-actions"><button class="secondary" :disabled="!form.editable.value || form.state.reviewing || !form.changed.value" @click="form.review">{{ form.state.reviewing ? 'Validando alteração…' : 'Revisar alteração do Formulário' }}</button></div>
        <p v-if="form.state.message" class="operation-notice" role="status">{{ form.state.message }}</p>
        <section v-if="form.state.candidate" id="form-comparison" class="form-comparison" aria-labelledby="form-comparison-heading">
          <h3 id="form-comparison-heading">Revisar substituição do YAML</h3>
          <p>Aplicar substitui o texto do rascunho pelo candidato abaixo. Os comentários, a formatação e as quebras CRLF podem mudar: a serialização usa aspas e quebras LF. Os nove campos foram conferidos com a projeção do Server. Cancelar conserva o YAML original e a base r{{ draft.base }}.</p>
          <div class="form-comparison-texts"><div><h4>YAML original</h4><pre id="form-original-yaml" class="code-panel" tabindex="0" aria-label="YAML original da alteração">{{ form.state.candidate.original }}</pre></div><div><h4>YAML candidato</h4><pre id="form-candidate-yaml" class="code-panel" tabindex="0" aria-label="YAML candidato da alteração">{{ form.state.candidate.yaml }}</pre></div></div>
          <div class="operation-actions"><button class="primary" :disabled="!form.editable.value || draft.validating" @click="form.apply">Aplicar ao rascunho</button><button class="secondary" @click="form.cancel">Cancelar alteração</button></div>
        </section>
      </div>
      <p v-if="form.changed.value" class="field-help">Há campos editados no Formulário. Aplique ou cancele a alteração antes de iniciar uma publicação. O YAML do rascunho permanece preservado até aplicar.</p>
      <div class="operation-actions"><button class="secondary" :disabled="draft.validating" @click="store.validate(api, project)">{{ draft.validating ? 'Validando…' : 'Validar YAML' }}</button><button v-if="form.changed.value && (mode === 'yaml' || !form.state.candidate)" class="secondary" @click="form.cancel">Cancelar alteração</button><button v-if="allowed" class="primary" :disabled="!store.isValid(draft) || form.changed.value || draft.busy || !!draft.pending || draft.conflict" @click="publish('new')">Publicar configuração</button></div>
      <div id="yaml-validation" class="validation-feedback" role="status"><p v-if="currentValidation?.valid">YAML válido para este rascunho. Publicação ainda não confirmada.</p><p v-else-if="currentValidation?.diagnostic">YAML inválido: {{ currentValidation.diagnostic.message }} <span v-if="currentValidation.diagnostic.line">· linha {{ currentValidation.diagnostic.line }}</span><span v-if="currentValidation.diagnostic.column">, coluna {{ currentValidation.diagnostic.column }}</span><span v-if="currentValidation.diagnostic.field">· campo {{ currentValidation.diagnostic.field }}</span> ({{ currentValidation.diagnostic.code }})</p><p v-else>Rascunho não validado.</p></div>
      <p v-if="draft.message" class="operation-notice" role="status">{{ draft.message }}</p>
      <div v-if="draft.pending && !draft.conflict" class="pending-operation"><p>Pedido de publicação <code>{{ draft.pending.requestId }}</code> · base r{{ draft.pending.baseRevision }}. O reenvio usa o texto enviado, preservando edições posteriores.</p><div class="operation-actions"><button class="secondary" :disabled="draft.busy" @click="publish('receipt')">Consultar recibo de publicação</button><button class="secondary" :disabled="draft.busy" @click="publish('replay')">Reenviar publicação</button></div></div>
      <div v-if="draft.conflict" class="operation-error"><button class="secondary" @click="store.compare(api, project)">Comparar revisão remota</button><template v-if="draft.remote"><p>Revisão remota r{{ draft.remote.revision }}. Compare abaixo antes de escolher a base.</p><button class="secondary" @click="store.resolve(project)">Usar base remota e manter rascunho</button></template></div>
      <p v-if="draft.receipt">Último recibo confirmado: r{{ draft.receipt.revision }} · SHA-256 <code>{{ draft.receipt.sha256 }}</code>.</p>
      <details class="yaml-details"><summary>Texto com realce e números de linha</summary><pre class="code-panel" aria-label="YAML com linhas"><span v-for="(line, i) in lines" :key="i" class="code-line"><span class="line-number" aria-hidden="true">{{ i + 1 }}</span><span :class="{ 'yaml-comment': lexical(line).comment }"><span class="yaml-key">{{ lexical(line).key }}</span>{{ lexical(line).value }}</span>{{ '\n' }}</span></pre></details>
      <details class="yaml-details" :open="draft.conflict && !!draft.remote"><summary>Comparação {{ draft.remote ? 'remota' : 'com a base' }} e rascunho</summary><p>Diferenças por linha; − base e + rascunho. Quebras de linha originais são preservadas no envio sem edição.</p><pre class="code-panel" aria-label="Diferenças do rascunho"><template v-for="line in comparison" :key="line.number"><span v-if="line.changed" class="diff-remove">− {{ line.number }} {{ line.before ?? '∅' }}{{ '\n' }}</span><span v-if="line.changed" class="diff-add">+ {{ line.number }} {{ line.after ?? '∅' }}{{ '\n' }}</span><span v-else>  {{ line.number }} {{ line.after }}{{ '\n' }}</span></template></pre></details>
      <details class="yaml-details"><summary>Preview da configuração validada</summary><p>Projeção de campos do texto validado. Publicar cria uma revisão; o efeito efetivo só é confirmado nos ponteiros do Server.</p><dl v-if="currentValidation?.valid && currentValidation.projection" class="technical-details"><div v-for="(value, key) in currentValidation.projection" :key="key"><dt>{{ key }}</dt><dd>{{ value }}</dd></div></dl><p v-else>Valide o rascunho atual para consultar o preview.</p></details>
    </template>
    <details v-if="published" class="yaml-details"><summary>Histórico de revisões publicadas</summary><p>Revisões imutáveis r1 a r{{ published }}. Consultar não altera o rascunho.</p><label for="history-revision">Número da revisão</label><input id="history-revision" v-model.number="historyId" type="number" min="1" :max="published" /><button class="secondary" @click="readHistory">Consultar revisão</button><p role="status">{{ historyMessage }}</p><template v-if="history"><p>r{{ history.revision }} · SHA-256 <code>{{ history.sha256 }}</code></p><pre class="code-panel">{{ history.yaml }}</pre></template></details>
  </section>
</template>
