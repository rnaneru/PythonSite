import { Link } from 'react-router-dom'
import styles from './NotFound.module.css'

export function NotFound() {
  return (
    <div className={styles.wrapper}>
      <span className={styles.code} aria-hidden="true">
        404
      </span>
      <h1 className={styles.title}>Страница не найдена</h1>
      <p className={styles.text}>
        Запрашиваемый адрес не существует. Проверьте ссылку или вернитесь на
        главную страницу.
      </p>
      <Link to="/" className={styles.link}>
        Вернуться на главную
      </Link>
    </div>
  )
}
