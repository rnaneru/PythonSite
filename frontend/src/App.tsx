import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Layout } from './components/layout/Layout'
import { ProtectedRoute } from './components/ProtectedRoute'
import { LoginPage, RegisterPage } from './pages/Auth'
import { CategoriesList, CategoryForm } from './pages/Categories'
import { Dashboard } from './pages/Dashboard'
import { Forbidden } from './pages/Forbidden'
import { Home } from './pages/Home'
import { NotFound } from './pages/NotFound'
import { OrderForm, OrdersList } from './pages/Orders'
import { ProductForm, ProductsList } from './pages/Products'
import { AnalyticsReport } from './pages/Reports'
import { ReviewForm, ReviewsList } from './pages/Reviews'
import { Stats } from './pages/Stats'
import { UserForm, UsersList } from './pages/Users'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          {/* Публичные маршруты */}
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forbidden" element={<Forbidden />} />

          <Route path="/categories" element={<CategoriesList />} />
          <Route path="/products" element={<ProductsList />} />
          <Route path="/reviews" element={<ReviewsList />} />

          {/* Редактирование каталога — manager+ */}
          <Route path="/categories/new" element={<ProtectedRoute requiredRole="manager"><CategoryForm /></ProtectedRoute>} />
          <Route path="/categories/:id/edit" element={<ProtectedRoute requiredRole="manager"><CategoryForm /></ProtectedRoute>} />
          <Route path="/products/new" element={<ProtectedRoute requiredRole="manager"><ProductForm /></ProtectedRoute>} />
          <Route path="/products/:id/edit" element={<ProtectedRoute requiredRole="manager"><ProductForm /></ProtectedRoute>} />

          {/* Отзывы: создание — любой авторизованный, изменение — владелец/admin (backend) */}
          <Route path="/reviews/new" element={<ProtectedRoute><ReviewForm /></ProtectedRoute>} />
          <Route path="/reviews/:id/edit" element={<ProtectedRoute><ReviewForm /></ProtectedRoute>} />

          {/* Заказы — авторизованные */}
          <Route path="/orders" element={<ProtectedRoute><OrdersList /></ProtectedRoute>} />
          <Route path="/orders/new" element={<ProtectedRoute><OrderForm /></ProtectedRoute>} />
          <Route path="/orders/:id/edit" element={<ProtectedRoute><OrderForm /></ProtectedRoute>} />

          {/* Отчёты и статистика — manager+ */}
          <Route path="/stats" element={<ProtectedRoute requiredRole="manager"><Stats /></ProtectedRoute>} />
          <Route path="/dashboard" element={<ProtectedRoute requiredRole="manager"><Dashboard /></ProtectedRoute>} />
          <Route path="/reports/analytics" element={<ProtectedRoute requiredRole="manager"><AnalyticsReport /></ProtectedRoute>} />

          {/* Пользователи — admin */}
          <Route path="/users" element={<ProtectedRoute requiredRole="admin"><UsersList /></ProtectedRoute>} />
          <Route path="/users/new" element={<ProtectedRoute requiredRole="admin"><UserForm /></ProtectedRoute>} />
          <Route path="/users/:id/edit" element={<ProtectedRoute requiredRole="admin"><UserForm /></ProtectedRoute>} />

          <Route path="*" element={<NotFound />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App
