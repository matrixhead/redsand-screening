import { useEffect, useState } from 'react'
import {
  listCustomerEnquiries,
  listFieldReports,
  listOutboundMessages,
  listRouteMessages,
  updateOutboundMessage,
  updateRouteMessage,
} from '../api'
import { when } from '../format'
import { navigate } from '../router'
import { SEED_KEY } from './EntriesPage'
import Shell from '../Shell'

// One tab, two streams, and each stream's two directions. Drivers and customers
// keep their own sub-tab so a driver report never sits among customer enquiries,
// and Inbox and Outbound keep their own so neither list crowds the other.
const STREAMS = [
  { id: 'drivers', label: 'Drivers' },
  { id: 'customers', label: 'Customers' },
]

const VIEWS = [
  { id: 'inbox', label: 'Inbox' },
  { id: 'outbound', label: 'Outbound' },
]

const STREAM_KEY = 'swiftroute:messages-stream'
const VIEW_KEY = 'swiftroute:messages-view'

// Coming back from a message page lands on the list it came from.
function readStream() {
  return sessionStorage.getItem(STREAM_KEY) === 'customers'
    ? 'customers'
    : 'drivers'
}

function readView() {
  return sessionStorage.getItem(VIEW_KEY) === 'outbound' ? 'outbound' : 'inbox'
}

// The panel for one list, with its role wired to the sub-tab that selects it.
function FeedPanel({ id, action, empty, rows, render }) {
  return (
    <div id={id} role="tabpanel" aria-labelledby={`${id}-tab`}>
      <section className="panel">
        {action}
        {rows.length === 0 ? (
          <p>{empty}</p>
        ) : (
          <ul className="entries">{rows.map(render)}</ul>
        )}
      </section>
    </div>
  )
}

// An incoming item; Start entry hands it to the form and nothing is saved here.
function InboxRow({ eyebrow, text, onStart }) {
  return (
    <li className="outbound">
      <div className="entry-body">
        <small>{eyebrow}</small>
        <span>{text}</span>
      </div>
      <div className="entry-actions">
        <button type="button" onClick={onStart}>
          Start entry
        </button>
      </div>
    </li>
  )
}

