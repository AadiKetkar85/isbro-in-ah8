// Bro's setup. The tracker cannot work without Traccar Client on his phone, so for him there is no way to skip it:
// it ends only when a new report from his phone has reached the server.
//
// It never touches the group's page: a friend who opens his link by mistake can say so, and nothing is kept.
//
// He opens a private link: /bro#K7Q2-9XPA-MN4T. The server swaps that code for his phone's settings,
// and stops doing so once his phone has reported. After that the same link opens his own page, me.html.
const LOCAL = ['localhost', '127.0.0.1'].includes(location.hostname)
const API = LOCAL ? location.origin : CONFIG.server
const $ = (id) => document.getElementById(id)
const ANDROID = /Android/i.test(navigator.userAgent)
const STORE = ANDROID ? 'https://play.google.com/store/apps/details?id=org.traccar.client' : 'https://apps.apple.com/app/traccar-client/id843156974'

const read = (key) => { try { return JSON.parse(localStorage.getItem(key)) } catch { return null } }
let setup = read('setup'), timer = 0
if (!setup?.id) setup = null
/** Opens Traccar with everything filled in: a report every 20 m while he moves, one now and then while he doesn't. */
const settings = () => 'org.traccar.client://config?' + new URLSearchParams({
  url: API + '/ingest', id: setup.id, accuracy: 'high', distance: 20, heartbeat: 900, buffer: true, stop_detection: true,
})

const list = (items) => `<ol>${items.map((t) => `<li>${t}</li>`).join('')}</ol>`
const PAGES = [
  () => ({
    pic: 'shops-3', title: 'Step 1 of 4', head: 'Get Traccar Client',
    body: '<p>This free app shares your live spot on campus with the group. Install it, open it once, then come back here.</p><p><b>Don\'t turn on tracking yet.</b></p>',
    link: [ANDROID ? 'Open Play Store' : 'Open App Store', STORE], next: "I've installed it",
  }),
  () => ({
    pic: 'ah8-2', title: 'Step 2 of 4', head: 'Load your settings',
    body: `<p>Tap this and let your phone open Traccar. It asks <b>Apply new configuration?</b> Tap <b>OK</b>.</p><p>The Server URL in Traccar should now contain <b>supabase.co</b>.</p>`,
    link: ['Load settings', settings()], next: "They're loaded",
  }),
  () => ({
    pic: 'walk-2', title: 'Step 3 of 4', head: 'Turn on tracking',
    body: ANDROID
      ? list(['In Traccar, turn on <b>Continuous tracking</b> and allow everything it asks for.', 'Phone Settings, Apps, <b>Traccar Client</b>, Permissions, Location: <b>Allow all the time</b>, with <b>precise location</b> on.', 'Battery: <b>Unrestricted</b>.'])
      : list(['In Traccar, turn on <b>Continuous tracking</b> and allow everything it asks for.', 'iPhone Settings, Privacy &amp; Security, Location Services, <b>Traccar Client</b>: choose <b>Always</b> and turn on <b>Precise Location</b>.']),
    next: 'Done that',
  }),
  () => ({
    pic: 'cricket', title: 'Step 4 of 4', head: 'Send your first report',
    body: '<p>In Traccar, tap <b>Send location</b>. Then come back here.</p><p id="state">Waiting for your phone…</p>',
  }),
]

function page(n) {
  clearTimeout(timer)
  setup.page = n; localStorage.setItem('setup', JSON.stringify(setup))
  const { pic, title, head, body, link, next } = PAGES[n]()
  draw(pic, title, head, body)
  $('do').hidden = !link
  if (link) { $('do').textContent = link[0]; $('do').href = link[1] }
  $('next').hidden = !next; $('next').textContent = next ?? ''; $('next').onclick = () => page(n + 1)
  $('next').classList.toggle('quiet', !!link)
  $('back').hidden = false; $('back').textContent = n ? 'Back' : "I'm not Bro"; $('back').onclick = () => (n ? page(n - 1) : notHim())
  if (n === PAGES.length - 1) waitForReport()
}
function draw(pic, title, head, body) {
  $('pic').style.backgroundImage = `url(sprites/${pic}.png)`; $('pic').style.setProperty('--time', 8 / SPRITES[pic] + 's')
  $('step').textContent = title; $('text').innerHTML = `<h2>${head}</h2>${body}`
}
/** Forgets his settings on this phone and opens the group's page. */
function notHim() {
  localStorage.removeItem('setup'); localStorage.removeItem('phone'); localStorage.removeItem('mine'); setup = null
  location.replace('tracker.html')
}
/** A message with at most one button. */
function say(head, body, button, action) {
  draw('confused', 'Setup', head, `<p>${body}</p>`)
  $('do').hidden = $('back').hidden = true
  $('next').hidden = !button; $('next').textContent = button ?? ''; $('next').onclick = action; $('next').classList.remove('quiet')
}

