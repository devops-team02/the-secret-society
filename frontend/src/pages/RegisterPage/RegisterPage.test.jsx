import { fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import RegisterPage from './RegisterPage'

afterEach(() => {
  document.cookie = 'csrftoken=; Max-Age=0; path=/'
  vi.unstubAllGlobals()
})

function submitRegistration(response) {
  document.cookie = 'csrftoken=test-token; path=/'
  const fetch = vi.fn().mockResolvedValue(response)
  vi.stubGlobal('fetch', fetch)
  render(<RegisterPage />)
  fireEvent.change(screen.getByLabelText('Name'), { target: { value: 'Ann' } })
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'ann@test.com' } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'test-pass' } })
  fireEvent.click(screen.getByText('Sign up'))
  return fetch
}

test('sends the display name and shows where the confirmation link was sent', async () => {
  const fetch = submitRegistration(Response.json({}, { status: 201 }))
  expect(await screen.findByText(/confirmation link to ann@test.com/)).toBeInTheDocument()
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    display_name: 'Ann', email: 'ann@test.com', password: 'test-pass',
  })
})

test('offers login when the email is already registered', async () => {
  submitRegistration(Response.json({ error: 'Already registered', code: 'email_exists' }, { status: 409 }))
  const alert = await screen.findByRole('alert')
  expect(alert).toHaveTextContent('Already registered')
  expect(within(alert).getByRole('link')).toHaveAttribute('href', '/login')
  expect(screen.getByText('Sign up')).toBeEnabled()
})
