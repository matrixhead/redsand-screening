import { useEffect, useState } from 'react'
import { createEntry, getEntry, getEntryDataSchema, updateEntry } from '../api'
import { navigate } from '../router'
import SchemaForm from '../SchemaForm'

// One page for both jobs: `entryId` set means edit, absent means new.
export default function EntryFormPage({ entryId }) {
  const [schema, setSchema] = useState(null)
  const [entry, setEntry] = useState(null)
  const [loadError, setLoadError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)

  // The form is drawn from the schema, so the page cannot render without it.
  useEffect(() => {
    let live = true
    Promise.all([
      getEntryDataSchema(),
      entryId ? getEntry(entryId) : Promise.resolve(null),
    ])
      .then(([loadedSchema, loadedEntry]) => {
        if (!live) return
        setSchema(loadedSchema)
        setEntry(loadedEntry)
      })
      .catch((error) => {
        if (!live) return
        setLoadError(error.status === 404 ? 'Entry not found.' : 'Could not load the form.')
      })
    return () => {
      live = false
    }
  }, [entryId, attempt])

  function retry() {
    setLoadError(null)
    setAttempt((count) => count + 1)
  }

  function save(payload) {
    setSaving(true)
    setSaveError(null)
    const action = entryId ? updateEntry(entryId, payload) : createEntry(payload)
    action
      .then(() => navigate('/'))
      .catch(() => setSaveError('Could not save. Try again.'))
      .finally(() => setSaving(false))
  }

  return (
    <main>
      <header className="bar">
        <h1>{entryId ? 'Edit entry' : 'New entry'}</h1>
        <a className="button ghost" href="#/">
          Back
        </a>
      </header>

      {schema && (
        <SchemaForm
          schema={schema}
          entry={entry}
          saving={saving}
          error={saveError}
          onSubmit={save}
          onCancel={() => navigate('/')}
        />
      )}

      {!schema && (
        <p role="alert">
          {loadError ?? 'Loading form…'}{' '}
          {loadError && (
            <button type="button" className="link" onClick={retry}>
              Retry
            </button>
          )}
        </p>
      )}
    </main>
  )
}
