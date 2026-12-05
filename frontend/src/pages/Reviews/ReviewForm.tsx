import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { reviewsApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Loader } from '../../components/ui/Loader'
import { useNotification } from '../../components/Notification/NotificationContext'
import { getApiErrorField, handleApiError } from '../../utils/apiErrorHandler'
import styles from '../../components/common/FormPage.module.css'

interface FormData {
  product_id: string
  user_id: string
  rating: string
  comment: string
}

const EMPTY: FormData = { product_id: '', user_id: '', rating: '5', comment: '' }

export function ReviewForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)
  const reviewId = Number(id)
  const navigate = useNavigate()
  const showNotification = useNotification()

  const [form, setForm] = useState<FormData>(EMPTY)
  const [errors, setErrors] = useState<Partial<Record<keyof FormData | 'general', string>>>({})
  const [loading, setLoading] = useState(false)
  const [loadingInitial, setLoadingInitial] = useState(isEdit)

  useEffect(() => {
    if (!isEdit) return
    if (!Number.isFinite(reviewId) || reviewId <= 0) {
      setErrors({ general: 'Некорректный ID отзыва' })
      setLoadingInitial(false)
      return
    }
    let cancelled = false
    ;(async () => {
      try {
        setLoadingInitial(true)
        const r = await reviewsApi.get(reviewId)
        if (cancelled) return
        setForm({ product_id: String(r.product_id), user_id: String(r.user_id), rating: String(r.rating), comment: r.comment ?? '' })
      } catch (err) {
        if (!cancelled) setErrors({ general: handleApiError(err) })
      } finally {
        if (!cancelled) setLoadingInitial(false)
      }
    })()
    return () => { cancelled = true }
  }, [isEdit, reviewId])

  function setField<K extends keyof FormData>(key: K, value: FormData[K]) {
    setForm((p) => ({ ...p, [key]: value }))
    setErrors((p) => ({ ...p, [key]: undefined, general: undefined }))
  }

  function validate(): boolean {
    const next: Partial<Record<keyof FormData, string>> = {}
    if (!form.product_id.trim() || Number(form.product_id) <= 0) next.product_id = 'Укажите корректный ID товара'
    if (!form.user_id.trim() || Number(form.user_id) <= 0) next.user_id = 'Укажите корректный ID пользователя'
    const rating = Number(form.rating)
    if (!form.rating.trim() || !Number.isInteger(rating) || rating < 1 || rating > 5) next.rating = 'Оценка должна быть от 1 до 5'
    setErrors(next)
    return Object.keys(next).length === 0
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!validate()) return
    const payload = {
      product_id: Number(form.product_id),
      user_id: Number(form.user_id),
      rating: Number(form.rating),
      comment: form.comment.trim() || null,
    }
    try {
      setLoading(true)
      if (isEdit) {
        await reviewsApi.update(reviewId, payload)
        showNotification('Отзыв обновлён', 'success')
      } else {
        await reviewsApi.create(payload)
        showNotification('Отзыв создан', 'success')
      }
      navigate('/reviews')
    } catch (err) {
      const field = getApiErrorField(err)
      const message = handleApiError(err)
      if (field && field in EMPTY) setErrors({ [field as keyof FormData]: message })
      else setErrors({ general: message })
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <PageHeader
        title={isEdit ? `Редактирование отзыва #${id}` : 'Новый отзыв'}
        subtitle={isEdit ? 'Измените данные отзыва.' : 'Создание отзыва к товару.'}
      />
      {loadingInitial ? (
        <Loader label="Загрузка отзыва..." />
      ) : (
        <form className={styles.form} onSubmit={handleSubmit} noValidate>
          {errors.general && <div className={styles.error} role="alert">{errors.general}</div>}
          <div className={styles.grid}>
            <Input label="ID товара" type="number" min={1} value={form.product_id} onChange={(v) => setField('product_id', v)} error={errors.product_id} required placeholder="1" />
            <Input label="ID пользователя" type="number" min={1} value={form.user_id} onChange={(v) => setField('user_id', v)} error={errors.user_id} required placeholder="1" />
            <Input label="Оценка (1–5)" type="number" min={1} max={5} step={1} value={form.rating} onChange={(v) => setField('rating', v)} error={errors.rating} required placeholder="5" />
          </div>
          <Input label="Комментарий" value={form.comment} onChange={(v) => setField('comment', v)} error={errors.comment} placeholder="Текст отзыва (необязательно)" />
          <div className={styles.actions}>
            <Button type="submit" isLoading={loading}>{isEdit ? 'Сохранить изменения' : 'Создать отзыв'}</Button>
            <Button variant="secondary" onClick={() => navigate('/reviews')} disabled={loading}>Отмена</Button>
          </div>
        </form>
      )}
    </>
  )
}
