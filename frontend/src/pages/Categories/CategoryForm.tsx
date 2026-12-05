import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { categoriesApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Loader } from '../../components/ui/Loader'
import { useNotification } from '../../components/Notification/NotificationContext'
import { getApiErrorField, handleApiError } from '../../utils/apiErrorHandler'
import styles from '../../components/common/FormPage.module.css'

interface FormData {
  name: string
  description: string
  parent_id: string
}

const EMPTY: FormData = { name: '', description: '', parent_id: '' }

export function CategoryForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)
  const categoryId = Number(id)
  const navigate = useNavigate()
  const showNotification = useNotification()

  const [form, setForm] = useState<FormData>(EMPTY)
  const [errors, setErrors] = useState<Partial<Record<keyof FormData | 'general', string>>>({})
  const [loading, setLoading] = useState(false)
  const [loadingInitial, setLoadingInitial] = useState(isEdit)

  useEffect(() => {
    if (!isEdit) return
    if (!Number.isFinite(categoryId) || categoryId <= 0) {
      setErrors({ general: 'Некорректный ID категории' })
      setLoadingInitial(false)
      return
    }
    let cancelled = false
    ;(async () => {
      try {
        setLoadingInitial(true)
        const c = await categoriesApi.get(categoryId)
        if (cancelled) return
        setForm({ name: c.name, description: c.description ?? '', parent_id: c.parent_id == null ? '' : String(c.parent_id) })
      } catch (err) {
        if (!cancelled) setErrors({ general: handleApiError(err) })
      } finally {
        if (!cancelled) setLoadingInitial(false)
      }
    })()
    return () => { cancelled = true }
  }, [isEdit, categoryId])

  function setField<K extends keyof FormData>(key: K, value: FormData[K]) {
    setForm((p) => ({ ...p, [key]: value }))
    setErrors((p) => ({ ...p, [key]: undefined, general: undefined }))
  }

  function validate(): boolean {
    const next: Partial<Record<keyof FormData, string>> = {}
    if (!form.name.trim()) next.name = 'Название обязательно'
    if (form.parent_id.trim() && (!Number.isInteger(Number(form.parent_id)) || Number(form.parent_id) <= 0)) {
      next.parent_id = 'ID родителя должен быть положительным числом'
    }
    if (isEdit && form.parent_id.trim() && Number(form.parent_id) === categoryId) {
      next.parent_id = 'Категория не может быть родителем самой себя'
    }
    setErrors(next)
    return Object.keys(next).length === 0
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!validate()) return
    const payload = {
      name: form.name.trim(),
      description: form.description.trim() || null,
      parent_id: form.parent_id.trim() ? Number(form.parent_id) : null,
    }
    try {
      setLoading(true)
      if (isEdit) {
        await categoriesApi.update(categoryId, payload)
        showNotification('Категория обновлена', 'success')
      } else {
        await categoriesApi.create(payload)
        showNotification('Категория создана', 'success')
      }
      navigate('/categories')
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
        title={isEdit ? `Редактирование категории #${id}` : 'Новая категория'}
        subtitle={isEdit ? 'Измените данные категории.' : 'Создание категории (можно указать родителя).'}
      />
      {loadingInitial ? (
        <Loader label="Загрузка категории..." />
      ) : (
        <form className={styles.form} onSubmit={handleSubmit} noValidate>
          {errors.general && <div className={styles.error} role="alert">{errors.general}</div>}
          <div className={styles.grid}>
            <Input label="Название" value={form.name} onChange={(v) => setField('name', v)} error={errors.name} required placeholder="Электроника" />
            <Input label="ID родительской категории" type="number" min={1} value={form.parent_id} onChange={(v) => setField('parent_id', v)} error={errors.parent_id} placeholder="Пусто = корневая" hint="Оставьте пустым для корневой категории" />
          </div>
          <Input label="Описание" value={form.description} onChange={(v) => setField('description', v)} error={errors.description} placeholder="Краткое описание" />
          <div className={styles.actions}>
            <Button type="submit" isLoading={loading}>{isEdit ? 'Сохранить изменения' : 'Создать категорию'}</Button>
            <Button variant="secondary" onClick={() => navigate('/categories')} disabled={loading}>Отмена</Button>
          </div>
        </form>
      )}
    </>
  )
}
