// The placeholders the operator writes in a customer message. Each copy gets
// its own delivery number and updated time when it is queued or sent.
export const DELIVERY_PLACEHOLDER = '{delivery_id}'
export const NEW_TIME_PLACEHOLDER = '{new_time}'

export const DEFAULT_TEMPLATE =
  'Hi, your delivery {delivery_id} is now expected around {new_time}. We are sorry for the wait.'

export const DEFAULT_COMPLETED_TEMPLATE =
  'Hi, your delivery {delivery_id} has been delivered. Thank you.'

export const DEFAULT_DRIVER_TEMPLATE =
  'Hi, the customer for delivery {delivery_id} has asked where it is. Could you check on it?'

export const DEFAULT_CANCEL_TEMPLATE =
  'Hi, the customer for delivery {delivery_id} has cancelled it. Please do not deliver it.'

export const DEFAULT_UNSUCCESSFUL_TEMPLATE =
  'Hi, we tried to deliver {delivery_id} today but could not complete it. We are sorry we missed you.'

// `scheduled_date` is a plain day, so read it as local midnight.
export function deliveryDueDate(value) {
  const date = new Date(`${value}T00:00:00`)
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleDateString(undefined, { dateStyle: 'medium' })
}

export function renderMessage(template, deliveryId, newTime = '') {
  return template
    .replaceAll(DELIVERY_PLACEHOLDER, deliveryId)
    .replaceAll(NEW_TIME_PLACEHOLDER, newTime)
}
