const STORAGE_KEY = 'claude-api-key'

// This tab only: sessionStorage is cleared when the tab closes.
export const getApiKey = () => sessionStorage.getItem(STORAGE_KEY)
export const saveApiKey = (key: string) => sessionStorage.setItem(STORAGE_KEY, key)
export const forgetApiKey = () => sessionStorage.removeItem(STORAGE_KEY)

/** Returns what is wrong with the key, or null if it works. */
export async function checkApiKey(key: string): Promise<string | null> {
  // The browser refuses to send some characters, such as the "…" in a shortened key.
  if (!/^[!-~]+$/.test(key)) return "That doesn't look like a Claude API key. Copy all of it and try again."
  try {
    const response = await fetch('/api/key/check', {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}` },
    })
    if (response.ok) return null
    const { detail } = await response.json()
    if (typeof detail === 'string') return detail
  } catch {
    // No answer, or one that isn't ours: same advice as below.
  }
  return "Can't reach the server. Check that it is running, then try again."
}
