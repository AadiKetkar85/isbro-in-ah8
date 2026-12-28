import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'

interface Spot { lat: number; lon: number }
interface Me extends Spot { acc: number }
const source = readFileSync(new URL('../web/near.js', import.meta.url), 'utf8')
const step = new Function(source + '; return nearStep')() as
  (memory: { near: boolean; last: number }, dot: Spot | null, seenAt: number, me: Me | null, now: number, hour: number) => boolean
const HIM = { lat: 15.392, lon: 73.88 }, T = 1_800_000_000
const me = (metres: number, acc = 10): Me => ({ lat: HIM.lat + metres / 111_195, lon: HIM.lon, acc })

test('near: one alert when they meet, none while they stay together', () => {
  const m = { near: false, last: 0 }, at = (metres: number, minute: number) => step(m, HIM, T + minute * 60, me(metres), T + minute * 60, 15)
  assert.deepEqual([at(400, 0), at(150, 1), at(90, 2), at(20, 3), at(120, 4), at(80, 5), at(30, 90)], [false, false, true, false, false, false, false])
  assert.equal(at(300, 100), false); assert.equal(at(50, 101), true, 'they parted and met again')
  at(300, 105); assert.equal(at(50, 110), false, 'too soon after the last one')
})
test('near: silent at night, when his spot is old or private, and when the fix is rough', () => {
  const ask = (dot: Spot | null, seen: number, spot: Me | null, hour: number) => step({ near: false, last: 0 }, dot, seen, spot, T, hour)
  assert.equal(ask(HIM, T, me(10), 3), false)
  assert.equal(ask(HIM, T, me(10), 7), true)
  assert.equal(ask(HIM, T - 46 * 60, me(10), 15), false)
  assert.equal(ask(HIM, T - 44 * 60, me(10), 15), true, 'he is sitting still')
  assert.equal(ask(null, T, me(10), 15), false)
  assert.equal(ask(HIM, T, null, 15), false)
  assert.equal(ask(HIM, T, me(10, 500), 15), false)
})
const adoptium = 'C:/Program Files/Eclipse Adoptium'
const jdk = process.env.JAVA_HOME ?? (existsSync(adoptium) ? join(adoptium, readdirSync(adoptium).sort().at(-1)!) : '')
test('near: the Android app decides exactly like the website', { skip: !jdk }, () => {
  const cases: [Spot, number, Me, number, number][] = []
  let now = T, seed = 7
  const random = () => (seed = (seed * 48271) % 2147483647) / 2147483647
  for (let i = 0; i < 5000; i++) {
    now += Math.floor(random() * 900)
    cases.push([HIM, now - Math.floor(random() * 3600), { lat: HIM.lat + (random() - .5) * .006, lon: HIM.lon + (random() - .5) * .006, acc: random() * 130 }, now, Math.floor(random() * 24)])
  }
  const memory = { near: false, last: 0 }
  const web = cases.map(([dot, seen, spot, at, hour]) => +step(memory, dot, seen, spot, at, hour)).join('')
  const out = mkdtempSync(join(tmpdir(), 'near-')), java = new URL('../android/src/in/ah8/isbro/Near.java', import.meta.url), check = new URL('./java/in/ah8/isbro/NearCheck.java', import.meta.url)
  const path = (u: URL) => decodeURIComponent(u.pathname).replace(/^\/(\w:)/, '$1')
  execFileSync(join(jdk, 'bin/javac'), ['-d', out, path(java), path(check)])
  const app = execFileSync(join(jdk, 'bin/java'), ['-cp', out, 'in.ah8.isbro.NearCheck'], {
    input: cases.map(([d, s, m, n, h]) => [d.lat, d.lon, s, m.lat, m.lon, m.acc.toFixed(6), n, h].join(' ')).join('\n') }).toString().trim()
  rmSync(out, { recursive: true, force: true })
  assert.equal(app, web)
  assert.ok(web.split('1').length > 20, 'the cases include alerts')
})
