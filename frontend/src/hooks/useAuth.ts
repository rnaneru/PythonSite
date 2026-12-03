import { useCallback, useState } from 'react'

const TOKEN_KEY = 'access_token'

/**
 * Задел под авторизацию (ПЗ 8+).
 * Токен хранится в localStorage и автоматически подставляется в Axios.
 */
export function useAuth() {
  const [token, setToken] = useState<string | null>(() =>
    localStorage.getItem(TOKEN_KEY),
  )

  const login = useCallback((newToken: string) => {
    localStorage.setItem(TOKEN_KEY, newToken)
    setToken(newToken)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setToken(null)
  }, [])

  return {
    token,
    isAuthenticated: Boolean(token),
    login,
    logout,
  }
}
