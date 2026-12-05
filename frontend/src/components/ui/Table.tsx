import type { ReactNode } from 'react'
import { Loader } from './Loader'
import styles from './Table.module.css'

export interface Column<T> {
  key: string
  title: ReactNode
  width?: string
  render?: (row: T) => ReactNode
}

interface TableProps<T> {
  columns: Column<T>[]
  data: T[]
  rowKey: (row: T) => string | number
  emptyMessage?: string
  isLoading?: boolean
}

function defaultCell<T>(row: T, key: string): ReactNode {
  const value = (row as Record<string, unknown>)[key]
  return value === null || value === undefined || value === '' ? '—' : String(value)
}

export function Table<T>({
  columns,
  data,
  rowKey,
  emptyMessage = 'Нет данных',
  isLoading = false,
}: TableProps<T>) {
  return (
    <div className={styles.wrapper}>
      <table className={styles.table}>
        <thead>
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                scope="col"
                style={column.width ? { width: column.width } : undefined}
              >
                {column.title}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {isLoading && (
            <tr>
              <td className={styles.state} colSpan={columns.length}>
                <Loader />
              </td>
            </tr>
          )}

          {!isLoading && data.length === 0 && (
            <tr>
              <td className={styles.state} colSpan={columns.length}>
                {emptyMessage}
              </td>
            </tr>
          )}

          {!isLoading &&
            data.map((row) => (
              <tr key={rowKey(row)}>
                {columns.map((column) => (
                  <td key={column.key}>
                    {column.render
                      ? column.render(row)
                      : defaultCell(row, column.key)}
                  </td>
                ))}
              </tr>
            ))}
        </tbody>
      </table>
    </div>
  )
}
