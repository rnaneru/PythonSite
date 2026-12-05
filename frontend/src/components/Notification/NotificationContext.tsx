import { createContext, useCallback, useContext, useState } from 'react'
import type { ReactNode } from 'react'
import styles from './Notification.module.css'

export type NotificationType = 'success' | 'error' | 'info'

interface Notification {
  id: number
  message: string
  type: NotificationType
}

interface NotificationContextType {
  showNotification: (message: string, type?: NotificationType) => void
}

const NotificationContext = createContext<NotificationContextType | null>(null)

export function NotificationProvider({ children }: { children: ReactNode }) {
  const [notifications, setNotifications] = useState<Notification[]>([])

  const showNotification = useCallback(
    (message: string, type: NotificationType = 'info') => {
      const id = Date.now() + Math.floor(Math.random() * 1000)
      setNotifications((prev) => [...prev, { id, message, type }])
      setTimeout(() => {
        setNotifications((prev) => prev.filter((n) => n.id !== id))
      }, 3500)
    },
    [],
  )

  const dismiss = (id: number) => {
    setNotifications((prev) => prev.filter((n) => n.id !== id))
  }

  return (
    <NotificationContext.Provider value={{ showNotification }}>
      {children}
      <div className={styles.container} aria-live="polite" aria-label="Уведомления">
        {notifications.map((n) => (
          <div key={n.id} className={`${styles.toast} ${styles[n.type]}`} role="status">
            <span className={styles.message}>{n.message}</span>
            <button
              type="button"
              className={styles.close}
              onClick={() => dismiss(n.id)}
              aria-label="Закрыть уведомление"
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </NotificationContext.Provider>
  )
}

export function useNotification() {
  const context = useContext(NotificationContext)
  if (!context) {
    throw new Error('useNotification must be used within NotificationProvider')
  }
  return context.showNotification
}
