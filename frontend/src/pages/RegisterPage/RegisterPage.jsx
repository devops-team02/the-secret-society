import { useState } from 'react'
import { registerUser } from '../../services/api'
import './RegisterPage.css'

export default function RegisterPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')
  const [errorCode, setErrorCode] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setStatus('sending')
    setError('')
    try {
      await registerUser({ email, password, displayName })
      setStatus('sent')
    } catch (err) {
      setError(err.message)
      setErrorCode(err.code)
      setStatus('idle')
    }
  }

  if (status === 'sent') {
    return (
      <main className="register">
        <h1>Check your email</h1>
        <p>We sent a confirmation link to {email}.</p>
      </main>
    )
  }

  return (
    <main className="register">
      <h1>Join the Society</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Name
          <input value={displayName} onChange={(e) => setDisplayName(e.target.value)} required />
        </label>
        <label>
          Email
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        </label>
        <label>
          Password
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        {error && (
          <p role="alert">
            {error}{' '}
            {errorCode === 'email_exists' && <a href="/login">Log in</a>}
          </p>
        )}
        <button type="submit" disabled={status === 'sending'}>
          {status === 'sending' ? 'Sending...' : 'Sign up'}
        </button>
      </form>
      <p className="switch">
        Already have an account? <a href="/login">Log in</a>
      </p>
    </main>
  )
}
