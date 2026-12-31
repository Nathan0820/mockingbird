import { useEffect, useState } from 'react'

export default function App() {
  const [status, setStatus] = useState('Loading…')

  useEffect(() => {
    async function loadUser() {
      try {
        const response = await fetch('/api/me')
        if (response.status === 401) return setStatus('You are signed out.')
        if (!response.ok) throw new Error(`Server answered ${response.status}`)
        const user: { name: string } = await response.json()
        setStatus(`Signed in as ${user.name}`)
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
    </main>
  )
}
