<template>
  <div class="shell auth-shell">
    <NuxtLink to="/" class="brand auth-brand">
      <span class="brand-bulb" aria-hidden="true" />
      Twenty Questions
    </NuxtLink>
    <main class="auth-card card"><slot /></main>
  </div>
</template>
