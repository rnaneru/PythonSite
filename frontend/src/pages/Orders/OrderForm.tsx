import { useParams } from 'react-router-dom'
import {
  EntityFormPlaceholder,
  type PlaceholderField,
} from '../../components/common/EntityFormPlaceholder'

const FIELDS: PlaceholderField[] = [
  { name: 'user_id', label: 'ID пользователя', type: 'number', placeholder: '1', required: true },
  { name: 'status', label: 'Статус', placeholder: 'Новый' },
  { name: 'shipping_address', label: 'Адрес доставки', placeholder: 'г. Москва, ул. Ленина, 1', required: true },
]

export function OrderForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)

  return (
    <EntityFormPlaceholder
      title={isEdit ? `Заказ #${id}` : 'Новый заказ'}
      subtitle="Позиции заказа будут добавлены вместе с API заказов."
      fields={FIELDS}
      submitLabel={isEdit ? 'Сохранить изменения' : 'Создать заказ'}
      backTo="/orders"
    />
  )
}
