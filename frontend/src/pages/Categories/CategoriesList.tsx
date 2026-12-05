import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { categoriesApi } from '../../api'
import type { CategoryQuery } from '../../api'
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
import type { Category, PaginatedResponse } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import styles from '../../components/common/ListPage.module.css'

type SortOrder = 'asc' | 'desc'
const PER_PAGE = 10
const get = (sp: URLSearchParams, k: string) => sp.get(k) ?? ''

export function CategoriesList() {
  const showNotification = useNotification()
  const [searchParams, setSearchParams] = useSearchParams()

  const page = Math.max(1, Number(searchParams.get('page') || '1') || 1)
  const sortBy = searchParams.get('sort_by') || 'id'
  const sortOrder = (searchParams.get('sort_order') === 'desc' ? 'desc' : 'asc') as SortOrder
  const search = get(searchParams, 'search')
  const rootOnly = get(searchParams, 'root_only')
  const hasProducts = get(searchParams, 'has_products')
  const parentId = get(searchParams, 'parent_id')

  const [searchInput, setSearchInput] = useState(search)
  const debouncedSearch = useDebounce(searchInput, 500)
  const [rootOnlyInput, setRootOnlyInput] = useState(rootOnly)
  const [hasProductsInput, setHasProductsInput] = useState(hasProducts)
  const [parentIdInput, setParentIdInput] = useState(parentId)

  const [data, setData] = useState<PaginatedResponse<Category> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [deletingId, setDeletingId] = useState<number | null>(null)

  useEffect(() => { setSearchInput(search) }, [search])
  useEffect(() => { setRootOnlyInput(rootOnly) }, [rootOnly])
  useEffect(() => { setHasProductsInput(hasProducts) }, [hasProducts])
  useEffect(() => { setParentIdInput(parentId) }, [parentId])

  const updateParams = useCallback((patch: Record<string, string | undefined>, resetPage = true) => {
    const next = new URLSearchParams(searchParams)
    for (const [k, v] of Object.entries(patch)) {
      if (v === undefined || v === '') next.delete(k)
      else next.set(k, v)
    }
    if (resetPage && !('page' in patch)) next.set('page', '1')
    setSearchParams(next)
  }, [searchParams, setSearchParams])

  useEffect(() => {
    if (debouncedSearch !== search) updateParams({ search: debouncedSearch || undefined })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [debouncedSearch])

  const load = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const params: CategoryQuery = {
        page, per_page: PER_PAGE, sort_by: sortBy, sort_order: sortOrder,
        search: search || undefined,
        root_only: rootOnly === '' ? undefined : rootOnly === 'true',
        has_products: hasProducts === '' ? undefined : hasProducts === 'true',
        parent_id: parentId ? Number(parentId) : undefined,
      }
      setData(await categoriesApi.list(params))
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }, [page, sortBy, sortOrder, search, rootOnly, hasProducts, parentId])

  useEffect(() => { void load() }, [load])

  function handleSort(field: string) {
    const nextOrder: SortOrder = sortBy === field && sortOrder === 'asc' ? 'desc' : 'asc'
    updateParams({ sort_by: field, sort_order: nextOrder, page: '1' }, false)
  }
  function applyFilters() {
    updateParams({ root_only: rootOnlyInput || undefined, has_products: hasProductsInput || undefined, parent_id: parentIdInput || undefined })
  }
  function resetFilters() {
    setSearchInput(''); setRootOnlyInput(''); setHasProductsInput(''); setParentIdInput('')
    setSearchParams(new URLSearchParams({ page: '1', sort_by: 'id', sort_order: 'asc' }))
  }
  async function handleDelete(id: number) {
    if (!confirm('Удалить категорию? Это действие нельзя отменить.')) return
    try {
      setDeletingId(id)
      await categoriesApi.remove(id)
      showNotification('Категория удалена', 'success')
      if (data && data.items.length === 1 && page > 1) updateParams({ page: String(page - 1) }, false)
      else await load()
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setDeletingId(null)
    }
  }

  const activeFilters = useMemo<ActiveFilter[]>(() => {
    const items: ActiveFilter[] = []
    if (search) items.push({ key: 'search', label: 'Поиск', value: search })
    if (rootOnly) items.push({ key: 'root_only', label: 'Только корневые', value: rootOnly === 'true' ? 'Да' : 'Нет' })
    if (hasProducts) items.push({ key: 'has_products', label: 'Есть товары', value: hasProducts === 'true' ? 'Да' : 'Нет' })
    if (parentId) items.push({ key: 'parent_id', label: 'Родитель ID', value: parentId })
    return items
  }, [search, rootOnly, hasProducts, parentId])

  function removeFilter(key: string) {
    if (key === 'search') setSearchInput('')
    if (key === 'root_only') setRootOnlyInput('')
    if (key === 'has_products') setHasProductsInput('')
    if (key === 'parent_id') setParentIdInput('')
    updateParams({ [key]: undefined })
  }

  const columns: Column<Category>[] = [
    { key: 'id', title: <SortHeader label="ID" field="id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '70px' },
    { key: 'name', title: <SortHeader label="Название" field="name" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} /> },
    { key: 'parent_id', title: <SortHeader label="Родитель" field="parent_id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '110px', render: (c) => c.parent_id ?? '—' },
    { key: 'description', title: 'Описание', render: (c) => c.description || '—' },
    {
      key: 'actions', title: 'Действия', width: '220px',
      render: (c) => (
        <div className={styles.actions}>
          <Link to={`/categories/${c.id}/edit`}><Button variant="secondary" size="sm">Редактировать</Button></Link>
          <Button variant="danger" size="sm" onClick={() => void handleDelete(c.id)} disabled={deletingId === c.id} isLoading={deletingId === c.id}>Удалить</Button>
        </div>
      ),
    },
  ]

  return (
    <>
      <PageHeader title="Категории" subtitle="Поиск с debounce, фильтры, сортировка, пагинация, синхронизация с URL."
        actions={<Link to="/categories/new"><Button>Добавить категорию</Button></Link>} />

      <div className={styles.filters}>
        <div className={styles.searchRow}>
          <Input label="Поиск (debounce 500мс)" value={searchInput} onChange={setSearchInput} placeholder="Название или описание" />
        </div>
        <div className={styles.filterRow}>
          <label className={styles.field}>
            <span className={styles.label}>Только корневые</span>
            <select className={styles.select} value={rootOnlyInput} onChange={(e) => setRootOnlyInput(e.target.value)}>
              <option value="">Все</option>
              <option value="true">Только корневые</option>
              <option value="false">Не корневые</option>
            </select>
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Есть товары</span>
            <select className={styles.select} value={hasProductsInput} onChange={(e) => setHasProductsInput(e.target.value)}>
              <option value="">Все</option>
              <option value="true">С товарами</option>
              <option value="false">Без товаров</option>
            </select>
          </label>
          <label className={styles.field}>
            <span className={styles.label}>ID родителя</span>
            <input className={styles.select} type="number" min={1} value={parentIdInput} onChange={(e) => setParentIdInput(e.target.value)} placeholder="Напр. 1" />
          </label>
          <div className={styles.filterActions}>
            <Button variant="secondary" onClick={applyFilters}>Применить</Button>
            <Button variant="ghost" onClick={resetFilters}>Сбросить</Button>
          </div>
        </div>
      </div>

      <ActiveFilters filters={activeFilters} onRemove={removeFilter} onClearAll={resetFilters} />

      {error && <div className={styles.error} role="alert"><span>{error}</span><Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button></div>}

      <Table<Category> columns={columns} data={data?.items ?? []} rowKey={(c) => c.id} isLoading={loading} emptyMessage="Категории не найдены. Попробуйте изменить фильтры." />
      {data && !loading && <Pagination page={data.page} totalPages={data.total_pages} total={data.total} onPageChange={(p) => updateParams({ page: String(p) }, false)} />}
    </>
  )
}

function SortHeader({ label, field, sortBy, sortOrder, onSort }: { label: string; field: string; sortBy: string; sortOrder: SortOrder; onSort: (f: string) => void }) {
  const active = sortBy === field
  const arrow = active ? (sortOrder === 'asc' ? ' ↑' : ' ↓') : ''
  return (
    <button type="button" className={styles.sortButton} onClick={() => onSort(field)} title="Сортировать">
      {label}<span className={active ? styles.sortActive : styles.sortIdle}>{arrow || ' ↕'}</span>
    </button>
  )
}
