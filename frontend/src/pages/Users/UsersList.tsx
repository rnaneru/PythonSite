import { EntityListPlaceholder } from '../../components/common/EntityListPlaceholder'
import type { Column } from '../../components/ui/Table'
import type { User } from '../../types/models'

const columns: Column<User>[] = [
  { key: 'id', title: 'ID', width: '70px' },
  { key: 'name', title: 'Имя' },
  { key: 'email', title: 'Email' },
  { key: 'phone', title: 'Телефон' },
  { key: 'role_id', title: 'Роль', width: '90px' },
]

export function UsersList() {
  return (
    <EntityListPlaceholder<User>
      title="Пользователи"
      subtitle="Клиенты магазина и их роли. Таблица будет загружаться из API."
      columns={columns}
      rows={[]}
      rowKey={(user) => user.id}
      createTo="/users/new"
      createLabel="Добавить пользователя"
      note="CRUD пользователей появится на ПЗ 8: список, пагинация, поиск и формы."
    />
  )
}
