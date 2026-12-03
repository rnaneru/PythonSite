import { useParams } from 'react-router-dom'
import {
  EntityFormPlaceholder,
  type PlaceholderField,
} from '../../components/common/EntityFormPlaceholder'

const FIELDS: PlaceholderField[] = [
  { name: 'name', label: 'Имя', placeholder: 'Иван Петров', required: true },
  { name: 'email', label: 'Email', type: 'email', placeholder: 'ivan@example.com', required: true },
  { name: 'phone', label: 'Телефон', type: 'tel', placeholder: '+7 900 000-00-00' },
  { name: 'password', label: 'Пароль', type: 'password', hint: 'На backend хранится только hash', required: true },
  { name: 'role_id', label: 'ID роли', type: 'number', placeholder: '1', required: true },
]

export function UserForm() {
  const { id } = useParams<{ id: string }>()
  const isEdit = Boolean(id)

  return (
    <EntityFormPlaceholder
      title={isEdit ? `Пользователь #${id}` : 'Новый пользователь'}
      subtitle={
        isEdit
          ? 'Форма редактирования пользователя.'
          : 'Форма создания пользователя.'
      }
      fields={FIELDS}
      submitLabel={isEdit ? 'Сохранить изменения' : 'Создать пользователя'}
      backTo="/users"
    />
  )
}
