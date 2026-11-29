// Entry kinds that take more than one page. The key is the entry kind and the
// record kind inside it; the value names each page. Kinds not named here stay a
// single page. The second delivery-delayed page is an empty placeholder for now:
// page one keeps every field, so nothing is written until Process on the last page.
const PAGED = {
  'field_update.delivery_delayed': ['Report', 'Next part'],
  'customer_ticket.delivery_delayed': ['Enquiry', 'Next part'],
}

// The pages for the values on screen, or null when the form is a single page.
export function stepsFor(values) {
  const recordKind = values?.kind ? values[values.kind]?.kind : null
  return PAGED[`${values?.kind}.${recordKind}`] ?? null
}
