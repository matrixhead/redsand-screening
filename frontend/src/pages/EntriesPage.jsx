import { useEffect, useState } from 'react'
import { createEntry, getEntryDataSchema, listEntries } from '../api'
import { kindValues, labelOf } from '../schema'

export default function EntriesPage() {
  const [entries, setEntries] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)
  const [kinds, setKinds] = useState([])
  const [quickKind, setQuickKind] = useState('')
  const [note, setNote] = useState('')
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listEntries(), getEntryDataSchema()])
      .then(([loadedEntries, schema]) => {
        if (!live) return
        setEntries(loadedEntries)
        setKinds(kindValues(schema))
      })
      .catch(() => {
        if (live) setError('Could not reach the server.')
      })
      .finally(() => {
        if (live) setLoading(false)
      })
    return () => {
      live = false
    }
  }, [])

  function addQuickEntry(event) {
    event.preventDefault()
    const text = note.trim()
    if (!text || !quickKind) return

    setSaving(true)
    setSaveError(null)
    createEntry({ data: { kind: quickKind, note: text } })
      .then((entry) => {
        // Same order as the list endpoint: newest first.
        setEntries((current) => [entry, ...current])
        setNote('')
      })
      .catch(() => setSaveError('Could not add the note. Try again.'))
      .finally(() => setSaving(false))
  }

  return (
    <main>
      <header className="bar">
        <h1>SwiftRoute Intake</h1>
        <div className="actions">
          <a className="button ghost" href="#/deliveries">
            Deliveries
          </a>
          <a className="button" href="#/new">
            New entry
          </a>
        </div>
      </header>

      {kinds.length > 0 && (
        <form className="panel quick" onSubmit={addQuickEntry}>
          <label className="field" htmlFor="quick-note">
            <span>Quick note</span>
            <textarea
              id="quick-note"
              rows={2}
              value={note}
              onChange={(e) => setNote(e.target.value)}
            />
          </label>
          <label className="field" htmlFor="quick-kind">
            <span>Kind</span>
            <select
              id="quick-kind"
              value={quickKind}
              onChange={(e) => setQuickKind(e.target.value)}
              required
            >
              <option value="" disabled>
                Choose…
              </option>
              {kinds.map((kind) => (
                <option key={kind} value={kind}>
                  {labelOf(kind)}
                </option>
              ))}
            </select>
          </label>
          <div className="actions">
            <button type="submit" disabled={saving || !note.trim() || !quickKind}>
              {saving ? 'Adding…' : 'Add'}
            </button>
          </div>
        </form>
      )}

      {saveError && <p role="alert">{saveError}</p>}

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && entries.length === 0 && <p>No entries yet.</p>}

      {entries.length > 0 && (
        <ul className="entries">
          {entries.map((entry) => (
            <li key={entry.id}>
              <a href={`#/entries/${entry.id}`}>
                {entry.data?.kind && (
                  <small>{labelOf(entry.data.kind)}</small>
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
