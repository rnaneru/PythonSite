import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import type { TopProduct } from '../../types/stats'
import { formatMoney } from '../../utils/formatters'

interface TopProductsProps {
  data: TopProduct[]
}

export function TopProducts({ data }: TopProductsProps) {
  const columns: Column<TopProduct>[] = [
    { key: 'rank', title: '#', width: '60px' },
    { key: 'product_name', title: 'Товар' },
    { key: 'category_name', title: 'Категория' },
    { key: 'units_sold', title: 'Продано', width: '100px' },
    { key: 'revenue', title: 'Выручка', width: '150px', render: (p) => formatMoney(p.revenue) },
  ]

  return (
    <Table<TopProduct>
      columns={columns}
      data={data}
      rowKey={(p) => p.product_id}
      emptyMessage="Продаж пока нет."
    />
  )
}
