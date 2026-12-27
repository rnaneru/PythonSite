import type { ReactNode } from 'react'
import { Link, NavLink } from 'react-router-dom'
import styles from './Layout.module.css'

const CURRENT_YEAR = new Date().getFullYear()

const NAV_ITEMS = [
  { to: '/', label: 'Главная', end: true },
  { to: '/dashboard', label: 'Дашборд' },
  { to: '/categories', label: 'Категории' },
  { to: '/products', label: 'Товары' },
  { to: '/reviews', label: 'Отзывы' },
  { to: '/orders', label: 'Заказы' },
  { to: '/users', label: 'Пользователи' },
  { to: '/stats', label: 'Статистика' },
  { to: '/reports/analytics', label: 'Отчёты' },
]

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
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
            {NAV_ITEMS.map((item) => (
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
