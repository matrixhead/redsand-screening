import { useEffect, useState } from 'react'
import { createRouteMessage, listRoutes } from '../api'
import { navigate } from '../router'
import Shell from '../Shell'

// A message written from scratch to a run's driver. The run is the key: it has
// to be on file before the message can be saved, and the contact defaults to
// that driver's own number.
export default function NewDriverMessagePage() {
  const [routes, setRoutes] = useState([])
  const [routeId, setRouteId] = useState('')
  const [contact, setContact] = useState('')
  const [msg, setMsg] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    listRoutes()
      .then((loaded) => {
        if (live) setRoutes(loaded)
      })
      .catch(() => {
        if (live) setError('Could not load the runs.')
      })
    return () => {
      live = false
    }
  }, [])

  function submit(event) {
    event.preventDefault()
    setSaving(true)
    setError(null)
    createRouteMessage({
      route_id: routeId,
      msg: msg.trim(),
      ...(contact.trim() ? { contact: contact.trim() } : {}),
    })
      .then(() => navigate('/driver-messages'))
      .catch((failure) => {
        if (failure?.status === 400 && failure.detail) {
          setError(`${failure.detail}.`)
        } else {
          setError('Could not save the message. Try again.')
        }
      })
      .finally(() => setSaving(false))
  }

  const valid = routeId !== '' && msg.trim() !== ''

  return (
    <Shell
      narrow
      actions={
        <a className="button ghost" href="#/driver-messages">
          Back
        </a>
      }
    >
      <header className="page-head">
        <h1>New driver message</h1>
        <p className="hint">Saved as a draft; nothing is sent until you send it.</p>
      </header>

      <form className="panel" onSubmit={submit}>
        <label className="field" htmlFor="driver-message-route">
          <span>Route</span>
          <select
            id="driver-message-route"
            value={routeId}
            onChange={(event) => setRouteId(event.target.value)}
            autoFocus
          >
            <option value="" disabled>
              Choose…
            </option>
            {routes.map((route) => (
              <option key={route.route_id} value={route.route_id}>
                {route.route_id} · {route.driver}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span>Contact</span>
          <input
            value={contact}
            onChange={(event) => setContact(event.target.value)}
            inputMode="tel"
            placeholder="Leave blank for the driver's number"
          />
        </label>

        <label className="field">
          <span>Message</span>
          <textarea
            rows={4}
            value={msg}
            onChange={(event) => setMsg(event.target.value)}
          />
        </label>

        {error && <p role="alert">{error}</p>}

        <div className="actions">
          <button type="submit" disabled={saving || !valid}>
            {saving ? 'Saving…' : 'Save'}
          </button>
          <a className="button ghost" href="#/driver-messages">
            Cancel
          </a>
        </div>
      </form>
    </Shell>
  )
}
