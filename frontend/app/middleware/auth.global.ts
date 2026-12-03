const PUBLIC = ['/', '/login', '/register', '/forgot-password', '/reset-password']

export default defineNuxtRouteMiddleware(async (to) => {
  const auth = useAuth()
  if (!auth.loaded.value) await auth.refresh()
  if (!auth.me.value && !PUBLIC.includes(to.path)) return navigateTo('/login')
  if (auth.me.value && ['/login', '/register'].includes(to.path)) return navigateTo('/dashboard')
})
