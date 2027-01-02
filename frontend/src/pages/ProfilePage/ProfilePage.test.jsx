import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import ProfilePage from './ProfilePage'

const user = { display_name: 'Ann', email: 'ann@test.com', rank: 'GOLD', wants_announcements: true }

beforeEach(async () => {
  document.cookie = 'csrftoken=test-token; path=/'
  vi.stubGlobal('fetch', vi.fn().mockResolvedValueOnce(Response.json(user)))
  render(<ProfilePage />)
  await screen.findByText(user.email)
})

afterEach(() => {
  document.cookie = 'csrftoken=; Max-Age=0; path=/'
  vi.unstubAllGlobals()
})

test('saves a changed name', async () => {
  fetch.mockResolvedValueOnce(Response.json({ ...user, display_name: 'Anna' }))
  fireEvent.click(screen.getByLabelText('Change name'))
  expect(screen.getByText('Save')).toBeDisabled()
  fireEvent.change(screen.getByLabelText('Name'), { target: { value: 'Anna' } })
  fireEvent.click(screen.getByText('Save'))

  expect(await screen.findByText('Name updated.')).toBeInTheDocument()
  expect(screen.getByText('Anna')).toBeInTheDocument()
  expect(JSON.parse(fetch.mock.lastCall[1].body)).toEqual({ display_name: 'Anna' })
})

test('a rejected name can be cancelled without changing the profile', async () => {
  fetch.mockResolvedValueOnce(Response.json({ error: 'Name taken' }, { status: 409 }))
  fireEvent.click(screen.getByLabelText('Change name'))
  fireEvent.change(screen.getByLabelText('Name'), { target: { value: 'Bob' } })
  fireEvent.click(screen.getByText('Save'))
  expect(await screen.findByRole('alert')).toHaveTextContent('Name taken')
  fireEvent.click(screen.getByText('Cancel'))
  expect(screen.getByText('Ann')).toBeInTheDocument()
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
})

test('turns off event emails', async () => {
  fetch.mockResolvedValueOnce(Response.json({ ...user, wants_announcements: false }))
  const toggle = screen.getByRole('switch')
  expect(toggle).toBeChecked()
  fireEvent.click(toggle)
  await waitFor(() => expect(toggle).not.toBeChecked())
  expect(JSON.parse(fetch.mock.lastCall[1].body)).toEqual({ wants_announcements: false })
})

test('keeps the subscription when the server cannot be reached', async () => {
  fetch.mockRejectedValueOnce(new Error('offline'))
  fireEvent.click(screen.getByRole('switch'))
  expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server')
  expect(screen.getByRole('switch')).toBeChecked()
})

test('uploads and removes an avatar', async () => {
  const file = new File(['photo'], 'ann.png', { type: 'image/png' })
  fetch.mockResolvedValueOnce(Response.json({ ...user, avatar_url: '/ann.png' }))
  fireEvent.change(screen.getByLabelText('Change avatar'), { target: { files: [file] } })
  expect(await screen.findByRole('img')).toHaveAttribute('src', '/ann.png')
  expect(fetch.mock.lastCall[1].body.get('avatar')).toBe(file)

  fetch.mockResolvedValueOnce(Response.json(user))
  fireEvent.click(screen.getByText('Remove'))
  await waitFor(() => expect(screen.queryByRole('img')).not.toBeInTheDocument())
  expect(fetch.mock.lastCall[1].method).toBe('DELETE')
})
