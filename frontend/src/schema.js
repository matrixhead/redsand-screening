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

// A field that may be null can be left unanswered.
export function isOptional(schema, root) {
  const node = resolve(schema, root)
  const options = node.anyOf ?? node.oneOf
  return Array.isArray(options) && options.some((option) => option.type === 'null')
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

// Only blanks are filled: anything the operator typed or picked wins.
export function fillBlanks(values, proposed) {
  const next = { ...values }
  for (const [key, value] of Object.entries(proposed ?? {})) {
    const current = next[key]
    if (value && typeof value === 'object') {
      if (current && typeof current === 'object') {
        next[key] = fillBlanks(current, value)
      }
    } else if (current === '' || current === null || current === undefined) {
      next[key] = value
    }
  }
  return next
}

export function labelOf(key, ...nodes) {
  const titled = nodes.find((node) => node?.title)
  if (titled) return titled.title
  const words = key.replaceAll('_', ' ')
  return words.charAt(0).toUpperCase() + words.slice(1)
}
