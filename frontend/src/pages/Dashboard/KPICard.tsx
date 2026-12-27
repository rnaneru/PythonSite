import styles from './Dashboard.module.css'

interface KPICardProps {
  title: string
  value: string
  hint?: string
}

export function KPICard({ title, value, hint }: KPICardProps) {
  return (
    <article className={styles.card}>
      <h2 className={styles.cardTitle}>{title}</h2>
      <p className={styles.cardValue}>{value}</p>
      {hint && <p className={styles.cardHint}>{hint}</p>}
    </article>
  )
}
