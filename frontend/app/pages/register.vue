<script setup lang="ts">
definePageMeta({ layout: 'auth' })
const auth = useAuth()
const form = reactive({ email: '', username: '', password: '', confirm: '' })
const error = ref('')
const busy = ref(false)

function problem() {
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email)) return 'Enter a valid email address.'
  if (!/^[A-Za-z0-9_]{3,20}$/.test(form.username)) return 'Username must be 3 to 20 letters, numbers or underscores.'
  if (form.password.length < 8) return 'Password must be at least 8 characters.'
  if (form.password !== form.confirm) return 'The two passwords do not match.'
  return ''
}

async function submit() {
  if (busy.value) return
  error.value = problem()
  if (error.value) return
  busy.value = true
  try {
    await auth.register(form.email, form.username, form.password)
    await navigateTo('/dashboard')
  } catch (e: any) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <form class="stack" @submit.prevent="submit" novalidate>
    <h1>Create your player</h1>
    <div v-if="error" class="error" role="alert">{{ error }}</div>
    <div class="field"><label for="email">Email</label><input id="email" v-model="form.email" class="input" type="email" autocomplete="email" /></div>
    <div class="field">
      <label for="username">Username</label>
      <input id="username" v-model="form.username" class="input" autocomplete="username" maxlength="20" />
      <span class="hint-text">Shown on the leaderboard. You can change it later.</span>
    </div>
    <div class="field"><label for="password">Password</label><input id="password" v-model="form.password" class="input" type="password" autocomplete="new-password" /></div>
    <div class="field"><label for="confirm">Confirm password</label><input id="confirm" v-model="form.confirm" class="input" type="password" autocomplete="new-password" /></div>
    <button class="btn primary wide" :disabled="busy">{{ busy ? 'Creating…' : 'Create account' }}</button>
    <p class="small-text muted">You get a unique Player ID automatically. Already registered? <NuxtLink to="/login">Log in</NuxtLink></p>
  </form>
</template>
