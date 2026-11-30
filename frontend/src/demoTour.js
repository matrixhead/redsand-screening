import { navigate } from './router'

// One entry per stop on the tour. `prepare` puts the screen into the state the
// step describes, and `target` says what the spotlight sits on. The steps act
// like an operator: they click the real buttons and type into the real fields,
// so everything they make is a real entry in this browser's copy.
//
// Every helper checks the tour's epoch first. Restarting or leaving the demo
// bumps it, so a click that was already queued cannot fire after the tour has
// gone.

const ANSWER =
  'Yes, card it. Wait two minutes, then ring or knock and try the contact number. With no safe place, leave the calling card with the reattempt date and scan the parcel as attempted.'

const QUICK_NOTE =
  'Gate code at Cross Green is 4412. Tell drivers to use the side entrance.'

const QUESTION =
  'What do I do with the dl-8334 stop, gate locked?'

let epoch = 0

export function beginTour() {
  epoch += 1
  return epoch
}

export function endTour() {
  epoch += 1
}

const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

function check(stamp) {
  if (stamp !== epoch) throw new Error('tour ended')
}

// Poll for something that a page, a request or the model is still producing.
async function until(read, stamp, timeout = 15000) {
  const started = Date.now()
  for (;;) {
    check(stamp)
    const found = read()
    if (found) return found
    if (Date.now() - started > timeout) throw new Error('tour step timed out')
    await pause(80)
  }
}

function textOf(element) {
  return (element?.textContent ?? '').replace(/\s+/g, ' ').trim()
}

function button(label, root = document) {
  const buttons = [...root.querySelectorAll('button')]
  return (
    buttons.find((element) => textOf(element) === label) ??
    buttons.find((element) => textOf(element).includes(label)) ??
    null
  )
}

function tab(label) {
  return (
    [...document.querySelectorAll('[role="tab"]')].find(
      (element) => textOf(element) === label,
    ) ?? null
  )
}

// The tour card has its own Next, so a form button must be looked up inside the
// form or it could find the card's instead.
function formButton(label) {
  return button(label, document.querySelector('form.panel') ?? document)
}

// React keeps its own copy of a field, so a plain assignment is ignored. Set
// through the prototype's setter and dispatch the event React listens for.
function setValue(element, value) {
  const proto =
    element instanceof HTMLTextAreaElement
      ? HTMLTextAreaElement.prototype
      : element instanceof HTMLSelectElement
        ? HTMLSelectElement.prototype
        : HTMLInputElement.prototype
  Object.getOwnPropertyDescriptor(proto, 'value').set.call(element, value)
  element.dispatchEvent(
    new Event(element instanceof HTMLSelectElement ? 'change' : 'input', {
      bubbles: true,
    }),
  )
}

async function click(element, stamp) {
  check(stamp)
  if (!element) throw new Error('nothing to click')
  element.click()
  await pause(120)
}

// A person's typing, at a pace the eye can follow.
async function type(element, text, stamp, delay = 12) {
  if (!element) throw new Error('no field to type into')
  setValue(element, '')
  await pause(80)
  let written = ''
  for (const character of text) {
    check(stamp)
    written += character
    setValue(element, written)
    await pause(delay)
  }
}

async function open(hash, stamp) {
  if (window.location.hash.slice(1) !== hash) {
    navigate(hash)
    await pause(220)
  }
  check(stamp)
}

function reportRow(code) {
  return (
    [...document.querySelectorAll('.home-side .feed li')].find((row) =>
      textOf(row).includes(code),
    ) ?? null
  )
}

function suggestionHint() {
  return document.querySelector('form.panel .actions .hint')
}

// The model may be away, or may decline. The question form is two pages either
// way, so if no Next appeared, choose the report type the way an operator would
// and write the question in by hand.
async function ensureQuestion(stamp) {
  if (formButton('Next')) return
  const kind = document.getElementById('1-kind')
  if (kind && !kind.value) {
    setValue(kind, 'query')
    await pause(150)
  }
  const question = await until(
    () => document.getElementById('2-query'),
    stamp,
    5000,
  )
  if (!question.value.trim()) await type(question, QUESTION, stamp, 8)
}

// The row the tour wants in the outbound list: the reply saved from the
// question above. If that save failed, any draft will show the same feature.
function answerRow() {
  const list = document.querySelector('#messages-drivers-outbound .entries')
  if (!list) return null
  const rows = [...list.children]
  const own = rows.find(
    (row) => textOf(row).includes('R-04') && textOf(row).includes('Draft'),
  )
  const any = rows.find((row) => textOf(row).includes('Draft'))
  return (own ?? any)?.querySelector('a.entry-body') ?? null
}

