<script setup lang="ts">
import type { GameSummary } from '~/types'
const games = ref<GameSummary[]>([])
const error = ref('')
const loading = ref(true)
const more = ref(false)
const PAGE = 15

async function load(reset = false) {
  try {
    const rows = await api<GameSummary[]>(`/games?limit=${PAGE}&offset=${reset ? 0 : games.value.length}`)
    games.value = reset ? rows : [...games.value, ...rows]
    more.value = rows.length === PAGE
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
onMounted(() => load(true))
</script>

<template>
  <div class="stack">
    <h1 style="font-size: 2.4rem">Game history</h1>
    <div v-if="error" class="error" role="alert">{{ error }}</div>
    <p v-if="loading" class="muted">Loading…</p>
    <p v-else-if="!games.length" class="muted">No games yet. <NuxtLink to="/dashboard">Start your first one.</NuxtLink></p>
    <div v-else class="table-wrap">
      <table>
        <thead><tr><th>Started</th><th>Category</th><th>Result</th><th class="num">Moves</th><th class="num">Points</th><th /></tr></thead>
        <tbody>
          <tr v-for="game in games" :key="game.game_id">
            <td>{{ when(game.started_at) }}</td>
            <td style="text-transform: capitalize">{{ game.category }}<span v-if="game.answer" class="muted"> ({{ game.answer }})</span></td>
            <td><span class="pill" :class="game.status">{{ game.status }}</span></td>
            <td class="num">{{ game.used }}</td>
            <td class="num">{{ game.score }}</td>
            <td><NuxtLink :to="`/game/${game.game_id}`">{{ game.status === 'active' ? 'Resume' : 'View' }}</NuxtLink></td>
          </tr>
        </tbody>
      </table>
    </div>
    <button v-if="more" class="btn ghost" @click="load()">Load more</button>
  </div>
</template>
