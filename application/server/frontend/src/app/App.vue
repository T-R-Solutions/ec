<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { SignIn, useSession, signInMessages } from '../domains/access/src'
import { Home } from '../domains/projects/src'

const session = useSession()
const ended = ref(false)
const leaving = ref(false)
const warning = ref('')
const verification = ref<'current' | 'checking' | 'stale'>('current')
let requestCheck: (() => Promise<void>) | undefined
const onFocus = () => { void requestCheck?.() }
onMounted(() => { if (typeof window !== 'undefined') window.addEventListener('focus', onFocus) })
onBeforeUnmount(() => { if (typeof window !== 'undefined') window.removeEventListener('focus', onFocus) })

watch(() => session.api, async (api, previous, cleanup) => {
  if (api) {
    warning.value = ''
    verification.value = 'current'
    const generation = session.generation
    let current = true
    let check: AbortController | undefined
    let expiry: ReturnType<typeof setTimeout> | undefined
    function armExpiry() {
      clearTimeout(expiry)
      const remaining = Date.parse(session.expires) - Date.now()
      if (!Number.isFinite(remaining)) return
      if (remaining <= 0) { session.clear(); return }
      // Timers JavaScript aceitam no máximo um inteiro assinado de 32 bits.
      expiry = setTimeout(armExpiry, Math.min(remaining, 2_147_483_647))
    }
    async function refresh() {
      if (!current || check || leaving.value) return
      const controller = new AbortController()
      check = controller
      verification.value = 'checking'
      try {
        await session.refresh(controller.signal)
        if (current && session.generation === generation) {
          verification.value = 'current'
          armExpiry()
        }
      } catch {
        if (current && session.generation === generation) verification.value = 'stale'
      } finally { if (check === controller) check = undefined }
    }
    requestCheck = refresh
    const poll = setInterval(() => { void refresh() }, 30_000)
    cleanup(() => {
      current = false
      clearInterval(poll)
      clearTimeout(expiry)
      check?.abort()
      if (requestCheck === refresh) requestCheck = undefined
    })
    armExpiry()
  } else if (previous) ended.value = true
}, { flush: 'post' })

async function leave() {
  if (leaving.value) return
  leaving.value = true
  try { await session.leave() }
  catch {
    warning.value = signInMessages.revocation
  } finally { leaving.value = false }
}
</script>

<template>
  <Home v-if="session.api" :api="session.api" :identity="session.identity" :expires="session.expires" :verification="verification" :leaving="leaving" @leave="leave" />
  <div v-else class="access-page">
    <a class="skip" href="#access-content">Ir ao conteúdo</a>
    <main id="access-content" class="access-main" tabindex="-1">
      <SignIn :ended="ended" :warning="warning" />
    </main>
  </div>
</template>
