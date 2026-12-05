import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { productsApi } from '../../api'
import type { ProductQuery } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { ActiveFilters } from '../../components/common/ActiveFilters'
import type { ActiveFilter } from '../../components/common/ActiveFilters'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Pagination } from '../../components/ui/Pagination'
import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import { useNotification } from '../../components/Notification/NotificationContext'
import { useDebounce } from '../../hooks/useDebounce'
import type { PaginatedResponse, Product } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatMoney } from '../../utils/formatters'
import styles from '../../components/common/ListPage.module.css'

type SortOrder = 'asc' | 'desc'
const PER_PAGE = 10

function readString(sp: URLSearchParams, key: string): string {
  return sp.get(key) ?? ''
}

export function ProductsList() {
  const showNotification = useNotification()
  const [searchParams, setSearchParams] = useSearchParams()

  const page = Math.max(1, Number(searchParams.get('page') || '1') || 1)
  const sortBy = searchParams.get('sort_by') || 'id'
  const sortOrder = (searchParams.get('sort_order') === 'desc' ? 'desc' : 'asc') as SortOrder
  const search = readString(searchParams, 'search')
  const categoryId = readString(searchParams, 'category_id')
  const inStock = readString(searchParams, 'in_stock')
  const minPrice = readString(searchParams, 'min_price')
  const maxPrice = readString(searchParams, 'max_price')
  const createdAfter = readString(searchParams, 'created_after')
  const createdBefore = readString(searchParams, 'created_before')

  // Local input state for debounce (search)
  const [searchInput, setSearchInput] = useState(search)
  const debouncedSearch = useDebounce(searchInput, 500)

  // Local inputs for numeric/date filters (applied by button/Enter)
  const [categoryInput, setCategoryInput] = useState(categoryId)
  const [inStockInput, setInStockInput] = useState(inStock)
  const [minPriceInput, setMinPriceInput] = useState(minPrice)
  const [maxPriceInput, setMaxPriceInput] = useState(maxPrice)
  const [createdAfterInput, setCreatedAfterInput] = useState(createdAfter)
  const [createdBeforeInput, setCreatedBeforeInput] = useState(createdBefore)

  const [data, setData] = useState<PaginatedResponse<Product> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [deletingId, setDeletingId] = useState<number | null>(null)

  // Sync local inputs when URL changes externally (back/forward/reset)
  useEffect(() => { setSearchInput(search) }, [search])
  useEffect(() => { setCategoryInput(categoryId) }, [categoryId])
  useEffect(() => { setInStockInput(inStock) }, [inStock])
  useEffect(() => { setMinPriceInput(minPrice) }, [minPrice])
  useEffect(() => { setMaxPriceInput(maxPrice) }, [maxPrice])
  useEffect(() => { setCreatedAfterInput(createdAfter) }, [createdAfter])
  useEffect(() => { setCreatedBeforeInput(createdBefore) }, [createdBefore])

  const updateParams = useCallback((patch: Record<string, string | undefined>, resetPage = true) => {
    const next = new URLSearchParams(searchParams)
    for (const [key, value] of Object.entries(patch)) {
      if (value === undefined || value === '') next.delete(key)
      else next.set(key, value)
    }
    if (resetPage && !('page' in patch)) next.set('page', '1')
    setSearchParams(next)
  }, [searchParams, setSearchParams])

  // Debounced search -> URL
  useEffect(() => {
    if (debouncedSearch !== search) {
      updateParams({ search: debouncedSearch || undefined })
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [debouncedSearch])

  const loadProducts = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const params: ProductQuery = {
        page,
        per_page: PER_PAGE,
        sort_by: sortBy,
        sort_order: sortOrder,
        search: search || undefined,
        category_id: categoryId ? Number(categoryId) : undefined,
        in_stock: inStock === '' ? undefined : inStock === 'true',
        min_price: minPrice ? Number(minPrice) : undefined,
        max_price: maxPrice ? Number(maxPrice) : undefined,
        created_after: createdAfter ? `${createdAfter}T00:00:00` : undefined,
        created_before: createdBefore ? `${createdBefore}T23:59:59` : undefined,
      }
      const result = await productsApi.list(params)
      setData(result)
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }, [page, sortBy, sortOrder, search, categoryId, inStock, minPrice, maxPrice, createdAfter, createdBefore])

  useEffect(() => { void loadProducts() }, [loadProducts])

  function handleSort(field: string) {
    const nextOrder: SortOrder = sortBy === field && sortOrder === 'asc' ? 'desc' : 'asc'
    updateParams({ sort_by: field, sort_order: nextOrder, page: '1' }, false)
  }

  function applyFilters() {
    updateParams({
      category_id: categoryInput || undefined,
      in_stock: inStockInput || undefined,
      min_price: minPriceInput || undefined,
      max_price: maxPriceInput || undefined,
      created_after: createdAfterInput || undefined,
      created_before: createdBeforeInput || undefined,
    })
  }

  function resetFilters() {
    setSearchInput('')
    setCategoryInput('')
    setInStockInput('')
    setMinPriceInput('')
    setMaxPriceInput('')
    setCreatedAfterInput('')
    setCreatedBeforeInput('')
    setSearchParams(new URLSearchParams({ page: '1', sort_by: 'id', sort_order: 'asc' }))
  }

  async function handleDelete(id: number) {
    if (!confirm('Удалить товар? Это действие нельзя отменить.')) return
    try {
      setDeletingId(id)
      await productsApi.remove(id)
      showNotification('Товар удалён', 'success')
      if (data && data.items.length === 1 && page > 1) updateParams({ page: String(page - 1) }, false)
      else await loadProducts()
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setDeletingId(null)
    }
  }

  const activeFilters = useMemo<ActiveFilter[]>(() => {
    const items: ActiveFilter[] = []
    if (search) items.push({ key: 'search', label: 'Поиск', value: search })
    if (categoryId) items.push({ key: 'category_id', label: 'Категория ID', value: categoryId })
    if (inStock) items.push({ key: 'in_stock', label: 'Наличие', value: inStock === 'true' ? 'В наличии' : 'Нет в наличии' })
    if (minPrice) items.push({ key: 'min_price', label: 'Цена от', value: minPrice })
    if (maxPrice) items.push({ key: 'max_price', label: 'Цена до', value: maxPrice })
    if (createdAfter) items.push({ key: 'created_after', label: 'Создан после', value: createdAfter })
    if (createdBefore) items.push({ key: 'created_before', label: 'Создан до', value: createdBefore })
    return items
  }, [search, categoryId, inStock, minPrice, maxPrice, createdAfter, createdBefore])

  function removeFilter(key: string) {
    if (key === 'search') setSearchInput('')
    if (key === 'category_id') setCategoryInput('')
    if (key === 'in_stock') setInStockInput('')
    if (key === 'min_price') setMinPriceInput('')
    if (key === 'max_price') setMaxPriceInput('')
    if (key === 'created_after') setCreatedAfterInput('')
    if (key === 'created_before') setCreatedBeforeInput('')
    updateParams({ [key]: undefined })
  }

  const columns: Column<Product>[] = [
    { key: 'id', title: <SortHeader label="ID" field="id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '70px' },
    { key: 'name', title: <SortHeader label="Название" field="name" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} /> },
    { key: 'category_id', title: 'Категория', width: '100px' },
    { key: 'price', title: <SortHeader label="Цена" field="price" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '130px', render: (p) => formatMoney(p.price) },
    { key: 'stock_quantity', title: <SortHeader label="Остаток" field="stock_quantity" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '100px' },
    {
      key: 'actions', title: 'Действия', width: '220px',
      render: (p) => (
        <div className={styles.actions}>
          <Link to={`/products/${p.id}/edit`}><Button variant="secondary" size="sm">Редактировать</Button></Link>
          <Button variant="danger" size="sm" onClick={() => void handleDelete(p.id)} disabled={deletingId === p.id} isLoading={deletingId === p.id}>Удалить</Button>
        </div>
      ),
    },
  ]

  return (
    <>
      <PageHeader
        title="Товары"
        subtitle="Каталог товаров: поиск с debounce, фильтры, сортировка, пагинация и синхронизация с URL."
        actions={<Link to="/products/new"><Button>Добавить товар</Button></Link>}
      />

      <div className={styles.filters}>
        <div className={styles.searchRow}>
          <Input label="Поиск (debounce 500мс)" value={searchInput} onChange={setSearchInput} placeholder="Название или описание" />
        </div>
        <div className={styles.filterRow}>
          <label className={styles.field}>
            <span className={styles.label}>ID категории</span>
            <input className={styles.select} type="number" min={1} value={categoryInput} onChange={(e) => setCategoryInput(e.target.value)} placeholder="Напр. 2" />
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Наличие</span>
            <select className={styles.select} value={inStockInput} onChange={(e) => setInStockInput(e.target.value)}>
              <option value="">Все</option>
              <option value="true">В наличии</option>
              <option value="false">Нет в наличии</option>
            </select>
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Цена от</span>
            <input className={styles.select} type="number" min={0} step="0.01" value={minPriceInput} onChange={(e) => setMinPriceInput(e.target.value)} placeholder="0" />
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Цена до</span>
            <input className={styles.select} type="number" min={0} step="0.01" value={maxPriceInput} onChange={(e) => setMaxPriceInput(e.target.value)} placeholder="100000" />
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Создан после</span>
            <input className={styles.select} type="date" value={createdAfterInput} onChange={(e) => setCreatedAfterInput(e.target.value)} />
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Создан до</span>
            <input className={styles.select} type="date" value={createdBeforeInput} onChange={(e) => setCreatedBeforeInput(e.target.value)} />
          </label>
          <div className={styles.filterActions}>
            <Button variant="secondary" onClick={applyFilters}>Применить</Button>
            <Button variant="ghost" onClick={resetFilters}>Сбросить</Button>
          </div>
        </div>
      </div>

      <ActiveFilters filters={activeFilters} onRemove={removeFilter} onClearAll={resetFilters} />

      {error && (
        <div className={styles.error} role="alert">
          <span>{error}</span>
          <Button variant="secondary" size="sm" onClick={() => void loadProducts()}>Повторить</Button>
        </div>
      )}

      <Table<Product> columns={columns} data={data?.items ?? []} rowKey={(p) => p.id} isLoading={loading} emptyMessage="Товары не найдены. Попробуйте изменить фильтры." />
      {data && !loading && <Pagination page={data.page} totalPages={data.total_pages} total={data.total} onPageChange={(p) => updateParams({ page: String(p) }, false)} />}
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
