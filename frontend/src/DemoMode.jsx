import { useEffect, useRef, useSyncExternalStore } from 'react'
import {
  dismissIntro,
  exitDemo,
  getState,
  init,
  openIntro,
  subscribe,
} from './demoStore'

// The demo's furniture: a corner control while the demo is on, and the card
// that explains what it is and how to leave. Once the demo is left, this is
// gone for good; the top bar keeps the one action that matters, Reset.
export default function DemoMode() {
  const state = useSyncExternalStore(subscribe, getState)
  const primary = useRef(null)

  useEffect(() => {
    init()
  }, [])

  // The card is a short stop, not a trap: Esc closes it, never the demo.
  useEffect(() => {
    if (!state.intro) return
    primary.current?.focus()
    const onKey = (event) => {
      if (event.key === 'Escape') dismissIntro()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [state.intro])

  if (!state.ready || state.failed || !state.on) return null

  return (
    <>
      <div className="demo-dock">
        <button
          type="button"
          className="demo-badge"
          onClick={openIntro}
          aria-haspopup="dialog"
        >
          <span className="demo-dot" aria-hidden="true" />
          Demo
        </button>
        <button type="button" className="demo-leave" onClick={exitDemo}>
          Exit
        </button>
      </div>

      {state.intro && (
        <div
          className="dialog-scrim"
          onPointerDown={(event) => {
            if (event.target === event.currentTarget) dismissIntro()
          }}
        >
          <section
            className="dialog-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="demo-title"
          >
            <h2 id="demo-title">Demo mode</h2>
            <p>
              You are in a guided demo of SwiftRoute Intake. Take over whenever
              you like.
            </p>
            <ol className="demo-points">
              <li>
                <span className="demo-num">1</span>
                <span>
                  Leave the demo any time with <strong>Exit</strong>, bottom
                  left. Nothing here is locked, and it does not come back.
                </span>
              </li>
              <li>
                <span className="demo-num">2</span>
                <span>
                  You are working in this browser's own copy of the sample data.{' '}
                  <strong>Reset</strong>, top right, puts it back to the seed set;
                  nobody else's work moves.
                </span>
              </li>
              <li>
                <span className="demo-num">3</span>
                <span>
                  While it runs, the assistant is pinned to one seed
                  {state.seed ? ` (${state.seed})` : ''}, so the same note gives
                  the same answer.
                </span>
              </li>
            </ol>
            <div className="dialog-actions">
              <button type="button" className="ghost" onClick={exitDemo}>
                Exit demo
              </button>
              <button type="button" ref={primary} onClick={dismissIntro}>
                Got it
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  )
}
