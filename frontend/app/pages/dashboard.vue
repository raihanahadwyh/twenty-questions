<script setup lang="ts">
import type { Game, GameSummary, Stats } from '~/types'
const auth = useAuth()
const stats = ref<Stats | null>(null)
const active = ref<GameSummary[]>([])
const recent = ref<GameSummary[]>([])
const error = ref('')
const starting = ref(false)

async function load() {
  try {
    const [s, a, r] = await Promise.all([
      api<Stats>('/players/me/stats'),
      api<GameSummary[]>('/games?status=active&limit=10'),
      api<GameSummary[]>('/games?limit=5'),
    ])
    stats.value = s
    active.value = a
    recent.value = r.filter((g) => g.status !== 'active')
  } catch (e: any) {
    error.value = e.message
  }
}

async function start() {
  if (starting.value) return
  starting.value = true
  error.value = ''
  try {
    const game = await api<Game>('/games', { method: 'POST' })
    await navigateTo(`/game/${game.game_id}`)
  } catch (e: any) {
    error.value = e.message
  } finally {
    starting.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="stack">
    <div class="row between">
      <div>
        <h1 style="font-size: 2.4rem">Hello, {{ auth.me.value?.username }}</h1>
        <p class="muted">Your Player ID is <span class="chip">{{ auth.me.value?.player_id }}</span></p>
      </div>
      <button class="btn primary" :disabled="starting" @click="start">{{ starting ? 'Picking a secret…' : 'Start a new game' }}</button>
    </div>
    <div v-if="error" class="error" role="alert">{{ error }}</div>

    <section class="card">
      <div v-if="stats" class="score">
        <div><strong>{{ stats.points }}</strong><span class="muted">Points</span></div>
        <div><strong>{{ stats.wins }}</strong><span class="muted">Wins from {{ stats.games_played }} games</span></div>
        <div><strong>{{ stats.win_rate }}%</strong><span class="muted">Win rate</span></div>
        <div><strong>{{ stats.rank ? '#' + stats.rank : 'None yet' }}</strong><span class="muted">Leaderboard rank</span></div>
      </div>
      <p v-else class="muted">Loading your scorecard…</p>
    </section>

    <section class="stack">
      <h2>Games in progress</h2>
      <div v-if="active.length" class="list">
        <div v-for="game in active" :key="game.game_id" class="item">
          <span><strong>{{ game.category }}</strong> <span class="muted">{{ game.used }} of 20 moves used, started {{ when(game.started_at) }}</span></span>
          <NuxtLink :to="`/game/${game.game_id}`" class="btn primary small">Resume</NuxtLink>
        </div>
      </div>
      <p v-else class="muted">Nothing running. Start a new game and the host will pick a secret.</p>
    </section>

    <section class="stack">
      <div class="row between"><h2>Recent games</h2><NuxtLink to="/history" class="small-text">See all</NuxtLink></div>
      <div v-if="recent.length" class="list">
        <NuxtLink v-for="game in recent" :key="game.game_id" :to="`/game/${game.game_id}`" class="item" style="text-decoration: none; color: inherit">
          <span><strong>{{ game.category }}</strong> <span class="muted">{{ game.answer ? 'It was ' + game.answer : '' }}</span></span>
          <span class="row"><span class="pill" :class="game.status">{{ game.status }}</span><span>{{ game.score }} pts</span></span>
        </NuxtLink>
      </div>
      <p v-else class="muted">Finished games appear here.</p>
    </section>
  </div>
</template>
