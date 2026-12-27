import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { reportsApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Table } from '../../components/ui/Table'
import type { Column } from '../../components/ui/Table'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { CategorySales } from '../../types/reports'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatMoney } from '../../utils/formatters'
import { ExportButtons } from './ExportButtons'
import { ReportFilters } from './ReportFilters'
import styles from './Reports.module.css'

function isoDaysAgo(days: number): string {
  const date = new Date()
  date.setDate(date.getDate() - days)
  return date.toISOString().split('T')[0]
}

// Значения по умолчанию фиксируются при загрузке страницы отчёта.
const DEFAULT_DATE_FROM = isoDaysAgo(30)
const DEFAULT_DATE_TO = new Date().toISOString().split('T')[0]

export function AnalyticsReport() {
  const showNotification = useNotification()
  const [searchParams, setSearchParams] = useSearchParams()
  const dateFrom = searchParams.get('date_from') || DEFAULT_DATE_FROM
  const dateTo = searchParams.get('date_to') || DEFAULT_DATE_TO

  const [data, setData] = useState<CategorySales[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  function updateDates(patch: { dateFrom?: string; dateTo?: string }) {
    const next = new URLSearchParams(searchParams)
    if (patch.dateFrom !== undefined) next.set('date_from', patch.dateFrom)
    if (patch.dateTo !== undefined) next.set('date_to', patch.dateTo)
    setSearchParams(next)
  }

  async function load() {
    try {
      setLoading(true)
      setError(null)
      setData(await reportsApi.salesByCategory(dateFrom, dateTo))
    } catch (err) {
      const message = handleApiError(err)
      setError(message)
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { void load() }, [dateFrom, dateTo]) // eslint-disable-line react-hooks/exhaustive-deps

  const columns: Column<CategorySales>[] = [
    { key: 'category', title: 'Категория' },
    { key: 'items_count', title: 'Позиций', width: '100px' },
    { key: 'total_quantity', title: 'Количество', width: '110px' },
    { key: 'total_amount', title: 'Сумма', width: '160px', render: (r) => formatMoney(r.total_amount) },
    { key: 'avg_price', title: 'Средняя цена', width: '150px', render: (r) => formatMoney(r.avg_price) },
  ]

  return (
    <>
      <PageHeader
        title="Продажи по категориям"
        subtitle="Аналитический отчёт за период с экспортом (ПЗ 11–12)."
        actions={<Button variant="secondary" onClick={() => void load()} disabled={loading}>Обновить</Button>}
      />

      <ReportFilters
        dateFrom={dateFrom}
        dateTo={dateTo}
        onDateFromChange={(value) => updateDates({ dateFrom: value })}
        onDateToChange={(value) => updateDates({ dateTo: value })}
      />

      <div className={styles.toolbar}>
        <span />
        <ExportButtons dateFrom={dateFrom} dateTo={dateTo} />
      </div>

      {error && !loading && (
        <div className={styles.error} role="alert">
          <span>{error}</span>
          <Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button>
        </div>
      )}

      <Table<CategorySales>
        columns={columns}
        data={data}
        rowKey={(r) => r.category}
        isLoading={loading}
        emptyMessage="Нет продаж за выбранный период."
      />
    </>
  )
}
