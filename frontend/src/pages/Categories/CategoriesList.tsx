import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { categoriesApi } from '../../api'
import type { CategoryQuery } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Pagination } from '../../components/ui/Pagination'
import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { Category, PaginatedResponse } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import styles from '../../components/common/ListPage.module.css'

type SortOrder = 'asc' | 'desc'
const PER_PAGE = 10

export function CategoriesList() {
  const showNotification = useNotification()
  const [data, setData] = useState<PaginatedResponse<Category> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const [page, setPage] = useState(1)
  const [sortBy, setSortBy] = useState('id')
  const [sortOrder, setSortOrder] = useState<SortOrder>('asc')

  const [search, setSearch] = useState('')
  const [appliedSearch, setAppliedSearch] = useState('')
  const [rootOnly, setRootOnly] = useState('')
  const [hasProducts, setHasProducts] = useState('')

  const [deletingId, setDeletingId] = useState<number | null>(null)

  const load = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const params: CategoryQuery = {
        page,
        per_page: PER_PAGE,
        sort_by: sortBy,
        sort_order: sortOrder,
        search: appliedSearch || undefined,
        root_only: rootOnly === '' ? undefined : rootOnly === 'true',
        has_products: hasProducts === '' ? undefined : hasProducts === 'true',
      }
      const result = await categoriesApi.list(params)
      setData(result)
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }, [page, sortBy, sortOrder, appliedSearch, rootOnly, hasProducts])

  useEffect(() => {
    void load()
  }, [load])

  function handleSort(field: string) {
    if (sortBy === field) setSortOrder((p) => (p === 'asc' ? 'desc' : 'asc'))
    else {
      setSortBy(field)
      setSortOrder('asc')
    }
    setPage(1)
  }

  function applyFilters() {
    setPage(1)
    setAppliedSearch(search.trim())
  }

  function resetFilters() {
    setSearch('')
    setAppliedSearch('')
    setRootOnly('')
    setHasProducts('')
    setSortBy('id')
    setSortOrder('asc')
    setPage(1)
  }

  async function handleDelete(id: number) {
    if (!confirm('Удалить категорию? Это действие нельзя отменить.')) return
    try {
      setDeletingId(id)
      await categoriesApi.remove(id)
      showNotification('Категория удалена', 'success')
      if (data && data.items.length === 1 && page > 1) setPage((p) => p - 1)
      else await load()
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setDeletingId(null)
    }
  }

  const columns: Column<Category>[] = [
    { key: 'id', title: <SortHeader label="ID" field="id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '70px' },
    { key: 'name', title: <SortHeader label="Название" field="name" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} /> },
    {
      key: 'parent_id',
      title: <SortHeader label="Родитель" field="parent_id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
      width: '110px',
      render: (c) => c.parent_id ?? '—',
    },
    { key: 'description', title: 'Описание', render: (c) => c.description || '—' },
    {
      key: 'actions',
      title: 'Действия',
      width: '220px',
      render: (c) => (
        <div className={styles.actions}>
          <Link to={`/categories/${c.id}/edit`}><Button variant="secondary" size="sm">Редактировать</Button></Link>
          <Button variant="danger" size="sm" onClick={() => void handleDelete(c.id)} disabled={deletingId === c.id} isLoading={deletingId === c.id}>
            Удалить
          </Button>
        </div>
      ),
    },
  ]

  return (
    <>
      <PageHeader
        title="Категории"
        subtitle="Категории товаров с поиском, фильтрами, сортировкой и пагинацией."
        actions={<Link to="/categories/new"><Button>Добавить категорию</Button></Link>}
      />

      <div className={styles.filters}>
        <div className={styles.searchRow}>
          <Input
            label="Поиск"
            value={search}
            onChange={setSearch}
            placeholder="Название или описание"
            onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); applyFilters() } }}
          />
        </div>
        <div className={styles.filterRow}>
          <label className={styles.field}>
            <span className={styles.label}>Только корневые</span>
            <select className={styles.select} value={rootOnly} onChange={(e) => setRootOnly(e.target.value)}>
              <option value="">Все</option>
              <option value="true">Только корневые</option>
              <option value="false">Не корневые</option>
            </select>
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Есть товары</span>
            <select className={styles.select} value={hasProducts} onChange={(e) => setHasProducts(e.target.value)}>
              <option value="">Все</option>
              <option value="true">С товарами</option>
              <option value="false">Без товаров</option>
            </select>
          </label>
          <div className={styles.filterActions}>
            <Button variant="secondary" onClick={applyFilters}>Применить</Button>
            <Button variant="ghost" onClick={resetFilters}>Сбросить</Button>
          </div>
        </div>
      </div>

      {error && (
        <div className={styles.error} role="alert">
          <span>{error}</span>
          <Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button>
        </div>
      )}

      <Table<Category> columns={columns} data={data?.items ?? []} rowKey={(c) => c.id} isLoading={loading} emptyMessage="Категории не найдены" />

      {data && !loading && <Pagination page={data.page} totalPages={data.total_pages} total={data.total} onPageChange={setPage} />}
    </>
  )
}

function SortHeader({ label, field, sortBy, sortOrder, onSort }: { label: string; field: string; sortBy: string; sortOrder: SortOrder; onSort: (f: string) => void }) {
  const active = sortBy === field
  const arrow = active ? (sortOrder === 'asc' ? ' ↑' : ' ↓') : ''
  return (
    <button type="button" className={styles.sortButton} onClick={() => onSort(field)} title="Сортировать">
      {label}
      <span className={active ? styles.sortActive : styles.sortIdle}>{arrow || ' ↕'}</span>
    </button>
  )
}
