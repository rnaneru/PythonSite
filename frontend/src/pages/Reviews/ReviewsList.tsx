import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { reviewsApi } from '../../api'
import type { ReviewQuery } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Pagination } from '../../components/ui/Pagination'
import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { PaginatedResponse, Review } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatDateTime } from '../../utils/formatters'
import styles from '../../components/common/ListPage.module.css'

type SortOrder = 'asc' | 'desc'
const PER_PAGE = 10

export function ReviewsList() {
  const showNotification = useNotification()
  const [data, setData] = useState<PaginatedResponse<Review> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const [page, setPage] = useState(1)
  const [sortBy, setSortBy] = useState('id')
  const [sortOrder, setSortOrder] = useState<SortOrder>('asc')

  const [search, setSearch] = useState('')
  const [appliedSearch, setAppliedSearch] = useState('')
  const [productId, setProductId] = useState('')
  const [minRating, setMinRating] = useState('')

  const [deletingId, setDeletingId] = useState<number | null>(null)

  const load = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const params: ReviewQuery = {
        page,
        per_page: PER_PAGE,
        sort_by: sortBy,
        sort_order: sortOrder,
        search: appliedSearch || undefined,
        product_id: productId ? Number(productId) : undefined,
        min_rating: minRating ? Number(minRating) : undefined,
      }
      const result = await reviewsApi.list(params)
      setData(result)
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }, [page, sortBy, sortOrder, appliedSearch, productId, minRating])

  useEffect(() => { void load() }, [load])

  function handleSort(field: string) {
    if (sortBy === field) setSortOrder((p) => (p === 'asc' ? 'desc' : 'asc'))
    else { setSortBy(field); setSortOrder('asc') }
    setPage(1)
  }

  function applyFilters() { setPage(1); setAppliedSearch(search.trim()) }
  function resetFilters() {
    setSearch(''); setAppliedSearch(''); setProductId(''); setMinRating('')
    setSortBy('id'); setSortOrder('asc'); setPage(1)
  }

  async function handleDelete(id: number) {
    if (!confirm('Удалить отзыв? Это действие нельзя отменить.')) return
    try {
      setDeletingId(id)
      await reviewsApi.remove(id)
      showNotification('Отзыв удалён', 'success')
      if (data && data.items.length === 1 && page > 1) setPage((p) => p - 1)
      else await load()
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setDeletingId(null)
    }
  }

  const columns: Column<Review>[] = [
    { key: 'id', title: <SortHeader label="ID" field="id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '70px' },
    { key: 'product_id', title: <SortHeader label="Товар" field="product_id" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '90px' },
    { key: 'user_id', title: 'Пользователь', width: '110px' },
    { key: 'rating', title: <SortHeader label="Оценка" field="rating" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '100px', render: (r) => `${r.rating} / 5` },
    { key: 'comment', title: 'Комментарий', render: (r) => r.comment || '—' },
    { key: 'created_at', title: <SortHeader label="Дата" field="created_at" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />, width: '150px', render: (r) => formatDateTime(r.created_at) },
    {
      key: 'actions',
      title: 'Действия',
      width: '220px',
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
      <PageHeader
        title="Отзывы"
        subtitle="Отзывы покупателей с фильтрами, сортировкой и пагинацией."
        actions={<Link to="/reviews/new"><Button>Добавить отзыв</Button></Link>}
      />

      <div className={styles.filters}>
        <div className={styles.searchRow}>
          <Input label="Поиск" value={search} onChange={setSearch} placeholder="Комментарий или название товара"
            onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); applyFilters() } }} />
        </div>
        <div className={styles.filterRow}>
          <label className={styles.field}>
            <span className={styles.label}>ID товара</span>
            <input className={styles.select} type="number" min={1} value={productId} onChange={(e) => setProductId(e.target.value)} placeholder="Напр. 1" />
          </label>
          <label className={styles.field}>
            <span className={styles.label}>Мин. оценка</span>
            <select className={styles.select} value={minRating} onChange={(e) => setMinRating(e.target.value)}>
              <option value="">Любая</option>
              {[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n}+</option>)}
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

      <Table<Review> columns={columns} data={data?.items ?? []} rowKey={(r) => r.id} isLoading={loading} emptyMessage="Отзывы не найдены" />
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
