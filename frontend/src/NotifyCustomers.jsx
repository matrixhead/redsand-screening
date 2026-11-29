import { useEffect, useMemo, useState } from 'react'
import {
  listDeliveries,
  listDeliveryStops,
  listEmployees,
  listRoutes,
  listRouteStatus,
} from './api'
import {
  DEFAULT_TEMPLATE,
  DELIVERY_PLACEHOLDER,
  NEW_TIME_PLACEHOLDER,
  deliveryDueDate,
  renderMessage,
} from './notify'

// "route 03" and "R-03" both name the same run.
function routeInNote(note) {
  const match =
    note.match(/\bR-?\s*0?([1-9])\b/i) ?? note.match(/\broute\s*0?([1-9])\b/i)
  return match ? `R-0${match[1]}` : null
}

// The form's driver is "Driver 1" or a name; the run list is by name.
function routeForDriver(driver, employees, routes) {
  const value = (driver ?? '').trim()
  if (!value) return null
  const id = value.match(/^driver\s+(\d+)$/i)?.[1]
  const staff = id
    ? employees.find((employee) => employee.id === Number(id))
    : employees.find(
        (employee) => employee.name.toLowerCase() === value.toLowerCase(),
      )
  if (!staff) return null
  return (
    routes.find(
      (route) => route.driver.toLowerCase() === staff.name.toLowerCase(),
    )?.route_id ?? null
  )
}

// An ETA is local wall-clock, like "2026-11-29 12:10".
function timeAt(eta, minutesLate = 0) {
  const date = new Date(String(eta ?? '').replace(' ', 'T'))
  if (Number.isNaN(date.getTime())) return ''
  date.setMinutes(date.getMinutes() + minutesLate)
  return date.toLocaleTimeString(undefined, {
    hour: '2-digit',
    minute: '2-digit',
  })
}

