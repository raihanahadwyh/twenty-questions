<script setup lang="ts">
import type { BoardRow } from '~/types'
const auth = useAuth()
const rows = ref<BoardRow[]>([])
const mine = ref<BoardRow | null>(null)
const error = ref('')
const loading = ref(true)

async function load() {
  loading.value = true
  try {
    const [board, me] = await Promise.all([api<BoardRow[]>('/leaderboard?limit=50'), api<BoardRow | null>('/leaderboard/me')])
    rows.value = board
    mine.value = me
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>

<template>
  <div class="stack">
    <div class="row between">
      <h1 style="font-size: 2.4rem">Leaderboard</h1>
      <button class="btn ghost small" :disabled="loading" @click="load">Refresh</button>
    </div>
    <p class="muted">Ranked by total points, then wins, then fewest average moves per win. Only finished games count.</p>
    <div v-if="error" class="error" role="alert">{{ error }}</div>
    <p v-if="mine" class="notice">You are ranked <strong>#{{ mine.rank }}</strong> with {{ mine.points }} points.</p>
    <p v-else-if="!loading" class="muted">Finish a game to get on the board.</p>
    <p v-if="!loading && !rows.length" class="muted">Nobody has finished a game yet. Be the first.</p>
    <div v-else-if="rows.length" class="table-wrap">
      <table>
        <thead><tr><th>Rank</th><th>Player</th><th>Player ID</th><th class="num">Games</th><th class="num">Wins</th><th class="num">Win rate</th><th class="num">Avg moves</th><th class="num">Points</th></tr></thead>
        <tbody>
          <tr v-for="row in rows" :key="row.player_id" :class="{ me: row.player_id === auth.me.value?.player_id }">
            <td><span class="rank" :class="row.rank <= 3 ? 'r' + row.rank : ''">{{ row.rank }}</span></td>
            <td>{{ row.username }}</td>
            <td class="muted">{{ row.player_id }}</td>
            <td class="num">{{ row.games_played }}</td>
            <td class="num">{{ row.wins }}</td>
            <td class="num">{{ row.win_rate }}%</td>
            <td class="num">{{ row.avg_moves ?? '-' }}</td>
            <td class="num"><strong>{{ row.points }}</strong></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
