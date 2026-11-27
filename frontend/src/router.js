import { useEffect, useState } from 'react'

// Hash routing keeps the static build working on GitHub Pages: no server-side
// rewrite needed, and deep links survive a reload.
const read = () => window.location.hash.slice(1) || '/'

export function navigate(to) {
  window.location.hash = to
}

export function useRoute() {
  const [path, setPath] = useState(read)

  useEffect(() => {
    const onChange = () => setPath(read())
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])

  return path
}
