import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { reviewsApi } from '../../api'
import type { ReviewQuery } from '../../api'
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
import type { PaginatedResponse, Review } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatDateTime } from '../../utils/formatters'
import styles from '../../components/common/ListPage.module.css'

type SortOrder = 'asc' | 'desc'
const PER_PAGE = 10
const get = (sp: URLSearchParams, k: string) => sp.get(k) ?? ''

export function ReviewsList() {
  const showNotification = useNotification()
  const [searchParams, setSearchParams] = useSearchParams()

  const page = Math.max(1, Number(searchParams.get('page') || '1') || 1)
  const sortBy = searchParams.get('sort_by') || 'id'
  const sortOrder = (searchParams.get('sort_order') === 'desc' ? 'desc' : 'asc') as SortOrder
  const search = get(searchParams, 'search')
  const productId = get(searchParams, 'product_id')
  const minRating = get(searchParams, 'min_rating')
  const maxRating = get(searchParams, 'max_rating')
  const createdAfter = get(searchParams, 'created_after')
  const createdBefore = get(searchParams, 'created_before')

  const [searchInput, setSearchInput] = useState(search)
  const debouncedSearch = useDebounce(searchInput, 500)
  const [productIdInput, setProductIdInput] = useState(productId)
  const [minRatingInput, setMinRatingInput] = useState(minRating)
  const [maxRatingInput, setMaxRatingInput] = useState(maxRating)
  const [createdAfterInput, setCreatedAfterInput] = useState(createdAfter)
  const [createdBeforeInput, setCreatedBeforeInput] = useState(createdBefore)

  const [data, setData] = useState<PaginatedResponse<Review> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [deletingId, setDeletingId] = useState<number | null>(null)

  useEffect(() => { setSearchInput(search) }, [search])
  useEffect(() => { setProductIdInput(productId) }, [productId])
  useEffect(() => { setMinRatingInput(minRating) }, [minRating])
  useEffect(() => { setMaxRatingInput(maxRating) }, [maxRating])
  useEffect(() => { setCreatedAfterInput(createdAfter) }, [createdAfter])
  useEffect(() => { setCreatedBeforeInput(createdBefore) }, [createdBefore])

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
      const params: ReviewQuery = {
        page, per_page: PER_PAGE, sort_by: sortBy, sort_order: sortOrder,
        search: search || undefined,
        product_id: productId ? Number(productId) : undefined,
        min_rating: minRating ? Number(minRating) : undefined,
        max_rating: maxRating ? Number(maxRating) : undefined,
        created_after: createdAfter ? `${createdAfter}T00:00:00` : undefined,
        created_before: createdBefore ? `${createdBefore}T23:59:59` : undefined,
      }
      setData(await reviewsApi.list(params))
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }, [page, sortBy, sortOrder, search, productId, minRating, maxRating, createdAfter, createdBefore])

  useEffect(() => { void load() }, [load])

  function handleSort(field: string) {
    const nextOrder: SortOrder = sortBy === field && sortOrder === 'asc' ? 'desc' : 'asc'
    updateParams({ sort_by: field, sort_order: nextOrder, page: '1' }, false)
  }
  function applyFilters() {
    updateParams({
      product_id: productIdInput || undefined,
      min_rating: minRatingInput || undefined,
      max_rating: maxRatingInput || undefined,
      created_after: createdAfterInput || undefined,
      created_before: createdBeforeInput || undefined,
    })
  }
  function resetFilters() {
    setSearchInput(''); setProductIdInput(''); setMinRatingInput(''); setMaxRatingInput('')
    setCreatedAfterInput(''); setCreatedBeforeInput('')
    setSearchParams(new URLSearchParams({ page: '1', sort_by: 'id', sort_order: 'asc' }))
  }
  async function handleDelete(id: number) {
    if (!confirm('Удалить отзыв? Это действие нельзя отменить.')) return
    try {
      setDeletingId(id)
      await reviewsApi.remove(id)
      showNotification('Отзыв удалён', 'success')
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
    if (productId) items.push({ key: 'product_id', label: 'Товар ID', value: productId })
    if (minRating) items.push({ key: 'min_rating', label: 'Оценка от', value: minRating })
    if (maxRating) items.push({ key: 'max_rating', label: 'Оценка до', value: maxRating })
    if (createdAfter) items.push({ key: 'created_after', label: 'Создан после', value: createdAfter })
    if (createdBefore) items.push({ key: 'created_before', label: 'Создан до', value: createdBefore })
    return items
  }, [search, productId, minRating, maxRating, createdAfter, createdBefore])

  function removeFilter(key: string) {
    if (key === 'search') setSearchInput('')
    if (key === 'product_id') setProductIdInput('')
    if (key === 'min_rating') setMinRatingInput('')
    if (key === 'max_rating') setMaxRatingInput('')
    if (key === 'created_after') setCreatedAfterInput('')
    if (key === 'created_before') setCreatedBeforeInput('')
    updateParams({ [key]: undefined })
  }

  const columns: Column<Review>[] = [
    { key: 'id', title: <SortHeader label="ID" field="id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '70px' },
    { key: 'product_id', title: <SortHeader label="Товар" field="product_id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '90px' },
    { key: 'user_id', title: 'Пользователь', width: '110px' },
    { key: 'rating', title: <SortHeader label="Оценка" field="rating" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '100px', render: (r) => `${r.rating} / 5` },
    { key: 'comment', title: 'Комментарий', render: (r) => r.comment || '—' },
    { key: 'created_at', title: <SortHeader label="Дата" field="created_at" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '150px', render: (r) => formatDateTime(r.created_at) },
    {
      key: 'actions', title: 'Действия', width: '220px',
      render: (r) => (
        <div className={styles.actions}>
          <Link to={`/reviews/${r.id}/edit`}><Button variant="secondary" size="sm">Редактировать</Button></Link>
          <Button variant="danger" size="sm" onClick={() => void handleDelete(r.id)} disabled={deletingId === r.id} isLoading={deletingId === r.id}>Удалить</Button>
        </div>
      ),
    },
  ]

  return (
    <>
      <PageHeader title="Отзывы" subtitle="Поиск с debounce, фильтры по рейтингу/датам, сортировка, пагинация, URL."
        actions={<Link to="/reviews/new"><Button>Добавить отзыв</Button></Link>} />

      <div className={styles.filters}>
        <div className={styles.searchRow}>
          <Input label="Поиск (debounce 500мс)" value={searchInput} onChange={setSearchInput} placeholder="Комментарий или название товара" />
        </div>
        <div className={styles.filterRow}>
          <label className={styles.field}><span className={styles.label}>ID товара</span>
            <input className={styles.select} type="number" min={1} value={productIdInput} onChange={(e) => setProductIdInput(e.target.value)} placeholder="Напр. 1" />
          </label>
          <label className={styles.field}><span className={styles.label}>Оценка от</span>
            <select className={styles.select} value={minRatingInput} onChange={(e) => setMinRatingInput(e.target.value)}>
              <option value="">Любая</option>{[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n}</option>)}
            </select>
          </label>
          <label className={styles.field}><span className={styles.label}>Оценка до</span>
            <select className={styles.select} value={maxRatingInput} onChange={(e) => setMaxRatingInput(e.target.value)}>
              <option value="">Любая</option>{[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n}</option>)}
            </select>
          </label>
          <label className={styles.field}><span className={styles.label}>Создан после</span>
            <input className={styles.select} type="date" value={createdAfterInput} onChange={(e) => setCreatedAfterInput(e.target.value)} />
          </label>
          <label className={styles.field}><span className={styles.label}>Создан до</span>
            <input className={styles.select} type="date" value={createdBeforeInput} onChange={(e) => setCreatedBeforeInput(e.target.value)} />
          </label>
          <div className={styles.filterActions}>
            <Button variant="secondary" onClick={applyFilters}>Применить</Button>
            <Button variant="ghost" onClick={resetFilters}>Сбросить</Button>
          </div>
        </div>
      </div>

      <ActiveFilters filters={activeFilters} onRemove={removeFilter} onClearAll={resetFilters} />
      {error && <div className={styles.error} role="alert"><span>{error}</span><Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button></div>}

      <Table<Review> columns={columns} data={data?.items ?? []} rowKey={(r) => r.id} isLoading={loading} emptyMessage="Отзывы не найдены. Попробуйте изменить фильтры." />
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
