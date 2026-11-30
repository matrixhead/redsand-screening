// The city map: one black-and-white basemap image per city, bundled under
// `public/maps`, so there is no network and no tile seams at runtime. Stops are
// numbered markers in route order; the selected run's latest reported stop
// carries a car icon instead of a number.

import { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// The bundled images are one level deep, so the map stays at this zoom.
const ZOOM = 14

const CAR_PATH =
  'M18.92 6.01C18.72 5.42 18.16 5 17.5 5h-11c-.66 0-1.21.42-1.42 1.01L3 12v8c0 .55.45 1 1 1h1c.55 0 1-.45 1-1v-1h12v1c0 .55.45 1 1 1h1c.55 0 1-.45 1-1v-8l-2.08-5.99zM6.5 16c-.83 0-1.5-.67-1.5-1.5S5.67 13 6.5 13s1.5.67 1.5 1.5S7.33 16 6.5 16zm11 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zM5 11l1.5-4.5h11L19 11H5z'

const FONT = "system-ui, 'Segoe UI', Roboto, sans-serif"

// The marker is an SVG, so the number and the car are centred in the circle
// by the drawing itself rather than by font and line-box metrics.
function stopIcon(position, selected) {
  const size = selected ? 24 : 20
  const half = size / 2
  const stroke = selected ? '#e9edf2' : '#5a6572'
  const ink = selected ? '#e9edf2' : '#a2acb9'

  return L.divIcon({
    className: 'map-marker',
    iconSize: [size, size],
    iconAnchor: [half, half],
    html: `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" aria-hidden="true">
      <circle cx="${half}" cy="${half}" r="${half - 1}" fill="#151a21"
        stroke="${stroke}" stroke-width="2"/>
      <text x="${half}" y="${half}" dy="0.34em" text-anchor="middle"
        font-family="${FONT}"
        font-size="${selected ? 12 : 10}" font-weight="${selected ? 700 : 600}"
        fill="${ink}">${position}</text>
    </svg>`,
  })
}

const DRIVER_ICON = L.divIcon({
  className: 'map-marker',
  iconSize: [30, 30],
  iconAnchor: [15, 15],
  html: `<svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
    <circle cx="15" cy="15" r="14" fill="#e9edf2" stroke="#0d1116" stroke-width="2"/>
    <g transform="translate(7 6.33) scale(0.6667)">
      <path fill="#0d1116" d="${CAR_PATH}"/>
    </g>
  </svg>`,
})

// Each city's image covers a four-tile square, starting one tile on each side
// of the corner stop. This is the geographic footprint of the bundled image.
function blockBounds(stops) {
  const n = 2 ** ZOOM
  const tileX = (lng) => Math.floor(((lng + 180) / 360) * n)
  const tileY = (lat) => {
    const rad = (lat * Math.PI) / 180
    return Math.floor(
      ((1 - Math.log(Math.tan(rad) + 1 / Math.cos(rad)) / Math.PI) / 2) * n,
    )
  }
  const tileLat = (y) =>
    (180 / Math.PI) * Math.atan(Math.sinh(Math.PI - (2 * Math.PI * y) / n))

  const west = Math.min(...stops.map((stop) => tileX(stop.lng))) - 1
  const north = Math.min(...stops.map((stop) => tileY(stop.lat))) - 1

  return [
    [tileLat(north + 4), (west / n) * 360 - 180],
    [tileLat(north), ((west + 4) / n) * 360 - 180],
  ]
}

function mapFile(city) {
  return `${import.meta.env.BASE_URL}maps/${city.toLowerCase().replaceAll(' ', '-')}.jpg`
}

export default function RouteMap({ routes, stops, statuses, selectedId, city }) {
  const holder = useRef(null)
  const map = useRef(null)
  const layer = useRef(null)

  const placed = stops.filter(
    (stop) => Number.isFinite(stop.lat) && Number.isFinite(stop.lng),
  )

  // One map for the life of the panel; the layers are redrawn below.
  useEffect(() => {
    if (!holder.current || placed.length === 0) return

    const lat =
      (Math.min(...placed.map((stop) => stop.lat)) +
        Math.max(...placed.map((stop) => stop.lat))) /
      2
    const lng =
      (Math.min(...placed.map((stop) => stop.lng)) +
        Math.max(...placed.map((stop) => stop.lng))) /
      2
    const bounds = blockBounds(placed)

    const instance = L.map(holder.current, {
      center: [lat, lng],
      zoom: ZOOM,
      minZoom: ZOOM,
      maxZoom: ZOOM,
      zoomControl: false,
      attributionControl: false,
      fadeAnimation: false,
      scrollWheelZoom: false,
      doubleClickZoom: false,
      touchZoom: false,
      boxZoom: false,
      keyboard: false,
      // Panning stays inside the image that is actually bundled.
      maxBounds: bounds,
      maxBoundsViscosity: 1,
    })

    L.imageOverlay(mapFile(city), bounds, {
      interactive: false,
      alt: `Map of ${city}`,
    }).addTo(instance)

    layer.current = L.layerGroup().addTo(instance)
    map.current = instance

    return () => {
      instance.remove()
      map.current = null
      layer.current = null
    }
    // The map is rebuilt only when the panel is mounted for a new city.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // Redraw stops and the driver pin whenever the selection changes.
  useEffect(() => {
    const instance = map.current
    const group = layer.current
    if (!instance || !group || placed.length === 0) return

    group.clearLayers()

    const runs = new Map()
    for (const stop of placed) {
      if (!runs.has(stop.route_id)) runs.set(stop.route_id, [])
      runs.get(stop.route_id).push(stop)
    }
    for (const run of runs.values()) {
      run.sort((a, b) => a.position - b.position)
    }

    // Where the selected run says the driver is now.
    const status = statuses.find((row) => row.route_id === selectedId)
    const selectedRun = runs.get(selectedId) ?? []
    const currentStop =
      selectedRun.find((stop) => stop.position === status?.current_position) ??
      (status ? selectedRun.at(-1) : null)

    // A full day of stops is wider than the panel, so open on the car: the
    // numbered stops around it are the ones the operator is looking at.
    const focus = currentStop ?? selectedRun[0] ?? placed[0]
    instance.setView([focus.lat, focus.lng], ZOOM)

    for (const stop of placed) {
      const selected = stop.route_id === selectedId
      // The car icon takes the current stop's place, so no number sits under it.
      if (selected && currentStop?.id === stop.id) continue

      L.marker([stop.lat, stop.lng], {
        icon: stopIcon(stop.position, selected),
        zIndexOffset: selected ? 100 : 0,
        title: stop.location,
      })
        .bindTooltip(`${stop.position}. ${stop.location}`, { direction: 'top' })
        .addTo(group)
    }

    if (currentStop) {
      const route = routes.find((row) => row.route_id === selectedId)
      L.marker([currentStop.lat, currentStop.lng], {
        icon: DRIVER_ICON,
        zIndexOffset: 1000,
        title: `${route?.driver ?? 'Driver'} · ${currentStop.location}`,
      })
        .bindTooltip(
          `${route?.driver ?? 'Driver'} — last reported at stop ${currentStop.position}`,
          { direction: 'top', offset: [0, -18] },
        )
        .addTo(group)
    }
  }, [routes, stops, statuses, selectedId, city, placed])

  if (placed.length === 0) {
    return <p className="hint">No map position for this city's stops yet.</p>
  }

  return (
    <figure className="map-figure">
      <div className="map" ref={holder} role="img" aria-label={`Map of ${city}`} />

      <figcaption className="hint map-credit">
        Map © Esri, HERE, Garmin, ©{' '}
        <a
          href="https://www.openstreetmap.org/copyright"
          target="_blank"
          rel="noreferrer"
        >
          OpenStreetMap contributors
        </a>
        .
      </figcaption>
    </figure>
  )
}
