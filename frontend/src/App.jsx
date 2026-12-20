import HomePage from './pages/HomePage/HomePage'
import RegisterPage from './pages/RegisterPage/RegisterPage'

export default function App() {
  if (window.location.pathname === '/register') {
    return <RegisterPage />
  }
  return <HomePage />
}
