import { useEffect, useRef, useState } from 'react'
import {
  createEntry,
  createOutboundMessages,
  delayRoute,
  deleteCustomerEnquiry,
  deleteFieldReport,
  getEntry,
  getEntryDataSchema,
  markDelivered,
  markFailed,
  updateEntry,
} from '../api'
import { navigate } from '../router'
import { SEED_KEY } from './EntriesPage'
import NotifyCustomers from '../NotifyCustomers'
import NotifyDelivery from '../NotifyDelivery'
import { DEFAULT_TEMPLATE, renderMessage } from '../notify'
import SchemaForm from '../SchemaForm'
import Shell from '../Shell'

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
  // recipient.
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
  })
  // A notify, run shift or delivered mark that already succeeded must not run
  // again if the entry write needs a retry.
  const notified = useRef(false)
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
    // if one was prepared before the kind was changed.
    const record = payload.data?.kind
      ? payload.data[payload.data.kind]
      : null
    const delaying = record?.kind === 'delivery_delayed'
    const finishing =
      record?.kind === 'delivery_completed' ||
      record?.kind === 'unsuccessful_delivery'
    const failed = record?.kind === 'unsuccessful_delivery'
    const reported = record?.kind ? record[record.kind] : null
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

    if (finishing && outcomeId && action.recipientId !== outcomeId) {
      setSaveError('Still loading the delivery. Try again in a moment.')
      return
    }

    if (selected.length > 0 && !action.template.trim()) {
      setSaveError('Write a message before processing.')
      return
    }

    setSaving(true)
    setSaveError(null)

    // The delayed run moves, or the delivery's outcome is stamped, before
    // anything else: a failure leaves the entry untouched, so a retry starts
    // from the same place.
    const shouldShift =
      delaying && action.minutes > 0 && Boolean(action.routeId)
    const shouldMark =
      finishing && Boolean(outcomeId) && action.canMark === true
    const doMark = shouldMark && !marked.current
    const before = shouldShift
      ? delayRoute(action.routeId, action.minutes)
      : doMark
        ? failed
          ? markFailed(outcomeId)
          : markDelivered(outcomeId)
        : Promise.resolve(null)

    before
      .then(() => {
        if (shouldShift) shifted.current = true
        if (doMark) marked.current = true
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
            ? 'This entry is processed and cannot be edited.'
            : 'Could not save. Try again.',
        )
      })
      .finally(() => setSaving(false))
  }

  // A quick note stays open until the form is saved; then it is final.
  const readOnly = Boolean(entry && !entry.draft)
  const heading = readOnly
    ? 'Processed entry'
    : onActionPage
      ? 'Suggested action'
      : entryId
        ? 'Edit entry'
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
            return oneCustomer ? (
              <NotifyDelivery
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
