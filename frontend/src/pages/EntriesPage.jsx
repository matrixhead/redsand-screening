import { useEffect, useState } from 'react'
import {
  createEntry,
  getEntryDataSchema,
  listCustomerEnquiries,
  listEntries,
  listFieldReports,
} from '../api'
import Shell from '../Shell'
import { navigate } from '../router'
import { kindValues, labelOf } from '../schema'

// The feed hands a raw item to the form through this key; nothing is written
// until the operator saves there.
export const SEED_KEY = 'swiftroute:seed'

function Feed({ title, loading, error, children }) {
  return (
    <section className="panel feed">
      <h2>{title}</h2>
      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && children}
    </section>
  )
}

export default function EntriesPage() {
  const [entries, setEntries] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)
  const [kinds, setKinds] = useState([])
  const [kindLabel, setKindLabel] = useState('Entry type')
  const [quickKind, setQuickKind] = useState('')
  const [note, setNote] = useState('')
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)
  const [reports, setReports] = useState([])
  const [enquiries, setEnquiries] = useState([])
  const [feedsLoading, setFeedsLoading] = useState(true)
  const [feedsError, setFeedsError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listEntries(), getEntryDataSchema()])
      .then(([loadedEntries, schema]) => {
        if (!live) return
        setEntries(loadedEntries)
        setKinds(kindValues(schema))
        // The schema names the field, so the label here cannot drift from it.
        setKindLabel(labelOf('kind', schema.properties?.kind))
      })
      .catch(() => {
        if (live) setError('Could not reach the server.')
      })
      .finally(() => {
        if (live) setLoading(false)
      })

    Promise.all([listFieldReports(), listCustomerEnquiries()])
      .then(([loadedReports, loadedEnquiries]) => {
        if (!live) return
        setReports(loadedReports)
        setEnquiries(loadedEnquiries)
      })
      .catch(() => {
        if (live) setFeedsError('Could not load the inbox.')
      })
      .finally(() => {
        if (live) setFeedsLoading(false)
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
    createEntry({ data: { kind: quickKind, note: text }, draft: true })
      .then((entry) => {
        // Same order as the list endpoint: newest first.
        setEntries((current) => [entry, ...current])
        setNote('')
      })
      .catch(() => setSaveError('Could not add the note. Try again.'))
      .finally(() => setSaving(false))
  }

  // Hand the raw item to the entry form. Nothing is saved or deleted here.
  function openInForm(kind, note, source, id, driverId = null) {
    sessionStorage.setItem(
      SEED_KEY,
      JSON.stringify({ kind, note, source, id, driverId }),
    )
    navigate('/new')
  }

  return (
    <Shell fill>
      <header className="page-head">
        <h1>Intake</h1>
        <p className="hint">Capture what came in, then turn it into an entry.</p>
      </header>
      <div className="home">
        <section className="home-main">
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
                <span>{kindLabel}</span>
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
                  {saving ? 'Saving…' : 'Save note'}
                </button>
              </div>
            </form>
          )}

          {saveError && <p role="alert">{saveError}</p>}

          <section className="panel list-panel" aria-label="Entries">
            <h2 className="section-title">Entries</h2>
            {loading && <p>Loading…</p>}
            {error && <p role="alert">{error}</p>}

            {!loading && !error && entries.length === 0 && <p>No entries yet.</p>}

            {entries.length > 0 && (
              <ul className="entries">
                {entries.map((entry) => (
                  <li key={entry.id}>
                    <a href={`#/entries/${entry.id}`}>
                      <small>
                        {[entry.data?.kind && labelOf(entry.data.kind), entry.draft && 'Draft']
                          .filter(Boolean)
                          .join(' · ')}
                      </small>
                      <span>{entry.data?.note || <em>No note</em>}</span>
                    </a>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </section>

        <aside className="home-side" aria-label="Inbox">
          <Feed title="Driver inbox" loading={feedsLoading} error={feedsError}>
            {reports.length === 0 ? (
              <p>No driver messages yet.</p>
            ) : (
              <ul className="feed">
                {reports.map((report) => (
                  <li key={report.id}>
                    <small>Driver {report.driver_id}</small>
                    <span>{report.msg}</span>
                    <button
                      type="button"
                      onClick={() =>
                        openInForm(
                          'field_update',
                          report.msg,
                          'report',
                          report.id,
                          report.driver_id,
                        )
                      }
                    >
                      Start entry
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </Feed>

          <Feed
            title="Customer inbox"
            loading={feedsLoading}
            error={feedsError}
          >
            {enquiries.length === 0 ? (
              <p>No customer enquiries yet.</p>
            ) : (
              <ul className="feed">
                {enquiries.map((enquiry) => (
                  <li key={enquiry.pk}>
                    <span>{enquiry.msg}</span>
                    <button
                      type="button"
                      onClick={() =>
                        openInForm('customer_ticket', enquiry.msg, 'enquiry', enquiry.pk)
                      }
                    >
                      Start entry
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </Feed>
        </aside>
      </div>
    </Shell>
  )
}
