<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch, nextTick } from 'vue'
import { ApiError, projectPath, type Api } from '../../../shared/api'
import { projectHref } from '../../../shared/navigation'
import type { Project } from './index'
const props = defineProps<{ api: Api; project: string; section: string }>()
const detail = ref<{project:string;published:number;effective:number}>()
const role = ref('')
const loading = ref(true)
const error = ref('')
const heading = ref<HTMLElement>()
let sequence = 0
let controller: AbortController | undefined
const allowed = computed(() => ['operator', 'admin'].includes(role.value))
async function load() {
  const n = ++sequence
  controller?.abort(); controller = new AbortController()
  const signal = controller.signal
  detail.value = undefined; role.value = ''; error.value = ''; loading.value = true
  try {
    const [value, list] = await Promise.all([
      props.api<{project:string;published:number;effective:number}>(projectPath(props.project), undefined, signal),
      props.api<{projects:Project[]}>('/projects', undefined, signal),
    ])
    if (signal.aborted || n !== sequence) return
    const access = list.projects.find(p => p.project === props.project)
    if (!access || value.project !== props.project || !Number.isSafeInteger(value.published) || value.published < 0 || !Number.isSafeInteger(value.effective) || value.effective < 0) throw new Error('invalid_project')
    detail.value = value; role.value = access.role
  } catch (cause) {
    if (signal.aborted || n !== sequence) return
    error.value = cause instanceof ApiError && [403,404].includes(cause.status) ? 'Projeto indisponível ou sem acesso.' : 'Não foi possível consultar o projeto. Confira a conexão e tente novamente.'
  } finally {
    if (!signal.aborted && n === sequence) { loading.value = false; await nextTick(); if (n === sequence) heading.value?.focus() }
  }
}
watch(() => [props.api, props.project], () => { void load() }, { immediate: true })
watch(() => props.section, async () => { await nextTick(); heading.value?.focus() })
onBeforeUnmount(() => { sequence++; controller?.abort() })
async function refreshPointers() {
  const n = sequence, project = props.project, signal = controller?.signal
  const value = await props.api<{project:string;published:number;effective:number}>(projectPath(project), undefined, signal)
  if (n === sequence && !signal?.aborted && value.project === project) detail.value = value
}
</script>
<template>
  <nav class="project-breadcrumb" aria-label="Caminho do projeto"><a href="#/">Projetos</a><span aria-hidden="true">/</span><span>{{ detail ? project : 'Projeto' }}</span></nav>
  <div v-if="loading" role="status">Carregando projeto…</div>
  <div v-else-if="error" class="operation-error" role="alert"><h1>Projeto indisponível</h1><p>{{ error }}</p><button class="secondary" @click="load">Tentar novamente</button></div>
  <template v-else-if="detail">
    <div class="page-heading"><div><p class="eyebrow">Projeto · {{ role }}</p><h1 ref="heading" tabindex="-1">{{ project }}</h1><p>Publicada: r{{ detail.published }} · Efetiva: r{{ detail.effective }}</p></div></div>
    <nav class="project-tabs" aria-label="Navegação do projeto"><a :href="projectHref(project)" :aria-current="section === 'project' ? 'page' : undefined">Visão geral</a><a :href="projectHref(project, 'configuration')" :aria-current="section === 'configuration' ? 'page' : undefined">Configuração YAML</a><a :href="projectHref(project, 'runs')" :aria-current="section === 'runs' ? 'page' : undefined">Execuções</a></nav>
    <slot :published="detail.published" :effective="detail.effective" :allowed="allowed" :refresh="refreshPointers">
    <section class="operation-section"><h2>Configuração e execução</h2><p v-if="!detail.published">Este projeto ainda não tem uma configuração publicada. Abra Configuração YAML para preparar o primeiro rascunho.</p><p v-else>{{ detail.published === detail.effective ? 'A revisão publicada é a revisão efetiva.' : 'A revisão publicada difere da revisão efetiva.' }} A execução usa uma revisão publicada imutável.</p><p>Seu acesso: {{ role }}. {{ allowed ? 'Você pode publicar e executar revisões.' : 'Consulta disponível. Publicação e execução exigem operação ou administração.' }}</p></section>
    </slot>
  </template>
</template>