/** The link closes at the first report, so the server only has to say that there is one. */
async function waitForReport() {
  const began = Date.now()
  const check = async () => {
    let said = 'Waiting for your phone…'
    try {
      const r = await fetch(API + '/status', { headers: { 'x-passcode': setup.passcode } })
      if (r.status === 401) said = 'This setup is out of date. Ask for a new link.'
      else if (!r.ok) throw new Error()
      else {
        const s = await r.json()
        if (s.state === 'ghost') said = 'Ghost mode is on, so reports are ignored. Turn it off to finish.'
        else if (s.seen_at) return finish(s)
        else if (Date.now() - began > 60000) said = 'Still nothing. Check that the Server URL in Traccar contains supabase.co (step 2) and that location is set to Always (step 3), then tap Send location again.'
      }
    } catch { said = "Can't reach the tracker. Check your internet." }
    if (setup?.page !== PAGES.length - 1) return
    if ($('state').textContent !== said) $('state').textContent = said
    timer = setTimeout(check, 4000)
  }
  check()
}
const SEEN = { at_ah8: 'At AH8', at_home: 'At home', on_campus: 'On campus', off_campus: 'Off campus', out_of_range: 'Out of range' }
function finish(s) {
  localStorage.setItem('passcode', setup.passcode); localStorage.setItem('phone', 'done')
  const mine = setup.code                                // opens his own page from now on
  localStorage.removeItem('setup'); setup = null                                   // his phone's id is not kept here
  draw('ah8-4', 'All set', 'We got your phone!', `<p>The group now sees: <b>${SEEN[s.state] ?? 'Finding you'}</b>.</p><p>Leave Traccar running, and don't swipe it away. To stop, turn off <b>Continuous tracking</b>.</p>`)
  $('do').hidden = false; $('do').textContent = mine ? 'Open Bro HQ' : 'Open the tracker'; $('do').href = mine ? 'me.html#' + mine : 'tracker.html'
  $('next').hidden = $('back').hidden = true
}

/** Asked before the code is used, because the setup makes this the phone that the group follows. */
function askWho() {
  say('Are you Bro?', "This link is only for his phone. The group will follow the phone that finishes this setup.", "Yes, I'm Bro", open)
  $('back').hidden = false; $('back').textContent = "No, I'm a friend"; $('back').onclick = notHim
}
async function open() {
  const code = location.hash.slice(1)
  if (!code) return setup ? page(Math.min(setup.page, PAGES.length - 1)) : say('Open your setup link', 'This page only works from the private link that was sent to Bro.')
  say('One moment', 'Opening your link…')
  let r
  try { r = await fetch(API + '/status', { headers: { 'x-setup': code.replace(/[^\w-]/g, '') } }) } catch { /* offline, handled next */ }
  if (r?.ok) {
    setup = { ...await r.json(), page: 0, code }
    history.replaceState(null, '', location.pathname)
    return page(0)
  }
  if (r?.status === 410) return location.replace('me.html#' + code)   // his phone is set up, so the link now opens his own page
  if (r?.status === 401) return say('That link is not right', 'Part of it may be missing. Copy the whole message again, or ask for a new link.')
  say("Can't reach the tracker", 'Check your internet, then try again.', 'Try again', open)
}
addEventListener('hashchange', () => location.hash && askWho())
if (location.hash.length > 1) askWho(); else open()
