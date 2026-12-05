import { Button } from './Button'
import styles from './Pagination.module.css'

interface PaginationProps {
  page: number
  totalPages: number
  total: number
  onPageChange: (page: number) => void
}

export function Pagination({ page, totalPages, total, onPageChange }: PaginationProps) {
  if (totalPages <= 0) return null

  return (
    <div className={styles.pagination}>
      <span className={styles.info}>
        Страница {page} из {totalPages} <span className={styles.total}>(всего: {total})</span>
      </span>
      <div className={styles.buttons}>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => onPageChange(Math.max(1, page - 1))}
          disabled={page <= 1}
        >
          Назад
        </Button>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => onPageChange(Math.min(totalPages, page + 1))}
          disabled={page >= totalPages}
        >
          Вперёд
        </Button>
      </div>
    </div>
  )
}
