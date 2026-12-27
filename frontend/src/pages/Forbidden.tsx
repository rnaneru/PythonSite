import { Link } from 'react-router-dom'
import { PageHeader } from '../components/common/PageHeader'

export function Forbidden() {
  return (
    <>
      <PageHeader title="Доступ запрещён" subtitle="403: вашей роли недостаточно прав для этой страницы." />
      <p>
        Обратитесь к администратору или вернитесь на <Link to="/">главную страницу</Link>.
      </p>
    </>
  )
}
