import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import DemoMode from './DemoMode.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    {/* The demo locks the workbench by making this wrapper's contents inert,
        so the corner control and the tour card outside it stay live. */}
    <div id="app">
      <App />
    </div>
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
