import { useState } from 'react'
import { reportsApi } from '../../api'
import { Button } from '../../components/ui/Button'
import { useNotification } from '../../components/Notification/NotificationContext'
import { handleApiError } from '../../utils/apiErrorHandler'
import { downloadBlob } from '../../utils/download'
import styles from './Reports.module.css'

interface ExportButtonsProps {
  dateFrom: string
  dateTo: string
}

export function ExportButtons({ dateFrom, dateTo }: ExportButtonsProps) {
  const showNotification = useNotification()
  const [busy, setBusy] = useState<'csv' | 'excel' | null>(null)

  async function handleExport(format: 'csv' | 'excel') {
    try {
      setBusy(format)
      const blob = format === 'csv'
        ? await reportsApi.exportSalesCSV(dateFrom, dateTo)
        : await reportsApi.exportSalesExcel(dateFrom, dateTo)
      downloadBlob(blob, format === 'csv' ? 'sales_by_category.csv' : 'sales_by_category.xlsx')
      showNotification(`Экспорт в ${format === 'csv' ? 'CSV' : 'Excel'} выполнен`, 'success')
    } catch (err) {
      showNotification(handleApiError(err), 'error')
    } finally {
      setBusy(null)
    }
  }

  return (
    <div className={styles.exportButtons}>
      <Button variant="secondary" onClick={() => void handleExport('csv')} isLoading={busy === 'csv'} disabled={busy !== null}>
        Экспорт в CSV
      </Button>
      <Button onClick={() => void handleExport('excel')} isLoading={busy === 'excel'} disabled={busy !== null}>
        Экспорт в Excel
      </Button>
    </div>
  )
}
