import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import HomePage from './HomePage'

test('renders home page', () => {
  render(<HomePage />)
  expect(screen.getByText('The Secret Society')).toBeInTheDocument()
})
