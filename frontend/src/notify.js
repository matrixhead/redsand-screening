// The placeholders the operator writes in a customer message. Each copy gets
// its own delivery number and updated time when it is queued or sent.
export const DELIVERY_PLACEHOLDER = '{delivery_id}'
export const NEW_TIME_PLACEHOLDER = '{new_time}'

export const DEFAULT_TEMPLATE =
  'Hi, your delivery {delivery_id} is now expected around {new_time}. We are sorry for the wait.'

export function renderMessage(template, deliveryId, newTime = '') {
  return template
    .replaceAll(DELIVERY_PLACEHOLDER, deliveryId)
    .replaceAll(NEW_TIME_PLACEHOLDER, newTime)
}
