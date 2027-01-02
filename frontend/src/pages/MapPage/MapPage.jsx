import { useCallback, useEffect, useRef, useState } from 'react'
import { Icon } from 'leaflet'
import { MapContainer, Marker, Popup, TileLayer, useMapEvents } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import logo from '../../assets/logo.svg'
import UserMenu from '../HomePage/UserMenu'
import EventForm from './EventForm'
import {
  createMapEvent,
  deleteMapEvent,
  getEventParticipants,
  getMapEvents,
  getMe,
  joinMapEvent,
  leaveMapEvent,
  updateMapEvent,
} from '../../services/api'
import '../HomePage/HomePage.css'
import './MapPage.css'


const pinSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="26" height="34" viewBox="0 0 13 17">
<path fill="#c5a467" stroke="#0c1016" stroke-width="0.6" d="M6.35 0.4C3.07 0.4 0.4 3.07 0.4 6.35C0.4 9.9 6.35 16.2 6.35 16.2C6.35 16.2 12.3 9.9 12.3 6.35C12.3 3.07 9.63 0.4 6.35 0.4Z"/>
<circle cx="6.35" cy="6.4" r="2.1" fill="#0c1016"/>
</svg>`

const pinIcon = new Icon({
  iconUrl: `data:image/svg+xml;charset=utf-8,${encodeURIComponent(pinSvg)}`,
  iconSize: [26, 34],
  iconAnchor: [13, 34],
  popupAnchor: [0, -30],
})

const WORLD_CENTER = [30, 10]
const WORLD_ZOOM = 3

function formatDate(value) {
  if (!value) return 'Date not set'
  return new Date(value).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' })
}

function MapClickHandler({ onClick }) {
  useMapEvents({
    click(e) {
      onClick(e.latlng)
    },
  })
  return null
}

function AuthorActions({ event, onEdit, onDelete }) {
  const [confirming, setConfirming] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [error, setError] = useState('')

  async function handleDelete() {
    setDeleting(true)
    setError('')
    try {
      await onDelete(event.id)
    } catch (err) {
      setError(err.message)
      setDeleting(false)
    }
  }

  function handleCancel() {
    setConfirming(false)
    setError('')
  }

  if (!confirming) {
    return (
      <div className="event-form-actions">
        <button type="button" className="secondary" onClick={() => onEdit(event)}>
          Edit
        </button>
        <button type="button" className="danger" onClick={() => setConfirming(true)}>
          Delete
        </button>
      </div>
    )
  }

  return (
    <>
      <p>Delete this event? This cannot be undone.</p>
      {error && <p role="alert">{error}</p>}
      <div className="event-form-actions">
        <button type="button" className="secondary" onClick={handleCancel} disabled={deleting}>
          Cancel
        </button>
        <button type="button" className="danger" onClick={handleDelete} disabled={deleting}>
          {deleting ? 'Deleting...' : 'Yes, delete'}
        </button>
      </div>
    </>
  )
}

function EventPopup({ event, user, onChange, onEdit, onDelete }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [showList, setShowList] = useState(false)
  const [participants, setParticipants] = useState([])
  const isAuthor = Boolean(user?.id) && user.id === event.created_by?.id

  async function loadParticipants() {
    try {
      const data = await getEventParticipants(event.id)
      setParticipants(data.participants)
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleListClick() {
    if (showList) {
      setShowList(false)
      return
    }

    setError('')
    await loadParticipants()
    setShowList(true)
  }

  async function handleJoin() {
    setLoading(true)
    setError('')
    try {
      await joinMapEvent(event.id)
    } catch (err) {
      setError(err.message)
    }
    await onChange()
    if (showList) {
      await loadParticipants()
    }
    setLoading(false)
  }

  async function handleLeave() {
    setLoading(true)
    setError('')
    try {
      await leaveMapEvent(event.id)
    } catch (err) {
      setError(err.message)
    }
    await onChange()
    if (showList) {
      await loadParticipants()
    }
    setLoading(false)
  }

  return (
    <div className="event-info" onClick={(e) => e.stopPropagation()}>
      <h3>{event.title}</h3>
      {event.status === 'PENDING' && <span className="event-badge">Pending approval</span>}
      <p className="event-date">{formatDate(event.event_date)}</p>
      {event.description && <p className="event-description">{event.description}</p>}

      {event.participant_count === 0 && <p className="event-participants">No participants yet</p>}

      {event.participant_count > 0 && !user && (
        <p className="event-participants">Participants: {event.participant_count}</p>
      )}
      {event.participant_count > 0 && user && (
        <button type="button" className="participants-button" onClick={handleListClick}>
          Participants: {event.participant_count} {showList ? '▾' : '▸'}
        </button>
      )}
      {event.participant_count > 0 && showList && (
        <ul className="participant-list">
          {participants.map((participant) => (
            <li key={participant.id}>{participant.display_name}</li>
          ))}
        </ul>
      )}

      {error && <p role="alert">{error}</p>}

      {isAuthor && event.announcement?.status === 'pending' && (
        <p className="event-email-status">Sending announcement emails...</p>
      )}
      {isAuthor && event.announcement?.status === 'failed' && (
        <p className="event-email-error" role="alert">
          Announcement emails were not sent, so nobody was notified.
        </p>
      )}

      {!user && <a className="event-login" href="/login">Log in to join</a>}
      {user && !event.is_joined && (
        <button type="button" onClick={handleJoin} disabled={loading}>Join Event</button>
      )}
      {user && event.is_joined && (
        <button type="button" className="secondary" onClick={handleLeave} disabled={loading}>
          Leave Event
        </button>
      )}
      {isAuthor && <AuthorActions event={event} onEdit={onEdit} onDelete={onDelete} />}
    </div>
  )
}

function EventMarker({ event, children }) {
  const markerRef = useRef(null)

  useEffect(() => {
    const marker = markerRef.current
    marker.options.title = event.title
    marker.options.alt = event.title
    const element = marker.getElement()
    if (element) {
      element.title = event.title
      element.alt = event.title
    }
  }, [event.title])

  return (
    <Marker
      ref={markerRef}
      position={[event.latitude, event.longitude]}
      icon={pinIcon}
      title={event.title}
      alt={event.title}
      riseOnHover={true}
    >
      {children}
    </Marker>
  )
}

export default function MapPage() {
  const [user, setUser] = useState(null)
  const [events, setEvents] = useState([])
  const [status, setStatus] = useState('loading')
  const [error, setError] = useState('')
  const [newPosition, setNewPosition] = useState(null)
  const [editingEvent, setEditingEvent] = useState(null)
  const [message, setMessage] = useState('')

  const showEvents = useCallback((data) => {
    setEvents(Array.isArray(data) ? data : (data.events ?? []))
    setStatus('ok')
  }, [])

  const showError = useCallback((err) => {
    setError(err.message)
    setStatus('error')
  }, [])

  const loadEvents = useCallback(
    () => getMapEvents().then(showEvents).catch(showError),
    [showEvents, showError]
  )

  useEffect(() => {
    getMe().then(setUser).catch(() => setUser(null))
    getMapEvents().then(showEvents).catch(showError)
  }, [showEvents, showError])

  useEffect(() => {
    const hasPendingEmails = events.some(
      (item) =>
        item.announcement?.status === 'pending' &&
        Date.now() - new Date(item.announcement.created_at) < 2 * 60 * 1000
    )
    if (!hasPendingEmails) return undefined
    const timer = setTimeout(loadEvents, 5000)
    return () => clearTimeout(timer)
  }, [events, loadEvents])

  function handleRetry() {
    setStatus('loading')
    setError('')
    loadEvents()
  }

  function handleMapClick(latlng) {
    if (editingEvent) return // keep unsaved changes
    setMessage('')
    setNewPosition(latlng)
  }

  async function handleCreate(data) {
    await createMapEvent(data)
    setNewPosition(null)
    setMessage('Event added.')
    await loadEvents()
  }

  function handleEdit(event) {
    setMessage('')
    setNewPosition(null)
    setEditingEvent(event)
  }

  async function handleUpdate(data) {
    const updated = await updateMapEvent(editingEvent.id, data)
    setEvents((current) => current.map((item) => (item.id === updated.id ? updated : item)))
    setEditingEvent(null)
    setMessage('Event updated.')
  }

  async function handleDelete(id) {
    await deleteMapEvent(id)
    setEvents((current) => current.filter((item) => item.id !== id))
    setEditingEvent((current) => (current?.id === id ? null : current))
    setMessage('Event deleted.')
  }

  return (
    <div className="map-page">
      <header className="home-header">
        <a className="brand" href="/">
          <img className="logo" src={logo} alt="" />
          <h1>The Secret Society</h1>
        </a>
        {user ? (
          <UserMenu name={user.display_name} />
        ) : (
          <nav className="auth-links">
            <a href="/login">Log in</a>
            <a className="map-button" href="/register">Sign up</a>
          </nav>
        )}
      </header>

      <main className="map-area">
        <MapContainer center={WORLD_CENTER} zoom={WORLD_ZOOM} minZoom={2} scrollWheelZoom={true}>
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <MapClickHandler onClick={handleMapClick} />

          {events.map((event) => (
            <EventMarker key={event.id} event={event}>
              {/* 190px on top is free space for the opened participant list */}
              <Popup
                className="event-popup"
                minWidth={220}
                maxWidth={300}
                autoPanPaddingTopLeft={[5, 190]}
              >
                <EventPopup
                  event={event}
                  user={user}
                  onChange={loadEvents}
                  onEdit={handleEdit}
                  onDelete={handleDelete}
                />
              </Popup>
            </EventMarker>
          ))}

          {newPosition && <Marker position={newPosition} icon={pinIcon} opacity={0.6} alt="New event" />}
        </MapContainer>

        {status === 'loading' && <div className="map-status">Loading events...</div>}
        {status === 'error' && (
          <div className="map-status map-status-error" role="alert">
            Could not load events: {error}
            <button type="button" onClick={handleRetry}>Retry</button>
          </div>
        )}
        {status === 'ok' && !newPosition && !editingEvent && (
          <div className="map-status">{message || 'Click on the map to add an event.'}</div>
        )}

        {newPosition && (
          <aside className="map-panel" aria-label="New event">
            {user ? (
              <EventForm
                key={`${newPosition.lat},${newPosition.lng}`}
                position={newPosition}
                onSubmit={handleCreate}
                onCancel={() => setNewPosition(null)}
              />
            ) : (
              <div className="event-form">
                <h2>New event</h2>
                <p>
                  <a href="/login">Log in</a> to add events.
                </p>
                <button type="button" className="secondary" onClick={() => setNewPosition(null)}>
                  Close
                </button>
              </div>
            )}
          </aside>
        )}

        {editingEvent && (
          <aside className="map-panel" aria-label="Edit event">
            <EventForm
              key={editingEvent.id}
              event={editingEvent}
              position={{ lat: editingEvent.latitude, lng: editingEvent.longitude }}
              onSubmit={handleUpdate}
              onCancel={() => setEditingEvent(null)}
            />
          </aside>
        )}
      </main>
    </div>
  )
}
