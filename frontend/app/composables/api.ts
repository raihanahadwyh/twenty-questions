import { ref } from 'vue'
import type { Me } from '~/types'

const me = ref<Me | null>(null)
const loaded = ref(false)

export async function api<T>(path: string, options: Record<string, any> = {}): Promise<T> {
  try {
    return await $fetch<T>(`/api${path}`, { credentials: 'include', ...options })
  } catch (error: any) {
    const status = error?.statusCode ?? error?.status ?? 0
    const failure: any = new Error(
      error?.data?.detail || (status ? 'Something went wrong. Please try again.' : 'Cannot reach the server. Is the backend running?'),
    )
    failure.status = status
    failure.code = error?.data?.code
    if (status === 401 && !path.startsWith('/auth/')) {
      me.value = null
      navigateTo('/login')
    }
    throw failure
  }
}

export function useAuth() {
  async function refresh() {
    try {
      me.value = await api<Me>('/auth/me')
    } catch {
      me.value = null
    }
    loaded.value = true
  }

  async function login(email: string, password: string) {
    me.value = await api<Me>('/auth/login', { method: 'POST', body: { email, password } })
  }

  async function register(email: string, username: string, password: string) {
    me.value = await api<Me>('/auth/register', { method: 'POST', body: { email, username, password } })
  }

  async function logout() {
    try {
      await api('/auth/logout', { method: 'POST' })
    } finally {
      me.value = null
      await navigateTo('/')
    }
  }

  return { me, loaded, refresh, login, register, logout }
}

export function when(iso: string | null) {
  if (!iso) return ''
  return new Date(iso).toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
}
