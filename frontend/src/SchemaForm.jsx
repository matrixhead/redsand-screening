import { useState } from 'react'
import { initialValues, kindValues, labelOf, toPayload, unwrap } from './schema'

const NUMERIC = ['number', 'integer']

// One control per schema field. Nested records become fieldsets, so adding a
// field on the backend shows up here without touching this file.
function Fields({ node, root, value, onChange, depth = 0 }) {
  const kinds = kindValues(root)

  return Object.entries(unwrap(node, root).properties ?? {}).map(([key, field]) => {
    // Nested `kind` is implied by the branch; top-level `kind` is the selector.
    if (depth > 0 && key === 'kind') return null

    const resolved = unwrap(field, root)
    // Only the branch matching the chosen kind is shown.
    if (depth === 0 && kinds.includes(key) && value.kind !== key) return null

    const id = `${depth}-${key}`
    const label = labelOf(key, field, resolved)
    const set = (next) => onChange({ ...value, [key]: next })

    if (resolved.properties) {
      return (
        <fieldset key={key}>
          <legend>{label}</legend>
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
      return (
        <label key={key} className="field" htmlFor={id}>
          <span>{label}</span>
          <select id={id} value={value[key] ?? ''} onChange={(e) => set(e.target.value)}>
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
  const [note, setNote] = useState(entry?.note ?? '')
  const [values, setValues] = useState(() =>
    initialValues(schema, schema, 0, entry?.data ?? {}),
  )

  function submit(event) {
    event.preventDefault()
    onSubmit({ note: note.trim() || null, data: toPayload(values, schema) })
  }

  return (
    <form className="panel" onSubmit={submit}>
      <label className="field" htmlFor="note">
        <span>Note</span>
        <textarea
          id="note"
          rows={2}
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
      </label>

      <Fields node={schema} root={schema} value={values} onChange={setValues} />

      {error && <p role="alert">{error}</p>}

      <div className="actions">
        <button type="submit" disabled={saving}>
          {saving ? 'Saving…' : 'Save entry'}
        </button>
        <button type="button" className="ghost" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
      </div>
    </form>
  )
}
