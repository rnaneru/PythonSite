import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { authApi } from '../api/auth'
import type { AuthUser } from '../types/auth'
import { authStorage } from '../utils/auth'

interface AuthContextType {
  user: AuthUser | null
  token: string | null
  initializing: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, name: string, password: string) => Promise<void>
  logout: () => void
  isAdmin: boolean
  isManager: boolean
}

const AuthContext = createContext<AuthContextType | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => authStorage.getToken())
  const [user, setUser] = useState<AuthUser | null>(null)
  const [initializing, setInitializing] = useState(() => Boolean(authStorage.getToken()))

  useEffect(() => {
    if (!token) {
      setUser(null)
      setInitializing(false)
      return
    }
    let cancelled = false
    setInitializing(true)
    authApi.me()
      .then((profile) => { if (!cancelled) setUser(profile) })
      .catch(() => {
        if (!cancelled) {
          authStorage.removeToken()
          setToken(null)
          setUser(null)
        }
      })
      .finally(() => { if (!cancelled) setInitializing(false) })
    return () => { cancelled = true }
  }, [token])

  async function login(email: string, password: string) {
    const response = await authApi.login(email, password)
    authStorage.setToken(response.access_token)
    setToken(response.access_token)
    setUser(response.user)
  }

  async function register(email: string, name: string, password: string) {
    await authApi.register(email, name, password)
    await login(email, password)
  }

  function logout() {
    authStorage.removeToken()
    setToken(null)
    setUser(null)
  }

  const isAdmin = user?.role === 'admin'
  const isManager = user?.role === 'manager' || isAdmin

  return (
    <AuthContext.Provider value={{ user, token, initializing, login, register, logout, isAdmin, isManager }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used within AuthProvider')
  return context
}
