<script setup lang="ts">
definePageMeta({ layout: 'auth' })
const route = useRoute()
const token = String(route.query.token || '')
const password = ref('')
const confirm = ref('')
const error = ref('')
const done = ref(false)
const busy = ref(false)

async function submit() {
  if (busy.value) return
  error.value = ''
  if (password.value.length < 8) return void (error.value = 'Password must be at least 8 characters.')
  if (password.value !== confirm.value) return void (error.value = 'The two passwords do not match.')
  busy.value = true
  try {
    await api('/auth/reset-password', { method: 'POST', body: { token, password: password.value } })
    done.value = true
  } catch (e: any) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div v-if="!token" class="stack">
    <h1>Reset link missing</h1>
    <p class="muted">Open the link from the reset message, or request a new one.</p>
    <NuxtLink to="/forgot-password" class="btn primary wide">Request a reset link</NuxtLink>
  </div>
  <div v-else-if="done" class="stack">
    <h1>Password updated</h1>
    <p class="muted">All your old sessions were logged out. Log in with the new password.</p>
    <NuxtLink to="/login" class="btn primary wide">Log in</NuxtLink>
  </div>
  <form v-else class="stack" @submit.prevent="submit">
    <h1>Choose a new password</h1>
    <div v-if="error" class="error" role="alert">{{ error }}</div>
    <div class="field"><label for="password">New password</label><input id="password" v-model="password" class="input" type="password" autocomplete="new-password" /></div>
    <div class="field"><label for="confirm">Confirm new password</label><input id="confirm" v-model="confirm" class="input" type="password" autocomplete="new-password" /></div>
    <button class="btn primary wide" :disabled="busy">{{ busy ? 'Saving…' : 'Save new password' }}</button>
  </form>
</template>
