import { useState } from 'react'
import { prefillNote } from './api'
import { fillBlanks, initialValues, kindValues, labelOf, toPayload, unwrap } from './schema'

const NUMERIC = ['number', 'integer']

// `unstructured` is the "no kind" choice: the select shows it as the empty
// option instead of a kind an operator has to read and understand.
const NO_KIND = 'unstructured'
const NO_KIND_LABEL = 'No kind'

// One control per schema field. Nested records become fieldsets, so adding a
// field on the backend shows up here without touching this file.
function Fields({ node, root, value, onChange, depth = 0 }) {
  const kinds = kindValues(root)

  return Object.entries(unwrap(node, root).properties ?? {}).map(([key, field]) => {
    // Nested `kind` is implied by the branch; top-level `kind` is the selector.
    if (depth > 0 && key === 'kind') return null
    // The note has its own control above the schema fields.
    if (depth === 0 && key === 'note') return null

    const resolved = unwrap(field, root)
    // Fields the server owns, like the creation time, are never edited here.
    if (field.readOnly || resolved.readOnly) return null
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
      // "No kind" is a real value, but it reads as an empty choice, so it leads
      // the list with an empty option value.
      const choices = resolved.enum.map((option) =>
        option === NO_KIND
          ? { value: '', label: NO_KIND_LABEL }
          : { value: option, label: labelOf(option) },
      )
      const blank = choices.findIndex((choice) => choice.value === '')
      if (blank > 0) choices.unshift(...choices.splice(blank, 1))

      const chosen = value[key] === NO_KIND ? '' : (value[key] ?? '')

      return (
        <label key={key} className="field" htmlFor={id}>
          <span>{label}</span>
          <select
            id={id}
            value={chosen}
            onChange={(e) => set(e.target.value === '' ? NO_KIND : e.target.value)}
          >
            {choices.map((choice) => (
              <option key={choice.value || NO_KIND} value={choice.value}>
                {choice.label}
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
  const [values, setValues] = useState(() =>
    initialValues(schema, schema, 0, entry?.data ?? {}),
  )
  const [suggesting, setSuggesting] = useState(false)
  const [suggestion, setSuggestion] = useState(null)

  function suggest() {
    setSuggesting(true)
    setSuggestion(null)
    prefillNote(values.note ?? '', values.kind === NO_KIND ? null : values.kind || null)
      .then(({ data }) => {
        const keys = Object.keys(data ?? {})
        if (keys.length === 0) {
          setSuggestion('No suggestions.')
          return
        }

        // "No kind" is the absence of a choice, so the assistant may make one.
        const kind = values.kind === NO_KIND ? '' : values.kind
        // A branch the chosen kind hides would fill values nobody can see.
        const branch = keys.find((key) => data[key] && typeof data[key] === 'object')
        if (branch && kind && kind !== branch) {
          setSuggestion(`That reads like ${labelOf(branch)}. Change Kind to fill it in.`)
          return
        }

        setValues((current) => {
          // Re-read the kind: it may have changed while the assistant was reading.
          const currentKind = current.kind === NO_KIND ? '' : current.kind
          if (branch && currentKind && currentKind !== branch) return current
          return fillBlanks({ ...current, kind: currentKind }, data)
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
