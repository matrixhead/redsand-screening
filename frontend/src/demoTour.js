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

// The notify page writes one message and renders a copy per customer. This is
// the radio that makes the copies go out instead of waiting as drafts.
function sendNowRadio() {
  const label = [...document.querySelectorAll('.notify label.check')].find(
    (element) =>
      textOf(element).includes('Send each selected customer a message now'),
  )
  return label?.querySelector('input[type="radio"]') ?? null
}

// The affected customers are read from the server, so the list arrives a
// moment after the second page opens.
function affectedCustomers() {
  const list = document.querySelector('.notify-list li')
  if (list) return list
  const notify = document.querySelector('.notify')
  const text = textOf(notify)
  if (text.includes('No route was found') || text.includes('Loading deliveries')) {
    return null
  }
  return notify?.querySelector('[role="alert"]') ?? null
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

// The assistant answers when it can. Wait for the visible result: the draft
// changes, an error appears, or an open instruction box closes. The button's
// own busy state is not a safe signal on its own.
async function rewriteDone(before, menuWasOpen, stamp) {
  await until(() => {
    if (document.querySelector('form.panel [role="alert"]')) return true
    const area = document.querySelector('form.panel textarea')
    if (area && area.value !== before) return true
    if (menuWasOpen && !document.querySelector('.rewrite-menu')) return true
    return null
  }, stamp, 30000).catch(() => null)
  await pause(200)
}

// Selecting a sentence in an open guide is what raises the paste tooltip.
function selectPassage(paragraph, text) {
  const node = paragraph.firstChild
  if (!node || node.nodeType !== Node.TEXT_NODE) return
  const start = node.textContent.indexOf(text)
  if (start < 0) return
  const range = document.createRange()
  range.setStart(node, start)
  range.setEnd(node, start + text.length)
  const selection = window.getSelection()
  selection.removeAllRanges()
  selection.addRange(range)
  document
    .querySelector('.corpus-body')
    ?.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }))
}