// The second page of a delayed entry: one message, written once, then queued or
// sent to the customers whose stops are still ahead.
export default function NotifyCustomers({ values, action, onChange }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([
      listDeliveries(),
      listDeliveryStops(),
      listRouteStatus(),
      listEmployees(),
      listRoutes(),
    ])
      .then(([deliveries, stops, statuses, employees, routes]) => {
        if (!live) return
        setData({ deliveries, stops, statuses, employees, routes })
      })
      .catch(() => {
        if (live) setError('Could not load the deliveries for this report.')
      })
    return () => {
      live = false
    }
  }, [])

  const byId = useMemo(
    () =>
      new Map((data?.deliveries ?? []).map((delivery) => [delivery.id, delivery])),
    [data],
  )

  // The delay wording belongs to this page; coming back from a completed
  // entry restores it.
  useEffect(() => {
    onChange((current) =>
      current.templateKind === 'delayed'
        ? current
        : { ...current, templateKind: 'delayed', template: DEFAULT_TEMPLATE },
    )
  }, [onChange])

  // A delay affects the rest of the run: find the run (the ticket's delivery
  // sits on one; a driver note names one), then take every stop after the
  // position the driver has already reached. The delay moves those ETAs.
  const run = useMemo(() => {
    if (!data || !values.kind) return null
    const record = values[values.kind]
    if (!record || record.kind !== 'delivery_delayed') return null

    let routeId = null
    if (values.kind === 'customer_ticket') {
      const id = record.delivery_delayed?.delivery_id?.trim()
      routeId =
        data.stops.find((stop) => stop.delivery_id === id)?.route_id ?? null
    } else {
      routeId =
        routeInNote(values.note ?? '') ??
        routeForDriver(record.driver, data.employees, data.routes)
    }
    if (!routeId) return null

    const minutes =
      values.kind === 'field_update'
        ? Math.max(
            0,
            Math.round(Number(record.delivery_delayed?.minutes_late) || 0),
          )
        : 0
    const current =
      data.statuses.find((status) => status.route_id === routeId)
        ?.current_position ?? 0
    const stops = data.stops.filter(
      (stop) => stop.route_id === routeId && stop.position > current,
    )
    const newTimes = {}
    for (const stop of stops) {
      newTimes[stop.delivery_id] = timeAt(stop.eta, minutes)
    }
    return {
      routeId,
      minutes,
      ids: stops.map((stop) => stop.delivery_id),
      newTimes,
    }
  }, [data, values])

  const candidates = useMemo(
    () => (run?.ids ?? []).map((id) => byId.get(id)).filter(Boolean),
    [run, byId],
  )

  const newTimes = run?.newTimes ?? {}
  const minutes = run?.minutes ?? 0

  const candidateKey = candidates.map((delivery) => delivery.id).join(',')

  // Once the data is in, every affected customer starts selected. Changing the
  // report resets that unless the operator has already chosen by hand.
  useEffect(() => {
    if (!data) return
    const ids = candidateKey ? candidateKey.split(',') : []
    onChange((current) => {
      if (!current.touched) return { ...current, selected: ids }
      const kept = current.selected.filter((id) => ids.includes(id))
      return kept.length === current.selected.length
        ? current
        : { ...current, selected: kept }
    })
  }, [data, candidateKey, onChange])

  // The run and its shifted times travel with the entry, so Process can move
  // the stops and fill the message without working them out again.
  useEffect(() => {
    if (!data) return
    onChange((current) => {
      const routeId = run?.routeId ?? null
      const shift = run?.minutes ?? 0
      if (current.routeId === routeId && current.minutes === shift) {
        return current
      }
      return {
        ...current,
        routeId,
        minutes: shift,
        newTimes: run?.newTimes ?? {},
      }
    })
  }, [data, run, onChange])

  const selected = action.selected ?? []
  const selectedCount = candidates.filter((delivery) =>
    selected.includes(delivery.id),
  ).length
  const preview =
    candidates.find((delivery) => selected.includes(delivery.id)) ??
    candidates[0] ??
    null

  function toggle(deliveryId) {
    const current = action.selected ?? candidates.map((delivery) => delivery.id)
    const next = current.includes(deliveryId)
      ? current.filter((id) => id !== deliveryId)
      : [...current, deliveryId]
    onChange({ ...action, selected: next, touched: true })
  }

  return (
    <section className="notify">
      <h2>Notify customers about the delay</h2>
      <p className="hint">
        Write one message for the customers still waiting on this run.
      </p>

      {!data && !error && <p>Loading deliveries…</p>}
      {error && <p role="alert">{error}</p>}

      {data && (
        <>
          <fieldset>
            <legend>Customers still waiting</legend>
            {candidates.length === 0 ? (
              <p className="hint">
                No run was found for this report, so there is no one to notify.
              </p>
            ) : (
              <>
                <p className="hint">
                  {selectedCount} of {candidates.length} selected
                </p>
                <ul className="notify-list">
                  {candidates.map((delivery) => (
                    <li key={delivery.id}>
                      <label className="check">
                        <input
                          type="checkbox"
                          checked={selected.includes(delivery.id)}
                          onChange={() => toggle(delivery.id)}
                        />
                        <span>
                          <strong>{delivery.id}</strong> · {delivery.address}
                        </span>
                      </label>
                      <small>
                        Due {deliveryDueDate(delivery.scheduled_date)}
                        {minutes > 0 &&
                          newTimes[delivery.id] &&
                          ` · now ${newTimes[delivery.id]}`}
                      </small>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </fieldset>

          {candidates.length > 0 && (
            <div className="notify-message">
              <div className="field">
                <span id="notify-message-label">Message</span>
                <div className="notify-compose">
                  <textarea
                    id="notify-message"
                    aria-labelledby="notify-message-label"
                    rows={3}
                    value={action.template}
                    onChange={(event) =>
                      onChange({ ...action, template: event.target.value })
                    }
                  />
                  <div className="preview">
                    <small>
                      {preview ? `Preview — delivery ${preview.id}` : 'Preview'}
                    </small>
                    <p>
                      {preview && action.template.trim()
                        ? renderMessage(
                            action.template,
                            preview.id,
                            newTimes[preview.id],
                          )
                        : 'Write a message to see it here.'}
                    </p>
                  </div>
                </div>
              </div>
              <p className="hint">
                Each copy replaces <code>{DELIVERY_PLACEHOLDER}</code> and{' '}
                <code>{NEW_TIME_PLACEHOLDER}</code> with that customer's delivery
                number and time.
              </p>
            </div>
          )}

          <fieldset>
            <legend>When this entry is processed</legend>
            <label className="check">
              <input
                type="radio"
                name="notify-mode"
                checked={action.mode === 'queue'}
                onChange={() => onChange({ ...action, mode: 'queue' })}
              />
              Save a draft for each selected customer
            </label>
            <label className="check">
              <input
                type="radio"
                name="notify-mode"
                checked={action.mode === 'send'}
                onChange={() => onChange({ ...action, mode: 'send' })}
              />
              Send each selected customer a message now
            </label>
            <label className="check">
              <input
                type="radio"
                name="notify-mode"
                checked={action.mode === 'none'}
                onChange={() => onChange({ ...action, mode: 'none' })}
              />
              Don't notify anyone
            </label>
          </fieldset>
        </>
      )}
    </section>
  )
}
