import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { productsApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Loader } from '../../components/ui/Loader'
import { useNotification } from '../../components/Notification/NotificationContext'
import { getApiErrorField, handleApiError } from '../../utils/apiErrorHandler'
import styles from '../../components/common/FormPage.module.css'

interface FormData {
  name: string
  category_id: string
  price: string
  stock_quantity: string
  description: string
  image_url: string
}

const EMPTY: FormData = {
  name: '',
  category_id: '',
  price: '',
  stock_quantity: '0',
  description: '',
  image_url: '',
}

export function ProductForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)
  const productId = Number(id)
  const navigate = useNavigate()
  const showNotification = useNotification()

  const [form, setForm] = useState<FormData>(EMPTY)
  const [errors, setErrors] = useState<Partial<Record<keyof FormData | 'general', string>>>({})
  const [loading, setLoading] = useState(false)
  const [loadingInitial, setLoadingInitial] = useState(isEdit)

  useEffect(() => {
    if (!isEdit) return
    if (!Number.isFinite(productId) || productId <= 0) {
      setErrors({ general: 'Некорректный ID товара' })
      setLoadingInitial(false)
      return
    }
    let cancelled = false
    ;(async () => {
      try {
        setLoadingInitial(true)
        const product = await productsApi.get(productId)
        if (cancelled) return
        setForm({
          name: product.name,
          category_id: String(product.category_id),
          price: String(product.price),
          stock_quantity: String(product.stock_quantity),
          description: product.description ?? '',
          image_url: product.image_url ?? '',
        })
      } catch (err) {
        if (!cancelled) setErrors({ general: handleApiError(err) })
      } finally {
        if (!cancelled) setLoadingInitial(false)
      }
    })()
    return () => {
      cancelled = true
    }
  }, [isEdit, productId])

  function setField<K extends keyof FormData>(key: K, value: FormData[K]) {
    setForm((prev) => ({ ...prev, [key]: value }))
    setErrors((prev) => ({ ...prev, [key]: undefined, general: undefined }))
  }

  function validate(): boolean {
    const next: Partial<Record<keyof FormData, string>> = {}
    if (!form.name.trim()) next.name = 'Название обязательно'
    if (!form.category_id.trim()) next.category_id = 'Укажите ID категории'
    else if (Number(form.category_id) <= 0) next.category_id = 'ID категории должен быть положительным'
    if (!form.price.trim()) next.price = 'Укажите цену'
    else if (Number.isNaN(Number(form.price)) || Number(form.price) <= 0) next.price = 'Цена должна быть больше 0'
    if (form.stock_quantity.trim() === '') next.stock_quantity = 'Укажите остаток'
    else if (!Number.isInteger(Number(form.stock_quantity)) || Number(form.stock_quantity) < 0)
      next.stock_quantity = 'Остаток не может быть отрицательным'
    setErrors(next)
    return Object.keys(next).length === 0
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!validate()) return

    const payload = {
      name: form.name.trim(),
      category_id: Number(form.category_id),
      price: Number(form.price),
      stock_quantity: Number(form.stock_quantity),
      description: form.description.trim() || null,
      image_url: form.image_url.trim() || null,
    }

    try {
      setLoading(true)
      if (isEdit) {
        await productsApi.update(productId, payload)
        showNotification('Товар обновлён', 'success')
      } else {
        await productsApi.create(payload)
        showNotification('Товар создан', 'success')
      }
      navigate('/products')
    } catch (err) {
      const field = getApiErrorField(err)
      const message = handleApiError(err)
      if (field && field in EMPTY) {
        setErrors({ [field as keyof FormData]: message })
      } else {
        setErrors({ general: message })
      }
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <PageHeader
        title={isEdit ? `Редактирование товара #${id}` : 'Новый товар'}
        subtitle={isEdit ? 'Измените данные и сохраните.' : 'Заполните форму для создания товара.'}
      />

      {loadingInitial ? (
        <Loader label="Загрузка товара..." />
      ) : (
        <form className={styles.form} onSubmit={handleSubmit} noValidate>
          {errors.general && <div className={styles.error} role="alert">{errors.general}</div>}

          <div className={styles.grid}>
            <Input
              label="Название"
              value={form.name}
              onChange={(v) => setField('name', v)}
              error={errors.name}
              required
              placeholder="Apple iPhone 15 128GB"
            />
            <Input
              label="ID категории"
              type="number"
              min={1}
              value={form.category_id}
              onChange={(v) => setField('category_id', v)}
              error={errors.category_id}
              required
              placeholder="2"
            />
            <Input
              label="Цена, ₽"
              type="number"
              min={0.01}
              step="0.01"
              value={form.price}
              onChange={(v) => setField('price', v)}
              error={errors.price}
              required
              placeholder="79990"
            />
            <Input
              label="Количество на складе"
              type="number"
              min={0}
              step={1}
              value={form.stock_quantity}
              onChange={(v) => setField('stock_quantity', v)}
              error={errors.stock_quantity}
              placeholder="10"
            />
          </div>

          <Input
            label="Описание"
            value={form.description}
            onChange={(v) => setField('description', v)}
            error={errors.description}
            placeholder="Краткое описание товара"
          />
          <Input
            label="Ссылка на изображение"
            value={form.image_url}
            onChange={(v) => setField('image_url', v)}
            error={errors.image_url}
            placeholder="https://example.com/image.jpg"
          />

          <div className={styles.actions}>
            <Button type="submit" isLoading={loading}>
              {isEdit ? 'Сохранить изменения' : 'Создать товар'}
            </Button>
            <Button variant="secondary" onClick={() => navigate('/products')} disabled={loading}>
              Отмена
            </Button>
          </div>
        </form>
      )}
    </>
  )
}
