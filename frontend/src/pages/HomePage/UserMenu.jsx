import { useEffect, useRef, useState } from 'react'
import chevron from '../../assets/chevron.svg'
import './UserMenu.css'
import { logoutUser } from '../../services/api'

export default function UserMenu({ name, avatarUrl }) {
  const [open, setOpen] = useState(false)
  const menuRef = useRef(null)
  const buttonRef = useRef(null)

  useEffect(() => {
    if (!open) return undefined

    function closeOnOutsideClick(event) {
      if (!menuRef.current?.contains(event.target)) setOpen(false)
    }
    function closeOnEscape(event) {
      if (event.key === 'Escape') {
        setOpen(false)
        buttonRef.current?.focus()
      }
    }

    document.addEventListener('pointerdown', closeOnOutsideClick)
    document.addEventListener('keydown', closeOnEscape)
    return () => {
      document.removeEventListener('pointerdown', closeOnOutsideClick)
      document.removeEventListener('keydown', closeOnEscape)
    }
  }, [open])

  async function handleLogout() {
    await logoutUser()
    window.location.href = '/'
  }

  return (
    <div className="user" ref={menuRef}>
      <button
        ref={buttonRef}
        type="button"
        className="user-button"
        aria-label={`${name}, user menu`}
        aria-expanded={open}
        aria-controls="user-menu"
        onClick={() => setOpen(!open)}
      >
        <span className="user-name">{name}</span>
        <span className="user-avatar">
          {avatarUrl && (
            <img
              src={avatarUrl}
              alt=""
              style={{ width: '100%', height: '100%', borderRadius: '50%', objectFit: 'cover' }}
            />
          )}
        </span>
        <img className="user-chevron" src={chevron} alt="" />
      </button>

      <nav id="user-menu" className="user-menu" aria-label="User menu" hidden={!open}>
        <a href="/profile">Profile</a>
        <button type="button" onClick={handleLogout}>Log out</button>
      </nav>
    </div>
  )
}
