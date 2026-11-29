import { useEffect, useMemo, useState } from 'react'
import { listDeliveries, listDeliveryStops, listRoutes } from './api'
import {
  DEFAULT_DRIVER_TEMPLATE,
  DELIVERY_PLACEHOLDER,
  deliveryDueDate,
} from './notify'

// The second page of a customer's late-delivery enquiry: one message to the
// driver whose run holds that delivery, asking them to check on it. Nothing
// else changes — the run and its ETAs stay exactly as they are.
export default function NotifyDriver({ values, action, onChange }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listDeliveries(), listDeliveryStops(), listRoutes()])
      .then(([deliveries, stops, routes]) => {
        if (!live) return
        setData({ deliveries, stops, routes })
      })
      .catch(() => {
        if (live) setError('Could not load the run for this enquiry.')
      })
    return () => {
      live = false
    }
  }, [])

  const record = values.kind ? values[values.kind] : null
  const deliveryId = record?.delivery_delayed?.delivery_id?.trim() ?? ''

  const delivery = useMemo(
    () => data?.deliveries.find((row) => row.id === deliveryId) ?? null,
    [data, deliveryId],
  )
  const stop = useMemo(
    () => data?.stops.find((row) => row.delivery_id === deliveryId) ?? null,
    [data, deliveryId],
  )
  const route = useMemo(
    () => data?.routes.find((row) => row.route_id === stop?.route_id) ?? null,
    [data, stop],
  )
  const driverName = route?.driver ?? ''

  // The recipient and the wording belong to this page. The delivery fixes the
  // run, so the only choice left is whether to message the driver.
  useEffect(() => {
    if (!data) return
    onChange((current) => {
      const routeId = route?.route_id ?? ''
      if (
        current.driverRouteId === routeId &&
        current.driverName === driverName &&
        current.templateKind === 'driver' &&
        (current.selected ?? []).length === 0
      ) {
        return current
      }
      return {
        ...current,
        driverRouteId: routeId,
        driverName,
        selected: [],
        templateKind: 'driver',
        template:
          current.templateKind === 'driver'
            ? current.template
            : DEFAULT_DRIVER_TEMPLATE,
      }
    })
  }, [data, route, driverName, onChange])

  return (
    <section className="notify">
      <h2>Ask the driver about this delivery</h2>
      <p className="hint">
        Write one message for the driver who has this delivery on their run.
      </p>

      {!data && !error && <p>Loading run…</p>}
      {error && <p role="alert">{error}</p>}

      {data && (
        <>
          <fieldset>
            <legend>Driver</legend>
            {!deliveryId ? (
              <p className="hint">
                This enquiry has no delivery number, so there is no run to
                check.
              </p>
            ) : !stop ? (
              <p className="hint">
                Delivery {deliveryId} is not on a run, so there is no driver to
                message.
              </p>
            ) : (
              <ul className="notify-list">
                <li>
                  <span>
                    <strong>{stop.route_id}</strong> · {driverName || 'Unknown driver'}
                  </span>
                  <small>
                    Delivery {deliveryId} ·{' '}
                    {delivery ? delivery.address : 'not on file'}
                    {delivery && ` · due ${deliveryDueDate(delivery.scheduled_date)}`}
                  </small>
                </li>
              </ul>
            )}
          </fieldset>

          {stop && (
            <div className="notify-message">
              <label className="field" htmlFor="notify-message">
                <span>Message</span>
                <textarea
                  id="notify-message"
                  rows={3}
                  value={action.template}
                  onChange={(event) =>
                    onChange({ ...action, template: event.target.value })
                  }
                />
              </label>
              <p className="hint">
                The message replaces <code>{DELIVERY_PLACEHOLDER}</code> with
                the delivery number. Processing leaves the run as it is.
              </p>
            </div>
          )}

          {stop && (
            <fieldset>
              <legend>When this entry is processed</legend>
              <label className="check">
                <input
                  type="radio"
                  name="notify-mode"
                  checked={action.mode === 'queue'}
                  onChange={() => onChange({ ...action, mode: 'queue' })}
                />
                Save a draft message for the driver
              </label>
              <label className="check">
                <input
                  type="radio"
                  name="notify-mode"
                  checked={action.mode === 'send'}
                  onChange={() => onChange({ ...action, mode: 'send' })}
                />
                Send the driver a message now
              </label>
              <label className="check">
                <input
                  type="radio"
                  name="notify-mode"
                  checked={action.mode === 'none'}
                  onChange={() => onChange({ ...action, mode: 'none' })}
                />
                Don't message the driver
              </label>
            </fieldset>
          )}
        </>
      )}
    </section>
  )
}
