import { useEffect, useState } from 'react'
import {
  listFieldReports,
  listRouteMessages,
  updateRouteMessage,
} from '../api'
import { when } from '../format'
import { navigate } from '../router'
import { SEED_KEY } from './EntriesPage'
import Shell from '../Shell'

const TABS = [
  { id: 'reports', label: 'Field reports' },
  { id: 'outbound', label: 'Outbound' },
]

const TAB_KEY = 'swiftroute:driver-tab'

// Coming back from a message page should land on the list it came from.
function readTab() {
  return sessionStorage.getItem(TAB_KEY) === 'outbound' ? 'outbound' : 'reports'
}

// A draft message can go straight out from the list; sent ones only read.
function RouteMessageRow({ message, onUpdated }) {
  const [sending, setSending] = useState(false)
  const [error, setError] = useState(null)

  function send() {
    setSending(true)
    setError(null)
    updateRouteMessage(message.id, { sent: true })
      .then(onUpdated)
      .catch((failure) =>
        setError(
          failure?.status === 409
            ? 'This message has already been sent.'
            : 'Could not send the message. Try again.',
        ),
      )
      .finally(() => setSending(false))
  }

  const body = (
    <>
      <small>
        Route {message.route_id} · {message.contact} ·{' '}
        {message.sent ? 'Sent' : 'Draft'}
      </small>
      <span>{message.msg}</span>
      {error && (
        <small className="row-error" role="alert">
          {error}
        </small>
      )}
      <time className="stamp" dateTime={message.created_at}>
        {when(message.created_at)}
      </time>
    </>
  )

  return (
    <li className="outbound">
      <a className="entry-body" href={`#/driver-messages/${message.id}`}>
        {body}
      </a>
      {!message.sent && (
        <div className="entry-actions">
          <button
            type="button"
            className="send"
            disabled={sending}
            onClick={send}
          >
            {sending ? 'Sending…' : 'Send'}
          </button>
        </div>
      )}
    </li>
  )
}

// Driver contact in one place: what drivers report in, and what goes out.
export default function DriverMessagesPage() {
  const [tab, setTab] = useState(readTab)
  const [reports, setReports] = useState([])
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listFieldReports(), listRouteMessages()])
      .then(([loadedReports, loadedMessages]) => {
        if (!live) return
        setReports(loadedReports)
        setMessages(loadedMessages)
      })
      .catch(() => {
        if (live) setError('Could not load driver messages.')
      })
      .finally(() => {
        if (live) setLoading(false)
      })
    return () => {
      live = false
    }
  }, [])

  function chooseTab(id) {
    setTab(id)
    sessionStorage.setItem(TAB_KEY, id)
  }

  // A message sent from the list comes back stored, so the row turns read-only.
  function replaceMessage(updated) {
    setMessages((current) =>
      current.map((message) => (message.id === updated.id ? updated : message)),
    )
  }

  // Hand the raw report to the entry form. Nothing is saved or deleted here.
  function openInForm(report) {
    sessionStorage.setItem(
      SEED_KEY,
      JSON.stringify({
        kind: 'field_update',
        note: report.msg,
        source: 'report',
        id: report.id,
        driverId: report.driver_id,
      }),
    )
    navigate('/new')
  }

  return (
    <Shell>
      <header className="page-head">
        <h1>Driver messages</h1>
        <p className="hint">What drivers report in, and what is going out to them.</p>
      </header>

      <div className="subtabs" role="tablist" aria-label="Driver messages">
        {TABS.map((entry) => (
          <button
            key={entry.id}
            type="button"
            role="tab"
            id={`driver-${entry.id}-tab`}
            aria-selected={tab === entry.id}
            aria-controls={`driver-${entry.id}`}
            onClick={() => chooseTab(entry.id)}
          >
            {entry.label}
          </button>
        ))}
      </div>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && tab === 'reports' && (
        <section
          className="panel"
          id="driver-reports"
          role="tabpanel"
          aria-labelledby="driver-reports-tab"
        >
          {reports.length === 0 ? (
            <p>No field reports yet.</p>
          ) : (
            <ul className="entries">
              {reports.map((report) => (
                <li key={report.id} className="outbound">
                  <div className="entry-body">
                    <small>
                      Driver {report.driver_id} · {when(report.created_at)}
                    </small>
                    <span>{report.msg}</span>
                  </div>
                  <div className="entry-actions">
                    <button type="button" onClick={() => openInForm(report)}>
                      Make entry
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {!loading && !error && tab === 'outbound' && (
        <section
          className="panel"
          id="driver-outbound"
          role="tabpanel"
          aria-labelledby="driver-outbound-tab"
        >
          <div className="panel-bar">
            <a className="button" href="#/driver-messages/new">
              New message
            </a>
          </div>

          {messages.length === 0 ? (
            <p>No driver messages yet.</p>
          ) : (
            <ul className="entries">
              {messages.map((message) => (
                <RouteMessageRow
                  key={message.id}
                  message={message}
                  onUpdated={replaceMessage}
                />
              ))}
            </ul>
          )}
        </section>
      )}
    </Shell>
  )
}
