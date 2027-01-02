import emblem from '../../assets/emblem.svg'
import logo from '../../assets/logo.svg'
import mapIcon from '../../assets/map-icon.svg'
import UserMenu from './UserMenu'
import './HomePage.css'
import { useEffect, useState } from 'react'
import { getMe } from '../../services/api'

export default function HomePage() {
  const [user, setUser] = useState(null)

  useEffect(() => {
    getMe().then(setUser).catch(() => setUser(null))
  }, [])
  return (
    <div className="home">
      <header className="home-header">
        <a className="brand" href="/">
          <img className="logo" src={logo}/>
          <h1>The Secret Society</h1>
        </a>
        {user ? (
          <UserMenu name={user.display_name} avatarUrl={user.avatar_url} />
        ) : (
          <nav className="auth-links">
            <a href="/login">Log in</a>
            <a className="map-button" href="/register">Sign up</a>
          </nav>
        )}
      </header>

      <main className="hero">
        <div className="emblem">
          <img src={emblem}/>
        </div>
        <p className="motto">“Hear, See, be Silent”</p>
        <a className="map-button" href="/map">
          Go to Map
          <img src={mapIcon} alt="" />
        </a>
      </main>
    </div>
  )
}
