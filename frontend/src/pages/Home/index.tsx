import { Link, useNavigate } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { API_BASE_URL } from '../../api'
import styles from './Home.module.css'

const SECTIONS = [
  {
    to: '/categories',
    icon: '🗂️',
    title: 'Категории',
    text: 'Иерархия категорий, родительские связи и поиск.',
  },
  {
    to: '/products',
    icon: '📦',
    title: 'Товары',
    text: 'Каталог с фильтрами по цене, наличию и категории.',
  },
  {
    to: '/reviews',
    icon: '⭐',
    title: 'Отзывы',
    text: 'Оценки и комментарии покупателей к товарам.',
  },
  {
    to: '/orders',
    icon: '🧾',
    title: 'Заказы',
    text: 'Статусы заказов и состав позиций.',
  },
  {
    to: '/users',
    icon: '👤',
    title: 'Пользователи',
    text: 'Клиенты, роли и контактные данные.',
  },
  {
    to: '/stats',
    icon: '📊',
    title: 'Статистика',
    text: 'Выручка, средний чек и топ товаров.',
  },
]

const STACK = ['React 19', 'TypeScript', 'Vite', 'React Router', 'Axios', 'CSS Modules']

export function Home() {
  const navigate = useNavigate()

  return (
    <div className={styles.page}>
      <section className={styles.hero}>
        <div className={styles.heroContent}>
          <span className={styles.eyebrow}>Практическое занятие 7 · Frontend Init</span>
          <h1 className={styles.title}>Админ-панель магазина</h1>
          <p className={styles.lead}>
            Фронтенд для REST API на FastAPI: маршрутизация, общий layout,
            библиотека UI-компонентов и типизированный клиент для интеграции
            с backend.
          </p>

          <div className={styles.heroActions}>
            <Button onClick={() => navigate('/products')}>
              Перейти к товарам
            </Button>
            <Button variant="secondary" onClick={() => navigate('/stats')}>
              Посмотреть статистику
            </Button>
          </div>

          <div className={styles.meta}>
            <span>
              API: <code>{API_BASE_URL}</code>
            </span>
            <span>Dev-сервер: localhost:5173</span>
          </div>
        </div>

        <aside className={styles.heroCard} aria-label="Стек проекта">
          <h2 className={styles.heroCardTitle}>Стек</h2>
          <ul className={styles.stackList}>
            {STACK.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <p className={styles.heroCardNote}>
            Следующий шаг — загрузка данных, пагинация и CRUD-формы (ПЗ 8).
          </p>
        </aside>
      </section>

      <section>
        <div className={styles.sectionHeader}>
          <h2 className={styles.sectionTitle}>Разделы приложения</h2>
          <span className={styles.sectionHint}>Все маршруты уже настроены</span>
        </div>

        <div className={styles.grid}>
          {SECTIONS.map((section) => (
            <Link key={section.to} to={section.to} className={styles.card}>
              <span className={styles.cardIcon} aria-hidden="true">
                {section.icon}
              </span>
              <h3 className={styles.cardTitle}>{section.title}</h3>
              <p className={styles.cardText}>{section.text}</p>
              <span className={styles.cardLink}>Открыть →</span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}
