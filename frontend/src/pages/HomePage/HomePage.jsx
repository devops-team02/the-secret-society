import emblem from '../../assets/emblem.svg'
import logo from '../../assets/logo.svg'
import mapIcon from '../../assets/map-icon.svg'
import UserMenu from './UserMenu'
import './HomePage.css'

export default function HomePage() {
  return (
    <div className="home">
      <header className="home-header">
        <a className="brand" href="/">
          <img className="logo" src={logo}/>
          <h1>The Secret Society</h1>
        </a>
        <UserMenu name="Mason Nickname" />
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
