import { DEMO_KEY, getDemo, read, resetAll, write } from './api'

// One small store for the demo chrome. The corner control, the intro card and
// the (later) walkthrough all read the same state, and it has to outlive route
// changes, so it lives above the page tree.
//
// Every browser works in its own copy of the data, so "start the demo" only
// ever reseeds this browser; nothing here can disturb someone else's screen.
// The switch itself is local: it travels with each request as a header.
const SEEN_KEY = 'swiftroute:demo-seen'

// Scratch state the walkthrough or the last operator left behind.
const SESSION_KEYS = [
  'swiftroute:seed',
  'swiftroute:messages-stream',
  'swiftroute:messages-view',
]

let state = {
  ready: false,
  on: false,
  intro: false, // the card is showing
  seed: null,
  failed: false,
}
let starting = null
const listeners = new Set()

function set(patch) {
  state = { ...state, ...patch }
  for (const listener of listeners) listener()
}

export function subscribe(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

export function getState() {
  return state
}

function seen() {
  return read(SEEN_KEY) === '1'
}

function remember() {
  write(SEEN_KEY, '1')
}

function setOn(value) {
  write(DEMO_KEY, value ? '1' : '0')
}

// Called once when the app mounts. StrictMode mounts twice in development, so
// the first call owns the fetch and the second waits for it.
export function init() {
  if (starting) return starting
  starting = (async () => {
    try {
      // The first visit joins the demo, and that browser's copy is minted
      // already seeded, so joining never has to reset anything.
      const first = !seen()
      if (first) setOn(true)
      const server = await getDemo()
      set({
        ready: true,
        on: server.on,
        seed: server.seed,
        intro: first && server.on,
      })
    } catch {
      // The assistant is optional and so is the demo: without the API, stay out.
      set({ ready: true, on: false, failed: true })
    }
  })()
  return starting
}

export function openIntro() {
  set({ intro: true })
}

export function dismissIntro() {
  remember()
  set({ intro: false })
}

// Leaving the demo keeps this browser's copy exactly as it is; it only stops
// pinning the assistant.
export function exitDemo() {
  setOn(false)
  remember()
  set({ on: false, intro: false })
}

// The top-bar reset: this browser's copy goes back to the seed set, and any
// scratch the last screen left behind is dropped. The demo switch is untouched.
export async function resetData() {
  const reset = await resetAll()
  for (const key of SESSION_KEYS) sessionStorage.removeItem(key)
  // Every screen is holding rows from before the reset, so start it again.
  window.location.hash = '/'
  window.location.reload()
  return reset
}
