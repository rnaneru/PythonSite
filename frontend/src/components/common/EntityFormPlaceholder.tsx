import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../ui/Button'
import { Input } from '../ui/Input'
import { PageHeader } from './PageHeader'
import styles from './EntityFormPlaceholder.module.css'

export interface PlaceholderField {
  name: string
  label: string
  type?: string
  placeholder?: string
  hint?: string
  required?: boolean
}

interface EntityFormPlaceholderProps {
  title: string
  subtitle: string
  fields: PlaceholderField[]
  submitLabel: string
  backTo: string
}

/**
 * Заготовка формы: поля и локальная валидация уже работают,
 * отправка в API будет добавлена на ПЗ 8.
 */
export function EntityFormPlaceholder({
  title,
  subtitle,
  fields,
  submitLabel,
  backTo,
}: EntityFormPlaceholderProps) {
  const navigate = useNavigate()
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(fields.map((field) => [field.name, ''])),
  )
  const [submitted, setSubmitted] = useState(false)

  const handleChange = (name: string, value: string) => {
    setValues((previous) => ({ ...previous, [name]: value }))
    setSubmitted(false)
  }

  return (
    <>
      <PageHeader title={title} subtitle={subtitle} />

      <form
        className={styles.form}
        onSubmit={(event) => {
          event.preventDefault()
          setSubmitted(true)
        }}
      >
        <div className={styles.fields}>
          {fields.map((field) => (
            <Input
              key={field.name}
              label={field.label}
              type={field.type}
              value={values[field.name] ?? ''}
              onChange={(value) => handleChange(field.name, value)}
              placeholder={field.placeholder}
              hint={field.hint}
              required={field.required}
            />
          ))}
        </div>

        {submitted && (
          <p className={styles.notice} role="status">
            Форма работает локально. Отправка данных в API появится на
            следующем занятии.
          </p>
        )}

        <div className={styles.actions}>
          <Button type="submit">{submitLabel}</Button>
          <Button variant="secondary" onClick={() => navigate(backTo)}>
            Отмена
          </Button>
        </div>
      </form>
    </>
  )
}
