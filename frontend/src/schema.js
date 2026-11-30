// Reading the JSON Schema served at /api/schema/entry-data.
// Pydantic wraps optional fields as `anyOf: [X, null]`, so most helpers here
// exist to see through that one pattern.

const DEFS = '#/$defs/'

export function resolve(schema, root) {
  const node = schema ?? {}
  if (node.$ref && node.$ref.startsWith(DEFS)) {
    return root.$defs?.[node.$ref.slice(DEFS.length)] ?? {}
  }
  return node
}

// `string | null` -> `string`
export function unwrap(schema, root) {
  const node = resolve(schema, root)
  const options = node.anyOf ?? node.oneOf
  if (Array.isArray(options)) {
    const inner = options.find((option) => option.type !== 'null')
    return inner ? unwrap(inner, root) : node
  }
  return node
}

// The values of a record's `kind` enum. A nested record uses it to say which
// of its alternatives the form should show.
export function kindValues(node) {
  const kind = node?.properties?.kind
  return kind ? (unwrap(kind, node).enum ?? []) : []
}

// Once a kind is chosen, its fields must be answered. The model relaxes one by
// adding `json_schema_extra={"optional": True}`, which reaches the schema as
// `optional: true`.
export function isOptional(schema, root) {
  return resolve(schema, root).optional === true || unwrap(schema, root).optional === true
}

// Starting state for the form: one entry per field the schema declares, seeded
// from a saved record when editing. Keys outside the schema are ignored.
export function initialValues(node, root, seed = {}) {
  const local = unwrap(node, root)
  const values = {}
  for (const [key, field] of Object.entries(local.properties ?? {})) {
    const saved = seed?.[key]
    const resolved = unwrap(field, root)
    if (resolved.enum) {
      // A new entry starts with no choice made, which is the empty option.
      // Prefill can then fill a kind without overwriting a real pick.
      values[key] = resolved.enum.includes(saved)
        ? saved
        : (resolved.default ?? '')
    } else if (resolved.properties) {
      values[key] = initialValues(field, root, saved)
    } else if (resolved.type === 'boolean') {
      values[key] = typeof saved === 'boolean' ? saved : (resolved.default ?? false)
    } else {
      values[key] = saved ?? ''
    }
  }

  // Rows saved before a record had a `kind` still show the record they hold.
  const kinds = kindValues(local)
  if (kinds.length > 0 && !kinds.includes(values.kind)) {
    const filled = kinds.find((kind) => seed?.[kind] && typeof seed[kind] === 'object')
    if (filled) values.kind = filled
  }
  return values
}

// Drop blanks so every optional field really is optional in the payload.
export function prune(value) {
  if (value === null || value === undefined) return undefined

  if (typeof value === 'string') {
    const trimmed = value.trim()
    return trimmed ? trimmed : undefined
  }

  if (Array.isArray(value)) {
    const kept = value.map(prune).filter((item) => item !== undefined)
    return kept.length ? kept : undefined
  }

  if (typeof value === 'object') {
    const kept = {}
    for (const [key, item] of Object.entries(value)) {
      const pruned = prune(item)
      if (pruned !== undefined) kept[key] = pruned
    }
    return Object.keys(kept).length ? kept : undefined
  }

  return value
}

// The payload: only the chosen alternative in each record, then blanks pruned.
export function toPayload(values, root) {
  return prune(keepChosen(values, root, root)) ?? {}
}

// Walk the record and drop every alternative its `kind` does not select. This
// applies at each level, so a nested report follows the same rule as the entry.
function keepChosen(value, node, root) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return value
  const local = unwrap(node, root)
  const properties = local.properties ?? {}
  const kinds = kindValues(local)
  const kept = {}
  for (const [key, item] of Object.entries(value)) {
    if (kinds.includes(key) && value.kind !== key) continue
    kept[key] = properties[key] ? keepChosen(item, properties[key], root) : item
  }
  return kept
}

// An unset field, or one the operator has left blank. `false` and `0` are
// answers, not blanks.
function isBlank(value) {
  if (value === null || value === undefined) return true
  return typeof value === 'string' && value.trim() === ''
}

// Only blanks are filled: anything the operator typed or picked wins. Reports
// whether a value was actually added, so the form can say so honestly.
export function fillBlanks(values, proposed) {
  let changed = false
  const next = { ...values }
  for (const [key, value] of Object.entries(proposed ?? {})) {
    if (value === null || value === undefined) continue
    const current = next[key]
    if (typeof value === 'object') {
      if (current && typeof current === 'object') {
        const merged = fillBlanks(current, value)
        if (merged.changed) {
          next[key] = merged.values
          changed = true
        }
      }
    } else if (isBlank(current)) {
      next[key] = value
      changed = true
    }
  }
  return { values: next, changed }
}

// The screen's words for values the schema only knows by internal name. Keys
// and generated titles both land here, so one thing is spelled one way.
const DISPLAY = {
  query: 'Question',
  field_update: 'Driver report',
  customer_ticket: 'Customer enquiry',
  unsuccessful_delivery: 'Failed delivery',
  delivery_id: 'Delivery number',
  left_with: 'Left with',
  minutes_late: 'Minutes late',
}

export function labelOf(key, ...nodes) {
  if (DISPLAY[key]) return DISPLAY[key]
  const titled = nodes.find((node) => node?.title)
  if (titled) return DISPLAY[titled.title] ?? titled.title
  const words = key.replaceAll('_', ' ')
  return words.charAt(0).toUpperCase() + words.slice(1)
}
