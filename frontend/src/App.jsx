import Header from './components/Header/Header'
import HomePage from './pages/HomePage/HomePage'
import LoginPage from './pages/LoginPage/LoginPage'
import RegisterPage from './pages/RegisterPage/RegisterPage'

function Page() {
  const path = window.location.pathname
  if (path === '/register') return <RegisterPage />
  if (path === '/login') return <LoginPage />
  return <HomePage />
}

export default function App() {
  return (
    <>
      <Header />
      <Page />
    </>
  )
}
