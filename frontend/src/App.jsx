import HomePage from './pages/HomePage/HomePage'
import LoginPage from './pages/LoginPage/LoginPage'
import RegisterPage from './pages/RegisterPage/RegisterPage'
import MapPage from './pages/MapPage/MapPage'

export default function App() {
  const path = window.location.pathname
  if (path === '/register') return <RegisterPage />
  if (path === '/login') return <LoginPage />
  if (path === '/map') return <MapPage />
  return <HomePage />
}
