import { useEffect, useState } from 'react'
import { createEntry, getEntryDataSchema, listEntries } from '../api'
import { kindValues } from '../schema'

export default function EntriesPage() {
  const [entries, setEntries] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)
  const [noteOnlyKind, setNoteOnlyKind] = useState(null)
  const [note, setNote] = useState('')
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listEntries(), getEntryDataSchema()])
      .then(([loadedEntries, schema]) => {
        if (!live) return
        setEntries(loadedEntries)
        // A kind with no branch of its own holds nothing but the note.
        setNoteOnlyKind(
          kindValues(schema).find((kind) => !schema.properties?.[kind]) ?? null,
        )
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
    if (!text) return

    setSaving(true)
    setSaveError(null)
    createEntry({ data: { kind: noteOnlyKind, note: text } })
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
        <a className="button" href="#/new">
          New entry
        </a>
      </header>

      {noteOnlyKind && (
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
          <div className="actions">
            <button type="submit" disabled={saving || !note.trim()}>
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
                {entry.data?.kind && entry.data.kind !== noteOnlyKind && (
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
