import { useParams } from 'react-router-dom'
import {
  EntityFormPlaceholder,
  type PlaceholderField,
} from '../../components/common/EntityFormPlaceholder'

const FIELDS: PlaceholderField[] = [
  { name: 'name', label: 'Название', placeholder: 'Apple iPhone 15 128GB', required: true },
  { name: 'category_id', label: 'ID категории', type: 'number', placeholder: '2', required: true },
  { name: 'price', label: 'Цена, ₽', type: 'number', placeholder: '79990', required: true },
  { name: 'stock_quantity', label: 'Количество на складе', type: 'number', placeholder: '10' },
  { name: 'description', label: 'Описание', placeholder: 'Смартфон с OLED-экраном' },
  { name: 'image_url', label: 'Ссылка на изображение', placeholder: '/img/iphone.jpg' },
]

export function ProductForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)

  return (
    <EntityFormPlaceholder
      title={isEdit ? `Товар #${id}` : 'Новый товар'}
      subtitle="Цена и категория проверяются на backend."
      fields={FIELDS}
      submitLabel={isEdit ? 'Сохранить изменения' : 'Создать товар'}
      backTo="/products"
    />
  )
}
