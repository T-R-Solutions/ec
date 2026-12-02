<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { Api } from '../../../shared/api'
import { ApiError } from '../../../shared/api'
import type { Project } from './index'
import Icon from '../../../shared/ui/Icon.vue'
import { projectHref } from '../../../shared/navigation'

const props = defineProps<{ api: Api; identity: string; expires: string; verification: 'current' | 'checking' | 'stale'; leaving: boolean; context?: string }>()
const emit = defineEmits<{ leave: [] }>()
const projects = ref<Project[]>([])
const query = ref('')
const status = ref<'loading' | 'ready' | 'error'>('loading')
const error = ref('')
const activeOpen = ref(true)
const inactiveOpen = ref(true)
const navigationOpen = ref(false)
const panel = ref<'user' | 'settings' | undefined>()
const expanded = ref<string>()
const title = ref<HTMLElement>()
const userButton = ref<HTMLButtonElement>()
const settingsButton = ref<HTMLButtonElement>()
const theme = ref('light')
const navItems = [
  { label: 'Pipelines', icon: 'pipeline' }, { label: 'Execuções', icon: 'runs' },
  { label: 'Entregas', icon: 'delivery' }, { label: 'Agentes e pools', icon: 'agents' },
  { label: 'Pessoas e acesso', icon: 'users' }, { label: 'Extensões', icon: 'extensions' },
]
const filtered = computed(() => projects.value.filter(p => p.project.toLocaleLowerCase().includes(query.value.trim().toLocaleLowerCase())))
const groups = computed(() => [
  { id: 'active', label: 'Projetos ativos', open: activeOpen.value, projects: filtered.value.filter(p => p.active !== false) },
  { id: 'inactive', label: 'Projetos inativos', open: inactiveOpen.value, projects: filtered.value.filter(p => p.active === false) },
])
const totalActive = computed(() => projects.value.filter(p => p.active !== false).length)
let controller: AbortController | undefined
let sequence = 0
async function load() {
  const current = ++sequence
  controller?.abort()
  const pending = new AbortController()
  controller = pending
  status.value = 'loading'
  projects.value = []
  error.value = ''
  expanded.value = undefined
  try {
    const value = await props.api<{ projects: Project[] }>('/projects', undefined, pending.signal)
    if (pending.signal.aborted || sequence !== current) return
    if (!value || !Array.isArray(value.projects) || value.projects.some(p => !p || typeof p.project !== 'string' || typeof p.role !== 'string' || !Number.isInteger(p.published) || !Number.isInteger(p.effective) || (p.active !== undefined && typeof p.active !== 'boolean'))) throw new Error('invalid_projects')
    projects.value = value.projects
    status.value = 'ready'
  } catch (cause) {
    if (pending.signal.aborted || sequence !== current) return
    status.value = 'error'
    error.value = cause instanceof ApiError && cause.status === 403 ? 'Seu acesso não permite consultar projetos. Solicite acesso ao administrador.' : 'Não foi possível carregar os projetos. Confira a conexão e tente novamente.'
  }
}
watch(() => props.api, () => { void load() }, { immediate: true })
onMounted(() => {
  if (typeof document !== 'undefined') theme.value = document.documentElement.dataset.theme ?? 'light'
  title.value?.focus()
})
onBeforeUnmount(() => { sequence++; controller?.abort(); projects.value = [] })
watch(() => props.context, async (context, previous) => { if (!context && previous) { await nextTick(); title.value?.focus() } })
function toggleGroup(id: string) { if (id === 'active') activeOpen.value = !activeOpen.value; else inactiveOpen.value = !inactiveOpen.value }
function setTheme(value: string) {
  theme.value = value
  if (typeof document !== 'undefined') document.documentElement.dataset.theme = value
}
async function closePanel() {
  const previous = panel.value
  panel.value = undefined
  await nextTick()
  if (previous === 'user') userButton.value?.focus()
  else settingsButton.value?.focus()
}
function roleLabel(role: string) { return ({ viewer: 'Leitura', editor: 'Edição', operator: 'Operação', admin: 'Administração' } as Record<string, string>)[role] ?? role }
</script>

