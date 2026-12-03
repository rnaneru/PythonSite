import { EntityListPlaceholder } from '../../components/common/EntityListPlaceholder'
import type { Column } from '../../components/ui/Table'
import type { Category } from '../../types/models'

const columns: Column<Category>[] = [
  { key: 'id', title: 'ID', width: '70px' },
  { key: 'name', title: 'Название' },
  { key: 'parent_id', title: 'Родитель', width: '110px' },
  { key: 'description', title: 'Описание' },
]

export function CategoriesList() {
  return (
    <EntityListPlaceholder<Category>
      title="Категории"
      subtitle="Дерево категорий с родительскими связями и фильтрами."
      columns={columns}
      rows={[]}
      rowKey={(category) => category.id}
      createTo="/categories/new"
      createLabel="Добавить категорию"
      note="На ПЗ 8 здесь появятся загрузка с /categories/, поиск и пагинация."
    />
  )
}
