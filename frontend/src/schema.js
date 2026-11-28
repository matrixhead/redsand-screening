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

// The values of the `kind` enum, which also name the properties to hide.
export function kindValues(root) {
  const kind = root.properties?.kind
  return kind ? (unwrap(kind, root).enum ?? []) : []
}

// Starting state for the form: one entry per field the schema declares, seeded
// from a saved record when editing. Keys outside the schema are ignored.
export function initialValues(node, root, depth = 0, seed = {}) {
  const values = {}
  for (const [key, field] of Object.entries(unwrap(node, root).properties ?? {})) {
    // A nested record's `kind` is implied by the branch that contains it.
    if (depth > 0 && key === 'kind') continue

    const saved = seed?.[key]
    const resolved = unwrap(field, root)
    if (resolved.enum) {
      // A new entry starts with no choice made, which is the leading empty
      // option. Prefill can then fill a kind without overwriting a real pick.
      values[key] = resolved.enum.includes(saved)
        ? saved
        : (resolved.default ?? '')
    } else if (resolved.properties) {
      values[key] = initialValues(field, root, depth + 1, saved)
    } else if (resolved.type === 'boolean') {
      values[key] = typeof saved === 'boolean' ? saved : (resolved.default ?? false)
    } else {
      values[key] = saved ?? ''
    }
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

// The payload: blanks pruned, and only the branch matching `kind` kept.
export function toPayload(values, root) {
  const data = prune(values) ?? {}
  for (const branch of kindValues(root)) {
    if (branch !== data.kind) delete data[branch]
  }
  return data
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
