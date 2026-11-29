import { useState } from 'react'
import { createOutboundMessage } from '../api'
import { navigate } from '../router'
import Shell from '../Shell'

// A message written from scratch, rather than raised from a delivery note.
// The delivery number is the key: it has to be on file before the message can
// be saved, and the contact defaults to that delivery's own number.
export default function NewOutboundMessagePage() {
  const [deliveryId, setDeliveryId] = useState('')
  const [contact, setContact] = useState('')
  const [msg, setMsg] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  function submit(event) {
    event.preventDefault()
    setSaving(true)
    setError(null)
    createOutboundMessage({
      delivery_id: deliveryId.trim(),
      msg: msg.trim(),
      ...(contact.trim() ? { contact: contact.trim() } : {}),
    })
      .then(() => navigate('/relations'))
      .catch((failure) => {
        if (failure?.status === 400 && failure.detail) {
          setError(`${failure.detail}.`)
        } else {
          setError('Could not save the message. Try again.')
        }
      })
      .finally(() => setSaving(false))
  }

  const valid = deliveryId.trim() !== '' && msg.trim() !== ''

  return (
    <Shell
      narrow
      actions={
        <a className="button ghost" href="#/relations">
          Back
        </a>
      }
    >
      <header className="page-head">
        <h1>New outbound message</h1>
        <p className="hint">Saved as a draft; nothing is sent until you send it.</p>
      </header>

      <form className="panel" onSubmit={submit}>
        <label className="field">
          <span>Delivery</span>
          <input
            value={deliveryId}
            onChange={(event) => setDeliveryId(event.target.value)}
            inputMode="numeric"
            placeholder="Delivery number, e.g. 5521"
            autoFocus
          />
        </label>

        <label className="field">
          <span>Contact</span>
          <input
            value={contact}
            onChange={(event) => setContact(event.target.value)}
            inputMode="tel"
            placeholder="Leave blank for the delivery's number"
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
          <a className="button ghost" href="#/relations">
            Cancel
          </a>
        </div>
      </form>
    </Shell>
  )
}
