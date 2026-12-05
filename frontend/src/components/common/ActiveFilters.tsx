import { Button } from '../ui/Button'
import styles from './ActiveFilters.module.css'

export interface ActiveFilter {
  key: string
  label: string
  value: string
}

interface ActiveFiltersProps {
  filters: ActiveFilter[]
  onRemove: (key: string) => void
  onClearAll: () => void
}

export function ActiveFilters({ filters, onRemove, onClearAll }: ActiveFiltersProps) {
  if (filters.length === 0) return null

  return (
    <div className={styles.wrapper} aria-label="Активные фильтры">
      <span className={styles.title}>Активные фильтры:</span>
      <div className={styles.chips}>
        {filters.map((filter) => (
          <span key={filter.key} className={styles.chip}>
            <span className={styles.chipLabel}>
              {filter.label}: {filter.value}
            </span>
            <button
              type="button"
              className={styles.chipRemove}
              onClick={() => onRemove(filter.key)}
              aria-label={`Убрать фильтр ${filter.label}`}
              title="Убрать фильтр"
            >
              ×
            </button>
          </span>
        ))}
      </div>
      <Button variant="ghost" size="sm" onClick={onClearAll}>
        Очистить все
      </Button>
    </div>
  )
}
