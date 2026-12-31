import { type FormEvent, useState } from 'react'
import { checkApiKey, forgetApiKey, getApiKey, saveApiKey } from './apiKey.ts'

export default function ApiKeyPanel() {
  const [ready, setReady] = useState(() => getApiKey() !== null)
  const [draft, setDraft] = useState('')
  const [checking, setChecking] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (checking) return
    const key = draft.trim()
    setChecking(true)
    setProblem(null)
    const found = await checkApiKey(key)
    setChecking(false)
    setProblem(found)
    if (found) return
    saveApiKey(key)
    setDraft('')
    setReady(true)
  }

  function forget() {
    forgetApiKey()
    setReady(false)
  }

  if (ready) {
    return (
      <section aria-label="Claude API key">
        <p>Your Claude API key is ready.</p>
        <button type="button" onClick={forget}>
          Forget key
        </button>
      </section>
    )
  }

  return (
    <form onSubmit={submit} aria-label="Claude API key">
      <label htmlFor="api-key">Claude API key</label>
      <input
        id="api-key"
        type="password"
        autoComplete="off"
        spellCheck={false}
        required
        value={draft}
        onChange={(event) => setDraft(event.target.value)}
        aria-describedby="api-key-help"
      />
      <button type="submit">{checking ? 'Checking…' : 'Check and use key'}</button>
      <p id="api-key-help">
        Create one in the{' '}
        <a href="https://platform.claude.com/keys/api-keys" target="_blank" rel="noreferrer">
          Claude Console
        </a>
        , for a single workspace. It stays in this tab until you close it. Our server passes it to Claude and never saves
        it.
      </p>
      {problem && <p role="alert">{problem}</p>}
    </form>
  )
}
