<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { ApiError } from '../../../shared/api'
import { useSession } from './index'
import { signInMessages } from './feedback'

defineProps<{ ended: boolean; warning?: string }>()
const session = useSession()
const login = ref('')
const password = ref('')
const visible = ref(false)
const pending = ref(false)
const error = ref('')
const invalid = ref<'login' | 'password' | 'both'>()
const field = ref<HTMLInputElement>()
const secret = ref<HTMLInputElement>()
onMounted(() => field.value?.focus())
function resetError() { error.value = ''; invalid.value = undefined }
async function enter() {
  if (pending.value) return
  if (!login.value.trim() || !password.value) {
    invalid.value = !login.value.trim() ? 'login' : 'password'
    error.value = invalid.value === 'login' ? signInMessages.login : signInMessages.password
    ;(invalid.value === 'login' ? field : secret).value?.focus()
    return
  }
  const credential = password.value
  password.value = ''
  visible.value = false
  resetError()
  pending.value = true
  try { await session.enter(login.value.trim(), credential) }
  catch (cause) {
    invalid.value = cause instanceof ApiError && [401, 403].includes(cause.status) ? 'both' : undefined
    error.value = cause instanceof ApiError && [401, 403].includes(cause.status)
      ? signInMessages.credentials
      : cause instanceof ApiError && cause.status === 429
        ? signInMessages.rate
        : signInMessages.network
  } finally {
    pending.value = false
    await nextTick()
    secret.value?.focus()
  }
}
</script>

<template>
  <section class="access-card" aria-labelledby="signin-title">
    <div class="access-brand">
      <img class="access-logo access-logo-light" src="/brand/logo.svg" width="160" height="60" alt="ec" />
      <img class="access-logo access-logo-dark" src="/brand/logo-escuro.svg" width="160" height="60" alt="ec" />
    </div>
    <div class="access-heading">
      <h1 id="signin-title">Acessar sua conta</h1>
    </div>
    <form novalidate :aria-busy="pending" @submit.prevent="enter">
      <div class="form-field">
        <label for="login">Usuário</label>
        <input id="login" ref="field" v-model="login" name="username" type="text"
          autocomplete="username" autocapitalize="none" :spellcheck="false" required maxlength="64"
          :disabled="pending" :aria-invalid="invalid === 'login' || invalid === 'both' ? 'true' : undefined"
          :aria-describedby="error ? 'signin-error' : undefined" @input="resetError" />
      </div>
      <div class="form-field">
        <label for="password">Senha</label>
        <div class="password-control">
          <input id="password" ref="secret" v-model="password" name="password" :type="visible ? 'text' : 'password'"
            autocomplete="current-password" required maxlength="1024" :disabled="pending"
            :aria-invalid="invalid === 'password' || invalid === 'both' ? 'true' : undefined"
            :aria-describedby="error ? 'signin-error' : undefined" @input="resetError" />
          <button class="password-toggle" type="button" :aria-label="visible ? 'Ocultar senha' : 'Mostrar senha'"
            :aria-pressed="visible" :disabled="pending" @click="visible = !visible">
            <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z" stroke="currentColor" stroke-width="1.5"/><circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="1.5"/><path v-if="visible" d="m3 3 18 18" stroke="currentColor" stroke-width="1.5"/></svg>
          </button>
        </div>
      </div>
      <div class="signin-feedback">
        <div class="feedback-sizer" aria-hidden="true">
          <p v-for="message in signInMessages" :key="message">{{ message }}</p>
          <p v-if="warning">{{ warning }}</p>
        </div>
        <div class="feedback-content" aria-live="polite" aria-atomic="true">
        <p v-if="error" id="signin-error" class="feedback-error" role="alert">{{ error }}</p>
        <p v-else-if="pending" role="status">{{ signInMessages.pending }}</p>
        <p v-else-if="warning" class="feedback-warning" role="status">{{ warning }}</p>
        <p v-else-if="ended" role="status">{{ signInMessages.ended }}</p>
        </div>
      </div>
      <button class="primary" type="submit" :disabled="pending">
        <span>{{ pending ? 'Entrando…' : 'Entrar' }}</span>
      </button>
    </form>
    <p class="access-help">Para obter acesso ou redefinir sua senha, contate o administrador.</p>
  </section>
</template>
