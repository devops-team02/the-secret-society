import HomePage from './pages/HomePage/HomePage'
import LoginPage from './pages/LoginPage/LoginPage'
import RegisterPage from './pages/RegisterPage/RegisterPage'
import MapPage from './pages/MapPage/MapPage'
import ProfilePage from './pages/ProfilePage/ProfilePage'

export default function App() {
  const path = window.location.pathname
  if (path === '/register') return <RegisterPage />
  if (path === '/login') return <LoginPage />
  if (path === '/map') return <MapPage />
  if (path === '/profile') return <ProfilePage />
  return <HomePage />
}
