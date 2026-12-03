import { useParams } from 'react-router-dom'
import {
  EntityFormPlaceholder,
  type PlaceholderField,
} from '../../components/common/EntityFormPlaceholder'

const FIELDS: PlaceholderField[] = [
  { name: 'name', label: 'Название', placeholder: 'Электроника', required: true },
  { name: 'description', label: 'Описание', placeholder: 'Смартфоны, ноутбуки и аксессуары' },
  { name: 'parent_id', label: 'ID родительской категории', type: 'number', hint: 'Оставьте пустым для корневой категории' },
]

export function CategoryForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)

  return (
    <EntityFormPlaceholder
      title={isEdit ? `Категория #${id}` : 'Новая категория'}
      subtitle="Иерархия категорий проверяется на backend."
      fields={FIELDS}
      submitLabel={isEdit ? 'Сохранить изменения' : 'Создать категорию'}
      backTo="/categories"
    />
  )
}