// A draft can go straight out from the list; sent ones only read.
function OutboundRow({ href, eyebrow, message, onSend, onUpdated }) {
  const [sending, setSending] = useState(false)
  const [error, setError] = useState(null)

  function send() {
    setSending(true)
    setError(null)
    onSend()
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

  return (
    <li className="outbound">
      <a className="entry-body" href={href}>
        <small>
          {eyebrow} · {message.contact} · {message.sent ? 'Sent' : 'Draft'}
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

export default function MessagesPage() {
  const [stream, setStream] = useState(readStream)
  const [view, setView] = useState(readView)
  const [reports, setReports] = useState([])
  const [enquiries, setEnquiries] = useState([])
  const [routeMessages, setRouteMessages] = useState([])
  const [outbound, setOutbound] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // All four lists load once: switching sub-tabs is a view change, not a reload.
  useEffect(() => {
    let live = true
    Promise.all([
      listFieldReports(),
      listCustomerEnquiries(),
      listRouteMessages(),
      listOutboundMessages(),
    ])
      .then(([loadedReports, loadedEnquiries, loadedRoute, loadedOutbound]) => {
        if (!live) return
        setReports(loadedReports)
        setEnquiries(loadedEnquiries)
        setRouteMessages(loadedRoute)
        setOutbound(loadedOutbound)
      })
      .catch(() => {
        if (live) setError('Could not load messages.')
      })
      .finally(() => {
        if (live) setLoading(false)
      })
    return () => {
      live = false
    }
  }, [])

  function chooseStream(id) {
    setStream(id)
    sessionStorage.setItem(STREAM_KEY, id)
  }

  function chooseView(id) {
    setView(id)
    sessionStorage.setItem(VIEW_KEY, id)
  }

  // Hand the raw item to the entry form. Nothing is saved or deleted here.
  function openInForm(kind, note, source, id, driverId = null) {
    sessionStorage.setItem(
      SEED_KEY,
      JSON.stringify({ kind, note, source, id, driverId }),
    )
    navigate('/new')
  }

  // A message sent from the list comes back stored, so the row turns read-only.
  function replaceRouteMessage(updated) {
    setRouteMessages((current) =>
      current.map((message) => (message.id === updated.id ? updated : message)),
    )
  }

  function replaceOutbound(updated) {
    setOutbound((current) =>
      current.map((message) => (message.id === updated.id ? updated : message)),
    )
  }

  return (
    <Shell>
      <header className="page-head">
        <h1>Messages</h1>
        <p className="hint">
          What drivers and customers send in, and what goes out.
        </p>
      </header>

      <div className="tab-bar">
        <div className="subtabs" role="tablist" aria-label="Messages">
          {STREAMS.map((entry) => (
            <button
              key={entry.id}
              type="button"
              role="tab"
              id={`messages-${entry.id}-tab`}
              aria-selected={stream === entry.id}
              aria-controls={`messages-${entry.id}`}
              onClick={() => chooseStream(entry.id)}
            >
              {entry.label}
            </button>
          ))}
        </div>

        <div className="subtabs view-tabs" role="tablist" aria-label="Direction">
          {VIEWS.map((entry) => (
            <button
              key={entry.id}
              type="button"
              role="tab"
              id={`messages-${stream}-${entry.id}-tab`}
              aria-selected={view === entry.id}
              aria-controls={`messages-${stream}-${entry.id}`}
              onClick={() => chooseView(entry.id)}
            >
              {entry.label}
            </button>
          ))}
        </div>
      </div>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && stream === 'drivers' && view === 'inbox' && (
        <FeedPanel
          id="messages-drivers-inbox"
          rows={reports}
          empty="No driver messages yet."
          render={(report) => (
            <InboxRow
              key={report.id}
              eyebrow={`Driver ${report.driver_id} · ${when(report.created_at)}`}
              text={report.msg}
              onStart={() =>
                openInForm(
                  'field_update',
                  report.msg,
                  'report',
                  report.id,
                  report.driver_id,
                )
              }
            />
          )}
        />
      )}

      {!loading && !error && stream === 'drivers' && view === 'outbound' && (
        <FeedPanel
          id="messages-drivers-outbound"
          rows={routeMessages}
          empty="No outbound messages yet."
          action={
            <div className="panel-bar">
              <a className="button" href="#/messages/new/driver">
                New driver message
              </a>
            </div>
          }
          render={(message) => (
            <OutboundRow
              key={message.id}
              href={`#/messages/driver/${message.id}`}
              eyebrow={`Route ${message.route_id}`}
              message={message}
              onSend={() => updateRouteMessage(message.id, { sent: true })}
              onUpdated={replaceRouteMessage}
            />
          )}
        />
      )}

      {!loading && !error && stream === 'customers' && view === 'inbox' && (
        <FeedPanel
          id="messages-customers-inbox"
          rows={enquiries}
          empty="No customer enquiries yet."
          render={(enquiry) => (
            <InboxRow
              key={enquiry.pk}
              eyebrow={when(enquiry.created_at)}
              text={enquiry.msg}
              onStart={() =>
                openInForm(
                  'customer_ticket',
                  enquiry.msg,
                  'enquiry',
                  enquiry.pk,
                )
              }
            />
          )}
        />
      )}

      {!loading && !error && stream === 'customers' && view === 'outbound' && (
        <FeedPanel
          id="messages-customers-outbound"
          rows={outbound}
          empty="No outbound messages yet."
          action={
            <div className="panel-bar">
              <a className="button" href="#/messages/new/customer">
                New customer message
              </a>
            </div>
          }
          render={(message) => (
            <OutboundRow
              key={message.id}
              href={`#/messages/customer/${message.id}`}
              eyebrow={`Delivery ${message.delivery_id}`}
              message={message}
              onSend={() => updateOutboundMessage(message.id, { sent: true })}
              onUpdated={replaceOutbound}
            />
          )}
        />
      )}
    </Shell>
  )
}