export const STEPS = [
  {
    id: 'welcome',
    title: 'Welcome to intake',
    body: 'Raw driver and customer messages arrive on the right; entries are built and kept on the left.',
    target: '.page-head',
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => document.querySelector('.home'), stamp)
    },
  },
  {
    id: 'inbox',
    title: 'The inbox',
    body: 'Raw messages from drivers and customers, waiting to be sorted. The next step turns one of them into an entry.',
    target: 'aside.home-side',
    prepare: async (stamp) => {
      await open('/', stamp)
      await until(() => document.querySelector('aside.home-side .feed'), stamp)
    },
  },
  {
    id: 'form',
    title: 'The form is prefilled',
    body: "The message and the driver's name would be prefilled.",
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
    body: 'The local model reads the note and proposes the report type and the question. It never saves, and it never overwrites what you typed. Before suggesting, it takes the entry type and whatever you filled in yourself into account.',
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
    id: 'guides',
    title: 'Search the guides',
    body: "The office's guides are searched by meaning, offline, beside the answer. Select a passage and Intake offers to paste it into the reply.",
    target: '.corpus-pane',
    noScroll: true,
    prepare: async (stamp) => {
      const search = await until(
        () => document.querySelector('.corpus-search input'),
        stamp,
      )
      await type(search, 'communal door locked', stamp, 10)

      const find = await until(() => {
        const found = button('Find')
        return found && !found.disabled ? found : null
      }, stamp)
      await click(find, stamp)

      // The previous results stay on screen while the new search runs, so wait
      // for the button to come back before reading the new hits.
      await until(() => {
        const found = button('Find')
        return found && !found.disabled ? found : null
      }, stamp, 15000)

      const hit = await until(() => {
        const hits = [...document.querySelectorAll('.corpus-hit')]
        if (hits.length > 0) {
          return (
            hits.find((row) => textOf(row).includes('Flats, apartments')) ??
            hits[0]
          )
        }
        return document.querySelector('.corpus-pane [role="alert"]')
          ? 'unavailable'
          : null
      }, stamp, 15000)
      if (hit === 'unavailable') return
      await click(hit, stamp)

      const paragraph = await until(() => {
        const text = document.querySelector('.corpus-text p')
        if (text) return text
        return document.querySelector('.corpus-doc [role="alert"]')
          ? 'unavailable'
          : null
      }, stamp, 15000)
      if (paragraph === 'unavailable') return

      // On a narrow screen the pane sits below the form; bring its top into
      // view without the spotlight effect scrolling it again.
      const pane = document.querySelector('.corpus-pane')
      const box = pane?.getBoundingClientRect()
      if (box && box.top > window.innerHeight - 120) {
        window.scrollTo({
          top: window.scrollY + box.top - 90,
          behavior: 'smooth',
        })
        await pause(450)
      }

      selectPassage(
        paragraph,
        'The intercom does not work, the communal door is locked, and the flat number is missing from the label.',
      )
      await until(
        () => document.querySelector('.corpus-pick'),
        stamp,
        5000,
      ).catch(() => null)
    },
  },
  {
    id: 'save',
    title: 'Operator saves it',
    body: 'Once saved, the entry appears as a driver report in the home list.',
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
    id: 'late-form',
    title: 'The late report',
    body: 'The note says 20 minutes late, so the report records 20 minutes. The next page works out who that delay reaches.',
    target: 'form.panel',
    prepare: async (stamp) => {
      await open('/', stamp)
      const row = await until(() => reportRow('dl-9931'), stamp)
      await click(button('Start entry', row), stamp)
      await until(() => document.querySelector('#note'), stamp)

      const kind = await until(
        () => document.getElementById('1-kind'),
        stamp,
      )
      setValue(kind, 'delivery_delayed')
      const minutes = await until(
        () => document.querySelector('form.panel input[id$="minutes_late"]'),
        stamp,
      )
      setValue(minutes, '20')
      await pause(200)
    },
  },
  {
    id: 'delay',
    title: 'Due today, now later',
    body: 'Every stop still ahead on the run moves 20 minutes later.',
    target: '.notify-list',
    prepare: async (stamp) => {
      const next = await until(() => {
        const found = formButton('Next')
        return found && !found.disabled ? found : null
      }, stamp)
      await click(next, stamp)
      await until(affectedCustomers, stamp, 20000).catch(() => null)
    },
  },
  {
    id: 'delay-message',
    title: 'One message, every customer',
    body: 'The message is written once. Each copy gets its own delivery number and new time, so every selected customer gets one. Send now, then Save.',
    target: '.notify-compose',
    prepare: async (stamp) => {
      await until(() => document.querySelector('.notify-list li'), stamp, 20000)
        .catch(() => null)
      const send = await until(sendNowRadio, stamp, 10000).catch(() => null)
      if (send && !send.checked) await click(send, stamp)
    },
  },
  {
    id: 'delay-sent',
    title: 'All sent',
    body: 'Save sends a copy to each selected customer and moves the run 20 minutes. The copies wait in Messages, and the report sits at the top of the list.',
    target: '.list-panel',
    prepare: async (stamp) => {
      // If the run never loaded, saving would only complain. Leave the form
      // and let the tour carry on rather than waiting on a save that cannot
      // happen.
      const notify = document.querySelector('.notify')
      const loaded = notify && !textOf(notify).includes('Loading deliveries')
      const save = loaded
        ? await until(() => {
            const found = formButton('Save entry')
            return found && !found.disabled ? found : null
          }, stamp)
        : null

      if (save) await click(save, stamp)
      await until(
        () =>
          window.location.hash === '#/' &&
          document.querySelector('.list-panel li'),
        stamp,
        30000,
      ).catch(() => null)
      if (window.location.hash !== '#/') await open('/', stamp)
    },
  },
  {
    id: 'routes',
    title: 'The route board',
    body: 'The board maps each run, stops numbered in driving order. The current stop is set by the last delivery a driver reported done, and moves as driver reports come in.',
    target: '.route-panel',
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
    title: 'The Messages tab',
    body: "Drivers and customers each keep their own list, and each list has an Inbox and an Outbound. All inbound and outbound assumes a channel that's not affected by internet outage like cellular.",
    target: '.tab-bar',
    prepare: async (stamp) => {
      await open('/messages', stamp)
      const drivers = await until(() => tab('Drivers'), stamp)
      if (drivers.getAttribute('aria-selected') !== 'true') {
        await click(drivers, stamp)
      }
      const inbox = await until(() => tab('Inbox'), stamp)
      if (inbox.getAttribute('aria-selected') !== 'true') {
        await click(inbox, stamp)
      }
      await until(
        () => document.querySelector('#messages-drivers-inbox .panel'),
        stamp,
      )
    },
  },
  {
    id: 'inbox',
    title: 'What comes in',
    body: 'Inbox holds what arrives, raw. Start entry hands it to the form, and nothing is saved until the operator saves it.',
    target: '#messages-drivers-inbox .panel',
    prepare: async (stamp) => {
      const drivers = await until(() => tab('Drivers'), stamp)
      if (drivers.getAttribute('aria-selected') !== 'true') {
        await click(drivers, stamp)
      }
      const inbox = await until(() => tab('Inbox'), stamp)
      if (inbox.getAttribute('aria-selected') !== 'true') {
        await click(inbox, stamp)
      }
      await until(
        () => document.querySelector('#messages-drivers-inbox .panel'),
        stamp,
      )
    },
  },
  {
    id: 'outbound',
    title: 'What goes out',
    body: 'Outbound holds what the team sends. Drafts stay editable; a sent copy is read-only, so the record matches what went out.',
    target: '#messages-drivers-outbound .panel',
    prepare: async (stamp) => {
      const outbound = await until(() => tab('Outbound'), stamp)
      if (outbound.getAttribute('aria-selected') !== 'true') {
        await click(outbound, stamp)
      }
      await until(
        () => document.querySelector('#messages-drivers-outbound .panel'),
        stamp,
      )
    },
  },
  {
    id: 'rewrite',
    title: 'Rewrite with AI',
    body: 'The assistant rewrites the draft in place: clearer, more professional, same point. It only changes the wording; Save still decides what is stored.',
    target: 'form.panel',
    prepare: async (stamp) => {
      const outbound = await until(() => tab('Outbound'), stamp)
      if (outbound.getAttribute('aria-selected') !== 'true') {
        await click(outbound, stamp)
      }
      const list = await until(
        () => document.querySelector('#messages-drivers-outbound .entries'),
        stamp,
      )
      const draft = [...list.children].find((row) =>
        textOf(row).includes('Draft'),
      )
      await click(draft?.querySelector('a.entry-body'), stamp)
      await until(
        () => document.querySelector('form.panel textarea'),
        stamp,
      )
      const rewrite = await until(() => {
        const found = formButton('Rewrite with AI')
        return found && !found.disabled ? found : null
      }, stamp)
      const before = (
        document.querySelector('form.panel textarea')?.value ?? ''
      ).trim()
      await click(rewrite, stamp)
      await rewriteDone(before, false, stamp)
    },
  },
  {
    id: 'steer',
    title: 'Steer the rewrite',
    body: 'The arrow opens an instruction box. Ask for the tone you want — shorter, warmer, no apology — and the assistant follows it.',
    target: '.rewrite-menu',
    prepare: async (stamp) => {
      const more = await until(
        () =>
          document.querySelector(
            'form.panel button[aria-label="Rewrite with a custom instruction"]',
          ),
        stamp,
      )
      if (!document.querySelector('.rewrite-menu')) {
        await click(more, stamp)
      }
      const input = await until(
        () => document.querySelector('.rewrite-menu input'),
        stamp,
      )
      await type(input, 'Shorter and warmer, no apology.', stamp, 18)
      await pause(250)
    },
  },
  {
    id: 'apply',
    title: 'Apply the steer',
    body: 'Rewrite applies the instruction and the draft updates. The assistant still never saves or sends; that stays with the operator.',
    target: 'form.panel',
    last: true,
    prepare: async (stamp) => {
      if (!document.querySelector('.rewrite-menu')) {
        const more = await until(
          () =>
            document.querySelector(
              'form.panel button[aria-label="Rewrite with a custom instruction"]',
            ),
          stamp,
        )
        await click(more, stamp)
        const input = await until(
          () => document.querySelector('.rewrite-menu input'),
          stamp,
        )
        setValue(input, 'Shorter and warmer, no apology.')
        await pause(200)
      }
      const rewrite = await until(() => {
        const menu = document.querySelector('.rewrite-menu')
        const found =
          menu &&
          [...menu.querySelectorAll('button')].find((element) =>
            textOf(element).startsWith('Rewrite'),
          )
        return found && !found.disabled ? found : null
      }, stamp)
      const before = (
        document.querySelector('form.panel textarea')?.value ?? ''
      ).trim()
      await click(rewrite, stamp)
      await rewriteDone(before, true, stamp)
    },
  },
]
