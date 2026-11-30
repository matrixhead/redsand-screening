import { useEffect, useRef, useState } from 'react'
import AiIcon from '../AiIcon'
import BusyLabel from '../BusyLabel'
import {
  getOutboundMessage,
  rewriteMessage,
  updateOutboundMessage,
} from '../api'
import { when } from '../format'
import { navigate } from '../router'
import Shell from '../Shell'

// One message on its own page: the list stays a list, and the editor has room.
// The delivery is fixed when the message is raised; only wording and contact
// can change. A sent message has already gone, so nothing here can change it.
export default function OutboundMessagePage({ messageId }) {
  const [message, setMessage] = useState(null)
  const [loadError, setLoadError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [msg, setMsg] = useState('')
  const [contact, setContact] = useState('')
  const [busy, setBusy] = useState(null)
  const [error, setError] = useState(null)
  const [steerOpen, setSteerOpen] = useState(false)
  const [instruction, setInstruction] = useState('')
  const rewriteRef = useRef(null)

  // The instruction bubble is a popover: a click anywhere else puts it away.
  useEffect(() => {
    if (!steerOpen) return
    function onDown(event) {
      if (!rewriteRef.current?.contains(event.target)) setSteerOpen(false)
    }
    document.addEventListener('mousedown', onDown)
    return () => document.removeEventListener('mousedown', onDown)
  }, [steerOpen])

  useEffect(() => {
    let live = true
    getOutboundMessage(messageId)
      .then((loaded) => {
        if (!live) return
        setMessage(loaded)
        setMsg(loaded.msg)
        setContact(loaded.contact)
      })
      .catch((failure) => {
        if (!live) return
        setLoadError(
          failure?.status === 404
            ? 'Message not found.'
            : 'Could not load the message.',
        )
      })
    return () => {
      live = false
    }
  }, [messageId, attempt])

  function retry() {
    setLoadError(null)
    setAttempt((count) => count + 1)
  }

  function submit(event, markSent = false) {
    event.preventDefault()
    if (!message || message.sent) return
    setBusy(markSent ? 'sent' : 'save')
    setError(null)
    updateOutboundMessage(messageId, {
      msg: msg.trim(),
      contact: contact.trim(),
      ...(markSent ? { sent: true } : {}),
    })
      .then(() => navigate('/messages'))
      .catch((failure) => {
        if (failure?.status === 409) {
          setError('This message has already been sent and cannot be edited.')
        } else if (failure?.status === 400) {
          setError('That contact is not on file with a delivery.')
        } else {
          setError('Could not save the message. Try again.')
        }
      })
      .finally(() => setBusy(null))
  }

  // The rewrite replaces the draft only; Save is still the operator's call.
  // `steer` is the operator's own instruction, or empty for the plain rewrite.
  function polish(steer = '') {
    const text = msg.trim()
    if (!text || !message || message.sent) return
    setBusy('rewrite')
    setError(null)
    rewriteMessage(text, steer.trim() || null)
      .then((result) => {
        setMsg(result.msg)
        setSteerOpen(false)
      })
      .catch(() => setError('Could not rewrite the message. Try again.'))
      .finally(() => setBusy(null))
  }

  const valid = msg.trim() !== '' && contact.trim() !== ''

  return (
    <Shell
      narrow
      actions={
        <a className="button ghost" href="#/messages">
          Back
        </a>
      }
    >
      <header className="page-head">
        <h1>{message?.sent ? 'Sent message' : 'Draft customer message'}</h1>
      </header>

      {loadError && (
        <p role="alert">
          {loadError}{' '}
          <button type="button" className="link" onClick={retry}>
            Retry
          </button>
        </p>
      )}

      {!loadError && !message && <p>Loading…</p>}

      {message && (
        <form className="panel" onSubmit={submit}>
          <label className="field">
            <span>Delivery</span>
            <input value={message.delivery_id} disabled />
          </label>

          <label className="field">
            <span>Phone</span>
            <input
              value={contact}
              onChange={(event) => setContact(event.target.value)}
              inputMode="tel"
              disabled={message.sent}
            />
          </label>

          <label className="field">
            <span>Message</span>
            <textarea
              rows={4}
              value={msg}
              onChange={(event) => setMsg(event.target.value)}
              disabled={message.sent}
            />
          </label>

          {!message.sent && (
            <div className="message-tools">
              <div className="rewrite" ref={rewriteRef}>
                <button
                  type="button"
                  className="ghost"
                  disabled={Boolean(busy) || msg.trim() === ''}
                  onClick={() => polish()}
                >
                  <AiIcon active={busy === 'rewrite'} />
                  <BusyLabel
                    busy={busy === 'rewrite'}
                    idle="Rewrite with AI"
                    active="Rewriting…"
                  />
                </button>
                <button
                  type="button"
                  className="ghost rewrite-more"
                  aria-label="Rewrite with a custom instruction"
                  aria-haspopup="dialog"
                  aria-expanded={steerOpen}
                  disabled={Boolean(busy) || msg.trim() === ''}
                  onClick={() => setSteerOpen((open) => !open)}
                >
                  ▾
                </button>

                {steerOpen && (
                  <div
                    className="rewrite-menu"
                    role="dialog"
                    aria-label="Rewrite with an instruction"
                  >
                    <label className="field">
                      <span>Instruction</span>
                      <input
                        value={instruction}
                        onChange={(event) => setInstruction(event.target.value)}
                        onKeyDown={(event) => {
                          if (event.key !== 'Enter') return
                          event.preventDefault()
                          polish(instruction)
                        }}
                        placeholder="Shorter, warmer, no apology…"
                        autoFocus
                      />
                    </label>
                    <div className="actions">
                      <button
                        type="button"
                        disabled={Boolean(busy)}
                        onClick={() => polish(instruction)}
                      >
                        <AiIcon active={busy === 'rewrite'} />
                        <BusyLabel
                          busy={busy === 'rewrite'}
                          idle="Rewrite"
                          active="Rewriting…"
                        />
                      </button>
                      <button
                        type="button"
                        className="ghost"
                        onClick={() => setSteerOpen(false)}
                      >
                        Close
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {error && <p role="alert">{error}</p>}

          <div className="actions">
            <button
              type="submit"
              disabled={message.sent || Boolean(busy) || !valid}
            >
              {busy === 'save' ? 'Saving…' : 'Save'}
            </button>
            <button
              type="button"
              className="ghost"
              disabled={message.sent || Boolean(busy) || !valid}
              onClick={(event) => submit(event, true)}
            >
              {busy === 'sent' ? 'Sending…' : 'Send'}
            </button>
            <a className="button ghost" href="#/messages">
              Cancel
            </a>
          </div>

          {message.sent && (
            <p className="hint">
              This message has been sent and can no longer be edited.
            </p>
          )}

          <small className="hint">
            {message.sent ? 'Sent' : 'Draft'} · {when(message.created_at)}
          </small>
        </form>
      )}
    </Shell>
  )
}
