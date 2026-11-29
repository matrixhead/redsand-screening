import { useEffect, useState } from 'react'
import {
  createEntry,
  deleteCustomerEnquiry,
  deleteFieldReport,
  getEntry,
  getEntryDataSchema,
  updateEntry,
} from '../api'
import { navigate } from '../router'
import { SEED_KEY } from './EntriesPage'
import SchemaForm from '../SchemaForm'
import Shell from '../Shell'

// A raw feed item waits here until the operator saves or leaves the form.
function readSeed(entryId) {
  if (entryId) return null
  try {
    return JSON.parse(sessionStorage.getItem(SEED_KEY) || 'null')
  } catch {
    return null
  }
}

// One page for both jobs: `entryId` set means edit, absent means new.
export default function EntryFormPage({ entryId }) {
  const [seed] = useState(() => readSeed(entryId))
  const [schema, setSchema] = useState(null)
  const [entry, setEntry] = useState(null)
  const [loadError, setLoadError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)

  // Leaving without saving drops the hand-off, so the next new entry starts blank.
  useEffect(
    () => () => {
      sessionStorage.removeItem(SEED_KEY)
    },
    [],
  )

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
      .then(() => {
        // The raw row leaves the inbox only after the entry is safely saved.
        // If that delete fails the entry still stands, so let the row be.
        if (seed?.source === 'report') {
          return deleteFieldReport(seed.id).catch(() => null)
        }
        if (seed?.source === 'enquiry') {
          return deleteCustomerEnquiry(seed.id).catch(() => null)
        }
        return null
      })
      .then(() => navigate('/'))
      .catch((error) =>
        setSaveError(
          error?.status === 409
            ? 'This entry is processed and cannot be edited.'
            : 'Could not save. Try again.',
        ),
      )
      .finally(() => setSaving(false))
  }

  // A quick note stays open until the form is saved; then it is final.
  const readOnly = Boolean(entry && !entry.draft)

  return (
    <Shell
      narrow
      actions={
        <a className="button ghost" href="#/">
          Back
        </a>
      }
    >
      <header className="page-head">
        <h1>{entryId ? (readOnly ? 'Processed entry' : 'Edit entry') : 'New entry'}</h1>
      </header>

      {schema && (
        <SchemaForm
          schema={schema}
          entry={
            entry ??
            (seed
              ? {
                  data: {
                    kind: seed.kind,
                    note: seed.note,
                    // A raw report already knows which driver filed it.
                    ...(seed.source === 'report' && seed.driverId
                      ? { field_update: { driver: `Driver ${seed.driverId}` } }
                      : {}),
                  },
                }
              : null)
          }
          saving={saving}
          error={saveError}
          onSubmit={save}
          onCancel={() => navigate('/')}
          readOnly={readOnly}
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
    </Shell>
  )
}
