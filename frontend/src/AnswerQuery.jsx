import { useEffect, useMemo, useState } from 'react'
import { listEmployees, listRoutes } from './api'

// The second page of a driver's question: one reply to the driver who asked.
// The answer starts blank, with no template and no preview, and nothing on the
// run changes.
export default function AnswerQuery({ values, action, onChange }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let live = true
    Promise.all([listEmployees(), listRoutes()])
      .then(([employees, routes]) => {
        if (!live) return
        setData({ employees, routes })
      })
      .catch(() => {
        if (live) setError('Could not load the driver for this question.')
      })
    return () => {
      live = false
    }
  }, [])

  const record = values.kind ? values[values.kind] : null
  const question = record?.query?.query?.trim() ?? ''
  const driverId = record?.driver ?? ''
  const driverNumber = /^Driver (\d+)$/.exec(driverId)?.[1]

  const route = useMemo(() => {
    if (!data || !driverNumber) return null
    const employee = data.employees.find(
      (row) => String(row.id) === driverNumber,
    )
    return employee
      ? (data.routes.find((row) => row.driver === employee.name) ?? null)
      : null
  }, [data, driverNumber])

  const routeId = route?.route_id ?? ''
  const driverName = route?.driver ?? driverId

  // The answer belongs to this page. It starts blank, so the operator writes
  // the reply rather than editing a template.
  useEffect(() => {
    if (!data) return
    onChange((current) => {
      if (
        current.driverRouteId === routeId &&
        current.driverName === driverName &&
        current.templateKind === 'answer' &&
        (current.selected ?? []).length === 0
      ) {
        return current
      }
      return {
        ...current,
        driverRouteId: routeId,
        driverName,
        selected: [],
        templateKind: 'answer',
        template: current.templateKind === 'answer' ? current.template : '',
      }
    })
  }, [data, routeId, driverName, onChange])

  return (
    <section className="notify">
      <h2>Answer the driver</h2>
      <p className="hint">Write one reply for the driver who asked.</p>

      {!data && !error && <p>Loading driver…</p>}
      {error && <p role="alert">{error}</p>}

      {data && (
        <>
          <fieldset>
            <legend>Driver</legend>
            {!driverId ? (
              <p className="hint">
                Choose the driver on the previous page first.
              </p>
            ) : !route ? (
              <p className="hint">
                {driverName} has no run to message.
              </p>
            ) : (
              <ul className="notify-list">
                <li>
                  <span>
                    <strong>{route.route_id}</strong> · {route.driver}
                  </span>
                  <small>{question || 'No question was written.'}</small>
                </li>
              </ul>
            )}
          </fieldset>

          {route && (
            <>
              <div className="notify-message">
                <label className="field" htmlFor="notify-message">
                  <span>Answer</span>
                  <textarea
                    id="notify-message"
                    rows={3}
                    value={action.template}
                    onChange={(event) =>
                      onChange({ ...action, template: event.target.value })
                    }
                  />
                </label>
              </div>

              <fieldset>
                <legend>When this entry is processed</legend>
                <label className="check">
                  <input
                    type="radio"
                    name="notify-mode"
                    checked={action.mode === 'queue'}
                    onChange={() => onChange({ ...action, mode: 'queue' })}
                  />
                  Save a draft answer for the driver
                </label>
                <label className="check">
                  <input
                    type="radio"
                    name="notify-mode"
                    checked={action.mode === 'send'}
                    onChange={() => onChange({ ...action, mode: 'send' })}
                  />
                  Send the answer now
                </label>
                <label className="check">
                  <input
                    type="radio"
                    name="notify-mode"
                    checked={action.mode === 'none'}
                    onChange={() => onChange({ ...action, mode: 'none' })}
                  />
                  Don't answer the driver
                </label>
              </fieldset>
            </>
          )}
        </>
      )}
    </section>
  )
}
