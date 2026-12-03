import { useParams } from 'react-router-dom'
import {
  EntityFormPlaceholder,
  type PlaceholderField,
} from '../../components/common/EntityFormPlaceholder'

const FIELDS: PlaceholderField[] = [
  { name: 'product_id', label: 'ID товара', type: 'number', placeholder: '1', required: true },
  { name: 'user_id', label: 'ID пользователя', type: 'number', placeholder: '1', required: true },
  { name: 'rating', label: 'Оценка (1–5)', type: 'number', placeholder: '5', required: true },
  { name: 'comment', label: 'Комментарий', placeholder: 'Отличный товар!' },
]

export function ReviewForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)

  return (
    <EntityFormPlaceholder
      title={isEdit ? `Отзыв #${id}` : 'Новый отзыв'}
      subtitle="Рейтинг проверяется на backend (1–5)."
      fields={FIELDS}
      submitLabel={isEdit ? 'Сохранить изменения' : 'Создать отзыв'}
      backTo="/reviews"
    />
  )
}
