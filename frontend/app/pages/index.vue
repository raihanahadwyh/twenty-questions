<script setup lang="ts">
import type { Rules } from '~/types'
definePageMeta({ layout: false })
const auth = useAuth()
const rules = ref<Rules | null>(null)
onMounted(async () => {
  try { rules.value = await api<Rules>('/game/rules') } catch { rules.value = null }
})
</script>

<template>
  <div>
    <header class="bar">
      <NuxtLink to="/" class="brand"><span class="brand-bulb" aria-hidden="true" />Twenty Questions</NuxtLink>
      <nav class="nav" />
      <div class="row">
        <template v-if="auth.me.value">
          <NuxtLink to="/dashboard" class="btn primary small">Go to dashboard</NuxtLink>
        </template>
        <template v-else>
          <NuxtLink to="/login" class="btn ghost small">Log in</NuxtLink>
          <NuxtLink to="/register" class="btn primary small">Create account</NuxtLink>
        </template>
      </div>
    </header>
    <main class="page">
      <section class="hero">
        <h1>I'm thinking of something.<br />You have twenty questions.</h1>
        <p class="lead">The host picked one secret. Ask yes or no questions, make a guess whenever you dare, and climb the leaderboard with the fewest moves.</p>
        <Marquee :used="0" :max="20" :hint-after="10" state="active" />
        <NuxtLink :to="auth.me.value ? '/dashboard' : '/register'" class="btn primary">
          {{ auth.me.value ? 'Start playing' : 'Create your player' }}
        </NuxtLink>
      </section>
      <section class="steps">
        <div class="card"><h3>Ask</h3><p class="muted">Each question gets one word back: yes, no, sometimes or unclear.</p></div>
        <div class="card"><h3>Guess</h3><p class="muted">A right guess wins at once. A wrong one costs a question.</p></div>
        <div class="card" v-if="rules"><h3>Use the hint once</h3><p class="muted">It unlocks after {{ rules.hint_after }} moves and also costs a move.</p></div>
        <div class="card" v-if="rules"><h3>Score</h3><p class="muted">A win earns {{ rules.win_points }} points plus {{ rules.bonus_per_unused }} for every unused move.</p></div>
      </section>
    </main>
  </div>
</template>
