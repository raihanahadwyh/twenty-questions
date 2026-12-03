<script setup lang="ts">
definePageMeta({ layout: 'auth' })
const email = ref('')
const message = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  error.value = ''
  message.value = ''
  busy.value = true
  try {
    const reply = await api<{ message: string }>('/auth/forgot-password', { method: 'POST', body: { email: email.value } })
    message.value = reply.message
  } catch (e: any) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <form class="stack" @submit.prevent="submit">
    <h1>Forgot password</h1>
    <p class="muted">Enter your email and we will create a reset link.</p>
    <div v-if="error" class="error" role="alert">{{ error }}</div>
    <div v-if="message" class="notice">{{ message }}</div>
    <div class="field"><label for="email">Email</label><input id="email" v-model="email" class="input" type="email" required /></div>
    <button class="btn primary wide" :disabled="busy">{{ busy ? 'Sending…' : 'Send reset link' }}</button>
    <p class="small-text"><NuxtLink to="/login">Back to log in</NuxtLink></p>
  </form>
</template>
