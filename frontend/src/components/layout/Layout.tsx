import type { ReactNode } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../../contexts/AuthContext'
import type { Role } from '../../types/auth'
import styles from './Layout.module.css'

const CURRENT_YEAR = new Date().getFullYear()

const ROLE_HIERARCHY: Record<Role, number> = { user: 0, manager: 1, admin: 2 }

const NAV_ITEMS: { to: string; label: string; end?: boolean; minRole?: Role; authOnly?: boolean }[] = [
  { to: '/', label: 'Главная', end: true },
  { to: '/dashboard', label: 'Дашборд', minRole: 'manager' },
  { to: '/categories', label: 'Категории' },
  { to: '/products', label: 'Товары' },
  { to: '/reviews', label: 'Отзывы' },
  { to: '/orders', label: 'Заказы', authOnly: true },
  { to: '/users', label: 'Пользователи', minRole: 'admin' },
  { to: '/stats', label: 'Статистика', minRole: 'manager' },
  { to: '/reports/analytics', label: 'Отчёты', minRole: 'manager' },
]

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
  const { user, logout, initializing } = useAuth()
  const level = user ? ROLE_HIERARCHY[user.role] : -1

  const visibleItems = NAV_ITEMS.filter((item) => {
    if (item.minRole) return level >= ROLE_HIERARCHY[item.minRole]
    if (item.authOnly) return level >= 0
    return true
  })

  return (
    <div className={styles.layout}>
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <Link to="/" className={styles.brand}>
            <span className={styles.brandMark} aria-hidden="true">
              S
            </span>
            <span className={styles.brandText}>
              Shop Admin
              <small>FastAPI + React</small>
            </span>
          </Link>

          <nav className={styles.nav} aria-label="Основная навигация">
            {visibleItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  [styles.navLink, isActive ? styles.active : '']
                    .filter(Boolean)
                    .join(' ')
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className={styles.userBox}>
            {initializing ? null : user ? (
              <>
                <span className={styles.userName} title={user.email}>
                  {user.name} <small>({user.role})</small>
                </span>
                <button type="button" className={styles.logoutButton} onClick={logout}>
                  Выйти
                </button>
              </>
            ) : (
              <Link to="/login" className={styles.navLink}>
                Войти
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className={styles.main}>
        <div className={styles.content}>{children}</div>
      </main>

      <footer className={styles.footer}>
        <div className={styles.footerInner}>
          <span>© {CURRENT_YEAR} Shop Admin</span>
          <span className={styles.footerNote}>
            ПЗ 7 · React + TypeScript + Vite
          </span>
        </div>
      </footer>
    </div>
  )
}
