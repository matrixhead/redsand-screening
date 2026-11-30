import { useEffect, useRef, useSyncExternalStore } from 'react'
import {
  dismissIntro,
  exitDemo,
  getState,
  init,
  openIntro,
  startAgain,
  subscribe,
} from './demoStore'

// The demo's furniture: a corner control that is always there while the demo
// is on, and the card that explains what it is and how to leave. The
// walkthrough itself will drive from the same store.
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

  if (!state.ready || state.failed) return null

  return (
    <>
      <div className="demo-dock">
        <button
          type="button"
          className="demo-badge"
          onClick={openIntro}
          aria-haspopup="dialog"
        >
          <span className={state.on ? 'demo-dot' : 'demo-dot is-off'} aria-hidden="true" />
          Demo
        </button>
        {state.on && (
          <button type="button" className="demo-leave" onClick={exitDemo}>
            Exit
          </button>
        )}
      </div>

      {state.intro && (
        <div
          className="demo-scrim"
          onPointerDown={(event) => {
            if (event.target === event.currentTarget) dismissIntro()
          }}
        >
          <section
            className="demo-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="demo-title"
          >
            {state.on ? (
              <>
                <h2 id="demo-title">Demo mode</h2>
                <p>
                  You are in a guided demo of SwiftRoute Intake. Take over
                  whenever you like.
                </p>
                <ol className="demo-points">
                  <li>
                    <span className="demo-num">1</span>
                    <span>
                      Leave the demo any time with <strong>Exit</strong>, bottom
                      left. Nothing here is locked.
                    </span>
                  </li>
                  <li>
                    <span className="demo-num">2</span>
                    <span>
                      You are working in this browser's own copy of the sample
                      data. Start it again and that copy goes back to the seed
                      set; nobody else's work moves.
                    </span>
                  </li>
                  <li>
                    <span className="demo-num">3</span>
                    <span>
                      While it runs, the assistant is pinned to one seed
                      {state.seed ? ` (${state.seed})` : ''}, so the same note
                      gives the same answer.
                    </span>
                  </li>
                </ol>
                <div className="demo-actions">
                  <button type="button" className="ghost" onClick={exitDemo}>
                    Exit demo
                  </button>
                  <button
                    type="button"
                    ref={primary}
                    onClick={dismissIntro}
                  >
                    Got it
                  </button>
                </div>
              </>
            ) : (
              <>
                <h2 id="demo-title">Start demo mode?</h2>
                <p>
                  Starting the demo reseeds this browser's copy of the sample
                  database: entries, inbox notes, messages and the run board all
                  go back to the seed set. Other browsers are not affected, and
                  the reference data and document index stay put.
                </p>
                <p className="hint">
                  While it runs, the assistant is pinned to one seed, so the same
                  note gives the same answer.
                </p>
                <div className="demo-actions">
                  <button type="button" className="ghost" onClick={dismissIntro}>
                    Not now
                  </button>
                  <button type="button" ref={primary} onClick={startAgain}>
                    Start demo
                  </button>
                </div>
              </>
            )}
          </section>
        </div>
      )}
    </>
  )
}
