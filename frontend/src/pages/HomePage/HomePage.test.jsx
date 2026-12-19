import { render, screen } from '@testing-library/react'
import { vi, expect, test } from 'vitest'
import HomePage from './HomePage'

vi.mock('../../services/api', () => ({
  checkBackendHealth: vi.fn().mockResolvedValue({ status: 'ok' }),
}))

test('renders home page and backend status', async () => {
  render(<HomePage />)
  expect(screen.getByText('The Secret Society')).toBeInTheDocument()
  expect(screen.getByText('Map Events')).toBeInTheDocument()
  expect(await screen.findByText('Backend status: Connected')).toBeInTheDocument()
})
