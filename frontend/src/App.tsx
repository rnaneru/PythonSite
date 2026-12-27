import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Layout } from './components/layout/Layout'
import { CategoriesList, CategoryForm } from './pages/Categories'
import { Dashboard } from './pages/Dashboard'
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
          <Route path="/" element={<Home />} />

          <Route path="/categories" element={<CategoriesList />} />
          <Route path="/categories/new" element={<CategoryForm />} />
          <Route path="/categories/:id/edit" element={<CategoryForm />} />

          <Route path="/products" element={<ProductsList />} />
          <Route path="/products/new" element={<ProductForm />} />
          <Route path="/products/:id/edit" element={<ProductForm />} />

          <Route path="/reviews" element={<ReviewsList />} />
          <Route path="/reviews/new" element={<ReviewForm />} />
          <Route path="/reviews/:id/edit" element={<ReviewForm />} />

          <Route path="/orders" element={<OrdersList />} />
          <Route path="/orders/new" element={<OrderForm />} />
          <Route path="/orders/:id/edit" element={<OrderForm />} />

          <Route path="/users" element={<UsersList />} />
          <Route path="/users/new" element={<UserForm />} />
          <Route path="/users/:id/edit" element={<UserForm />} />

          <Route path="/stats" element={<Stats />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/reports/analytics" element={<AnalyticsReport />} />

          <Route path="*" element={<NotFound />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App
