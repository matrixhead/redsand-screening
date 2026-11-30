import { useEffect, useRef, useState } from 'react'
import BusyLabel from './BusyLabel'
import { resetData } from './demoStore'

// The one destructive action in the workbench, so it asks first and says what
// it is about to undo: this browser's copy, and nobody else's.
export default function ResetButton() {
  const [asking, setAsking] = useState(false)
  const [busy, setBusy] = useState(false)
  const [failed, setFailed] = useState(false)
  const primary = useRef(null)

  useEffect(() => {
    if (!asking) return
    primary.current?.focus()
    const onKey = (event) => {
      if (event.key === 'Escape' && !busy) setAsking(false)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [asking, busy])

  async function reset() {
    setBusy(true)
    setFailed(false)
    try {
      await resetData()
      setAsking(false)
    } catch {
      setFailed(true)
    } finally {
      setBusy(false)
    }
  }

  function close() {
    if (!busy) setAsking(false)
  }

  return (
    <>
      <button
        type="button"
        className="appbar-reset"
        onClick={() => setAsking(true)}
        aria-haspopup="dialog"
        aria-label="Reset the sample data"
        title="Reset the sample data"
      >
        <span className="appbar-reset-text">Reset</span>
        <svg
          className="appbar-reset-icon"
          viewBox="0 0 24 24"
          width="14"
          height="14"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
          focusable="false"
        >
          <polyline points="1 4 1 10 7 10" />
          <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10" />
        </svg>
      </button>

      {asking && (
        <div
          className="dialog-scrim"
          onPointerDown={(event) => {
            if (event.target === event.currentTarget) close()
          }}
        >
          <section
            className="dialog-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="reset-title"
          >
            <h2 id="reset-title">Reset the sample data?</h2>
            <p>
              This puts this browser's copy back to the seed set and starts the
              demo again. Entries, notes and messages you added are removed;
              other browsers are not affected.
            </p>
            {failed && (
              <p className="dialog-error" role="alert">
                Could not reset. The workbench may be offline.
              </p>
            )}
            <div className="dialog-actions">
              <button type="button" className="ghost" onClick={close} disabled={busy}>
                Cancel
              </button>
              <button type="button" ref={primary} onClick={reset} disabled={busy}>
                <BusyLabel busy={busy} idle="Reset" active="Resetting…" />
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  )
}
