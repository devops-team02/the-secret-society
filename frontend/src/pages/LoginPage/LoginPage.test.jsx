import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import LoginPage from './LoginPage'

afterEach(() => {
  document.cookie = 'csrftoken=; Max-Age=0; path=/'
  vi.unstubAllGlobals()
})

test('shows the login error and lets the user try again', async () => {
  document.cookie = 'csrftoken=test-token; path=/'
  const fetch = vi.fn().mockResolvedValue(Response.json({ error: 'Wrong password' }, { status: 401 }))
  vi.stubGlobal('fetch', fetch)
  render(<LoginPage />)
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'ann@test.com' } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'wrong' } })
  fireEvent.click(screen.getByRole('button', { name: 'Log in' }))

  expect(screen.getByText('Logging in...')).toBeDisabled()
  expect(await screen.findByRole('alert')).toHaveTextContent('Wrong password')
  expect(screen.getByText('Log in')).toBeEnabled()
  expect(fetch).toHaveBeenCalledWith(expect.stringMatching(/\/api\/auth\/login\/$/), expect.objectContaining({
    method: 'POST',
    body: JSON.stringify({ email: 'ann@test.com', password: 'wrong' }),
  }))
})
