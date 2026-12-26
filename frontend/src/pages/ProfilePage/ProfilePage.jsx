import { useEffect, useState } from 'react'
import { getMe, updateDisplayName } from '../../services/api'
import '../RegisterPage/RegisterPage.css'
import './ProfilePage.css'

const RANKS = {
  BRONZE: 'Bronze',
  SILVER: 'Silver',
  GOLD: 'Gold',
  ARCHITECT: 'Architect',
}

export default function ProfilePage() {
  const [user, setUser] = useState(null)
  const [name, setName] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    getMe()
      .then((data) => {
        setUser(data)
        setName(data.display_name)
      })
      .catch(() => {
        window.location.href = '/login'
      })
  }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    setError('')
    setSaved(false)
    try {
      const data = await updateDisplayName(name)
      setUser(data)
      setName(data.display_name)
      setSaved(true)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  if (!user) return null

  return (
    <main className="register profile">
      <h1>Your profile</h1>

      <dl className="profile-info">
        <dt>Name</dt>
        <dd>{user.display_name}</dd>
        <dt>Email</dt>
        <dd>{user.email}</dd>
        <dt>Rank</dt>
        <dd>{RANKS[user.rank] ?? user.rank}</dd>
      </dl>

      <form onSubmit={handleSubmit}>
        <label>
          Display name
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            maxLength={50}
            required
          />
        </label>
        {error && <p role="alert">{error}</p>}
        {saved && <p className="profile-saved">Name updated.</p>}
        <button type="submit" disabled={saving || name.trim() === user.display_name}>
          {saving ? 'Saving...' : 'Save'}
        </button>
      </form>

      <p className="switch">
        <a href="/">Back to home</a>
      </p>
    </main>
  )
}
