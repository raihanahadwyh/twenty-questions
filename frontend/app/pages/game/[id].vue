<script setup lang="ts">
import type { Game } from '~/types'
const route = useRoute()
const id = String(route.params.id)
const game = ref<Game | null>(null)
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const text = ref('')
const mode = ref<'ask' | 'guess'>('ask')
const pending = ref('')
const celebrate = ref(false)
const chat = ref<HTMLElement | null>(null)
const HINT_AFTER = 10

const finished = computed(() => game.value && game.value.status !== 'active')
const valid = computed(() => text.value.trim().length >= 2 && text.value.length <= 200)
const hintLabel = computed(() => {
  if (!game.value) return 'Hint'
  if (game.value.hinted) return 'Hint used'
  if (game.value.hint_ready) return 'Use hint (costs 1 move)'
  return `Hint unlocks after ${HINT_AFTER} moves`
})

function scrollDown() {
  nextTick(() => chat.value?.scrollTo({ top: chat.value.scrollHeight, behavior: 'smooth' }))
}

function style(line: { who: string; text: string }) {
  if (line.who === 'you') return 'you'
  if (['yes', 'no', 'sometimes', 'unclear'].includes(line.text)) return `host answer ${line.text}`
  if (line.text.startsWith('Hint:')) return 'host tip'
  return 'host'
}

async function load() {
  try {
    game.value = await api<Game>(`/games/${id}`)
    scrollDown()
  } catch (e: any) {
    error.value = e.status === 404 ? 'We could not find that game.' : e.message
  } finally {
    loading.value = false
  }
}

async function act(kind: 'ask' | 'guess' | 'hint') {
  if (busy.value || !game.value) return
  busy.value = true
  error.value = ''
  const sent = text.value.trim()
  pending.value = kind === 'hint' ? 'Asking for a hint…' : kind === 'guess' ? `Is it ${sent}?` : sent
  scrollDown()
  try {
    const before = game.value.status
    game.value = await api<Game>(`/games/${id}/${kind}`, { method: 'POST', body: kind === 'hint' ? undefined : { text: sent } })
    if (kind !== 'hint') text.value = ''
    if (before === 'active' && game.value.status === 'won') celebrate.value = true
  } catch (e: any) {
    error.value = e.message
  } finally {
    pending.value = ''
    busy.value = false
    scrollDown()
  }
}

async function giveUp() {
  if (!window.confirm('Give up this game? It will not count as a win.')) return
  try {
    game.value = await api<Game>(`/games/${id}/abandon`, { method: 'POST' })
  } catch (e: any) {
    error.value = e.message
  }
}

async function again() {
  try {
    const next = await api<Game>('/games', { method: 'POST' })
    await navigateTo(`/game/${next.game_id}`)
  } catch (e: any) {
    error.value = e.message
  }
}

onMounted(load)
</script>

<template>
  <div>
    <p v-if="loading" class="muted">Loading game…</p>
    <div v-else-if="!game" class="stack">
      <div class="error" role="alert">{{ error }}</div>
      <NuxtLink to="/dashboard" class="btn primary">Back to dashboard</NuxtLink>
    </div>

    <div v-else class="stage">
      <Confetti v-if="celebrate" />
      <Marquee :used="game.used" :max="game.max" :hint-after="HINT_AFTER" :state="game.status" />
      <div class="stage-head">
        <div><span class="muted small-text">The secret is a kind of</span><div class="category">{{ game.category }}</div></div>
        <div class="counter">{{ game.used }} / {{ game.max }} <span class="muted small-text" style="font-family: var(--body)">{{ game.remaining }} left</span></div>
      </div>

      <div ref="chat" class="chat" aria-live="polite">
        <p v-if="!game.history.length && !pending" class="empty">Ask your first yes or no question. Try "Is it alive?"</p>
        <div v-for="(line, i) in game.history" :key="i" class="msg" :class="style(line)">{{ line.text }}</div>
        <template v-if="pending">
          <div class="msg you pending">{{ pending }}</div>
          <div class="msg host"><span class="dots"><span /><span /><span /></span></div>
        </template>
      </div>

      <div v-if="error" class="error" role="alert">{{ error }}</div>

      <section v-if="finished" class="card reveal" :class="[game.status, game.status === 'won' ? 'bone' : '']">
        <template v-if="game.status === 'won'">
          <h2>It was the {{ game.answer }}!</h2>
          <p>{{ game.message }} You earned <strong>{{ game.score }} points</strong>.</p>
        </template>
        <template v-else-if="game.status === 'lost'">
          <h2>It was the {{ game.answer }}.</h2>
          <p class="muted">Out of questions this time.</p>
        </template>
        <template v-else>
          <h2>Game abandoned</h2>
          <p class="muted">This one will not count toward your score.</p>
        </template>
        <div class="row" style="justify-content: center">
          <button class="btn primary" @click="again">Play again</button>
          <NuxtLink to="/leaderboard" class="btn ghost" :style="game.status === 'won' ? 'color: var(--ink); border-color: var(--ink)' : ''">Leaderboard</NuxtLink>
        </div>
      </section>

      <section v-else class="card compose">
        <div class="row between">
          <div class="modes" role="group" aria-label="Move type">
            <button type="button" :aria-pressed="mode === 'ask'" @click="mode = 'ask'">Ask</button>
            <button type="button" :aria-pressed="mode === 'guess'" @click="mode = 'guess'">Guess</button>
          </div>
          <button class="btn ghost small" :disabled="busy || !game.hint_ready" @click="act('hint')">{{ hintLabel }}</button>
        </div>
        <form class="send" @submit.prevent="valid && act(mode)">
          <input
            v-model="text"
            class="input"
            maxlength="200"
            :disabled="busy"
            :placeholder="mode === 'ask' ? 'Ask a yes or no question' : 'Type your guess'"
            :aria-label="mode === 'ask' ? 'Your question' : 'Your guess'"
          />
          <button class="btn primary" :disabled="busy || !valid">{{ busy ? 'Waiting…' : mode === 'ask' ? 'Ask' : 'Guess' }}</button>
        </form>
        <div class="row between">
          <span class="hint-text">{{ text.length }} of 200 characters. A wrong guess costs one move.</span>
          <button class="btn danger small" :disabled="busy" @click="giveUp">Give up</button>
        </div>
      </section>
    </div>
  </div>
</template>
