import { EntityListPlaceholder } from '../../components/common/EntityListPlaceholder'
import type { Column } from '../../components/ui/Table'
import type { Product } from '../../types/models'
import { formatMoney } from '../../utils/formatters'

const columns: Column<Product>[] = [
  { key: 'id', title: 'ID', width: '70px' },
  { key: 'name', title: 'Товар' },
  { key: 'category_id', title: 'Категория', width: '110px' },
  {
    key: 'price',
    title: 'Цена',
    width: '140px',
    render: (product) => formatMoney(product.price),
  },
  { key: 'stock_quantity', title: 'На складе', width: '110px' },
]

export function ProductsList() {
  return (
    <EntityListPlaceholder<Product>
      title="Товары"
      subtitle="Каталог с фильтрами по категории, цене, наличию и поиском."
      columns={columns}
      rows={[]}
      rowKey={(product) => product.id}
      createTo="/products/new"
      createLabel="Добавить товар"
      note="Список будет использовать /products/ с page, per_page, sort_by, sort_order, search."
    />
  )
}
