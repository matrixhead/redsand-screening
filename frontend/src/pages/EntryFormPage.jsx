import { useEffect, useRef, useState } from 'react'
import {
  createEntry,
  createOutboundMessages,
  createRouteMessage,
  delayRoute,
  deleteCustomerEnquiry,
  deleteFieldReport,
  getEntry,
  getEntryDataSchema,
  markDelivered,
  markFailed,
  updateEntry,
  updateRouteMessage,
} from '../api'
import { navigate } from '../router'
import { SEED_KEY } from './EntriesPage'
import AnswerQuery from '../AnswerQuery'
import NotifyCustomers from '../NotifyCustomers'
import NotifyDelivery from '../NotifyDelivery'
import NotifyDriver from '../NotifyDriver'
import { DEFAULT_TEMPLATE, renderMessage } from '../notify'
import SchemaForm from '../SchemaForm'
import Shell from '../Shell'
import CorpusPane from '../CorpusPane'

// A raw feed item waits here until the operator saves or leaves the form.
function readSeed(entryId) {
  if (entryId) return null
  try {
    return JSON.parse(sessionStorage.getItem(SEED_KEY) || 'null')
  } catch {
    return null
  }
}

// One page for both jobs: `entryId` set means edit, absent means new.
export default function EntryFormPage({ entryId }) {
  const [seed] = useState(() => readSeed(entryId))
  const [schema, setSchema] = useState(null)
  const [entry, setEntry] = useState(null)
  const [loadError, setLoadError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)
  const [onActionPage, setOnActionPage] = useState(false)
  // The action page's choices: which customers, what to say, and whether it
  // waits as a draft or goes out now. A completed or failed delivery has one
  // recipient; a customer's late enquiry has one driver.
  const [action, setAction] = useState({
    mode: 'queue',
    selected: null,
    routeId: null,
    minutes: 0,
    newTimes: {},
    touched: false,
    template: DEFAULT_TEMPLATE,
    templateKind: 'delayed',
    recipientId: null,
    canMark: null,
    driverRouteId: null,
    driverName: '',
  })
  // A notify, run shift or delivered mark that already succeeded must not run
  // again if the entry write needs a retry.
  const notified = useRef(false)
  const messaged = useRef(false)
  const shifted = useRef(false)
  const marked = useRef(false)

  // Leaving without saving drops the hand-off, so the next new entry starts blank.
  useEffect(
    () => () => {
      sessionStorage.removeItem(SEED_KEY)
    },
    [],
  )

  // The form is drawn from the schema, so the page cannot render without it.
  useEffect(() => {
    let live = true
    Promise.all([
      getEntryDataSchema(),
      entryId ? getEntry(entryId) : Promise.resolve(null),
    ])
      .then(([loadedSchema, loadedEntry]) => {
        if (!live) return
        setSchema(loadedSchema)
        setEntry(loadedEntry)
      })
      .catch((error) => {
        if (!live) return
        setLoadError(error.status === 404 ? 'Entry not found.' : 'Could not load the form.')
      })
    return () => {
      live = false
    }
  }, [entryId, attempt])

  function retry() {
    setLoadError(null)
    setAttempt((count) => count + 1)
  }

  function save(payload) {
    // Only a delayed, completed or failed delivery has a message action, even
    // if one was prepared before the kind was changed. A customer's late or
    // cancelled delivery messages one driver; a driver's delay messages the
    // customers.
    const record = payload.data?.kind
      ? payload.data[payload.data.kind]
      : null
    const reported = record?.kind ? record[record.kind] : null
    const ticket = payload.data?.kind === 'customer_ticket'
    const driving =
      ticket &&
      (record?.kind === 'delivery_delayed' ||
        record?.kind === 'cancellation_request')
    const delaying = !ticket && record?.kind === 'delivery_delayed'
    const finishing =
      record?.kind === 'delivery_completed' ||
      record?.kind === 'unsuccessful_delivery'
    const answering = !ticket && record?.kind === 'query'
    const failed = record?.kind === 'unsuccessful_delivery'
    const outcomeId = finishing ? (reported?.delivery_id?.trim() ?? '') : ''
    const selected =
      action.mode === 'none'
        ? []
        : delaying || finishing
          ? (action.selected ?? [])
          : []

    if (delaying && action.mode !== 'none' && action.selected === null) {
      setSaveError('Still loading the affected deliveries. Try again in a moment.')
      return
    }

    if (driving && action.mode !== 'none' && action.driverRouteId === null) {
      setSaveError('Still loading the route. Try again in a moment.')
      return
    }

    if (answering && action.mode !== 'none' && action.driverRouteId === null) {
      setSaveError('Still loading the driver. Try again in a moment.')
      return
    }

    if (finishing && outcomeId && action.recipientId !== outcomeId) {
      setSaveError('Still loading the delivery. Try again in a moment.')
      return
    }

    if (selected.length > 0 && !action.template.trim()) {
      setSaveError('Write a message before saving.')
      return
    }

    if (driving && action.mode !== 'none' && action.driverRouteId && !action.template.trim()) {
      setSaveError('Write a message before saving.')
      return
    }

    if (answering && action.mode !== 'none' && action.driverRouteId && !action.template.trim()) {
      setSaveError('Write an answer before saving.')
      return
    }

    setSaving(true)
    setSaveError(null)

    // The delayed run moves, or the delivery's outcome is stamped, or the
    // driver is messaged, before anything else: a failure leaves the entry
    // untouched, so a retry starts from the same place.
    const shouldShift =
      delaying && action.minutes > 0 && Boolean(action.routeId)
    const shouldMark =
      finishing && Boolean(outcomeId) && action.canMark === true
    const doMark = shouldMark && !marked.current
    const shouldMessageDriver =
      driving &&
      action.mode !== 'none' &&
      Boolean(action.driverRouteId)
    const doMessageDriver = shouldMessageDriver && !messaged.current
    const driverDeliveryId = shouldMessageDriver
      ? (reported?.delivery_id?.trim() ?? '')
      : ''
    const sendDriverNow = action.mode === 'send'
    const shouldAnswer =
      answering && action.mode !== 'none' && Boolean(action.driverRouteId)
    const doAnswer = shouldAnswer && !messaged.current
    const answerText = shouldAnswer ? action.template.trim() : ''
    const before = shouldShift
      ? delayRoute(action.routeId, action.minutes)
      : doMark
        ? failed
          ? markFailed(outcomeId)
          : markDelivered(outcomeId)
        : doMessageDriver
          ? createRouteMessage({
              route_id: action.driverRouteId,
              msg: renderMessage(action.template, driverDeliveryId),
            }).then((message) =>
              sendDriverNow
                ? updateRouteMessage(message.id, { sent: true })
                : message,
            )
          : doAnswer
            ? createRouteMessage({
                route_id: action.driverRouteId,
                msg: answerText,
              }).then((message) =>
                sendDriverNow
                  ? updateRouteMessage(message.id, { sent: true })
                  : message,
              )
            : Promise.resolve(null)

    before
      .then(() => {
        if (shouldShift) shifted.current = true
        if (doMark) marked.current = true
        if (doMessageDriver || doAnswer) messaged.current = true
        if (selected.length === 0 || notified.current) return null
        return createOutboundMessages(
          selected.map((deliveryId) => ({
            delivery_id: deliveryId,
            msg: renderMessage(
              action.template,
              deliveryId,
              delaying ? action.newTimes?.[deliveryId] : undefined,
            ),
          })),
          action.mode === 'send',
        )
      })
      .then(() => {
        if (selected.length > 0) notified.current = true
        return entryId ? updateEntry(entryId, payload) : createEntry(payload)
      })
      .then(() => {
        // The raw row leaves the inbox only after the entry is safely saved.
        // If that delete fails the entry still stands, so let the row be.
        if (seed?.source === 'report') {
          return deleteFieldReport(seed.id).catch(() => null)
        }
        if (seed?.source === 'enquiry') {
          return deleteCustomerEnquiry(seed.id).catch(() => null)
        }
        return null
      })
      .then(() => navigate('/'))
      .catch((error) => {
        if (error?.status === 400 && error.detail) {
          setSaveError(`${error.detail}.`)
          return
        }
        setSaveError(
          error?.status === 409
            ? 'This entry is saved and cannot be edited.'
            : 'Could not save. Try again.',
        )
      })
      .finally(() => setSaving(false))
  }

  // A quick note stays open until the form is saved; then it is final.
  const readOnly = Boolean(entry && !entry.draft)
  const heading = readOnly
    ? 'Saved entry'
    : onActionPage
      ? 'Follow-up'
      : entryId
        ? entry?.draft
          ? 'Complete entry'
          : 'Edit entry'
        : 'New entry'

  return (
    <Shell
      narrow
      actions={
        <a className="button ghost" href="#/">
          Back
        </a>
      }
    >
      <header className="page-head">
        <h1>{heading}</h1>
      </header>

      {schema && (
        <SchemaForm
          schema={schema}
          entry={
            entry ??
            (seed
              ? {
                  data: {
                    kind: seed.kind,
                    note: seed.note,
                    // A raw report already knows which driver filed it.
                    ...(seed.source === 'report' && seed.driverId
                      ? { field_update: { driver: `Driver ${seed.driverId}` } }
                      : {}),
                  },
                }
              : null)
          }
          saving={saving}
          error={saveError}
          onSubmit={save}
          onCancel={() => navigate('/')}
          readOnly={readOnly}
          onStepChange={setOnActionPage}
          pageContent={(values) => {
            const record = values.kind ? values[values.kind] : null
            const oneCustomer =
              record?.kind === 'delivery_completed' ||
              record?.kind === 'unsuccessful_delivery'
            const oneDriver =
              values.kind === 'customer_ticket' &&
              (record?.kind === 'delivery_delayed' ||
                record?.kind === 'cancellation_request')
            const answering =
              values.kind === 'field_update' && record?.kind === 'query'
            return oneCustomer ? (
              <NotifyDelivery
                values={values}
                action={action}
                onChange={setAction}
              />
            ) : oneDriver ? (
              <NotifyDriver
                values={values}
                action={action}
                onChange={setAction}
              />
            ) : answering ? (
              <AnswerQuery
                values={values}
                action={action}
                onChange={setAction}
              />
            ) : (
              <NotifyCustomers
                values={values}
                action={action}
                onChange={setAction}
              />
            )
          }}
          sideContent={(values) => {
            const record = values.kind ? values[values.kind] : null
            const answering =
              values.kind === 'field_update' && record?.kind === 'query'
            return answering ? (
              <CorpusPane
                question={record?.query?.query?.trim() ?? ''}
                onInsert={(passage) =>
                  setAction((current) => ({
                    ...current,
                    template: current.template.trim()
                      ? `${current.template.trimEnd()}\n\n${passage}`
                      : passage,
                  }))
                }
              />
            ) : null
          }}
        />
      )}

      {!schema && (
        <p role="alert">
          {loadError ?? 'Loading form…'}{' '}
          {loadError && (
            <button type="button" className="link" onClick={retry}>
              Retry
            </button>
          )}
        </p>
      )}
    </Shell>
  )
}
