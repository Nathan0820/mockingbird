import { useEffect, useState } from 'react'
import ApiKeyPanel from './ApiKeyPanel.tsx'

export default function App() {
  const [status, setStatus] = useState('Loading…')
  const [signedIn, setSignedIn] = useState(false)

  useEffect(() => {
    async function loadUser() {
      try {
        const response = await fetch('/api/me')
        if (response.status === 401) return setStatus('You are signed out.')
        if (!response.ok) throw new Error(`Server answered ${response.status}`)
        const user: { name: string } = await response.json()
        setStatus(`Signed in as ${user.name}`)
        setSignedIn(true)
      } catch {
        setStatus("Can't reach the server. Check that it is running, then refresh.")
      }
    }
    void loadUser()
  }, [])

  return (
    <main>
      <h1>Mockingbird</h1>
      <p role="status">{status}</p>
      {signedIn && <ApiKeyPanel />}
    </main>
  )
}
