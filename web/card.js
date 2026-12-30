// Bro's report card: his AH8 nights as a game's trainer card. The server sends the numbers only while he shares them.
const BADGES = [
  ['1', 'First night', (c) => c.nights >= 1], ['3', 'In a row', (c) => c.best >= 3], ['7', 'In a row', (c) => c.best >= 7], ['14', 'In a row', (c) => c.best >= 14],
  ['10', 'Nights', (c) => c.nights >= 10], ['50', 'Nights', (c) => c.nights >= 50], ['25', 'Visits', (c) => c.visits >= 25], ['24', 'Hours straight', (c) => c.longest_s >= 86400],
]
const MONTH = () => new Date().toLocaleString('en', { month: 'long', timeZone: 'Asia/Kolkata' })
function drawCard(c, message) {
  const h = c ? Math.floor(c.longest_s / 3600) : 0
  play($('card-pic'), c ? 'ah8' : 'ghost')
  $('card-main').replaceChildren(...(c ? [Object.assign(document.createElement('strong'), { textContent: c.month }), `AH8 ${c.month === 1 ? 'night' : 'nights'} in ${MONTH()}`] : [message]))
  $('card-stats').hidden = $('card-badges').hidden = !c
  if (!c) return
  $('card-stats').replaceChildren(...[['Streak now', c.streak], ['Longest streak', c.best], ['Visits', c.visits], ['Longest stay', c.longest_s ? h ? `${h} h` : 'Under 1 h' : '-']]
    .flatMap(([k, v]) => [Object.assign(document.createElement('dt'), { textContent: k }), Object.assign(document.createElement('dd'), { textContent: v })]))
  $('card-badges').replaceChildren(...BADGES.map(([number, name, won]) => {
    const li = document.createElement('li'), got = won(c)
    li.className = got ? 'won' : ''
    li.append(got ? coin('#ffd24a', '#fffaf0', []) : coin('#d9cfb4', '#ece4cf', []), Object.assign(document.createElement('b'), { textContent: number }), name)
    li.setAttribute('aria-label', `${number}, ${name}: ${got ? 'won' : 'not yet'}`)
    return li
  }))
}
let asking = 0
async function openCard() {
  if (!data || guided) return
  const mine = ++asking
  $('card').hidden = false; $('card-close').focus({ focusVisible: false })
  if (stop >= 0) return drawCard({ month: 9, nights: 16, streak: 3, best: 8, visits: 27, longest_s: 41 * 3600 })   // made up, for the demo
  drawCard(null, 'Checking his record')
  let message = "Can't reach the tracker. Try again soon.", card = null
  try {
    const r = await fetch(STATUS_URL + '?card=1', { headers: { 'x-passcode': localStorage.getItem('passcode') ?? '' } })
    if (r.ok) { card = (await r.json()).card; message = data?.state === 'ghost' ? 'Hidden while he is in Ghost mode.' : `${NAME} isn't sharing his record. Only he can turn it on, in Bro HQ.` }
  } catch { /* the message says it */ }
  if (mine === asking && !$('card').hidden) drawCard(card, message)
}
function closeCard() { asking++; $('card').hidden = true }
$('record').append(drawIcon(ICONS.card, 3)); $('sound').append(drawIcon(ICONS.sound, 3))
$('record').onclick = openCard; $('card-close').onclick = () => { closeCard(); $('record').focus({ focusVisible: false }) }
