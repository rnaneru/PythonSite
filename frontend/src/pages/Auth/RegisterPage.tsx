import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { useAuth } from '../../contexts/AuthContext'
import { handleApiError } from '../../utils/apiErrorHandler'
import styles from './Auth.module.css'

export function RegisterPage() {
  const navigate = useNavigate()
  const { register } = useAuth()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')
    if (password.length < 8) {
      setError('Пароль должен быть не короче 8 символов')
      return
    }
    try {
      setLoading(true)
      await register(email.trim(), name.trim(), password)
      navigate('/', { replace: true })
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.wrapper}>
      <div className={styles.card}>
        <h1 className={styles.title}>Регистрация</h1>
        <p className={styles.subtitle}>Новый аккаунт получает роль «user».</p>
        {error && <div className={styles.error} role="alert">{error}</div>}
        <form className={styles.form} onSubmit={handleSubmit} noValidate>
          <Input label="Имя" value={name} onChange={setName} required minLength={2} maxLength={100} />
          <Input label="Email" type="email" value={email} onChange={setEmail} required autoComplete="email" />
          <Input label="Пароль" type="password" value={password} onChange={setPassword} required minLength={8} hint="Минимум 8 символов" autoComplete="new-password" />
          <Button type="submit" isLoading={loading}>Зарегистрироваться</Button>
        </form>
        <p className={styles.footer}>
          Уже есть аккаунт? <Link to="/login">Войти</Link>
        </p>
      </div>
    </div>
  )
}
