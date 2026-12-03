<script setup lang="ts">
definePageMeta({ layout: 'auth' })
const auth = useAuth()
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  error.value = ''
  busy.value = true
  try {
    await auth.login(email.value, password.value)
    await navigateTo('/dashboard')
  } catch (e: any) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <form class="stack" @submit.prevent="submit">
    <h1>Log in</h1>
    <div v-if="error" class="error" role="alert">{{ error }}</div>
    <div class="field"><label for="email">Email</label><input id="email" v-model="email" class="input" type="email" autocomplete="email" required /></div>
    <div class="field"><label for="password">Password</label><input id="password" v-model="password" class="input" type="password" autocomplete="current-password" required /></div>
    <button class="btn primary wide" :disabled="busy">{{ busy ? 'Logging in…' : 'Log in' }}</button>
    <p class="small-text"><NuxtLink to="/forgot-password">Forgot your password?</NuxtLink></p>
    <p class="small-text muted">New here? <NuxtLink to="/register">Create an account</NuxtLink></p>
  </form>
</template>
