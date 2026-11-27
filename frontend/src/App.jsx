import { useEffect, useState } from 'react'
import { listEntries } from './api'

function App() {
  const [entries, setEntries] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listEntries()
      .then(setEntries)
      .catch(() => setError('Could not reach the server.'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <main>
      <h1>SwiftRoute Intake</h1>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && entries.length === 0 && <p>No entries yet.</p>}

      {entries.length > 0 && (
        <ul>
          {entries.map((entry) => (
            <li key={entry.id}>
              {entry.note || <em>No note</em>}
            </li>
          ))}
        </ul>
      )}
    </main>
  )
}

export default App
