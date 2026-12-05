import { toApiError } from '../api/client'
import type { ApiError } from '../api/client'

function detailToString(detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    // FastAPI validation errors: [{loc, msg, type}, ...]
    const parts = detail
      .map((item) => {
        if (item && typeof item === 'object' && 'msg' in item) {
          const msg = (item as { msg?: unknown }).msg
          const loc = (item as { loc?: unknown }).loc
          const field = Array.isArray(loc) ? loc.filter((x) => x !== 'body').join('.') : ''
          return field ? `${field}: ${String(msg)}` : String(msg)
        }
        return null
      })
      .filter(Boolean)
    if (parts.length > 0) return parts.join('; ')
  }
  if (detail && typeof detail === 'object' && 'message' in detail) {
    return String((detail as { message: unknown }).message)
  }
  return ''
}

/** Преобразовать ошибку API в понятное сообщение для пользователя. */
export function handleApiError(error: unknown): string {
  const apiError: ApiError = toApiError(error)

  if (apiError.status === 0) {
    if (apiError.code === 'NETWORK_ERROR') {
      return 'Нет соединения с сервером. Проверьте, что backend запущен.'
    }
    return 'Ошибка при выполнении запроса.'
  }

  const detail = detailToString(apiError.detail)

  switch (apiError.status) {
    case 400:
      return detail || 'Неверные данные. Проверьте введённые значения.'
    case 401:
      return 'Необходима авторизация.'
    case 403:
      return 'Доступ запрещён.'
    case 404:
      return detail || 'Ресурс не найден.'
    case 409:
      return detail || 'Конфликт данных.'
    case 422:
      return detail || 'Ошибка валидации данных.'
    case 500:
      return 'Внутренняя ошибка сервера.'
    default:
      return detail || `Произошла ошибка (${apiError.status}).`
  }
}

export function getApiErrorField(error: unknown): string | undefined {
  return toApiError(error).field
}
