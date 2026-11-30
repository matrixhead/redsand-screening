import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import DemoMode from './DemoMode.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
    <DemoMode />
  </StrictMode>,
)

// Two frames: the first commit is on the board, the second is painted. Only
// then may the splash lift off.
requestAnimationFrame(() => {
  requestAnimationFrame(() => {
    window.dispatchEvent(new Event('app:ready'))
  })
})
