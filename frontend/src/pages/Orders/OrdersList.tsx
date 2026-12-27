import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ordersApi, reportsApi } from '../../api'
import type { OrderQuery } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { ActiveFilters } from '../../components/common/ActiveFilters'
import type { ActiveFilter } from '../../components/common/ActiveFilters'
import { Button } from '../../components/ui/Button'
import { Pagination } from '../../components/ui/Pagination'
import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { Order, PaginatedResponse } from '../../types/models'
import { handleApiError } from '../../utils/apiErrorHandler'
import { downloadBlob } from '../../utils/download'
import { formatDateTime, formatMoney } from '../../utils/formatters'
import styles from '../../components/common/ListPage.module.css'

const PER_PAGE = 10
const get = (sp: URLSearchParams, k: string) => sp.get(k) ?? ''

export function OrdersList() {
  const showNotification = useNotification()
  const [searchParams, setSearchParams] = useSearchParams()

  const page = Math.max(1, Number(searchParams.get('page') || '1') || 1)
  const status = get(searchParams, 'status')
  const userId = get(searchParams, 'user_id')
  const [statusInput, setStatusInput] = useState(status)
  const [userIdInput, setUserIdInput] = useState(userId)

  const [data, setData] = useState<PaginatedResponse<Order> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [cancelingId, setCancelingId] = useState<number | null>(null)
  const [downloadingId, setDownloadingId] = useState<number | null>(null)

  useEffect(() => { setStatusInput(status) }, [status])
  useEffect(() => { setUserIdInput(userId) }, [userId])

  const updateParams = useCallback((patch: Record<string, string | undefined>, resetPage = true) => {
    const next = new URLSearchParams(searchParams)
    for (const [k, v] of Object.entries(patch)) {
      if (v === undefined || v === '') next.delete(k)
      else next.set(k, v)
    }
    if (resetPage && !('page' in patch)) next.set('page', '1')
    setSearchParams(next)
  }, [searchParams, setSearchParams])

  const load = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)
      const params: OrderQuery = {
        page, per_page: PER_PAGE,
        status: status || undefined,
        user_id: userId ? Number(userId) : undefined,
      }
      setData(await ordersApi.list(params))
    } catch (err) {
      setError(handleApiError(err))
    } finally {
      setLoading(false)
    }
  }, [page, status, userId])

  useEffect(() => { void load() }, [load])

  function applyFilters() { updateParams({ status: statusInput || undefined, user_id: userIdInput || undefined }) }
  function resetFilters() { setStatusInput(''); setUserIdInput(''); setSearchParams(new URLSearchParams({ page: '1' })) }

  async function handleCancel(id: number) {
    if (!confirm(`Отменить заказ #${id}? Товары вернутся на склад.`)) return
    try {
      setCancelingId(id)
      await ordersApi.cancel(id)
      showNotification(`Заказ #${id} отменён`, 'success')
      await load()
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setCancelingId(null)
    }
  }

  async function handleDownloadPdf(id: number) {
    try {
      setDownloadingId(id)
      const blob = await reportsApi.invoicePdf(id)
      downloadBlob(blob, `invoice_${id}.pdf`)
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setDownloadingId(null)
    }
  }

  const activeFilters = useMemo<ActiveFilter[]>(() => {
    const items: ActiveFilter[] = []
    if (status) items.push({ key: 'status', label: 'Статус', value: status })
    if (userId) items.push({ key: 'user_id', label: 'Пользователь', value: userId })
    return items
  }, [status, userId])

  function removeFilter(key: string) {
    if (key === 'status') setStatusInput('')
    if (key === 'user_id') setUserIdInput('')
    updateParams({ [key]: undefined })
  }

  const columns: Column<Order>[] = [
    { key: 'id', title: 'ID', width: '70px' },
    { key: 'user_id', title: 'Пользователь', width: '110px' },
    { key: 'status', title: 'Статус', width: '130px' },
    { key: 'items', title: 'Позиций', width: '90px', render: (o) => String(o.items?.length ?? 0) },
    { key: 'total_amount', title: 'Сумма', width: '130px', render: (o) => formatMoney(o.total_amount) },
    { key: 'shipping_address', title: 'Адрес доставки' },
    { key: 'created_at', title: 'Создан', width: '150px', render: (o) => formatDateTime(o.created_at) },
    {
      key: 'actions', title: 'Действия', width: '230px',
      render: (o) => (
        <div style={{ display: 'flex', gap: '0.4rem' }}>
          <Button variant="secondary" size="sm" onClick={() => void handleDownloadPdf(o.id)} isLoading={downloadingId === o.id} disabled={downloadingId !== null}>
            Счёт (PDF)
          </Button>
          <Button variant="danger" size="sm" onClick={() => void handleCancel(o.id)} disabled={cancelingId === o.id || o.status === 'Отменён' || o.status === 'cancelled'} isLoading={cancelingId === o.id}>
            Отменить
          </Button>
        </div>
      ),
    },
  ]

  return (
    <>
      <PageHeader
        title="Заказы"
        subtitle="Оформление и отмена заказов (ПЗ 10: транзакция, проверка остатков, блокировка)."
        actions={<Link to="/orders/new"><Button>Оформить заказ</Button></Link>}
      />

      <div className={styles.filters}>
        <div className={styles.filterRow}>
          <label className={styles.field}><span className={styles.label}>Статус</span>
            <input className={styles.select} value={statusInput} onChange={(e) => setStatusInput(e.target.value)} placeholder="Новый / Оплачен / Отменён" />
          </label>
          <label className={styles.field}><span className={styles.label}>ID пользователя</span>
            <input className={styles.select} type="number" min={1} value={userIdInput} onChange={(e) => setUserIdInput(e.target.value)} placeholder="Напр. 1" />
          </label>
          <div className={styles.filterActions}>
            <Button variant="secondary" onClick={applyFilters}>Применить</Button>
            <Button variant="ghost" onClick={resetFilters}>Сбросить</Button>
          </div>
        </div>
      </div>

      <ActiveFilters filters={activeFilters} onRemove={removeFilter} onClearAll={resetFilters} />
      {error && <div className={styles.error} role="alert"><span>{error}</span><Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button></div>}

      <Table<Order> columns={columns} data={data?.items ?? []} rowKey={(o) => o.id} isLoading={loading} emptyMessage="Заказы не найдены." />
      {data && !loading && <Pagination page={data.page} totalPages={data.total_pages} total={data.total} onPageChange={(p) => updateParams({ page: String(p) }, false)} />}
    </>
  )
}
