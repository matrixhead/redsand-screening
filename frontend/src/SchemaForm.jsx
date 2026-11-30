import { useEffect, useRef, useState } from 'react'
import AiIcon from './AiIcon'
import BusyLabel from './BusyLabel'
import { prefillNote } from './api'
import { pageCountFor } from './formSteps'
import { fillBlanks, initialValues, isOptional, kindValues, labelOf, toPayload, unwrap } from './schema'

const NUMERIC = ['number', 'integer']

// A kind is required, so the select starts empty and Save stays disabled until
// the operator answers it.
const NO_CHOICE = 'Choose…'

// One control per schema field. Nested records become fieldsets, so adding a
// field on the backend shows up here without touching this file.
function Fields({ node, root, value, onChange, depth = 0, readOnly = false }) {
  const kinds = kindValues(unwrap(node, root))

  return Object.entries(unwrap(node, root).properties ?? {}).map(([key, field]) => {
    // The note has its own control above the schema fields.
    if (depth === 0 && key === 'note') return null

    const resolved = unwrap(field, root)
    // Fields the server owns, like the creation time, are never edited here.
    if (field.readOnly || resolved.readOnly) return null
    // Only the alternative matching the record's chosen kind is shown.
    if (kinds.includes(key) && value.kind !== key) return null

    const id = `${depth}-${key}`
    const label = labelOf(key, field, resolved)
    const set = (next) => onChange({ ...value, [key]: next })
    // Fields are required once their kind is chosen, unless the model opts out.
    const optional = isOptional(field, root)

    if (resolved.properties) {
      // A one-field record whose name repeats the field's own label needs no
      // heading: "Query" over "Query" reads like a mistake.
      const children = Object.entries(resolved.properties)
      const only = children.length === 1 ? children[0] : null
      const repeated =
        only &&
        labelOf(only[0], only[1], unwrap(only[1], root)) === labelOf(key, field)

      return (
        <fieldset key={key}>
          {/* The property, not the model, carries the readable name. */}
          {!repeated && <legend>{labelOf(key, field)}</legend>}
          <Fields
            node={field}
            root={root}
            value={value[key] ?? {}}
            onChange={set}
            depth={depth + 1}
            readOnly={readOnly}
          />
        </fieldset>
      )
    }

    if (resolved.enum) {
      // Editing a row saved before the current enum leaves nothing selected.
      const chosen = resolved.enum.includes(value[key]) ? value[key] : ''

      return (
        <label key={key} className="field" htmlFor={id}>
          <span>{label}</span>
          <select
            id={id}
            value={chosen}
            onChange={(e) => set(e.target.value)}
            required={!optional}
            disabled={readOnly}
          >
            <option value="" disabled={!optional}>
              {optional ? 'None' : NO_CHOICE}
            </option>
            {resolved.enum.map((option) => (
              <option key={option} value={option}>
                {labelOf(option)}
              </option>
            ))}
          </select>
        </label>
      )
    }

    if (resolved.type === 'boolean') {
      return (
        <label key={key} className="check" htmlFor={id}>
          <input
            id={id}
            type="checkbox"
            checked={Boolean(value[key])}
            onChange={(e) => set(e.target.checked)}
            disabled={readOnly}
          />
          <span>{label}</span>
        </label>
      )
    }

    const numeric = NUMERIC.includes(resolved.type)

    return (
      <label key={key} className="field" htmlFor={id}>
        <span>{label}</span>
        <input
          id={id}
          type={numeric ? 'number' : 'text'}
          value={value[key] ?? ''}
          required={!optional}
          placeholder={resolved.description ?? ''}
          readOnly={readOnly}
          onChange={(e) =>
            set(numeric && e.target.value !== '' ? Number(e.target.value) : e.target.value)
          }
        />
      </label>
    )
  })
}

