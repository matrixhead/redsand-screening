// Entry kinds that take more than one page. The key is the entry kind and the
// record kind inside it. Kinds not named here stay a single page. Both
// delivery-delayed and delivery-completed second pages are the customer
// message action.
const PAGED = new Set([
  'field_update.delivery_delayed',
  'field_update.delivery_completed',
  'customer_ticket.delivery_delayed',
])

// How many pages the values on screen need, or null for a single page.
export function pageCountFor(values) {
  const recordKind = values?.kind ? values[values.kind]?.kind : null
  return PAGED.has(`${values?.kind}.${recordKind}`) ? 2 : null
}
