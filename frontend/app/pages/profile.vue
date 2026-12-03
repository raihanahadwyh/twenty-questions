<script setup lang="ts">
import type { Me } from '~/types'
const auth = useAuth()
const username = ref(auth.me.value?.username || '')
const nameMsg = ref('')
const nameErr = ref('')
const pw = reactive({ current: '', next: '', confirm: '' })
const pwMsg = ref('')
const pwErr = ref('')
const copied = ref(false)
const busy = ref(false)

async function copyId() {
  try {
    await navigator.clipboard.writeText(auth.me.value?.player_id || '')
    copied.value = true
    setTimeout(() => (copied.value = false), 1500)
  } catch {
    copied.value = false
  }
}

async function saveName() {
  nameMsg.value = nameErr.value = ''
  if (!/^[A-Za-z0-9_]{3,20}$/.test(username.value)) return void (nameErr.value = 'Username must be 3 to 20 letters, numbers or underscores.')
  busy.value = true
  try {
    auth.me.value = await api<Me>('/players/me', { method: 'PATCH', body: { username: username.value } })
    nameMsg.value = 'Username saved.'
  } catch (e: any) {
    nameErr.value = e.message
  } finally {
    busy.value = false
  }
}

async function savePassword() {
  pwMsg.value = pwErr.value = ''
  if (pw.next.length < 8) return void (pwErr.value = 'New password must be at least 8 characters.')
  if (pw.next !== pw.confirm) return void (pwErr.value = 'The two new passwords do not match.')
  busy.value = true
  try {
    const reply = await api<{ message: string }>('/auth/change-password', {
      method: 'POST',
      body: { current_password: pw.current, new_password: pw.next },
    })
    pwMsg.value = reply.message
    pw.current = pw.next = pw.confirm = ''
  } catch (e: any) {
    pwErr.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="stack" v-if="auth.me.value">
    <h1 style="font-size: 2.4rem">Profile</h1>
    <div class="badge">
      <div class="muted" style="color: #4b5090">Your permanent Player ID</div>
      <div class="id">{{ auth.me.value.player_id }}</div>
      <div class="row between">
        <span>{{ auth.me.value.username }}, {{ auth.me.value.email }}</span>
        <button class="btn ghost small" style="color: var(--ink); border-color: var(--ink)" @click="copyId">{{ copied ? 'Copied' : 'Copy ID' }}</button>
      </div>
    </div>

    <div class="grid-2">
      <form class="card stack" @submit.prevent="saveName">
        <h2>Username</h2>
        <div v-if="nameErr" class="error" role="alert">{{ nameErr }}</div>
        <div v-if="nameMsg" class="notice">{{ nameMsg }}</div>
        <div class="field"><label for="username">New username</label><input id="username" v-model="username" class="input" maxlength="20" /></div>
        <button class="btn primary" :disabled="busy">Save username</button>
      </form>

      <form class="card stack" @submit.prevent="savePassword">
        <h2>Password</h2>
        <div v-if="pwErr" class="error" role="alert">{{ pwErr }}</div>
        <div v-if="pwMsg" class="notice">{{ pwMsg }}</div>
        <div class="field"><label for="cur">Current password</label><input id="cur" v-model="pw.current" class="input" type="password" autocomplete="current-password" /></div>
        <div class="field"><label for="new">New password</label><input id="new" v-model="pw.next" class="input" type="password" autocomplete="new-password" /></div>
        <div class="field"><label for="conf">Confirm new password</label><input id="conf" v-model="pw.confirm" class="input" type="password" autocomplete="new-password" /></div>
        <button class="btn primary" :disabled="busy">Change password</button>
      </form>
    </div>
    <button class="btn ghost" @click="auth.logout()">Log out</button>
  </div>
</template>
