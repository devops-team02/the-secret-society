import { useState } from 'react'

// datetime-local inputs need local time as YYYY-MM-DDTHH:mm
function toInputDate(value) {
  if (!value) return ''
  const date = new Date(value)
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  return local.toISOString().slice(0, 16)
}

// Pass `event` to edit an existing event; without it the form creates one.
export default function EventForm({ event, position, onSubmit, onCancel }) {
  const [title, setTitle] = useState(event?.title ?? '')
  const [description, setDescription] = useState(event?.description ?? '')
  const [eventDate, setEventDate] = useState(toInputDate(event?.event_date))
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
      <h2>{event ? 'Edit event' : 'New event'}</h2>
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
          {sending ? 'Saving...' : event ? 'Save changes' : 'Add event'}
        </button>
      </div>
    </form>
  )
}
