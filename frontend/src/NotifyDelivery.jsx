import { useEffect, useMemo, useState } from 'react'
import { listDeliveries, listDeliveryStops } from './api'
import {
  DEFAULT_COMPLETED_TEMPLATE,
  DEFAULT_UNSUCCESSFUL_TEMPLATE,
  DELIVERY_PLACEHOLDER,
  deliveryDueDate,
} from './notify'

// The second page of a completed or failed delivery report: one message to the
// customer whose parcel was handed over or could not be delivered. Processing
// also stamps that stop, either delivered or failed.
export default function NotifyDelivery({ values, action, onChange }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listDeliveries(), listDeliveryStops()])
      .then(([deliveries, stops]) => {
        if (!live) return
        setData({ deliveries, stops })
      })
      .catch(() => {
        if (live) setError('Could not load the delivery for this report.')
      })
    return () => {
      live = false
    }
  }, [])

  const record = values.kind ? values[values.kind] : null
  const failed = record?.kind === 'unsuccessful_delivery'
  const recordKind = record?.kind
  const deliveryId = record?.[recordKind]?.delivery_id?.trim() ?? ''
  const templateKind = failed ? 'unsuccessful' : 'completed'
  const defaultTemplate = failed
    ? DEFAULT_UNSUCCESSFUL_TEMPLATE
    : DEFAULT_COMPLETED_TEMPLATE

  const delivery = useMemo(
    () => data?.deliveries.find((row) => row.id === deliveryId) ?? null,
    [data, deliveryId],
  )
  const stop = useMemo(
    () => data?.stops.find((row) => row.delivery_id === deliveryId) ?? null,
    [data, deliveryId],
  )
  const canMark = Boolean(stop)

  // The recipient and the wording belong to this page. The id is fixed by the
  // report, so the only choice left is whether to send.
  useEffect(() => {
    if (!data) return
    onChange((current) => {
      const ids = delivery ? [deliveryId] : []
      if (
        current.recipientId === deliveryId &&
        current.canMark === canMark &&
        current.templateKind === templateKind &&
        (current.selected ?? []).join(',') === ids.join(',')
      ) {
        return current
      }
      return {
        ...current,
        recipientId: deliveryId,
        canMark,
        selected: ids,
        touched: false,
        templateKind,
        template:
          current.templateKind === templateKind
            ? current.template
            : defaultTemplate,
      }
    })
  }, [
    data,
    deliveryId,
    delivery,
    canMark,
    templateKind,
    defaultTemplate,
    onChange,
  ])

  return (
    <section className="notify">
      <h2>{failed ? 'Confirm the failed attempt' : 'Confirm the delivery'}</h2>
      <p className="hint">
        {failed
          ? 'Write one message for the customer whose delivery could not be completed.'
          : 'Write one message for the customer whose delivery is complete.'}
      </p>

      {!data && !error && <p>Loading delivery…</p>}
      {error && <p role="alert">{error}</p>}

      {data && (
        <>
          <fieldset>
            <legend>Customer</legend>
            {!deliveryId ? (
              <p className="hint">
                This report has no delivery number, so there is no customer to
                notify.
              </p>
            ) : !delivery ? (
              <p className="hint">
                Delivery {deliveryId} is not on file, so there is no customer to
                notify.
              </p>
            ) : (
              <ul className="notify-list">
                <li>
                  <span>
                    <strong>{delivery.id}</strong> · {delivery.address}
                  </span>
                  <small>Due {deliveryDueDate(delivery.scheduled_date)}</small>
                </li>
              </ul>
            )}
          </fieldset>

          {delivery && (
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
                the customer's delivery number.
              </p>
            </div>
          )}

          {deliveryId && (
            <p className="hint">
              {canMark
                ? failed
                  ? `Processing also logs delivery ${deliveryId} as a failed attempt on ${stop.route_id}.`
                  : `Processing also marks delivery ${deliveryId} as delivered on ${stop.route_id}.`
                : failed
                  ? `Delivery ${deliveryId} is not on a run, so the failed attempt cannot be logged.`
                  : `Delivery ${deliveryId} is not on a run, so it cannot be marked delivered.`}
            </p>
          )}

          {delivery && (
            <fieldset>
              <legend>When this entry is processed</legend>
              <label className="check">
                <input
                  type="radio"
                  name="notify-mode"
                  checked={action.mode === 'queue'}
                  onChange={() => onChange({ ...action, mode: 'queue' })}
                />
                Save a draft message
              </label>
              <label className="check">
                <input
                  type="radio"
                  name="notify-mode"
                  checked={action.mode === 'send'}
                  onChange={() => onChange({ ...action, mode: 'send' })}
                />
                Send the message now
              </label>
              <label className="check">
                <input
                  type="radio"
                  name="notify-mode"
                  checked={action.mode === 'none'}
                  onChange={() => onChange({ ...action, mode: 'none' })}
                />
                Don't notify the customer
              </label>
            </fieldset>
          )}
        </>
      )}
    </section>
  )
}
