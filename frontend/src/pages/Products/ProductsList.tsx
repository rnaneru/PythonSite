import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { productsApi } from '../../api'
import type { ProductQuery } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Pagination } from '../../components/ui/Pagination'
import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { PaginatedResponse, Product } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatMoney } from '../../utils/formatters'
import styles from '../../components/common/ListPage.module.css'

type SortOrder = 'asc' | 'desc'

const PER_PAGE = 10

export function ProductsList() {
  const showNotification = useNotification()

  const [data, setData] = useState<PaginatedResponse<Product> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const [page, setPage] = useState(1)
  const [sortBy, setSortBy] = useState('id')
  const [sortOrder, setSortOrder] = useState<SortOrder>('asc')

  const [search, setSearch] = useState('')
  const [appliedSearch, setAppliedSearch] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [inStock, setInStock] = useState('')

  const [deletingId, setDeletingId] = useState<number | null>(null)

  const loadProducts = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const params: ProductQuery = {
        page,
        per_page: PER_PAGE,
        sort_by: sortBy,
        sort_order: sortOrder,
        search: appliedSearch || undefined,
        category_id: categoryId ? Number(categoryId) : undefined,
        in_stock: inStock === '' ? undefined : inStock === 'true',
      }
      const result = await productsApi.list(params)
      setData(result)
    } catch (err) {
      const message = handleApiError(err)
      setError(message)
    } finally {
      setLoading(false)
    }
  }, [page, sortBy, sortOrder, appliedSearch, categoryId, inStock])

  useEffect(() => {
    void loadProducts()
  }, [loadProducts])

  function handleSort(field: string) {
    if (sortBy === field) {
      setSortOrder((prev) => (prev === 'asc' ? 'desc' : 'asc'))
    } else {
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
    setCategoryId('')
    setInStock('')
    setSortBy('id')
    setSortOrder('asc')
    setPage(1)
  }

  async function handleDelete(id: number) {
    if (!confirm('Удалить товар? Это действие нельзя отменить.')) return
    try {
      setDeletingId(id)
      await productsApi.remove(id)
      showNotification('Товар удалён', 'success')
      // If last item on page was removed, go back a page.
      if (data && data.items.length === 1 && page > 1) {
        setPage((p) => p - 1)
      } else {
        await loadProducts()
      }
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setDeletingId(null)
    }
  }

  const columns: Column<Product>[] = [
    {
      key: 'id',
      title: <SortHeader label="ID" field="id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
      width: '70px',
    },
    {
      key: 'name',
      title: <SortHeader label="Название" field="name" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
    },
    { key: 'category_id', title: 'Категория', width: '100px' },
    {
      key: 'price',
      title: <SortHeader label="Цена" field="price" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
      width: '130px',
      render: (p) => formatMoney(p.price),
    },
    {
      key: 'stock_quantity',
      title: <SortHeader label="Остаток" field="stock_quantity" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
      width: '100px',
    },
    {
      key: 'actions',
      title: 'Действия',
      width: '220px',
      render: (p) => (
        <div className={styles.actions}>
          <Link to={`/products/${p.id}/edit`}>
            <Button variant="secondary" size="sm">Редактировать</Button>
          </Link>
          <Button
            variant="danger"
            size="sm"
            onClick={() => void handleDelete(p.id)}
            disabled={deletingId === p.id}
            isLoading={deletingId === p.id}
          >
            Удалить
          </Button>
        </div>
      ),
    },
  ]

  return (
    <>
      <PageHeader
        title="Товары"
        subtitle="Каталог товаров с пагинацией, сортировкой, поиском и фильтрами."
        actions={
          <Link to="/products/new">
            <Button>Добавить товар</Button>
          </Link>
        }
      />

      <div className={styles.filters}>
        <div className={styles.searchRow}>
          <Input
            label="Поиск"
            value={search}
            onChange={setSearch}
            placeholder="Название или описание"
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault()
                applyFilters()
              }
            }}
          />
        </div>
        <div className={styles.filterRow}>
          <label className={styles.field}>
            <span className={styles.label}>ID категории</span>
            <input
              className={styles.select}
              type="number"
              min={1}
              value={categoryId}
              onChange={(e) => setCategoryId(e.target.value)}
              placeholder="Напр. 2"
            />
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Наличие</span>
            <select className={styles.select} value={inStock} onChange={(e) => setInStock(e.target.value)}>
              <option value="">Все</option>
              <option value="true">В наличии</option>
              <option value="false">Нет в наличии</option>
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
          <Button variant="secondary" size="sm" onClick={() => void loadProducts()}>
            Повторить
          </Button>
        </div>
      )}

      <Table<Product>
        columns={columns}
        data={data?.items ?? []}
        rowKey={(p) => p.id}
        isLoading={loading}
        emptyMessage="Товары не найдены"
      />

      {data && !loading && (
        <Pagination
          page={data.page}
          totalPages={data.total_pages}
          total={data.total}
          onPageChange={setPage}
        />
      )}
    </>
  )
}

function SortHeader({
  label,
  field,
  sortBy,
  sortOrder,
  onSort,
}: {
  label: string
  field: string
  sortBy: string
  sortOrder: SortOrder
  onSort: (field: string) => void
}) {
  const active = sortBy === field
  const arrow = active ? (sortOrder === 'asc' ? ' ↑' : ' ↓') : ''
  return (
    <button type="button" className={styles.sortButton} onClick={() => onSort(field)} title="Сортировать">
      {label}
      <span className={active ? styles.sortActive : styles.sortIdle}>{arrow || ' ↕'}</span>
    </button>
  )
}
