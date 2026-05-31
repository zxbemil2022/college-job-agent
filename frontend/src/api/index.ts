/**
 * Axios 封装 —— 统一请求/响应拦截 + JWT
 */
import axios from 'axios'
import type { AxiosInstance, AxiosRequestConfig } from 'axios'
import type { ApiResponse } from '@/types'

const instance: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// 请求拦截器 —— 自动附加JWT
instance.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器 —— 统一错误处理
instance.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ── HTTP 方法封装 ──────────────────
export async function get<T>(url: string, params?: any): Promise<ApiResponse<T>> {
  return instance.get(url, { params }) as any
}

export async function post<T>(url: string, data?: any): Promise<ApiResponse<T>> {
  return instance.post(url, data) as any
}

export async function put<T>(url: string, data?: any): Promise<ApiResponse<T>> {
  return instance.put(url, data) as any
}

export async function del<T>(url: string): Promise<ApiResponse<T>> {
  return instance.delete(url) as any
}

export default instance
