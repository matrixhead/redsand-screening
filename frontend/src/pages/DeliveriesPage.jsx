import { useEffect, useState } from 'react'
import { listDeliveries } from '../api'

// Dates are stored as plain calendar days, so they are parsed as local time:
// a bare `YYYY-MM-DD` would read as UTC and show the day before.
function day(value) {
  const date = new Date(`${value}T00:00:00`)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString()
}

export default function DeliveriesPage() {
  const [deliveries, setDeliveries] = useState([])
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let live = true
    listDeliveries()
      .then((loaded) => {
        if (live) setDeliveries(loaded)
      })
      .catch(() => {
        if (live) setError('Could not reach the server.')
      })
      .finally(() => {
        if (live) setLoading(false)
      })
    return () => {
      live = false
    }
  }, [])

  return (
    <main>
      <header className="bar">
        <h1>Deliveries</h1>
        <a className="button ghost" href="#/">
          Back to entries
        </a>
      </header>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && deliveries.length === 0 && (
        <p>No deliveries on file.</p>
      )}

      {deliveries.length > 0 && (
        <table className="table">
          <thead>
            <tr>
              <th>Delivery</th>
              <th>Address</th>
              <th>Scheduled</th>
            </tr>
          </thead>
          <tbody>
            {deliveries.map((delivery) => (
              <tr key={delivery.id}>
                <td>{delivery.id}</td>
                <td>{delivery.address}</td>
                <td>{day(delivery.scheduled_date)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  )
}
