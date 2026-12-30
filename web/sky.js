// The light and the weather over campus. The map is drawn again in new colours when either changes.
/** phase: day, sunset, night or dawn. lit: he is in AH8. */
const sky = { phase: 'day', rain: false, storm: false, lit: false }
const rgb = (hex) => [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16))
const LOOK = location.hostname === 'localhost' ? new URLSearchParams(location.search) : new URLSearchParams()   // on this computer only: ?sky=night&rain=1

/** Sunrise and sunset in Goa, as hours of India's clock, good to a few minutes. */
function sunTimes(ms) {
  const rad = Math.PI / 180, lat = 15.39 * rad, day = Math.floor((ms / 3600000 + 5.5) / 24) * 24 * 3600000
  const n = (day - Date.UTC(new Date(day).getUTCFullYear(), 0, 1)) / 86400000 + 1, b = 360 / 365 * (n - 81) * rad
  const tilt = -23.44 * Math.cos(360 / 365 * (n + 10) * rad) * rad, clock = 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b)
  const noon = 12 + (82.5 - 73.88) / 15 - clock / 60, half = Math.acos((Math.sin(-.833 * rad) - Math.sin(lat) * Math.sin(tilt)) / (Math.cos(lat) * Math.cos(tilt))) / rad / 15
  return [noon - half, noon + half]
}
function phaseAt(ms) {
  if (LOOK.has('sky')) return LOOK.get('sky')
  const [rise, set] = sunTimes(ms), hour = (ms / 3600000 + 5.5) % 24
  return hour < rise - .5 || hour > set + .5 ? 'night' : hour < rise + .5 ? 'dawn' : hour > set - .6 ? 'sunset' : 'day'
}

const WARM = [1.08, .9, .62]                             // lamp light
const SEA = {
  sunset: { sea: '#e2703f', wave: '#ffc067', shallow: '#f09a5a', foam: '#ffe6bd' },
  dawn: { sea: '#7f8fc0', wave: '#ffc9c0', shallow: '#b9a8cc', foam: '#ffeef0' },
  night: { sea: '#0f2350', wave: '#2c5190', shallow: '#17376b', foam: '#6f90c0' },
}
const LIGHT = {
  day: (c) => c, sunset: ([r, g, b]) => [r * .98 + 14, g * .8 + 6, b * .72 + 14], dawn: ([r, g, b]) => [r * .88 + 18, g * .82 + 12, b * .86 + 34],
  night: ([r, g, b]) => [r * .27 + 8, g * .33 + 14, b * .48 + 36],
}
/** A colour as it looks in this light. It remembers its daylight colour, for under the lamps. */
function graded(c, name) {
  let out = SEA[sky.phase]?.[name] ? rgb(SEA[sky.phase][name]) : LIGHT[sky.phase](c)
  if (sky.rain) { const grey = (out[0] * .3 + out[1] * .59 + out[2] * .11) * .9; out = out.map((v, k) => v * .55 + grey * .3 + [2, 6, 14][k]) }
  return Object.assign(out.slice(), { day: c })
}

/** Rain in big pixels, blown a little to the left, with small splashes. */
function drawRain(g, w, h, tick, storm) {
  const drops = Math.round(w * h / (storm ? 170 : 300)), roll = (n) => { const v = Math.sin(n * 91.7) * 9301.3; return v - Math.floor(v) }
  for (let i = 0; i < drops; i++) {
    const fall = tick * (9 + i % 4), y = Math.floor(roll(i) * h + fall) % (h + 8) - 4, x = ((Math.floor(roll(i + .5) * w - fall / 4) % w) + w) % w
    g.fillStyle = i % 3 ? '#cfe6f0a6' : '#ffffffb8'
    if (i % 5 === 0) { const sx = Math.floor(roll(i + tick * .37) * w), sy = Math.floor(roll(i * 2 + tick * .61) * h); g.fillRect(sx - 1, sy, 1, 1); g.fillRect(sx + 1, sy, 1, 1); g.fillRect(sx, sy - 1, 1, 1) }
    g.fillRect(x, y, 1, 3); g.fillRect(x - 1, y + 3, 1, 2)
  }
}
/** Lil Bro's umbrella, shown only when it rains and he is outside. */
const OUTSIDE = ['walk', 'confused', 'cricket', 'football', 'basketball', 'shops', 'sac']
function umbrella() {
  const rows = ['.......k.......', '....kkkkkkk....', '..kkrrwwwrrkk..', '.krrrrwwwrrrrk.', 'krrrrwwwwwrrrrk', 'krrrrwwwwwrrrrk', 'kk.kkk.k.kkk.kk', '.......k.......', '.......k.......', '.......k.......', '.......k.k.....', '........k......']
  const c = Object.assign(document.createElement('canvas'), { className: 'umbrella', width: 15, height: rows.length }), g = c.getContext('2d')
  rows.forEach((row, y) => [...row].forEach((ch, x) => { if (ch !== '.') { g.fillStyle = { k: '#0b0f33', r: '#e8432f', w: '#fffaf0' }[ch]; g.fillRect(x, y, 1, 1) } }))
  return c
}

const RAIN = [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99], STORM = [65, 67, 82, 95, 96, 99]
/** Asks Open-Meteo whether it rains over campus. It is told only this fixed spot, never where anyone is. */
async function checkWeather() {
  if (document.hidden) return
  let code = LOOK.has('rain') ? [0, 61, 95][LOOK.get('rain')] : null
  if (code === null) try {
    const r = await fetch('https://api.open-meteo.com/v1/forecast?latitude=15.39&longitude=73.88&current=weather_code', { referrerPolicy: 'no-referrer', credentials: 'omit' })
    if (r.ok) code = (await r.json()).current?.weather_code ?? null
  } catch { /* the sky stays as it is */ }
  if (code === null) return
  sky.rain = RAIN.includes(code); sky.storm = STORM.includes(code)
  screen_.classList.toggle('wet', sky.rain)
  lookUp()
}
