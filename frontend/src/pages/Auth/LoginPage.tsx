import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { useAuth } from '../../contexts/AuthContext'
import { handleApiError } from '../../utils/apiErrorHandler'
import styles from './Auth.module.css'

export function LoginPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { login } = useAuth()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const from = (location.state as { from?: { pathname: string } } | null)?.from?.pathname || '/'

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')
    try {
      setLoading(true)
      await login(email.trim(), password)
      navigate(from, { replace: true })
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.wrapper}>
      <div className={styles.card}>
        <h1 className={styles.title}>Вход в систему</h1>
        <p className={styles.subtitle}>Shop Admin: JWT-аутентификация (ПЗ 13).</p>
        {error && <div className={styles.error} role="alert">{error}</div>}
        <form className={styles.form} onSubmit={handleSubmit} noValidate>
          <Input label="Email" type="email" value={email} onChange={setEmail} required autoComplete="email" />
          <Input label="Пароль" type="password" value={password} onChange={setPassword} required autoComplete="current-password" />
          <Button type="submit" isLoading={loading}>Войти</Button>
        </form>
        <p className={styles.footer}>
          Нет аккаунта? <Link to="/register">Зарегистрироваться</Link>
        </p>
      </div>
    </div>
  )
}
