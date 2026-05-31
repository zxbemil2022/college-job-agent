/**
 * 用户状态管理 —— Pinia Store
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, TokenResponse } from '@/types'
import { post, get } from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string>(localStorage.getItem('access_token') || '')

  const isLoggedIn = computed(() => !!token.value)

  async function login(username: string, password: string) {
    const res = await post<TokenResponse>('/auth/login', { username, password })
    token.value = res.data.access_token
    localStorage.setItem('access_token', res.data.access_token)
    await fetchProfile()
    return res.data
  }

  async function register(username: string, email: string, password: string) {
    const res = await post<TokenResponse>('/auth/register', { username, email, password })
    token.value = res.data.access_token
    localStorage.setItem('access_token', res.data.access_token)
    await fetchProfile()
    return res.data
  }

  async function fetchProfile() {
    const res = await get<User>('/user/me')
    user.value = res.data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('access_token')
  }

  return { user, token, isLoggedIn, login, register, fetchProfile, logout }
})
