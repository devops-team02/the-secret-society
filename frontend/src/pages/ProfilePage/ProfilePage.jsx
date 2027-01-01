import { useEffect, useState } from 'react'
import { deleteAvatar, getMe, updateDisplayName, updateProfile, uploadAvatar } from '../../services/api'
import '../RegisterPage/RegisterPage.css'
import './ProfilePage.css'

const RANKS = {
  BRONZE: 'Bronze',
  SILVER: 'Silver',
  GOLD: 'Gold',
  ARCHITECT: 'Architect',
}

function PencilIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M12 20h9" />
      <path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z" />
    </svg>
  )
}

export default function ProfilePage() {
  const [user, setUser] = useState(null)
  const [editing, setEditing] = useState(false)
  const [name, setName] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)
  const [togglingEmails, setTogglingEmails] = useState(false)
  const [emailsError, setEmailsError] = useState('')
  const [uploadingAvatar, setUploadingAvatar] = useState(false)
  const [avatarError, setAvatarError] = useState('')

  useEffect(() => {
    getMe()
      .then(setUser)
      .catch(() => {
        window.location.href = '/login'
      })
  }, [])

  function startEditing() {
    setName(user.display_name)
    setError('')
    setSaved(false)
    setEditing(true)
  }

  function cancelEditing() {
    setError('')
    setEditing(false)
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      const data = await updateDisplayName(name)
      setUser(data)
      setEditing(false)
      setSaved(true)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  async function toggleAnnouncements() {
    setTogglingEmails(true)
    setEmailsError('')
    try {
      const data = await updateProfile({ wants_announcements: !user.wants_announcements })
      setUser(data)
    } catch (err) {
      setEmailsError(err.message)
    } finally {
      setTogglingEmails(false)
    }
  }

  async function handleAvatarChange(e) {
    const file = e.target.files?.[0]
    if (!file) return
    setUploadingAvatar(true)
    setAvatarError('')
    try {
      const data = await uploadAvatar(file)
      setUser(data)
    } catch (err) {
      setAvatarError(err.message)
    } finally {
      setUploadingAvatar(false)
      e.target.value = ''
    }
  }

  async function handleAvatarRemove() {
    setUploadingAvatar(true)
    setAvatarError('')
    try {
      const data = await deleteAvatar()
      setUser(data)
    } catch (err) {
      setAvatarError(err.message)
    } finally {
      setUploadingAvatar(false)
    }
  }

  if (!user) return null

  return (
    <main className="register profile">
      <h1>Your profile</h1>

      <dl className="profile-info">
        <div className="profile-row">
          <dt>Avatar</dt>
          <dd className="profile-name">
            {user.avatar_url ? (
              <img
                src={user.avatar_url}
                alt={user.display_name}
                width="48"
                height="48"
                style={{ borderRadius: '50%', objectFit: 'cover' }}
              />
            ) : (
              <span
                style={{
                  width: 48,
                  height: 48,
                  borderRadius: '50%',
                  background: 'var(--avatar)',
                  display: 'inline-block',
                }}
              />
            )}
            <div style={{ display: 'flex', gap: 8 }}>
              <label className="profile-edit" style={{ cursor: 'pointer' }}>
                {uploadingAvatar ? 'Saving...' : 'Change avatar'}
                <input
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  onChange={handleAvatarChange}
                  hidden
                  disabled={uploadingAvatar}
                />
              </label>
              {user.avatar_url && (
                <button
                  type="button"
                  className="profile-edit"
                  onClick={handleAvatarRemove}
                  disabled={uploadingAvatar}
                >
                  Remove
                </button>
              )}
            </div>
          </dd>
          {avatarError && <p role="alert">{avatarError}</p>}
        </div>
        <div className="profile-row">
          <dt>Name</dt>
          {editing ? (
            <dd>
              <form className="profile-edit-form" onSubmit={handleSubmit}>
                <input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  maxLength={50}
                  aria-label="Name"
                  autoFocus
                  required
                />
                <div className="profile-edit-actions">
                  <button type="submit" disabled={saving || name.trim() === user.display_name}>
                    {saving ? 'Saving...' : 'Save'}
                  </button>
                  <button type="button" className="profile-cancel" onClick={cancelEditing}>
                    Cancel
                  </button>
                </div>
                {error && <p role="alert">{error}</p>}
              </form>
            </dd>
          ) : (
            <dd className="profile-name">
              <span>{user.display_name}</span>
              <button
                type="button"
                className="profile-edit"
                onClick={startEditing}
                aria-label="Change name"
                title="Change name"
              >
                <PencilIcon />
              </button>
            </dd>
          )}
          {saved && !editing && <p className="profile-saved">Name updated.</p>}
        </div>
        <div className="profile-row">
          <dt>Email</dt>
          <dd>{user.email}</dd>
        </div>
        <div className="profile-row">
          <dt>Rank</dt>
          <dd>
            <span className="profile-rank">{RANKS[user.rank] ?? user.rank}</span>
          </dd>
        </div>
        <div className="profile-row">
          <dt>Event emails</dt>
          <dd className="profile-name">
            <span>{user.wants_announcements ? 'On' : 'Off'}</span>
            <button
              type="button"
              role="switch"
              className="profile-switch"
              aria-checked={user.wants_announcements}
              aria-label="Event emails"
              disabled={togglingEmails}
              onClick={toggleAnnouncements}
            >
              <span className="profile-switch-knob" />
            </button>
          </dd>
          {emailsError && <p role="alert">{emailsError}</p>}
        </div>
      </dl>

      <p className="switch">
        <a href="/">Back to home</a>
      </p>
    </main>
  )
}
