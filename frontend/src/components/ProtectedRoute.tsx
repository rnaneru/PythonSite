import type { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import type { Role } from '../types/auth'
import { Loader } from './ui/Loader'

const ROLE_HIERARCHY: Record<Role, number> = { user: 0, manager: 1, admin: 2 }

interface ProtectedRouteProps {
  children: ReactNode
  requiredRole?: Role
}

export function ProtectedRoute({ children, requiredRole }: ProtectedRouteProps) {
  const { user, token, initializing } = useAuth()
  const location = useLocation()

  if (initializing) return <Loader label="Проверка доступа..." />
  if (!token || !user) return <Navigate to="/login" state={{ from: location }} replace />
  if (requiredRole && ROLE_HIERARCHY[user.role] < ROLE_HIERARCHY[requiredRole]) {
    return <Navigate to="/forbidden" replace />
  }
  return <>{children}</>
}
