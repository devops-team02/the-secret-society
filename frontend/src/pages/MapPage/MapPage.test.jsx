import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, expect, test, vi } from 'vitest'
import MapPage from './MapPage'
import {
  deleteMapEvent, getEventParticipants, getMapEvents, getMe,
  joinMapEvent, leaveMapEvent, updateMapEvent,
} from '../../services/api'

vi.mock('../../services/api')

const author = { id: 'user-1', display_name: 'Author' }
const otherUser = { id: 'user-2', display_name: 'Other' }
const event = {
  id: 'event-1',
  title: 'Secret Meetup',
  description: 'At the old clocktower',
  latitude: 49.8419,
  longitude: 24.0315,
  event_date: '2027-01-15T18:30:00+00:00',
  created_by: author,
  participant_count: 2,
}

beforeEach(() => {
  vi.resetAllMocks()
  getMapEvents.mockResolvedValue({ events: [event] })
})

async function openEvent(user) {
  if (user) getMe.mockResolvedValue(user)
  else getMe.mockRejectedValue(new Error('not logged in'))
  render(<MapPage />)
  if (user) await screen.findByText(user.display_name)
  fireEvent.click(await screen.findByTitle(event.title))
  await screen.findByText(event.description)
}

const button = (name) => screen.getByRole('button', { name })
const queryButton = (name) => screen.queryByRole('button', { name })

test('a user can show and hide the participant list', async () => {
  getEventParticipants.mockResolvedValue({ participants: [author, otherUser] })
  await openEvent(otherUser)
  fireEvent.click(button(/Participants: 2/))
  expect(await screen.findByText(author.display_name)).toBeInTheDocument()
  expect(getEventParticipants).toHaveBeenCalledWith(event.id)
  fireEvent.click(button(/Participants: 2/))
  expect(screen.queryByText(author.display_name)).not.toBeInTheDocument()
})

test('joining and leaving refreshes the participant count', async () => {
  await openEvent(otherUser)
  getMapEvents.mockResolvedValueOnce({
    events: [{ ...event, is_joined: true, participant_count: 3 }],
  })
  fireEvent.click(button('Join Event'))
  expect(await screen.findByText(/Participants: 3/)).toBeInTheDocument()
  expect(joinMapEvent).toHaveBeenCalledWith(event.id)

  fireEvent.click(button('Leave Event'))
  expect(await screen.findByText(/Participants: 2/)).toBeInTheDocument()
  expect(leaveMapEvent).toHaveBeenCalledWith(event.id)
  expect(button('Join Event')).toBeEnabled()
})

test('retry loads events after a failed request', async () => {
  getMe.mockResolvedValue(otherUser)
  getMapEvents.mockRejectedValueOnce(new Error('Offline'))
  render(<MapPage />)
  fireEvent.click(await screen.findByText('Retry'))
  expect(await screen.findByTitle(event.title)).toBeInTheDocument()
  expect(queryButton('Retry')).not.toBeInTheDocument()
})

test('clicking an event shows its details', async () => {
  await openEvent(null)
  expect(screen.getByRole('heading', { name: event.title })).toBeInTheDocument()
  expect(screen.getByText('Participants: 2')).toBeInTheDocument()
})

test('the author sees Edit and Delete', async () => {
  await openEvent(author)
  expect(button('Edit')).toBeInTheDocument()
  expect(button('Delete')).toBeInTheDocument()
})

test.each([
  ['another user', otherUser],
  ['a guest', null],
])('%s does not see Edit and Delete', async (_, user) => {
  await openEvent(user)
  expect(queryButton('Edit')).not.toBeInTheDocument()
  expect(queryButton('Delete')).not.toBeInTheDocument()
})

test('an edit is shown on the map without reloading events', async () => {
  updateMapEvent.mockResolvedValue({ ...event, title: 'New title' })
  await openEvent(author)
  fireEvent.click(button('Edit'))
  expect(screen.getByLabelText('Description')).toHaveValue(event.description)
  fireEvent.change(screen.getByLabelText('Title'), { target: { value: 'New title' } })
  fireEvent.click(button('Save changes'))

  expect(await screen.findByRole('heading', { name: 'New title' })).toBeInTheDocument()
  expect(screen.getByTitle('New title')).toBeInTheDocument()
  expect(updateMapEvent).toHaveBeenCalledWith(
    event.id,
    expect.objectContaining({
      title: 'New title',
      description: event.description,
      eventDate: '2027-01-15T18:30:00.000Z',
    })
  )
  expect(queryButton('Save changes')).not.toBeInTheDocument()
  expect(getMapEvents).toHaveBeenCalledTimes(1)
})

test('a failed edit shows the error and keeps the changes', async () => {
  updateMapEvent.mockRejectedValue(new Error('title is required'))
  await openEvent(author)
  fireEvent.click(button('Edit'))
  fireEvent.change(screen.getByLabelText('Title'), { target: { value: 'My draft' } })
  fireEvent.click(button('Save changes'))

  expect(await screen.findByRole('alert')).toHaveTextContent('title is required')
  expect(screen.getByLabelText('Title')).toHaveValue('My draft')
})

test('deleting asks for confirmation, then removes the event', async () => {
  deleteMapEvent.mockResolvedValue({})
  await openEvent(author)
  fireEvent.click(button('Delete'))
  expect(screen.getByText(/Delete this event\?/)).toBeInTheDocument()
  expect(deleteMapEvent).not.toHaveBeenCalled()

  fireEvent.click(button('Yes, delete'))
  await waitFor(() => expect(screen.queryByTitle(event.title)).not.toBeInTheDocument())
  expect(deleteMapEvent).toHaveBeenCalledWith(event.id)
  expect(screen.getByText('Event deleted.')).toBeInTheDocument()
  expect(getMapEvents).toHaveBeenCalledTimes(1)
})

test('clicks inside the popup do not reach the map', async () => {
  await openEvent(author)
  const onMapClick = vi.fn()
  document.querySelector('.leaflet-container').addEventListener('click', onMapClick)
  fireEvent.click(button('Delete'))
  expect(onMapClick).not.toHaveBeenCalled()
})

test('cancelling the confirmation keeps the event', async () => {
  await openEvent(author)
  fireEvent.click(button('Delete'))
  fireEvent.click(button('Cancel'))
  expect(button('Delete')).toBeInTheDocument()
  expect(deleteMapEvent).not.toHaveBeenCalled()
})

test('a failed delete shows the error and keeps the event', async () => {
  deleteMapEvent.mockRejectedValue(new Error('Event not found'))
  await openEvent(author)
  fireEvent.click(button('Delete'))
  fireEvent.click(button('Yes, delete'))
  expect(await screen.findByRole('alert')).toHaveTextContent('Event not found')
  expect(screen.getByTitle(event.title)).toBeInTheDocument()
})

test('the author sees an error when announcement emails failed', async () => {
  getMapEvents.mockResolvedValue({
    events: [{ ...event, announcement: { status: 'failed', error: 'HTTP Error 500', created_at: '2026-12-30T10:00:00+00:00' } }],
  })
  await openEvent(author)
  expect(screen.getByText(/Announcement emails were not sent/)).toBeInTheDocument()
})

test('no email error when there is no failed announcement', async () => {
  await openEvent(author)
  expect(screen.queryByText(/Announcement emails were not sent/)).not.toBeInTheDocument()
})