export const STEPS = [
  {
    id: 'welcome',
    title: 'Welcome to intake',
    body: 'Raw driver and customer messages arrive on the right; entries are built and kept on the left. The tour follows one real message all the way through.',
    target: '.page-head',
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => document.querySelector('.home'), stamp)
    },
  },
  {
    id: 'inbox',
    title: 'The inbox',
    body: 'Four driver reports and two customer enquiries, seeded for this browser. Nothing here has been sorted yet.',
    target: 'aside.home-side',
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => document.querySelector('aside.home-side .feed'), stamp)
    },
  },
  {
    id: 'question',
    title: 'A question from the road',
    body: 'Aisha Rahman cannot get to the dl-8334 stop because the gate is locked. A driver question becomes a record with a reply.',
    target: () => reportRow('dl-8334'),
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => reportRow('dl-8334'), stamp)
    },
  },
  {
    id: 'form',
    title: 'The form follows the note',
    body: 'Starting the entry carries the message and the driver across. Only the fields for the type of record being saved are shown.',
    target: 'form.panel',
    prepare: async (stamp) => {
      await open('/', stamp)
      const row = await until(() => reportRow('dl-8334'), stamp)
      await click(button('Start entry', row), stamp)
      await until(() => document.querySelector('#note'), stamp)
    },
  },
  {
    id: 'suggest',
    title: 'The assistant fills the blanks',
    body: 'The local model reads the note and proposes the report type and the question. It never saves, and it never overwrites what you typed. If it is away, the blank form still works.',
    target: 'form.panel',
    prepare: async (stamp) => {
      const suggest = await until(() => button('Suggest fields'), stamp)
      await click(suggest, stamp)
      await until(() => suggestionHint(), stamp, 30000).catch(() => null)
      await pause(300)
      await ensureQuestion(stamp)
    },
  },
  {
    id: 'answer',
    title: 'Answer the driver',
    body: 'A question gets one reply, not a customer message. The office guides sit beside the form, and the answer is saved as a draft for Aisha.',
    target: '.form-with-side',
    prepare: async (stamp) => {
      await ensureQuestion(stamp)
      const next = await until(() => {
        const found = formButton('Next')
        return found && !found.disabled ? found : null
      }, stamp)
      await click(next, stamp)
      const answer = await until(
        () => document.querySelector('#notify-message'),
        stamp,
        20000,
      )
      await pause(300)
      await type(answer, ANSWER, stamp, 10)
    },
  },
  {
    id: 'save',
    title: 'A person saves it',
    body: 'The entry is saved, the raw report has left the inbox, and the reply waits as a draft. Nothing reaches the driver until it is sent.',
    target: '.list-panel',
    prepare: async (stamp) => {
      const save = await until(() => {
        const found = formButton('Save entry')
        return found && !found.disabled ? found : null
      }, stamp)
      await click(save, stamp)
      await until(
        () =>
          window.location.hash === '#/' &&
          document.querySelector('.list-panel li'),
        stamp,
        20000,
      )
    },
  },
  {
    id: 'quick',
    title: 'Quick capture',
    body: 'Not every message needs the full form. A quick note is saved as a draft straight away, ready to be completed later.',
    target: '.quick',
    prepare: async (stamp) => {
      await open('/', stamp)
      const note = await until(
        () => document.querySelector('#quick-note'),
        stamp,
      )
      await type(note, QUICK_NOTE, stamp, 8)
      const kind = await until(
        () => document.querySelector('#quick-kind'),
        stamp,
      )
      setValue(kind, 'field_update')
      await pause(150)
      const before = document.querySelectorAll('.list-panel li').length
      const save = await until(() => {
        const found = formButton('Save note')
        return found && !found.disabled ? found : null
      }, stamp)
      await click(save, stamp)
      await until(
        () => document.querySelectorAll('.list-panel li').length > before,
        stamp,
      )
    },
  },
  {
    id: 'entries',
    title: 'One list',
    body: 'The completed question and the new draft sit together, newest first. Drafts can be opened and finished; saved entries stay readable.',
    target: '.list-panel',
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => document.querySelector('.list-panel li'), stamp)
    },
  },
  {
    id: 'routes',
    title: 'The route board',
    body: "Five runs across Leeds, Hull and York. R-01 is Daniel Okafor's Leeds run; the numbered stops follow the order he drives them.",
    target: '.map-figure',
    prepare: async (stamp) => {
      await open('/routes', stamp)
      const city = await until(
        () => document.querySelector('#route-city'),
        stamp,
      )
      setValue(city, 'Leeds')
      await pause(200)
      const route = await until(() => {
        const select = document.querySelector('#route-id')
        return select && !select.disabled ? select : null
      }, stamp)
      setValue(route, 'R-01')
      await until(() => document.querySelector('.map-figure'), stamp)
    },
  },
  {
    id: 'messages',
    title: 'The message queue',
    body: 'Every outbound message waits here. Drafts can be edited or sent; sent messages stay read-only. The answer just saved is at the top.',
    target: '#messages-drivers-outbound .panel',
    prepare: async (stamp) => {
      await open('/messages', stamp)
      const drivers = await until(() => tab('Drivers'), stamp)
      if (drivers.getAttribute('aria-selected') !== 'true') {
        await click(drivers, stamp)
      }
      const outbound = await until(() => tab('Outbound'), stamp)
      if (outbound.getAttribute('aria-selected') !== 'true') {
        await click(outbound, stamp)
      }
      await until(
        () => document.querySelector('#messages-drivers-outbound .entries'),
        stamp,
      )
    },
  },
  {
    id: 'rewrite',
    title: 'Rewrite, then send',
    body: "The assistant can tighten a draft, but it never sends. Save keeps it for later; Send stays a person's decision.",
    target: 'form.panel',
    prepare: async (stamp) => {
      const row = await until(() => answerRow(), stamp)
      await click(row, stamp)
      const area = await until(
        () => document.querySelector('form.panel textarea'),
        stamp,
      )
      const before = area.value
      const rewrite = await until(() => {
        const found = formButton('Rewrite with AI')
        return found && !found.disabled ? found : null
      }, stamp)
      await click(rewrite, stamp)
      await until(
        () =>
          document.querySelector('form.panel textarea')?.value !== before ||
          document.querySelector('[role="alert"]'),
        stamp,
        30000,
      )
    },
  },
  {
    id: 'handover',
    title: 'Your turn',
    body: 'That is the whole intake, from a raw message to a drafted reply. Exit, bottom left, unlocks the workbench. Reset, top right, restores the sample data and starts the demo again.',
    target: '.demo-dock',
    last: true,
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => document.querySelector('.home'), stamp)
    },
  },
]
