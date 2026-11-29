import { useEffect, useState } from 'react'
import {
  listCustomerEnquiries,
  listOutboundMessages,
  updateOutboundMessage,
} from '../api'
import { when } from '../format'
import Shell from '../Shell'

const TABS = [
  { id: 'enquiries', label: 'Customer enquiries' },
  { id: 'outbound', label: 'Outbound' },
]

const TAB_KEY = 'swiftroute:relations-tab'

// Coming back from a message page should land on the list it came from.
function readTab() {
  return sessionStorage.getItem(TAB_KEY) === 'outbound' ? 'outbound' : 'enquiries'
}

// A draft message can go straight out from the list; sent ones only read.
function OutboundRow({ message, onUpdated }) {
  const [sending, setSending] = useState(false)
  const [error, setError] = useState(null)

  function send() {
    setSending(true)
    setError(null)
    updateOutboundMessage(message.id, { sent: true })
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
        Delivery {message.delivery_id} · {message.contact} ·{' '}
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
      <a className="entry-body" href={`#/relations/outbound/${message.id}`}>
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

// Both lists are loaded once: switching tabs is a view change, not a reload.
export default function RelationsPage() {
  const [tab, setTab] = useState(readTab)
  const [enquiries, setEnquiries] = useState([])
  const [outbound, setOutbound] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listCustomerEnquiries(), listOutboundMessages()])
      .then(([loadedEnquiries, loadedOutbound]) => {
        if (!live) return
        setEnquiries(loadedEnquiries)
        setOutbound(loadedOutbound)
      })
      .catch(() => {
        if (live) setError('Could not load customer relations.')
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
  function replaceOutbound(updated) {
    setOutbound((current) =>
      current.map((message) => (message.id === updated.id ? updated : message)),
    )
  }

  return (
    <Shell>
      <header className="page-head">
        <h1>Customer relations</h1>
        <p className="hint">What customers have sent in, and what is going out.</p>
      </header>

      <div className="subtabs" role="tablist" aria-label="Customer relations">
        {TABS.map((entry) => (
          <button
            key={entry.id}
            type="button"
            role="tab"
            id={`relations-${entry.id}-tab`}
            aria-selected={tab === entry.id}
            aria-controls={`relations-${entry.id}`}
            onClick={() => chooseTab(entry.id)}
          >
            {entry.label}
          </button>
        ))}
      </div>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && tab === 'enquiries' && (
        <section
          className="panel"
          id="relations-enquiries"
          role="tabpanel"
          aria-labelledby="relations-enquiries-tab"
        >
          {enquiries.length === 0 ? (
            <p>No enquiries yet.</p>
          ) : (
            <ul className="entries">
              {enquiries.map((enquiry) => (
                <li key={enquiry.pk}>
                  <small>
                    Enquiry {enquiry.pk} · {when(enquiry.created_at)}
                  </small>
                  <span>{enquiry.msg}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {!loading && !error && tab === 'outbound' && (
        <section
          className="panel"
          id="relations-outbound"
          role="tabpanel"
          aria-labelledby="relations-outbound-tab"
        >
          <div className="panel-bar">
            <a className="button" href="#/relations/outbound/new">
              New message
            </a>
          </div>

          {outbound.length === 0 ? (
            <p>No outbound messages yet.</p>
          ) : (
            <ul className="entries">
              {outbound.map((message) => (
                <OutboundRow
                  key={message.id}
                  message={message}
                  onUpdated={replaceOutbound}
                />
              ))}
            </ul>
          )}
        </section>
      )}
    </Shell>
  )
}
