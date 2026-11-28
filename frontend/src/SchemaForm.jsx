import { useState } from 'react'
import { prefillNote } from './api'
import { fillBlanks, initialValues, isOptional, kindValues, labelOf, toPayload, unwrap } from './schema'

const NUMERIC = ['number', 'integer']

// A kind is required, so the select starts empty and Save stays disabled until
// the operator answers it.
const NO_CHOICE = 'Choose…'

// One control per schema field. Nested records become fieldsets, so adding a
// field on the backend shows up here without touching this file.
function Fields({ node, root, value, onChange, depth = 0 }) {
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

    if (resolved.properties) {
      return (
        <fieldset key={key}>
          {/* The property, not the model, carries the readable name. */}
          <legend>{labelOf(key, field)}</legend>
          <Fields
            node={field}
            root={root}
            value={value[key] ?? {}}
            onChange={set}
            depth={depth + 1}
          />
        </fieldset>
      )
    }

    if (resolved.enum) {
      // Editing a row saved before the current enum leaves nothing selected.
      const chosen = resolved.enum.includes(value[key]) ? value[key] : ''
      // An optional enum can be cleared back to no choice; a required one
      // starts on the placeholder until answered.
      const optional = isOptional(field, root)

      return (
        <label key={key} className="field" htmlFor={id}>
          <span>{label}</span>
          <select id={id} value={chosen} onChange={(e) => set(e.target.value)} required={!optional}>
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
          placeholder={resolved.description ?? ''}
          onChange={(e) =>
            set(numeric && e.target.value !== '' ? Number(e.target.value) : e.target.value)
          }
        />
      </label>
    )
  })
}

export default function SchemaForm({ schema, entry, saving, error, onSubmit, onCancel }) {
  const kinds = kindValues(schema)
  const [values, setValues] = useState(() =>
    initialValues(schema, schema, entry?.data ?? {}),
  )
  const [suggesting, setSuggesting] = useState(false)
  const [suggestion, setSuggestion] = useState(null)

  function suggest() {
    setSuggesting(true)
    setSuggestion(null)
    // With no kind chosen yet the assistant may propose one as well; the same
    // goes for the record inside it.
    const chosenRecord = values.kind ? values[values.kind]?.kind || null : null
    prefillNote(values.note ?? '', values.kind || null, chosenRecord)
      .then(({ data }) => {
        const keys = Object.keys(data ?? {})
        if (keys.length === 0) {
          setSuggestion('No suggestions.')
          return
        }

        // A branch the chosen kind hides would fill values nobody can see.
        const branch = keys.find((key) => data[key] && typeof data[key] === 'object')
        if (branch && values.kind && values.kind !== branch) {
          setSuggestion(`That reads like ${labelOf(branch)}. Change the kind to fill it in.`)
          return
        }

        // The same applies one level down, to the record inside the kind.
        const proposed = branch ? data[branch] : null
        const nested = proposed?.kind
        const chosen = branch ? values[branch]?.kind : ''
        if (nested && chosen && nested !== chosen) {
          setSuggestion(`That reads like ${labelOf(nested)}. Change the kind to fill it in.`)
          return
        }

        setValues((current) => {
          // Re-read the kinds: they may have changed while the assistant was reading.
          if (branch && current.kind && current.kind !== branch) return current
          if (nested && branch && current[branch]?.kind && current[branch].kind !== nested) {
            return current
          }
          return fillBlanks(current, data)
        })
        setSuggestion('Filled in the blanks. Check before saving.')
      })
      .catch(() => setSuggestion('Assistant unavailable. Fill it in yourself.'))
      .finally(() => setSuggesting(false))
  }

  function submit(event) {
    event.preventDefault()
    onSubmit({ data: toPayload(values, schema) })
  }

  return (
    <form className="panel" onSubmit={submit}>
      {values.created_at && (
        <p className="hint">Created {new Date(values.created_at).toLocaleString()}</p>
      )}

      <label className="field" htmlFor="note">
        <span>Note</span>
        <textarea
          id="note"
          rows={2}
          value={values.note ?? ''}
          onChange={(e) => setValues({ ...values, note: e.target.value })}
        />
      </label>

      <div className="actions">
        <button
          type="button"
          className="ghost"
          onClick={suggest}
          disabled={suggesting || !values.note?.trim()}
        >
          {suggesting ? 'Reading…' : 'Suggest fields'}
        </button>
        {suggestion && <p className="hint">{suggestion}</p>}
      </div>
      <Fields node={schema} root={schema} value={values} onChange={setValues} />

      {error && <p role="alert">{error}</p>}

      <div className="actions">
        <button type="submit" disabled={saving || !kinds.includes(values.kind)}>
          {saving ? 'Saving…' : 'Save entry'}
        </button>
        <button type="button" className="ghost" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
      </div>
    </form>
  )
}
