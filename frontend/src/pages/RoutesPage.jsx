import { useEffect, useState } from 'react'
import { listDeliveryStops, listRoutes, listRouteStatus } from '../api'
import { labelOf } from '../schema'
import RouteMap from '../RouteMap'
import Shell from '../Shell'

export default function RoutesPage() {
  const [routes, setRoutes] = useState([])
  const [statuses, setStatuses] = useState([])
  const [stops, setStops] = useState([])
  const [city, setCity] = useState('')
  const [routeId, setRouteId] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listRoutes(), listRouteStatus(), listDeliveryStops()])
      .then(([loadedRoutes, loadedStatuses, loadedStops]) => {
        if (!live) return
        setRoutes(loadedRoutes)
        setStatuses(loadedStatuses)
        setStops(loadedStops)
      })
      .catch(() => {
        if (live) setError('Could not load the routes.')
      })
      .finally(() => {
        if (live) setLoading(false)
      })
    return () => {
      live = false
    }
  }, [])

  // One entry per city, in alphabetical order, however the rows are stored.
  const cities = [...new Set(routes.map((route) => route.city))].sort()
  const cityRoutes = routes
    .filter((route) => route.city === city)
    .sort((a, b) => a.route_id.localeCompare(b.route_id))
  const selected = cityRoutes.find((route) => route.route_id === routeId)
  const current = statuses.find((status) => status.route_id === routeId)

  // Only this city's stops: the map is the city, not the whole country.
  const cityRouteIds = new Set(cityRoutes.map((route) => route.route_id))
  const cityStops = stops.filter((stop) => cityRouteIds.has(stop.route_id))

  return (
    <Shell>
      <header className="page-head">
        <h1>Routes</h1>
        <p className="hint">Pick a city, then the route you want to see.</p>
      </header>

      {loading && <p>Loading…</p>}
      {error && <p role="alert">{error}</p>}

      {!loading && !error && routes.length === 0 && (
        <p>No routes on file.</p>
      )}

      {!loading && !error && routes.length > 0 && (
        <section className="panel">
          <h2 className="section-title">Find a route</h2>
          <div className="filter-row">
            <label className="field" htmlFor="route-city">
              <span>City</span>
              <select
                id="route-city"
                value={city}
                onChange={(e) => {
                  setCity(e.target.value)
                  // A route from the old city would not belong to the new one.
                  setRouteId('')
                }}
              >
                <option value="" disabled>
                  Choose…
                </option>
                {cities.map((name) => (
                  <option key={name} value={name}>
                    {name}
                  </option>
                ))}
              </select>
            </label>

            <label className="field" htmlFor="route-id">
              <span>Route</span>
              <select
                id="route-id"
                value={routeId}
                onChange={(e) => setRouteId(e.target.value)}
                disabled={!city}
              >
                <option value="" disabled>
                  {city ? 'Choose…' : 'Choose a city first'}
                </option>
                {cityRoutes.map((route) => (
                  <option key={route.route_id} value={route.route_id}>
                    {route.route_id} · {route.driver}
                  </option>
                ))}
              </select>
            </label>
          </div>
        </section>
      )}

      {selected && (
        <section className="panel route-panel">
          <h2 className="section-title">
            {selected.route_id} · {selected.city}
          </h2>
          <dl className="facts">
            <div>
              <dt>Driver</dt>
              <dd>{selected.driver}</dd>
            </div>
            <div>
              <dt>Status</dt>
              <dd>{current ? labelOf(current.status) : '—'}</dd>
            </div>
            <div>
              <dt>Current stop</dt>
              <dd>{current ? `Stop ${current.current_position}` : '—'}</dd>
            </div>
          </dl>

          <RouteMap
            routes={cityRoutes}
            stops={cityStops}
            statuses={statuses}
            selectedId={selected.route_id}
            city={selected.city}
          />
        </section>
      )}
    </Shell>
  )
}
