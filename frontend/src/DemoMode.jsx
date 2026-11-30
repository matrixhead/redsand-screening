import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import BusyLabel from './BusyLabel'
import { STEPS, beginTour, endTour } from './demoTour'
import {
  dismissIntro,
  exitDemo,
  getState,
  init,
  openIntro,
  subscribe,
} from './demoStore'

// The demo's furniture: a corner control while the demo is on, the card that
// explains it, and the walkthrough itself. The workbench below is inert while
// the demo runs, so the tour is the only thing that can drive it; Exit, bottom
// left, is the way back to using it by hand.
export default function DemoMode() {
  const state = useSyncExternalStore(subscribe, getState)
  const [tour, setTour] = useState(null)
  const [busy, setBusy] = useState(false)
  const [target, setTarget] = useState(null)
  const [spot, setSpot] = useState(null)
  const runs = useRef(new Map())
  const primary = useRef(null)

  useEffect(() => {
    init()
  }, [])

  // The card is the first stop on every load, so it takes the focus.
  useEffect(() => {
    if (state.intro) primary.current?.focus()
  }, [state.intro])

  const step = tour ? STEPS[tour.index] : null
  const locked = state.ready && state.on

  // Locking is done with inert: it stops clicks, keystrokes and focus in the
  // workbench in one move. Pages are replaced on navigation, so a mutation
  // watcher locks each new control in turn. Text stays selectable, because the
  // guides step shows the paste tooltip working on a real selection. Reset
  // stays live as a demo control, except while the card is up and covering it.
  useEffect(() => {
    const root = document.getElementById('app')
    if (!root) return

    if (!locked) {
      unlock(root)
      return
    }

    const apply = () => {
      const controls =
        'main button, main a, main input, main select, main textarea, main summary'
      const selector = state.intro
        ? `${controls}, .brand, nav, .appbar-actions > a, .appbar-reset`
        : `${controls}, .brand, nav, .appbar-actions > a`
      for (const element of root.querySelectorAll(selector)) {
        if (element.hasAttribute('data-demo-lock')) continue
        element.setAttribute('data-demo-lock', '')
        element.inert = true
      }
    }

    apply()
    const watcher = new MutationObserver(apply)
    watcher.observe(root, { childList: true, subtree: true })

    return () => {
      watcher.disconnect()
      unlock(root)
    }
  }, [locked, state.intro])

  // Leaving the demo ends the walkthrough wherever it had got to.
  useEffect(() => {
    if (!state.ready || state.on) return
    endTour()
    setTour(null)
    setBusy(false)
    setTarget(null)
    setSpot(null)
  }, [state.ready, state.on])

  // Run the step's actions once. StrictMode mounts twice in development, so a
  // second effect joins the first run's promise instead of typing it all again.
  useEffect(() => {
    if (!tour || !step || state.intro) return
    let cancelled = false
    const key = `${tour.epoch}:${tour.index}`
    let task = runs.current.get(key)

    if (!task) {
      setBusy(true)
      task = Promise.resolve()
        .then(() => step.prepare?.(tour.epoch))
        .catch(() => null)
      runs.current.set(key, task)
    }

    task.then(() => {
      if (cancelled) return
      setBusy(false)

      let tries = 0
      const settle = () => {
        if (cancelled) return
        const found = resolveTarget(step.target)
        if (!found && tries < 30) {
          tries += 1
          window.setTimeout(settle, 100)
          return
        }
        setTarget(found)
      }
      settle()
    })

    return () => {
      cancelled = true
    }
  }, [tour, step, state.intro])

  // The spotlight follows the step's subject as the page scrolls or the model
  // fills the form under it.
  useEffect(() => {
    if (!target || !target.isConnected) {
      setSpot(null)
      return
    }

    const measure = () => {
      if (!target.isConnected) {
        setSpot(null)
        return
      }
      const box = target.getBoundingClientRect()
      setSpot({
        top: Math.round(box.top) - 6,
        left: Math.round(box.left) - 6,
        width: Math.round(box.width) + 12,
        height: Math.round(box.height) + 12,
      })
    }

    // Tall targets already fill the screen; scrolling them to the middle would
    // only hide their top. Everything else is brought into view if it sits
    // under the app bar or below the fold. A step can opt out when it has
    // already scrolled the pane it needs into place.
    const box = target.getBoundingClientRect()
    const tall = box.height > window.innerHeight * 0.7
    if (
      !step?.noScroll &&
      !tall &&
      (box.top < 72 || box.bottom > window.innerHeight - 72)
    ) {
      target.scrollIntoView({ block: 'center', behavior: 'smooth' })
    }
    measure()

    const watcher = new ResizeObserver(measure)
    watcher.observe(target)
    window.addEventListener('resize', measure)
    window.addEventListener('scroll', measure, true)
    const timer = window.setInterval(measure, 350)

    return () => {
      watcher.disconnect()
      window.removeEventListener('resize', measure)
      window.removeEventListener('scroll', measure, true)
      window.clearInterval(timer)
    }
  }, [target, step])

  // Keep the keyboard on the card: the workbench itself is not reachable.
  useEffect(() => {
    if (!tour || state.intro || busy) return
    primary.current?.focus()
  }, [tour, step, state.intro, busy])

  function startTour() {
    dismissIntro()
    runs.current.clear()
    const stamp = beginTour()
    setBusy(true)
    setTarget(null)
    setSpot(null)
    setTour({ index: 0, epoch: stamp })
  }

  function next() {
    if (busy || !tour) return
    // Close the gap between the click and the next step's effect: without
    // this, a second click could skip over the step that has not started yet.
    setBusy(true)
    setTarget(null)
    setSpot(null)
    setTour({ index: tour.index + 1, epoch: tour.epoch })
  }

  // The badge puts the card back, which also ends the walkthrough: Start begins
  // it again from the top.
  function showIntro() {
    endTour()
    runs.current.clear()
    setTour(null)
    setBusy(false)
    setTarget(null)
    setSpot(null)
    openIntro()
  }

  if (!state.ready || state.failed || !state.on) return null

  return (
    <>
      <div className="demo-dock">
        <button
          type="button"
          className="demo-badge"
          onClick={showIntro}
          aria-haspopup="dialog"
        >
          <span className="demo-dot" aria-hidden="true" />
          Demo
        </button>
        <button type="button" className="demo-leave" onClick={exitDemo}>
          Exit
        </button>
      </div>

      {tour && !state.intro && (
        <>
          {spot && (
            <div
              className="demo-spot"
              style={spot}
              aria-hidden="true"
            />
          )}

          <section
            className="demo-tour"
            role="dialog"
            aria-labelledby="demo-step-title"
          >
            <div className="demo-tour-head">
              <span className="demo-tour-count">
                Step {tour.index + 1} of {STEPS.length}
              </span>
              <span className="demo-tour-dots" aria-hidden="true">
                {STEPS.map((item, index) => (
                  <span
                    key={item.id}
                    className={
                      index === tour.index
                        ? 'demo-tour-dot is-now'
                        : index < tour.index
                          ? 'demo-tour-dot is-done'
                          : 'demo-tour-dot'
                    }
                  />
                ))}
              </span>
            </div>
            <h2 id="demo-step-title">{step.title}</h2>
            <p>{step.body}</p>
            <div className="demo-tour-actions">
              {step.last ? (
                <button type="button" ref={primary} onClick={exitDemo}>
                  Exit demo
                </button>
              ) : (
                <button type="button" ref={primary} onClick={next} disabled={busy}>
                  <BusyLabel busy={busy} idle="Next" active="Working…" />
                </button>
              )}
            </div>
          </section>
        </>
      )}

      {state.intro && (
        <div className="dialog-scrim">
          <section
            className="dialog-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="demo-title"
          >
            <h2 id="demo-title">Demo mode</h2>
            <p>
              This is a tour of SwiftRoute Intake. It shows how simple messages
              from customers and drivers become structured data that can power
              the whole operation, with a small local AI model helping.
            </p>
            <ol className="demo-points">
              <li>
                <span className="demo-num">1</span>
                <span>
                  <strong>Exit</strong>, bottom left, leaves the demo at any
                  time. Until you do, the tour holds the controls and the rest
                  of the screen is locked.
                </span>
              </li>
              <li>
                <span className="demo-num">2</span>
                <span>
                  The assistant is pinned to one seed until the demo is exited,
                  so the demo stays deterministic.
                </span>
              </li>
            </ol>
            <div className="dialog-actions">
              <button type="button" className="ghost" onClick={exitDemo}>
                Exit demo
              </button>
              <button type="button" ref={primary} onClick={startTour}>
                Start the tour
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  )
}

function unlock(root) {
  for (const element of root.querySelectorAll('[data-demo-lock]')) {
    element.inert = false
    element.removeAttribute('data-demo-lock')
  }
}

function resolveTarget(target) {
  if (!target) return null
  if (typeof target === 'function') return target()
  return document.querySelector(target)
}
