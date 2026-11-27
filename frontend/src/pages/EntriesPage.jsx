import { useEffect, useState } from 'react'
import { listEntries } from '../api'

export default function EntriesPage() {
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
      <header className="bar">
        <h1>SwiftRoute Intake</h1>
        <a className="button" href="#/new">
          New entry
        </a>
      </header>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && entries.length === 0 && <p>No entries yet.</p>}

      {entries.length > 0 && (
        <ul className="entries">
          {entries.map((entry) => (
            <li key={entry.id}>
              <a href={`#/entries/${entry.id}`}>
                {entry.data?.kind && entry.data.kind !== 'unstructured' && (
                  <small>{entry.data.kind.replaceAll('_', ' ')}</small>
                )}
                <span>{entry.data?.note || <em>No note</em>}</span>
              </a>
            </li>
          ))}
        </ul>
      )}
    </main>
  )
}
