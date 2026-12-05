import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ordersApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { useNotification } from '../../components/Notification/NotificationContext'
import { handleApiError } from '../../utils/apiErrorHandler'
import styles from '../../components/common/FormPage.module.css'

interface ItemRow {
  product_id: string
  quantity: string
}

export function OrderForm() {
  const navigate = useNavigate()
  const showNotification = useNotification()

  const [userId, setUserId] = useState('1')
  const [shippingAddress, setShippingAddress] = useState('')
  const [items, setItems] = useState<ItemRow[]>([{ product_id: '', quantity: '1' }])
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(false)

  function setItem(index: number, field: keyof ItemRow, value: string) {
    setItems((prev) => prev.map((it, i) => (i === index ? { ...it, [field]: value } : it)))
  }
  function addItem() { setItems((prev) => [...prev, { product_id: '', quantity: '1' }]) }
  function removeItem(index: number) { setItems((prev) => prev.filter((_, i) => i !== index)) }

  function validate(): boolean {
    const next: Record<string, string> = {}
    if (!userId.trim() || Number(userId) <= 0) next.user_id = 'Укажите корректный ID пользователя'
    if (shippingAddress.trim().length < 5) next.shipping_address = 'Адрес доставки слишком короткий'
    if (items.length === 0) next.items = 'Добавьте хотя бы одну позицию'
    items.forEach((it, i) => {
      if (!it.product_id.trim() || Number(it.product_id) <= 0) next[`product_${i}`] = 'Некорректный ID товара'
      if (!it.quantity.trim() || Number(it.quantity) <= 0) next[`qty_${i}`] = 'Количество должно быть > 0'
    })
    setErrors(next)
    return Object.keys(next).length === 0
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!validate()) return
    try {
      setLoading(true)
      const order = await ordersApi.checkout({
        user_id: Number(userId),
        shipping_address: shippingAddress.trim(),
        items: items.map((it) => ({ product_id: Number(it.product_id), quantity: Number(it.quantity) })),
      })
      showNotification(`Заказ #${order.id} оформлен. Сумма: ${order.total_amount}`, 'success')
      navigate('/orders')
    } catch (err) {
      const message = handleApiError(err)
      setErrors({ general: message })
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <PageHeader
        title="Оформление заказа"
        subtitle="Бизнес-операция (ПЗ 10): проверка остатков, блокировка товаров, создание заказа и списание склада в одной транзакции."
      />
      <form className={styles.form} onSubmit={handleSubmit} noValidate>
        {errors.general && <div className={styles.error} role="alert">{errors.general}</div>}

        <div className={styles.grid}>
          <Input label="ID пользователя" type="number" min={1} value={userId} onChange={setUserId} error={errors.user_id} required />
          <Input label="Адрес доставки" value={shippingAddress} onChange={setShippingAddress} error={errors.shipping_address} required placeholder="г. Москва, ул. Примерная, 1" />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '1rem' }}>
            <strong>Позиции заказа</strong>
            <Button variant="secondary" size="sm" onClick={addItem}>+ Добавить позицию</Button>
          </div>
          {errors.items && <div className={styles.error} role="alert">{errors.items}</div>}
          {items.map((item, index) => (
            <div key={index} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr auto', gap: '0.75rem', alignItems: 'end' }}>
              <Input label={`ID товара #${index + 1}`} type="number" min={1} value={item.product_id} onChange={(v) => setItem(index, 'product_id', v)} error={errors[`product_${index}`]} required placeholder="1" />
              <Input label="Количество" type="number" min={1} value={item.quantity} onChange={(v) => setItem(index, 'quantity', v)} error={errors[`qty_${index}`]} required placeholder="1" />
              <div style={{ paddingBottom: errors[`qty_${index}`] ? '1.4rem' : '0.1rem' }}>
                <Button variant="ghost" size="sm" onClick={() => removeItem(index)} disabled={items.length === 1}>Удалить</Button>
              </div>
            </div>
          ))}
        </div>

        <div className={styles.actions}>
          <Button type="submit" isLoading={loading}>Оформить заказ</Button>
          <Button variant="secondary" onClick={() => navigate('/orders')} disabled={loading}>Отмена</Button>
        </div>
      </form>
    </>
  )
}
