import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App.tsx'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

test.each([
  ['the signed-in user', () => Response.json({ id: 1, name: 'Local user' }), 'Signed in as Local user'],
  ['a signed-out visitor', () => new Response(null, { status: 401 }), 'You are signed out.'],
  ['a server error', () => new Response(null, { status: 502 }), /Can't reach the server/],
])('shows %s', async (_name, respond, expected) => {
  vi.stubGlobal('fetch', vi.fn(async () => respond()))
  render(<App />)
  expect(await screen.findByText(expected)).toBeTruthy()
})
