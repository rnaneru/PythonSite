import axios from 'axios'

/**
 * В dev-режиме используется прокси Vite: /api -> http://127.0.0.1:8000.
 * В production можно задать VITE_API_URL, например https://api.example.com.
 */
export const API_BASE_URL = import.meta.env.VITE_API_URL ?? '/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15_000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface ApiError {
  status: number
  code: string
  detail: unknown
  field?: string
}

interface ErrorPayload {
  detail?: unknown
  error_code?: string
  field?: string
}

api.interceptors.request.use((config) => {
  // Задел на авторизацию: токен появится на следующих занятиях.
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

/** Привести любую ошибку Axios/Fetch к единому виду. */
export function toApiError(error: unknown): ApiError {
  if (axios.isAxiosError(error)) {
    const payload = error.response?.data as ErrorPayload | undefined
    return {
      status: error.response?.status ?? 0,
      code: payload?.error_code ?? 'NETWORK_ERROR',
      detail: payload?.detail ?? error.message,
      field: payload?.field,
    }
  }

  return {
    status: 0,
    code: 'UNKNOWN_ERROR',
    detail: error instanceof Error ? error.message : String(error),
  }
}

/** Убрать пустые query-параметры, чтобы не отправлять `?search=`. */
export function cleanParams(params: object): Record<string, unknown> {
  return Object.fromEntries(
    Object.entries(params).filter(
      ([, value]) => value !== undefined && value !== null && value !== '',
    ),
  )
}
