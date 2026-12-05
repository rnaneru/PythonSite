import { useEffect, useState } from 'react'
import { statsApi } from '../../api'
import { PageHeader } from '../../components/common/PageHeader'
import { Button } from '../../components/ui/Button'
import { Loader } from '../../components/ui/Loader'
import { useNotification } from '../../components/Notification/NotificationContext'
import type { CategoryStats, OverviewStats, TopProduct } from '../../types/stats'
import { handleApiError } from '../../utils/apiErrorHandler'
import { formatMoney } from '../../utils/formatters'
import styles from './Stats.module.css'

export function Stats() {
  const showNotification = useNotification()
  const [overview, setOverview] = useState<OverviewStats | null>(null)
  const [topProducts, setTopProducts] = useState<TopProduct[]>([])
  const [categoryStats, setCategoryStats] = useState<CategoryStats[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  async function load() {
    try {
      setLoading(true)
      setError(null)
      const [ov, top, cats] = await Promise.all([
        statsApi.overview(),
        statsApi.topProducts(5),
        statsApi.productsByCategory(1),
      ])
      setOverview(ov)
      setTopProducts(top)
      setCategoryStats(cats)
    } catch (err) {
      const message = handleApiError(err)
      setError(message)
      showNotification(message, 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { void load() }, []) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <PageHeader
        title="Статистика"
        subtitle="Данные загружаются из API /stats (ПЗ 6)."
        actions={<Button variant="secondary" onClick={() => void load()} disabled={loading}>Обновить</Button>}
      />

      {loading && <Loader label="Загрузка статистики..." />}

      {error && !loading && (
        <div className={styles.error} role="alert">
          <span>{error}</span>
          <Button variant="secondary" size="sm" onClick={() => void load()}>Повторить</Button>
        </div>
      )}

      {!loading && overview && (
        <>
          <div className={styles.cards}>
            <Card title="Выручка" value={formatMoney(overview.total_revenue)} hint="Сумма позиций заказов" />
            <Card title="Средний чек" value={formatMoney(overview.avg_order_value)} hint="Выручка / количество заказов" />
            <Card title="Товаров" value={String(overview.total_products)} hint={`На складе: ${overview.total_stock}`} />
            <Card title="Средний рейтинг" value={overview.avg_rating == null ? '—' : overview.avg_rating.toFixed(2)} hint={`Отзывов: ${overview.total_reviews}`} />
            <Card title="Заказов" value={String(overview.total_orders)} hint={`Пользователей: ${overview.total_users}`} />
            <Card title="Диапазон цен" value={`${formatMoney(overview.min_price)} — ${formatMoney(overview.max_price)}`} hint={`Средняя: ${formatMoney(overview.avg_price)}`} />
          </div>

          <div className={styles.sections}>
            <section className={styles.section}>
              <h2 className={styles.sectionTitle}>Топ товаров по выручке</h2>
              {topProducts.length === 0 ? (
                <p className={styles.empty}>Нет данных</p>
              ) : (
                <div className={styles.tableWrap}>
                  <table className={styles.miniTable}>
                    <thead><tr><th>#</th><th>Товар</th><th>Категория</th><th>Продано</th><th>Выручка</th></tr></thead>
                    <tbody>
                      {topProducts.map((p) => (
                        <tr key={p.product_id}>
                          <td>{p.rank}</td>
                          <td>{p.product_name}</td>
                          <td>{p.category_name}</td>
                          <td>{p.units_sold}</td>
                          <td>{formatMoney(p.revenue)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            <section className={styles.section}>
              <h2 className={styles.sectionTitle}>Товары по категориям</h2>
              {categoryStats.length === 0 ? (
                <p className={styles.empty}>Нет данных</p>
              ) : (
                <div className={styles.tableWrap}>
                  <table className={styles.miniTable}>
                    <thead><tr><th>Категория</th><th>Товаров</th><th>Ср. цена</th><th>Остаток</th></tr></thead>
                    <tbody>
                      {categoryStats.map((c) => (
                        <tr key={c.category_id}>
                          <td>{c.category_name}</td>
                          <td>{c.product_count}</td>
                          <td>{formatMoney(c.avg_price)}</td>
                          <td>{c.total_stock}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </div>
        </>
      )}
    </>
  )
}

function Card({ title, value, hint }: { title: string; value: string; hint: string }) {
  return (
    <article className={styles.card}>
      <h2 className={styles.cardTitle}>{title}</h2>
      <p className={styles.cardValue}>{value}</p>
      <p className={styles.cardHint}>{hint}</p>
    </article>
  )
}
