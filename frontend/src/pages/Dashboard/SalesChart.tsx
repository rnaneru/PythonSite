import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { SalesChartPoint } from '../../types/reports'
import { formatDate, formatMoney } from '../../utils/formatters'
import styles from './Dashboard.module.css'

interface SalesChartProps {
  data: SalesChartPoint[]
}

export function SalesChart({ data }: SalesChartProps) {
  if (data.length === 0) {
    return <p className={styles.empty}>Нет продаж за выбранный период.</p>
  }

  const chartData = data.map((point) => ({ date: point.date, total: Number(point.total) }))

  return (
    <div style={{ width: '100%', height: 340 }}>
      <ResponsiveContainer>
        <LineChart data={chartData} margin={{ top: 8, right: 16, bottom: 8, left: 8 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" tickFormatter={(value: string) => formatDate(value)} fontSize={12} />
          <YAxis
            tickFormatter={(value: number) => `${value.toLocaleString('ru-RU')} ₽`}
            fontSize={12}
            width={95}
          />
          <Tooltip
            formatter={(value) => [formatMoney(Number(value)), 'Выручка']}
            labelFormatter={(label) => formatDate(String(label))}
          />
          <Line type="monotone" dataKey="total" stroke="#2e86c1" strokeWidth={2} name="Выручка" dot={{ r: 3 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
