import { EntityListPlaceholder } from '../../components/common/EntityListPlaceholder'
import type { Column } from '../../components/ui/Table'
import type { Order } from '../../types/models'
import { formatDateTime } from '../../utils/formatters'

const columns: Column<Order>[] = [
  { key: 'id', title: 'ID', width: '70px' },
  { key: 'user_id', title: 'Пользователь', width: '120px' },
  { key: 'status', title: 'Статус', width: '150px' },
  { key: 'shipping_address', title: 'Адрес доставки' },
  {
    key: 'created_at',
    title: 'Создан',
    width: '150px',
    render: (order) => formatDateTime(order.created_at),
  },
]

export function OrdersList() {
  return (
    <EntityListPlaceholder<Order>
      title="Заказы"
      subtitle="Заказы клиентов, статусы и адреса доставки."
      columns={columns}
      rows={[]}
      rowKey={(order) => order.id}
      createTo="/orders/new"
      createLabel="Создать заказ"
      note="Отдельный API заказов и состав позиций появятся после ПЗ 8."
    />
  )
}