export default function SchemaForm({
  schema,
  entry,
  saving,
  error,
  onSubmit,
  onCancel,
  readOnly = false,
  pageContent = null,
  sideContent = null,
  onStepChange = null,
}) {
  const kinds = kindValues(schema)
  const [values, setValues] = useState(() =>
    initialValues(schema, schema, entry?.data ?? {}),
  )
  const [suggesting, setSuggesting] = useState(false)
  const [suggestion, setSuggestion] = useState(null)
  // The latest values, for when the assistant answers after the operator typed.
  const latest = useRef(values)
  useEffect(() => {
    latest.current = values
  }, [values])

  // A page plan only applies to a few kinds, and never to a saved entry.
  // `step` is clamped so a plan that disappears drops back to page one.
  const pages = readOnly ? null : pageCountFor(values)
  const [step, setStep] = useState(0)
  const lastStep = pages ? pages - 1 : 0
  const active = Math.min(step, lastStep)
  const firstPage = !pages || active === 0
  const lastPage = !pages || active === lastStep

  // The page heading follows the step: page two is the action.
  useEffect(() => {
    onStepChange?.(active > 0)
  }, [active, onStepChange])

  function suggest() {
    setSuggesting(true)
    setSuggestion(null)
    // The assistant may still propose a different branch than the chosen kind.
    const chosenRecord = values.kind ? values[values.kind]?.kind || null : null
    prefillNote(values.note ?? '', values.kind || null, chosenRecord)
      .then(({ data }) => {
        const keys = Object.keys(data ?? {})
        if (keys.length === 0) {
          setSuggestion('No suggestions.')
          return
        }

        // Read against the newest values: the operator may have typed since.
        const current = latest.current

        // A branch the chosen kind hides would fill values nobody can see.
        const branch = keys.find((key) => data[key] && typeof data[key] === 'object')
        if (branch && current.kind && current.kind !== branch) {
          setSuggestion(`That reads like ${labelOf(branch)}. Change the kind to fill it in.`)
          return
        }

        // The same applies one level down, to the record inside the kind.
        const proposed = branch ? data[branch] : null
        const nested = proposed?.kind
        const chosen = branch ? current[branch]?.kind : ''
        if (nested && chosen && nested !== chosen) {
          setSuggestion(`That reads like ${labelOf(nested)}. Change the kind to fill it in.`)
          return
        }

        // Fields the operator already filled keep their value.
        const merged = fillBlanks(current, data)
        if (!merged.changed) {
          setSuggestion('Nothing new to fill in. Check before saving.')
          return
        }
        setValues(merged.values)
        setSuggestion('Filled in the blanks. Check before saving.')
      })
      .catch(() => setSuggestion('Assistant unavailable. Fill it in yourself.'))
      .finally(() => setSuggesting(false))
  }

  function submit(event) {
    event.preventDefault()
    // The browser has already checked this page, so advancing is safe. Only the
    // last page writes.
    if (!lastPage) {
      setStep(active + 1)
      return
    }
    onSubmit({ data: toPayload(values, schema) })
  }

  // One form, with an optional second pane beside it. The pane is a sibling of
  // the form, never inside it, so it can hold its own controls.
  const side = !firstPage ? sideContent?.(values) ?? null : null
  const form = (
    <form className="panel" onSubmit={submit}>
      {firstPage && values.created_at && (
        <p className="hint">Created {new Date(values.created_at).toLocaleString()}</p>
      )}

      {readOnly && <p className="hint">Saved. This entry cannot be edited.</p>}

      {firstPage && (
        <label className="field" htmlFor="note">
          <span>Note</span>
          <textarea
            id="note"
            rows={2}
            value={values.note ?? ''}
            onChange={(e) => setValues({ ...values, note: e.target.value })}
            readOnly={readOnly}
          />
        </label>
      )}

      {!readOnly && firstPage && (
        <div className="actions">
          <button
            type="button"
            className="ghost"
            onClick={suggest}
            disabled={suggesting || !values.note?.trim() || !kinds.includes(values.kind)}
          >
            <AiIcon active={suggesting} />
            <BusyLabel
              busy={suggesting}
              idle="Suggest fields"
              active="Reading…"
            />
          </button>
          {suggestion && <p className="hint">{suggestion}</p>}
        </div>
      )}
      {firstPage && (
        <Fields
          node={schema}
          root={schema}
          value={values}
          onChange={setValues}
          readOnly={readOnly}
        />
      )}
      {!firstPage && pageContent?.(values)}

      {error && <p role="alert">{error}</p>}

      <div className="actions">
        {!readOnly && (
          <button type="submit" disabled={saving || !kinds.includes(values.kind)}>
            {lastPage ? (saving ? 'Saving…' : 'Save entry') : 'Next'}
          </button>
        )}
        {!readOnly && pages && active > 0 && (
          <button
            type="button"
            className="ghost"
            onClick={() => setStep(active - 1)}
            disabled={saving}
          >
            Previous
          </button>
        )}
        <button type="button" className="ghost" onClick={onCancel} disabled={saving}>
          {readOnly ? 'Back' : 'Cancel'}
        </button>
      </div>
    </form>
  )

  return side ? (
    <div className="form-with-side">
      {form}
      {side}
    </div>
  ) : (
    form
  )
}
