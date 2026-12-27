import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import styles from './Reports.module.css'

interface ReportFiltersProps {
  dateFrom: string
  dateTo: string
  onDateFromChange: (value: string) => void
  onDateToChange: (value: string) => void
}

function isoDaysAgo(days: number): string {
  const date = new Date()
  date.setDate(date.getDate() - days)
  return date.toISOString().split('T')[0]
}

function todayIso(): string {
  return new Date().toISOString().split('T')[0]
}

export function ReportFilters({ dateFrom, dateTo, onDateFromChange, onDateToChange }: ReportFiltersProps) {
  return (
    <div className={styles.filters}>
      <Input label="Период с" type="date" value={dateFrom} onChange={onDateFromChange} max={dateTo || undefined} />
      <Input label="Период по" type="date" value={dateTo} onChange={onDateToChange} min={dateFrom || undefined} />
      <div className={styles.quickFilters}>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => { onDateFromChange(isoDaysAgo(30)); onDateToChange(todayIso()) }}
        >
          Последние 30 дней
        </Button>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => { onDateFromChange(`${new Date().getFullYear()}-01-01`); onDateToChange(todayIso()) }}
        >
          Текущий год
        </Button>
      </div>
    </div>
  )
}
