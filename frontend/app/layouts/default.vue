<script setup lang="ts">
const auth = useAuth()
const links = [
  { to: '/dashboard', label: 'Play' },
  { to: '/leaderboard', label: 'Leaderboard' },
  { to: '/history', label: 'History' },
  { to: '/profile', label: 'Profile' },
]
</script>

<template>
  <div class="shell">
    <header class="bar">
      <NuxtLink to="/dashboard" class="brand">
        <span class="brand-bulb" aria-hidden="true" />
        Twenty Questions
      </NuxtLink>
      <nav class="nav" aria-label="Main">
        <NuxtLink v-for="link in links" :key="link.to" :to="link.to" class="nav-link">{{ link.label }}</NuxtLink>
      </nav>
      <div v-if="auth.me.value" class="who">
        <span class="who-name">{{ auth.me.value.username }}</span>
        <span class="chip">{{ auth.me.value.player_id }}</span>
        <button class="btn ghost small" @click="auth.logout()">Log out</button>
      </div>
    </header>
    <main class="page"><slot /></main>
  </div>
</template>
