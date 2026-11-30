// Same origin in the container, where the API also serves the built UI.
const API = import.meta.env.VITE_API_BASE_URL ?? ''

// The demo switch lives in this browser and travels as a header, so the server
// never has to remember it and one browser cannot flip another's.
export const DEMO_KEY = 'swiftroute:demo-on'

// The browser also names its own data copy, so the several calls a page fires
// at once all land in the same one. 32 hex characters, made once per browser.
const SID_KEY = 'swiftroute:sid'
let sessionId = null

// Storage can be switched off by policy. The workbench must still open, so a
// browser without it gets an id that lasts as long as the tab.
export function read(key) {
  try {
    return localStorage.getItem(key)
  } catch {
    return null
  }
}

export function write(key, value) {
  try {
    localStorage.setItem(key, value)
  } catch {
    // Private mode: this page keeps working, it just forgets on reload.
  }
}

function currentSession() {
  if (sessionId) return sessionId
  sessionId = read(SID_KEY)
  if (!sessionId) {
    // Not randomUUID: the workbench is served over plain http on the office LAN.
    const bytes = crypto.getRandomValues(new Uint8Array(16))
    sessionId = [...bytes].map((b) => b.toString(16).padStart(2, '0')).join('')
    write(SID_KEY, sessionId)
  }
  return sessionId
}

async function request(path, options = {}) {
  const headers = { ...options.headers }
  headers['x-session'] = currentSession()
  if (read(DEMO_KEY) === '1') headers['x-demo'] = '1'
  const res = await fetch(`${API}${path}`, { ...options, headers })
  if (!res.ok) {
    const error = new Error(`Request failed: ${res.status}`)
    error.status = res.status
    // FastAPI puts the operator-facing reason in `detail`; keep it for alerts.
    const body = await res.json().catch(() => null)
    error.detail = typeof body?.detail === 'string' ? body.detail : null
    throw error
  }
  if (res.status === 204) return null
  return res.json()
}

export const listEntries = (limit = 100) => request(`/api/entries?limit=${limit}`)

export const listFieldReports = (limit = 100) =>
  request(`/api/field-reports?limit=${limit}`)

export const listCustomerEnquiries = (limit = 100) =>
  request(`/api/customer-enquiries?limit=${limit}`)

export const listOutboundMessages = (limit = 100) =>
  request(`/api/outbound-messages?limit=${limit}`)

export const getOutboundMessage = (id) =>
  request(`/api/outbound-messages/${id}`)

export const createOutboundMessage = (message) =>
  request('/api/outbound-messages', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(message),
  })

// One message to many customers: the entry form's delayed-delivery action.
export const createOutboundMessages = (items, sent = false) =>
  request('/api/outbound-messages/bulk', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ items, sent }),
  })

export const updateOutboundMessage = (id, changes) =>
  request(`/api/outbound-messages/${id}`, {
    method: 'PATCH',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(changes),
  })

export const listRouteMessages = (limit = 100) =>
  request(`/api/route-messages?limit=${limit}`)

export const getRouteMessage = (id) => request(`/api/route-messages/${id}`)

export const createRouteMessage = (message) =>
  request('/api/route-messages', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(message),
  })

export const updateRouteMessage = (id, changes) =>
  request(`/api/route-messages/${id}`, {
    method: 'PATCH',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(changes),
  })

// A suggestion for the textarea, not a write. A 503 means the model is away.
// `instruction` is the operator's own steer, when they open the small arrow.
export const rewriteMessage = (msg, instruction) =>
  request('/api/rewrite', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(instruction ? { msg, instruction } : { msg }),
  })

export const listRoutes = () => request('/api/routes')

export const listRouteStatus = () => request('/api/route-status')

export const markDelivered = (deliveryId) =>
  request(`/api/deliveries/${deliveryId}/delivered`, { method: 'POST' })

export const markFailed = (deliveryId) =>
  request(`/api/deliveries/${deliveryId}/failed`, { method: 'POST' })

export const delayRoute = (routeId, minutesLate) =>
  request(`/api/routes/${routeId}/delay`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ minutes_late: minutesLate }),
  })

export const listDeliveryStops = () => request('/api/delivery-stops')

export const listDeliveries = () => request('/api/deliveries')

export const listEmployees = () => request('/api/employees')

export const deleteFieldReport = (id) =>
  request(`/api/field-reports/${id}`, { method: 'DELETE' })

export const deleteCustomerEnquiry = (pk) =>
  request(`/api/customer-enquiries/${pk}`, { method: 'DELETE' })

export const getEntry = (id) => request(`/api/entries/${id}`)

export const getEntryDataSchema = () => request('/api/schema/entry-data')

// Reference documents: a search over the office's guides, and one whole guide.
export const searchCorpus = (q, limit = 5) =>
  request(
    `/api/internal-corpus/search?q=${encodeURIComponent(q)}&limit=${limit}`,
  )

export const getCorpusDocument = (id) => request(`/api/internal-corpus/${id}`)

// A proposal, not a write. Returns `{data: {}}` when the assistant is unavailable.
// `kind` and `record` are the choices already on the form, so it need not guess.
export const prefillNote = (note, kind, record) =>
  request('/api/prefill', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ note, kind, record }),
  })

export const createEntry = (entry) =>
  request('/api/entries', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(entry),
  })

export const updateEntry = (id, changes) =>
  request(`/api/entries/${id}`, {
    method: 'PATCH',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(changes),
  })

// Demo mode: pins the assistant's sampling seed for this browser, and a
// restart also puts this browser's own copy of the data back to the seed set.
export const getDemo = () => request('/api/demo')

export const startDemo = () =>
  request('/api/demo/start?reset=true', { method: 'POST' })
