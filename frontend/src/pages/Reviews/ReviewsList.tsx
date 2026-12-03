import { EntityListPlaceholder } from '../../components/common/EntityListPlaceholder'
import type { Column } from '../../components/ui/Table'
import type { Review } from '../../types/models'
import { formatDateTime } from '../../utils/formatters'

const columns: Column<Review>[] = [
  { key: 'id', title: 'ID', width: '70px' },
  { key: 'product_id', title: 'Товар', width: '100px' },
  { key: 'user_id', title: 'Пользователь', width: '120px' },
  { key: 'rating', title: 'Оценка', width: '100px' },
  { key: 'comment', title: 'Комментарий' },
  {
    key: 'created_at',
    title: 'Создан',
    width: '150px',
    render: (review) => formatDateTime(review.created_at),
  },
]

export function ReviewsList() {
  return (
    <EntityListPlaceholder<Review>
      title="Отзывы"
      subtitle="Оценки от 1 до 5 и комментарии покупателей."
      columns={columns}
      rows={[]}
      rowKey={(review) => review.id}
      createTo="/reviews/new"
      createLabel="Добавить отзыв"
      note="Фильтры по рейтингу и поиск по комментариям/товару появятся на ПЗ 8."
    />
  )
}
