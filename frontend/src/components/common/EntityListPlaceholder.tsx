import type { ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../ui/Button'
import { Table } from '../ui/Table'
import type { Column } from '../ui/Table'
import { PageHeader } from './PageHeader'
import styles from './EntityListPlaceholder.module.css'

interface EntityListPlaceholderProps<T> {
  title: string
  subtitle: string
  columns: Column<T>[]
  rows: T[]
  rowKey: (row: T) => string | number
  createTo: string
  createLabel: string
  note?: ReactNode
}

/**
 * Заготовка списка для сущностей, у которых backend ещё не реализован.
 */
export function EntityListPlaceholder<T>({
  title,
  subtitle,
  columns,
  rows,
  rowKey,
  createTo,
  createLabel,
  note,
}: EntityListPlaceholderProps<T>) {
  const navigate = useNavigate()

  return (
    <>
      <PageHeader
        title={title}
        subtitle={subtitle}
        actions={
          <Button onClick={() => navigate(createTo)}>{createLabel}</Button>
        }
      />

      {note && <div className={styles.note}>{note}</div>}

      <Table
        columns={columns}
        data={rows}
        rowKey={rowKey}
        emptyMessage="Нет данных (backend-эндпоинт для этой сущности пока не реализован)"
      />
    </>
  )
}
