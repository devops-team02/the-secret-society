import { useState } from 'react'
import { loginUser } from '../../services/api'
import '../RegisterPage/RegisterPage.css'

export default function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setSending(true)
    setError('')
    try {
      await loginUser({ email, password })
      window.location.href = '/'
    } catch (err) {
      setError(err.message)
      setSending(false)
    }
  }

  return (
    <main className="register">
      <h1>Welcome back</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Email
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        </label>
        <label>
          Password
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={sending}>
          {sending ? 'Logging in...' : 'Log in'}
        </button>
      </form>
      <p className="switch">
        No account yet? <a href="/register">Sign up</a>
      </p>
    </main>
  )
}
