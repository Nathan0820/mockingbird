import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import ApiKeyPanel from './ApiKeyPanel.tsx'
import { getApiKey, saveApiKey } from './apiKey.ts'

const KEY = 'sk-ant-api03-FAKE-KEY-FOR-TESTS'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
  sessionStorage.clear()
})

function enterKey(key: string, respond: () => Response) {
  const fetch = vi.fn<typeof globalThis.fetch>(async () => respond())
  vi.stubGlobal('fetch', fetch)
  render(<ApiKeyPanel />)
  fireEvent.change(screen.getByLabelText('Claude API key', { selector: 'input' }), { target: { value: key } })
  fireEvent.click(screen.getByRole('button', { name: 'Check and use key' }))
  return fetch
}

test('a working key is kept in this tab only, and can be forgotten', async () => {
  const fetch = enterKey(`  ${KEY}\n`, () => new Response(null, { status: 204 }))
  fireEvent.click(await screen.findByRole('button', { name: 'Forget key' }))

  expect(fetch.mock.calls[0][1]?.headers).toEqual({ Authorization: `Bearer ${KEY}` })
  expect(getApiKey()).toBeNull()
  expect(localStorage.length).toBe(0)
  expect(document.cookie).toBe('')
  expect(document.body.innerHTML).not.toContain(KEY)
  expect(screen.getByLabelText('Claude API key', { selector: 'input' })).toHaveProperty('value', '')
})

test('a key from earlier in this tab is still ready after a refresh', () => {
  saveApiKey(KEY)
  render(<ApiKeyPanel />)
  expect(screen.getByText('Your Claude API key is ready.')).toBeTruthy()
})

test('a rejected key shows the advice, is not kept, and can be corrected', async () => {
  enterKey(KEY, () => Response.json({ detail: 'This key is wrong.' }, { status: 400 }))
  expect((await screen.findByRole('alert')).textContent).toBe('This key is wrong.')
  expect(getApiKey()).toBeNull()
  expect(screen.getByLabelText('Claude API key', { selector: 'input' })).toHaveProperty('value', KEY)
})

test('a server that is down gets its own message', async () => {
  enterKey(KEY, () => new Response('Bad gateway', { status: 502 }))
  expect((await screen.findByRole('alert')).textContent).toContain("Can't reach the server")
})

test('a shortened key is caught before it is sent', async () => {
  const fetch = enterKey('sk-ant-api03…', () => new Response(null, { status: 204 }))
  expect((await screen.findByRole('alert')).textContent).toContain('Copy all of it')
  expect(fetch).not.toHaveBeenCalled()
})
