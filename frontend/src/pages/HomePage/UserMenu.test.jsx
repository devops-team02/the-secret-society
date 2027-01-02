import { fireEvent, render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import UserMenu from './UserMenu'

test('Escape closes the menu and returns focus to the button', () => {
  render(<UserMenu name="Ann" />)
  const button = screen.getByRole('button', { name: 'Ann, user menu' })
  fireEvent.click(button)
  const profile = screen.getByRole('link', { name: 'Profile' })
  expect(profile).toHaveAttribute('href', '/profile')
  profile.focus()
  fireEvent.keyDown(profile, { key: 'Escape' })
  expect(profile).not.toBeVisible()
  expect(button).toHaveFocus()
})

test('clicking outside closes the menu', () => {
  render(<UserMenu name="Ann" />)
  const button = screen.getByRole('button', { name: 'Ann, user menu' })
  fireEvent.click(button)
  expect(button).toHaveAttribute('aria-expanded', 'true')
  fireEvent.pointerDown(document.body)
  expect(button).toHaveAttribute('aria-expanded', 'false')
})
