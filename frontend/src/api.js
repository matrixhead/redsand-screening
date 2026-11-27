const API = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

async function request(path) {
  const res = await fetch(`${API}${path}`)
  if (!res.ok) throw new Error(`Request failed: ${res.status}`)
  return res.json()
}

export const listEntries = (limit = 100) =>
  request(`/api/entries?limit=${limit}`)