<template>
  <div class="workspace" :class="{ 'navigation-open': navigationOpen }" @keydown.esc="panel ? closePanel() : navigationOpen = false">
    <a class="skip" href="#workspace-content">Ir ao conteúdo</a>
    <aside id="workspace-navigation" class="workspace-sidebar" aria-label="Barra lateral">
      <div class="workspace-brand"><span class="brand" aria-hidden="true">Ec<span class="brand-dot">.</span></span><div><strong>Ec Server</strong><span>Integração e entrega</span></div></div>
      <nav aria-label="Navegação principal">
        <p class="nav-caption">Área de trabalho</p>
        <a class="nav-item selected" href="#/" :aria-current="context ? undefined : 'page'" @click="navigationOpen = false"><Icon name="projects" /><span>Projetos</span></a>
        <div v-for="item in navItems" :key="item.label" class="nav-item unavailable" aria-disabled="true"><Icon :name="item.icon" /><span>{{ item.label }}</span><span class="nav-soon">Em breve</span></div>
      </nav>
      <div class="sidebar-foot"><span class="sidebar-mark" aria-hidden="true"></span><div><strong>Ec Server</strong><span>Workspace autenticado</span></div></div>
    </aside>
    <div class="workspace-body">
      <header class="workspace-topbar">
        <div class="topbar-location"><button class="icon-button navigation-toggle" type="button" aria-label="Alternar navegação" :aria-expanded="navigationOpen" aria-controls="workspace-navigation" @click="navigationOpen = !navigationOpen"><Icon name="menu" /></button><span>Workspace</span><span class="breadcrumb-slash" aria-hidden="true">/</span><strong>{{ context ?? 'Projetos' }}</strong></div>
        <div class="topbar-actions"><button ref="settingsButton" type="button" class="icon-button" aria-label="Configurações" :aria-expanded="panel === 'settings'" aria-controls="workspace-settings" @click="panel = panel === 'settings' ? undefined : 'settings'"><Icon name="settings" /></button><span class="topbar-divider" aria-hidden="true"></span><button ref="userButton" class="user-button" type="button" aria-label="Opções do usuário" :aria-expanded="panel === 'user'" aria-controls="workspace-user" @click="panel = panel === 'user' ? undefined : 'user'"><span class="user-avatar" aria-hidden="true">{{ identity.slice(0, 1).toLocaleUpperCase() }}</span><span class="topbar-identity">{{ identity }}</span><Icon name="chevron" /></button></div>
      </header>
      <section v-if="panel" :id="panel === 'user' ? 'workspace-user' : 'workspace-settings'" class="workspace-popover" :aria-label="panel === 'user' ? 'Sua sessão' : 'Preferências da interface'">
        <div class="popover-title"><h2>{{ panel === 'user' ? 'Sua sessão' : 'Configurações' }}</h2><button class="icon-button" type="button" aria-label="Fechar painel" @click="closePanel"><Icon name="close" /></button></div>
        <template v-if="panel === 'user'"><dl class="session-details"><div><dt>{{ verification === 'current' ? 'Identidade' : 'Última identidade confirmada' }}</dt><dd>{{ identity }}</dd></div><div><dt>Validade informada pelo servidor</dt><dd>{{ expires }}</dd></div></dl><button type="button" class="secondary logout-button" :disabled="leaving" @click="emit('leave')"><Icon name="logout" />{{ leaving ? 'Encerrando…' : 'Revogar e sair' }}</button></template>
        <template v-else><p class="panel-description">Preferências nesta aba.</p><fieldset class="theme-options"><legend>Aparência</legend><button type="button" class="secondary" :aria-pressed="theme === 'light'" @click="setTheme('light')">Claro</button><button type="button" class="secondary" :aria-pressed="theme === 'dark'" @click="setTheme('dark')">Escuro</button></fieldset><button type="button" class="text-button" @click="activeOpen = true; inactiveOpen = true">Expandir todas as áreas</button><button type="button" class="text-button" @click="activeOpen = false; inactiveOpen = false">Recolher todas as áreas</button></template>
      </section>
      <main id="workspace-content" class="workspace-main" tabindex="-1">
        <div v-if="verification !== 'current'" class="workspace-warning" role="status">{{ verification === 'checking' ? 'Verificando sessão…' : 'Não foi possível confirmar a sessão. Uma nova verificação será feita automaticamente.' }}</div>
        <slot><div class="page-heading"><div><p class="eyebrow">Área de trabalho</p><h1 ref="title" tabindex="-1">Projetos</h1><p>Acompanhe os projetos aos quais você tem acesso.</p></div><button class="secondary refresh-button" type="button" :disabled="status === 'loading'" @click="load"><Icon name="refresh" />{{ status === 'loading' ? 'Carregando…' : 'Atualizar' }}</button></div>
        <div class="projects-toolbar"><label class="project-search"><span class="sr-only">Buscar projetos</span><Icon name="search" /><input v-model="query" type="search" placeholder="Buscar projetos pelo nome…" /></label><p v-if="status === 'ready'" class="project-totals">{{ projects.length }} {{ projects.length === 1 ? 'projeto' : 'projetos' }}<span aria-hidden="true">·</span>{{ totalActive }} {{ totalActive === 1 ? 'ativo' : 'ativos' }}</p></div>
        <div v-if="status === 'loading'" class="project-feedback" role="status"><span class="loading-indicator" aria-hidden="true"></span><p>Carregando seus projetos…</p></div>
        <div v-else-if="status === 'error'" class="project-feedback project-error" role="alert"><h2>Projetos indisponíveis</h2><p>{{ error }}</p><button class="secondary" type="button" @click="load">Tentar novamente</button></div>
        <template v-else>
          <p v-if="projects.length === 0" class="workspace-empty" role="status">Você ainda não tem projetos acessíveis. Solicite ao administrador a criação de um projeto ou a concessão de acesso.</p>
          <p v-else-if="filtered.length === 0" class="search-empty" role="status">Nenhum projeto encontrado para “{{ query }}”.</p>
          <section v-for="group in groups" :key="group.id" class="project-group" :aria-labelledby="group.id + '-heading'">
            <h2 :id="group.id + '-heading'"><button type="button" class="group-toggle" :aria-expanded="group.open" :aria-controls="group.id + '-projects'" @click="toggleGroup(group.id)"><Icon name="chevron" :class="{ rotated: group.open }" /><span>{{ group.label }}</span><span class="group-count">{{ group.projects.length }}</span><span class="group-action">{{ group.open ? 'Ocultar' : 'Mostrar' }}</span></button></h2>
            <div v-if="group.open" :id="group.id + '-projects'" class="project-list">
              <div v-if="group.projects.length" class="project-columns" aria-hidden="true"><span>Projeto</span><span>Seu acesso</span><span>Publicada</span><span>Efetiva</span><span></span></div>
              <template v-for="project in group.projects" :key="project.project">
                <div class="project-row"><div class="project-name"><span class="project-symbol" aria-hidden="true"><Icon name="projects" /></span><div><button class="project-title" type="button" :aria-expanded="expanded === project.project" @click="expanded = expanded === project.project ? undefined : project.project">{{ project.project }}</button><a :href="projectHref(project.project)" :aria-label="'Abrir projeto ' + project.project">Abrir projeto</a><span class="project-state" :class="{ inactive: project.active === false }"><span aria-hidden="true"></span>{{ project.active === false ? 'Inativo' : 'Ativo' }}</span></div></div><span class="project-role"><span class="mobile-label">Seu acesso</span>{{ roleLabel(project.role) }}</span><span class="project-revision"><span class="mobile-label">Publicada</span>{{ project.published ? 'r' + project.published : '—' }}</span><span class="project-revision"><span class="mobile-label">Efetiva</span>{{ project.effective ? 'r' + project.effective : '—' }}</span><button class="icon-button project-expand" type="button" :aria-label="(expanded === project.project ? 'Ocultar detalhes de ' : 'Ver detalhes de ') + project.project" :aria-expanded="expanded === project.project" @click="expanded = expanded === project.project ? undefined : project.project"><Icon name="chevron" :class="{ rotated: expanded === project.project }" /></button></div>
                <div v-if="expanded === project.project" class="project-detail"><strong>{{ project.project }}</strong><p>{{ project.published === 0 ? 'Este projeto ainda não tem uma configuração publicada.' : project.effective === project.published ? 'A revisão publicada é a revisão efetiva.' : 'A revisão publicada difere da revisão efetiva.' }}</p><p>O estado {{ project.active === false ? 'inativo' : 'ativo' }} organiza a lista de projetos; não representa o resultado de uma execução.</p></div>
              </template>
              <p v-if="group.projects.length === 0" class="group-empty">{{ query.trim() ? 'Nenhum projeto nesta área corresponde à busca.' : group.id === 'active' ? 'Nenhum projeto ativo.' : 'Nenhum projeto inativo.' }}</p>
            </div>
          </section>
          <p class="projects-footnote">Somente projetos autorizados para sua conta são exibidos.</p>
        </template></slot>
      </main>
    </div>
  </div>
</template>
