import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { reportsApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Loader } from '../../components/ui/Loader'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { ChartPeriod, KPISummary, SalesChartPoint } from '../../types/reports'
import type { TopProduct } from '../../types/stats'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatMoney } from '../../utils/formatters'
import { KPICard } from './KPICard'
import { SalesChart } from './SalesChart'
import { TopProducts } from './TopProducts'
import styles from './Dashboard.module.css'

const PERIODS: { value: ChartPeriod; label: string }[] = [
  { value: 'week', label: 'Неделя' },
  { value: 'month', label: 'Месяц' },
  { value: 'year', label: 'Год' },
]

export function Dashboard() {
  const showNotification = useNotification()
  const [searchParams, setSearchParams] = useSearchParams()
  const periodParam = searchParams.get('period')
  const period: ChartPeriod =
    periodParam === 'week' || periodParam === 'year' ? periodParam : 'month'

  const [kpi, setKpi] = useState<KPISummary | null>(null)
  const [chartData, setChartData] = useState<SalesChartPoint[]>([])
  const [topProducts, setTopProducts] = useState<TopProduct[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  async function load() {
    try {
      setLoading(true)
      setError(null)
      const [kpiData, chart, top] = await Promise.all([
        reportsApi.kpi(period),
        reportsApi.salesChart(period),
        reportsApi.topProducts(5),
      ])
      setKpi(kpiData)
      setChartData(chart)
      setTopProducts(top)
    } catch (err) {
      const message = handleApiError(err)
      setError(message)
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { void load() }, [period]) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <PageHeader
        title="Дашборд"
        subtitle="KPI и динамика продаж из API /reports (ПЗ 11–12)."
        actions={<Button variant="secondary" onClick={() => void load()} disabled={loading}>Обновить</Button>}
      />

      <div className={styles.periodSelector} role="group" aria-label="Период">
        {PERIODS.map((p) => (
          <Button
            key={p.value}
            variant={p.value === period ? 'primary' : 'secondary'}
            size="sm"
            onClick={() => setSearchParams({ period: p.value })}
          >
            {p.label}
          </Button>
        ))}
      </div>

      {loading && <Loader label="Загрузка дашборда..." />}

      {error && !loading && (
        <div className={styles.error} role="alert">
          <span>{error}</span>
          <Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button>
        </div>
      )}

      {!loading && kpi && (
        <>
          <div className={styles.cards}>
            <KPICard title="Выручка" value={formatMoney(kpi.total_revenue)} hint="Без отменённых заказов" />
            <KPICard title="Заказы" value={String(kpi.total_orders)} hint={`Период: ${kpi.period}`} />
            <KPICard title="Средний чек" value={formatMoney(kpi.avg_order)} hint="Выручка / заказы" />
            <KPICard title="Новые пользователи" value={String(kpi.new_users)} hint="Зарегистрированы за период" />
          </div>

          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Динамика продаж</h2>
            <SalesChart data={chartData} />
          </section>

          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Топ товаров по выручке</h2>
            <TopProducts data={topProducts} />
          </section>
        </>
      )}
    </>
  )
}
