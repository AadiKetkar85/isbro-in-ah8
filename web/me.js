// Bro's own page: what the group sees, Ghost mode, his AH8 record and deleting his history.
// His private code opens it. It is the same code as in his setup link, and it stays in this page's address on purpose:
// "Add to Home Screen" saves that address, and an iPhone gives the new icon an empty memory. Browsers never send the part after #.
const LOCAL = ['localhost', '127.0.0.1'].includes(location.hostname)
const API = LOCAL ? location.origin : CONFIG.server
const $ = (id) => document.getElementById(id)
const clean = (text) => (/(?:^|#)((?:[A-Z0-9]{4}-?){2}[A-Z0-9]{4})$/i.exec(text.replace(/\s+/g, '')) ?? [])[1] ?? ''
let code = clean(location.hash) || localStorage.getItem('mine') || '', data = null, busy = false

const nowS = () => Math.floor(Date.now() / 1000)
function span(s) {
  const m = Math.max(0, Math.floor(s / 60)), h = Math.floor(m / 60)
  return h >= 48 ? `${Math.floor(h / 24)} days` : h ? `${h} h ${m % 60} min` : `${m} min`
}
/** What the group sees now, in words, and the scene that goes with it. */
function seen({ group: g, place_name: name }) {
  const scene = { bdome: 'bdome', nab: 'nab', dspine: 'dspine', library: 'library', shops: 'shops', sac: 'sac', basketball: 'basketball', cricket: 'cricket', football: 'football', hostel: 'confused' }[g.place]
  return {
    ghost: ['Ghost mode', 'ghost'], waiting: ['Nothing yet', 'waiting'], at_ah8: ['At AH8', 'ah8'], at_home: ['At home', 'home'],
    on_campus: [g.place === 'hostel' ? 'Wrong hostel' : name ? `At ${name}` : 'On campus', scene ?? (g.place ? 'mess' : 'walk')],
    off_campus: [`Off campus, about ${g.distance_km} km away`, 'away'], out_of_range: ['Out of range', 'out'],
  }[g.state]
}
/** Lil Bro is on his side here. */
function verdict({ nights, streak, visits }) {
  if (streak >= 7) return `${streak} nights in a row. Who's homeless now?`
  if (streak >= 2) return `${streak} nights in a row. Show them this.`
  if (nights) return `${nights} ${nights === 1 ? 'night' : 'nights'}. They said zero.`
  return visits ? 'You showed up. Now sleep there once.' : 'Nothing here yet. Prove them wrong.'
}
const clock = (s) => new Date(s * 1000).toLocaleString([], { weekday: 'short', hour: 'numeric', minute: '2-digit' })

function draw() {
  const { ghost, ghost_until, seen_at, show_home, show_card, stats: s, group } = data, [text, scene] = seen(data)
  $('shut').hidden = true; $('mine').hidden = false
  $('pic').style.backgroundImage = `url(sprites/${scene}.png)`; $('pic').style.setProperty('--time', 8 / SPRITES[scene] + 's')
  if ($('now').textContent !== text) $('now').textContent = text
  $('ago').textContent = ghost ? "They can't see where you are." : group.state === 'waiting' ? 'It updates at the next report from your phone.'
    : `Your phone reported ${span(nowS() - seen_at)} ago`
  $('ghost-text').textContent = ghost ? (ghost_until ? `You're hidden until ${clock(ghost_until)}. Then it ends by itself.` : "You're hidden until you come back.")
    : "Hide from everyone. Your phone's reports are thrown away until it ends."
  $('hide').hidden = ghost; $('show').hidden = !ghost
  $('stats').replaceChildren(...[['Nights', s.nights], ['Streak', s.streak], ['Best streak', s.best], ['Visits', s.visits], ['Longest stay', s.longest_s ? span(s.longest_s) : '-']]
    .flatMap(([k, v]) => { const a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = k; b.textContent = v; return [a, b] }))
  $('line').textContent = verdict(s)
  $('home').setAttribute('aria-pressed', show_home)
  $('card').hidden = show_card === undefined; $('card').setAttribute('aria-pressed', !!show_card)
}
function shut(head, text, form = false) {
  data = null; $('mine').hidden = true; $('shut').hidden = false
  $('shut-head').textContent = head; $('shut-text').textContent = text
  $('enter').hidden = !form; $('retry').hidden = form
}
let toasting = 0
function toast(text) {
  clearTimeout(toasting); $('toast').textContent = text; $('toast').hidden = false
  toasting = setTimeout(() => { $('toast').hidden = true }, 2600)
}
/** Asks the server, or tells it a change. True when it worked. */
async function ask(change) {
  if (busy) return false
  busy = true
  try {
    const r = await fetch(API + '/status', { headers: { 'x-mine': code, ...(change && { 'content-type': 'application/json' }) }, ...(change && { method: 'POST', body: JSON.stringify(change) }) })
    if (r.status === 401) { localStorage.removeItem('mine'); code = ''; shut('Bro only', 'That code is not right. Use the private link that was sent to you.', true); return false }
    if (r.status === 409) { location.replace('setup.html#' + code); return false }
    if (!r.ok) throw new Error()
    data = await r.json()
    localStorage.setItem('mine', code); localStorage.setItem('phone', 'done');
    localStorage.setItem('passcode', data.passcode)      // so the map opens without asking him
    draw()
    return true
  } catch {
    if (data) toast(change ? "That didn't work. Check your internet." : "Can't reach the tracker."); else shut("Can't reach the tracker", 'Check your internet, then try again.')
    return false
  } finally { busy = false }
}
const change = async (what, done) => { if (await ask(what)) toast(done) }

function morning() { const d = new Date(); if (d.getHours() >= 7) d.setDate(d.getDate() + 1); d.setHours(7, 0, 0, 0); return Math.floor(d / 1000) }
document.querySelectorAll('[data-hide]').forEach((b) => {
  b.onclick = () => change({ what: 'ghost', until: { hour: nowS() + 3600, morning: morning(), ever: null }[b.dataset.hide] }, 'You are hidden')
})
$('show').onclick = () => change({ what: 'show' }, 'The group can see you again')
$('home').onclick = () => { const yes = !data.show_home; change({ what: 'home', yes }, yes ? 'Your building is on the map' : 'Your building is hidden') }
$('card').onclick = () => { const yes = !data.show_card; change({ what: 'card', yes }, yes ? 'The group can see your card' : 'Your card is hidden') }
const sure = (on) => { $('sure').hidden = !on; $('delete').hidden = on; if (on) $('sure').scrollIntoView({ block: 'end' }) }
$('delete').onclick = () => sure(true); $('sure-no').onclick = () => sure(false)
$('sure-yes').onclick = async () => { await change({ what: 'delete' }, 'Your history is deleted'); sure(false) }
$('retry').onclick = () => ask()
$('enter').addEventListener('submit', (e) => { e.preventDefault(); code = clean($('code').value); $('code').value = ''; start() })
$('tip').hidden = !(/iPhone|iPad/.test(navigator.userAgent) && !navigator.standalone)

function start() {
  if (!code) return shut('Bro only', 'This page opens with the private link that was sent to you.', true)
  history.replaceState(null, '', '#' + code)
  ask()
}
start()
addEventListener('hashchange', () => { code = clean(location.hash); start() })
document.addEventListener('visibilitychange', () => { if (!document.hidden && data) ask() })
setInterval(() => { if (data && !document.hidden) ask() }, 20000)
