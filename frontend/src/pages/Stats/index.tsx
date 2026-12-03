import { PageHeader } from '../../components/common/PageHeader'
import styles from './Stats.module.css'

const CARDS = [
  { title: 'Выручка', value: '—', hint: 'Сумма позиций заказов' },
  { title: 'Средний чек', value: '—', hint: 'Выручка / количество заказов' },
  { title: 'Товаров', value: '—', hint: 'Всего в каталоге' },
  { title: 'Средний рейтинг', value: '—', hint: 'По всем отзывам' },
]

const REPORTS = [
  {
    path: '/stats/overview',
    title: 'Общая статистика',
    text: 'COUNT, SUM, AVG, MIN, MAX по товарам, заказам и отзывам.',
  },
  {
    path: '/stats/products-by-category',
    title: 'Товары по категориям',
    text: 'GROUP BY + HAVING: количество, средняя цена и остатки.',
  },
  {
    path: '/stats/orders-by-status',
    title: 'Заказы по статусам',
    text: 'Количество заказов и выручка в разрезе статусов.',
  },
  {
    path: '/stats/top-products',
    title: 'Топ товаров',
    text: 'Рейтинг по выручке с оконной функцией RANK().',
  },
  {
    path: '/stats/sales-by-month',
    title: 'Продажи по месяцам',
    text: 'Динамика выручки и количества заказов по месяцам.',
  },
]

export function Stats() {
  return (
    <>
      <PageHeader
        title="Статистика"
        subtitle="Аналитика магазина. Эндпоинты ПЗ 6 уже готовы, подключение виджетов — на ПЗ 8."
      />

      <div className={styles.cards}>
        {CARDS.map((card) => (
          <article key={card.title} className={styles.card}>
            <h2 className={styles.cardTitle}>{card.title}</h2>
            <p className={styles.cardValue}>{card.value}</p>
            <p className={styles.cardHint}>{card.hint}</p>
          </article>
        ))}
      </div>

      <section className={styles.reports}>
        <h2 className={styles.reportsTitle}>Доступные отчёты</h2>
        <div className={styles.list}>
          {REPORTS.map((report) => (
            <article key={report.path} className={styles.report}>
              <code className={styles.path}>{report.path}</code>
              <h3 className={styles.reportTitle}>{report.title}</h3>
              <p className={styles.reportText}>{report.text}</p>
            </article>
          ))}
        </div>
      </section>
    </>
  )
}
