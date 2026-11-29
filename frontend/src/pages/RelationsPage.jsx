import { useEffect, useState } from 'react'
import { listCustomerEnquiries, listOutboundMessages } from '../api'
import Shell from '../Shell'

const TABS = [
  { id: 'enquiries', label: 'Customer enquiries' },
  { id: 'outbound', label: 'Outbound' },
]

function when(stamp) {
  const date = new Date(stamp)
  if (Number.isNaN(date.getTime())) return ''
  return date.toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  })
}

// Both lists are loaded once: switching tabs is a view change, not a reload.
export default function RelationsPage() {
  const [tab, setTab] = useState('enquiries')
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
            onClick={() => setTab(entry.id)}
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
          {outbound.length === 0 ? (
            <p>No outbound messages yet.</p>
          ) : (
            <ul className="entries">
              {outbound.map((message) => (
                <li key={message.id}>
                  <small>
                    Delivery {message.delivery_id} · {message.contact} ·{' '}
                    {message.sent ? 'Sent' : 'Queued'}
                  </small>
                  <span>{message.msg}</span>
                  <time className="stamp" dateTime={message.created_at}>
                    {when(message.created_at)}
                  </time>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
    </Shell>
  )
}
