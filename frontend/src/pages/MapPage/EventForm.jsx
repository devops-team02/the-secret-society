import { useState } from 'react'

export default function EventForm({ position, onSubmit, onCancel }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [eventDate, setEventDate] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setSending(true)
    setError('')
    try {
      await onSubmit({
        title,
        description,
        latitude: Number(position.lat.toFixed(6)),
        longitude: Number(position.lng.toFixed(6)),
        eventDate: eventDate ? new Date(eventDate).toISOString() : null,
      })
    } catch (err) {
      setError(err.message)
      setSending(false)
    }
  }

  return (
    <form className="event-form" onSubmit={handleSubmit}>
      <h2>New event</h2>
      <p className="event-coords">
        {position.lat.toFixed(5)}, {position.lng.toFixed(5)}
      </p>
      <label>
        Title
        <input value={title} onChange={(e) => setTitle(e.target.value)} maxLength={150} required />
      </label>
      <label>
        Description
        <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={4} />
      </label>
      <label>
        Date
        <input type="datetime-local" value={eventDate} onChange={(e) => setEventDate(e.target.value)} />
      </label>
      {error && <p role="alert">{error}</p>}
      <div className="event-form-actions">
        <button type="button" className="secondary" onClick={onCancel} disabled={sending}>
          Cancel
        </button>
        <button type="submit" disabled={sending}>
          {sending ? 'Saving...' : 'Add event'}
        </button>
      </div>
    </form>
  )
}
