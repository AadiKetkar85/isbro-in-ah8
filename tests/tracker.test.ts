import assert from 'node:assert/strict'
import { before, beforeEach, test } from 'node:test'
import { AH8, CAMPUS_BOUNDARY, HOSTELS, HOTSPOTS, loadConfig, type Config } from '../supabase/functions/_shared/config.ts'
import { distanceOutsideM, type Point } from '../supabase/functions/_shared/geo.ts'
import { handleIngest, handleStatus, type Deps } from '../supabase/functions/_shared/handlers.ts'
import { classify } from '../supabase/functions/_shared/zones.ts'
import { localDb } from './local-db.ts'

// Everything is offset from AH8 in metres. The home here is made up.
const at = (east: number, north: number): Point => ({
  lat: AH8.lat + north / 111_195,
  lon: AH8.lon + east / (111_195 * Math.cos((AH8.lat * Math.PI) / 180)),
})
const HOME = at(0, 300)
const square = (m: number) => [at(-m, m), at(m, m), at(m, -m), at(-m, -m)]
const env: Record<string, string> = {
  HOME_LAT: String(HOME.lat), HOME_LON: String(HOME.lon), HOME_RADIUS_M: '80',
  OWNTRACKS_USER: 'resident', OWNTRACKS_PASSWORD: 'p'.repeat(24), STATUS_PASSCODE: 'c'.repeat(12), SETUP_CODE: 'ABCD-EFGH-JKMN',
}
const config: Config = { ...loadConfig((k) => env[k]) }
config.places = { ...config.places, campus: square(1000) }

const NOW = 1_800_000_000
let local: Awaited<ReturnType<typeof localDb>>
let deps: Deps
before(async () => {
  local = await localDb()
  deps = { config: () => config, store: () => local.store, now: () => NOW }
})
beforeEach(async () => {
  await local.db.exec(`delete from visits; delete from status; insert into status default values`)
})

const auth = 'Basic ' + btoa(`resident:${env.OWNTRACKS_PASSWORD}`)
const post = (body: unknown, authorization = auth) =>
  handleIngest(new Request('http://x/ingest', {
    method: 'POST', headers: { authorization }, body: typeof body === 'string' ? body : JSON.stringify(body),
  }), deps)
const T = NOW - 50_000
const loc = (p: Point, t: number, extra = {}) => post({ _type: 'location', ...p, acc: 20, tst: T + t, tid: 'r', ...extra })
const cross = (desc: string, event: string, t: number, p: Point = at(0, 0)) =>
  post({ _type: 'transition', desc, event, ...p, acc: 20, tst: T + t, wtst: 1, tid: 'r', t: 'c' })
const status = async (passcode = env.STATUS_PASSCODE) =>
  (await handleStatus(new Request('http://x/status', { headers: { 'x-passcode': passcode } }), deps)).json()
const label = async () => (await status()).state

test('zones: each place gets its label', () => {
  const c = (e: number, n: number, acc = 20) => classify(at(e, n), acc, config.places)
  assert.equal(c(0, 0)?.label, 'at_ah8')
  assert.equal(c(0, 300)?.label, 'at_home')
  assert.equal(c(-600, 0)?.label, 'on_campus')
  assert.equal(c(1010, 0)?.label, 'off_campus')
  assert.equal(c(990, 0)?.label, 'on_campus')
  assert.deepEqual([c(5950, 0)?.label, c(5950, 0)?.distanceKm], ['off_campus', 5])
  assert.deepEqual([c(6050, 0)?.label, c(6050, 0)?.distanceKm], ['out_of_range', null])
  assert.equal(c(2300, 0)?.distanceKm, 1.5)
  assert.equal(c(1010, 0)?.distanceKm, 0.5)
})
test('zones: vague positions give no answer', () => {
  const c = (n: number, acc: number) => classify(at(0, n), acc, config.places)
  assert.equal(c(0, 100), null, 'too rough this close to home')
  assert.equal(c(155, 74), null, 'could be either home or AH8')
  assert.equal(c(-800, 151), null)
  assert.equal(c(-800, 140)?.label, 'on_campus')
  assert.equal(c(0, -1), null)
})
test('distance to a boundary counts corners', () => {
  assert.ok(Math.abs(distanceOutsideM(at(1300, 1400), square(1000)) - 500) < 2)
})
test('config: refuses to run without a usable home', () => {
  const bads: Record<string, string>[] = [{ HOME_LAT: '' }, { HOME_LAT: 'abc' }, { HOME_LAT: '0' }, { HOME_LAT: String(AH8.lat) }, { OWNTRACKS_PASSWORD: 'short' }]
  for (const bad of bads) {
    const e: Record<string, string> = { ...env, ...bad }
    assert.throws(() => loadConfig((k) => e[k]))
  }
})

test('a normal evening: arrive, leave, walk home', async () => {
  assert.equal(await label(), 'waiting')
  await cross('AH8', 'enter', 0, at(0, 95)); await loc(at(0, 95), 5, { t: 'c' })
  assert.equal(await label(), 'at_ah8', 'edge position must not cancel an arrival')
  await cross('AH8', 'leave', 9000); await loc(at(0, 80), 9000, { t: 'c' })
  assert.equal(await label(), 'on_campus', 'edge position must not cancel a departure')
  await cross(' Home ', 'enter', 9300, HOME)
  assert.equal(await label(), 'at_home')
  const { ah8_visits } = await status()
  assert.equal(ah8_visits.length, 1)
  assert.equal(Date.parse(ah8_visits[0].left_at) - Date.parse(ah8_visits[0].entered_at), 9_000_000)
})
test('edge flicker: one outside report is not enough, two are', async () => {
  await loc(at(0, 0), 0)
  await loc(at(-150, 0), 1000); assert.equal(await label(), 'at_ah8')
  await loc(at(-150, 0), 1000); assert.equal(await label(), 'at_ah8', 'a duplicate is not a second report')
  await loc(at(-150, 0), 1500, { t: 'p' }); assert.equal(await label(), 'at_ah8', 'nor is a ping')
  await loc(at(0, 0), 2000); await loc(at(-150, 0), 3000); assert.equal(await label(), 'at_ah8')
  await loc(at(-150, 0), 4000); assert.equal(await label(), 'on_campus')
  assert.equal(Date.parse((await status()).ah8_visits[0].left_at) / 1000, T + 3000)
})
test('a report far from AH8 counts at once', async () => {
  await loc(at(0, 0), 0); await loc(at(3000, 0), 1000)
  assert.deepEqual([await label(), (await status()).distance_km], ['off_campus', 2])
  await loc(at(20_000, 0), 2000); assert.equal(await label(), 'out_of_range')
  assert.equal((await status()).distance_km, null)
  await loc(at(0, 0), 3000); assert.equal(await label(), 'at_ah8')
})
test('late and duplicate reports never undo newer ones', async () => {
  await cross('AH8', 'enter', 1000); await cross('AH8', 'enter', 1000)
  await loc(HOME, 500); await cross('AH8', 'leave', 900)
  assert.equal(await label(), 'at_ah8')
  assert.equal((await status()).ah8_visits.length, 1)
})
test('a clock in the future is ignored', async () => {
  await loc(at(0, 0), 50_000 + 4000); assert.equal(await label(), 'waiting')
})
test('simultaneous reports are all saved in order', async () => {
  await Promise.all([loc(at(0, 0), 10), cross('AH8', 'leave', 20), cross('Home', 'enter', 400, HOME)])
  assert.equal(await label(), 'at_home')
})
test('ghost mode discards reports and hides everything', async () => {
  await loc(at(0, 0), 0); await local.db.exec('update status set ghost = true')
  await loc(HOME, 1000)
  assert.deepEqual(await status(), { state: 'ghost' })
  await local.db.exec('update status set ghost = false')
  assert.equal(await label(), 'at_ah8')
})

const spot = (id: string) => HOTSPOTS[id]
test('places: positions and region alarms name the place', async () => {
  await loc(spot('bdome'), 0); assert.deepEqual([await label(), (await status()).place], ['on_campus', 'bdome'])
  await loc(spot('bdome'), 500, { acc: 70 }); assert.equal((await status()).place, 'bdome', 'a rough fix keeps the place')
  await cross('NAB', 'enter', 1000, spot('nab')); assert.equal((await status()).place, 'nab')
  await cross('B Dome', 'leave', 1010, spot('nab')); assert.equal((await status()).place, 'nab', 'a late goodbye changes nothing')
  await cross('NAB', 'leave', 5000, at(0, -500)); assert.deepEqual([await label(), (await status()).place], ['on_campus', null])
  await cross('AH8', 'enter', 6000); assert.deepEqual([await label(), (await status()).place], ['at_ah8', null])
})
test('places next door to AH8 need a sharp position', async () => {
  await cross('AH8', 'enter', 0)
  await cross('JV Shetty', 'enter', 500, at(0, 0)); assert.equal(await label(), 'at_ah8')
  const shops = (acc: number) => classify(spot('shops'), acc, config.places)
  assert.deepEqual([shops(20)?.label, shops(20)?.hotspot], ['on_campus', 'shops'])
  assert.equal(shops(40)?.label, 'at_ah8')
  await post({ _type: 'transition', desc: 'JV Shetty', event: 'enter', ...spot('shops'), acc: 15, tst: T + 900 })
  assert.equal((await status()).place, 'shops')
  for (const id of ['gaja', 'amess', 'shops']) assert.equal(classify(spot(id), 20, config.places)?.hotspot, id)
})
test('another hostel is never mistaken for AH8, and never named', async () => {
  for (const h of HOSTELS) assert.equal(classify(h, 20, config.places)?.hotspot, 'hostel')
  assert.equal(classify(AH8, 20, config.places)?.label, 'at_ah8')
  assert.equal(classify(HOSTELS[0], 40, config.places)?.label, 'at_ah8', 'a rough fix next door is not proof he left')
  await cross('AH8', 'enter', 0)
  await loc(HOSTELS[0], 500); assert.equal(await label(), 'at_ah8', 'one report is not enough')
  await loc(HOSTELS[0], 900)
  const s = await status()
  assert.deepEqual([s.state, s.place], ['on_campus', 'hostel'])
  assert.doesNotMatch(JSON.stringify(s), /[ACD]H-?[1-7]/)
})
test('places never sit on top of home or each other', () => {
  const all = Object.values(HOTSPOTS)
  for (const h of all) {
    assert.equal(classify(h, 20, config.places)?.hotspot, Object.keys(HOTSPOTS)[all.indexOf(h)])
  }
})

test('home pin: only with the passcode, only while he allows it, never in ghost mode', async () => {
  await loc(at(0, 0), 0)
  assert.equal('home' in await status(), false, 'off by default')
  await local.db.exec('update status set show_home = true')
  assert.deepEqual((await status()).home, { lat: +HOME.lat.toFixed(5), lon: +HOME.lon.toFixed(5) })
  assert.deepEqual(await status('nope'), { error: 'passcode' })
  await local.db.exec('update status set ghost = true')
  assert.deepEqual(await status(), { state: 'ghost' })
})

test('access: wrong or missing passwords get nothing', async () => {
  const body = { _type: 'location', ...at(0, 0), acc: 5, tst: T }
  for (const a of ['', 'Basic !!!', 'Basic ' + btoa('resident:nope'), 'Bearer x']) assert.equal((await post(body, a)).status, 401)
  assert.equal(await label(), 'waiting')
  assert.deepEqual(await status('nope'), { error: 'passcode' })
  assert.deepEqual(await status(''), { error: 'passcode' })
})
test('empty, broken and unknown messages are accepted and ignored', async () => {
  for (const b of ['', 'null', '{', '[]', { _type: 'waypoint', tst: T }, { _type: 'encrypted', data: 'x' }, { _type: 'location', tst: T }]) {
    const r = await post(b)
    assert.deepEqual([r.status, await r.json()], [200, []])
  }
  assert.equal(await label(), 'waiting')
})
test('a failed save is never reported as a success', async () => {
  const quiet = console.error; console.error = () => {}
  const broken = { ...local.store, apply: async () => { throw new Error('db') } }
  const r = await handleIngest(new Request('http://x', { method: 'POST', headers: { authorization: auth },
    body: JSON.stringify({ _type: 'location', ...at(0, 0), acc: 5, tst: T }) }), { ...deps, store: () => broken })
  console.error = quiet
  assert.equal(r.status, 500)
})
test('privacy: no position is kept or shown at home, in a hostel or off campus', async () => {
  const logged: unknown[] = []
  const real = { log: console.log, error: console.error, warn: console.warn }
  Object.assign(console, { log: (...a: unknown[]) => logged.push(a), error: (...a: unknown[]) => logged.push(a), warn: (...a: unknown[]) => logged.push(a) })
  await loc(at(-600, 0), 0); assert.ok((await status()).dot, 'on campus he has a dot')
  for (const [i, p] of [at(3000, 0), at(20_000, 0), HOTSPOTS.bdome, HOSTELS[10], HOTSPOTS.bdome, HOME].entries()) {
    await loc(p, (i + 1) * 1000)
    if (p === HOTSPOTS.bdome) continue
    const saved = await local.db.query('select to_jsonb(s) as s from status s union all select to_jsonb(v) from visits v')
    // without clock times: a report received at 15.42 seconds past the minute looks like a latitude
    assert.doesNotMatch(JSON.stringify([saved.rows, await status(), logged]).replace(/T\d\d:\d\d:\d\d\.\d+/g, ''), /15\.\d{2}|73\.\d{2}|"lat|"lon/)
  }
  Object.assign(console, real)
  assert.equal(logged.length, 0)
})
test('database: public roles can neither read nor write', async () => {
  for (const role of ['anon', 'authenticated']) {
    for (const q of ['select * from status', 'select * from visits', `select apply_report(0, '{}', null, null)`, `select his_change('delete', 0)`]) {
      await local.db.exec(`set role ${role}`)
      await assert.rejects(local.db.query(q), /permission denied/)
      await local.db.exec('reset role')
    }
  }
  await local.db.exec('set role service_role')
})
// The same fields, in the same form, as traccar-client-sdk's HttpUploader.kt.
const traccar = (p: Point | null, t: number, { id = env.OWNTRACKS_PASSWORD, acc = 8, speed = '2.6' } = {}) =>
  handleIngest(new Request('http://x', { method: 'POST', body: new URLSearchParams({
    id, ...(p && { lat: String(p.lat), lon: String(p.lon), accuracy: String(acc) }), timestamp: String(t), altitude: '60.2', speed, bearing: '91.0', batt: '80', charge: 'false',
  }) }), deps)
test('Traccar: a walk around campus is followed, report by report', async () => {
  let t = NOW - 7200
  const seen: string[] = []
  const walk = async (from: Point, to: Point) => {
    const steps = Math.max(1, Math.ceil(Math.hypot((to.lat - from.lat) * 111_195, (to.lon - from.lon) * 107_200) / 20))
    for (let i = 0; i <= steps; i++) {
      const p = { lat: from.lat + (to.lat - from.lat) * i / steps, lon: from.lon + (to.lon - from.lon) * i / steps }
      assert.equal((await traccar(p, t += 15)).status, 200)
      const s = await status() as { state: string; place: string | null }
      const now = s.place ?? s.state
      if (seen.at(-1) !== now) seen.push(now)
    }
  }
  const stops = [AH8, HOTSPOTS.bdome, HOTSPOTS.library, HOTSPOTS.cmess, AH8, HOME, at(2500, 0)]
  for (let i = 1; i < stops.length; i++) await walk(stops[i - 1], stops[i])
  console.log('   the group saw:', seen.join(' > '))
  let at_ = -1
  for (const want of ['at_ah8', 'bdome', 'library', 'cmess', 'at_ah8', 'at_home', 'off_campus']) {
    at_ = seen.indexOf(want, at_ + 1)
    assert.notEqual(at_, -1, `never saw ${want}`)
  }
})
test('Traccar: walking past a hostel is not a visit, stopping there is', async () => {
  await traccar(HOSTELS[10], NOW - 60)
  assert.deepEqual([(await status()).place, (await status()).dot], [null, null])
  await traccar(HOSTELS[10], NOW, { speed: '0' })
  assert.deepEqual([(await status()).place, (await status()).dot], ['hostel', null])
})
test('Traccar: wrong id is refused, messages without a position are harmless', async () => {
  assert.equal((await traccar(AH8, NOW, { id: '12345678' })).status, 401)
  assert.equal((await traccar(AH8, NOW, { id: '' })).status, 401)
  assert.equal(await label(), 'waiting')
  await traccar(AH8, NOW - 60)
  assert.equal((await traccar(null, NOW)).status, 200)
  assert.equal((await traccar(at(900, 0), NOW, { acc: 900 })).status, 200)
  assert.equal(await label(), 'at_ah8')
})
test('the dot follows him, and is empty wherever it could give away a private place', async () => {
  const dot = async (p: Point, t: number, acc = 8) => { await loc(p, t, { acc }); return (await status()).dot }
  assert.deepEqual(await dot(at(-600, 0), 0), { lat: +at(-600, 0).lat.toFixed(5), lon: +at(-600, 0).lon.toFixed(5) })
  assert.equal(await dot(at(-600, 0), 10, 60), null, 'too rough to be sure it is not a hostel')
  assert.ok(await dot(HOTSPOTS.library, 20))
  assert.equal(await dot(at(0, 215), 40), null, 'close enough to home that it could be home')
  assert.equal(await dot({ lat: HOSTELS[10].lat + 45 / 111_195, lon: HOSTELS[10].lon }, 50), null, 'at the door of a hostel')
  assert.ok(await dot(AH8, 60))
  await local.db.exec('update status set ghost = true')
  assert.deepEqual(await status(), { state: 'ghost' })
  assert.equal((await local.db.query<{ dot_lat: unknown }>('select dot_lat from status')).rows[0].dot_lat, null, 'Ghost mode wipes it')
})
test('database: refuses a dot where he must not have one', async () => {
  for (const [label, hotspot] of [['at_home', null], ['off_campus', null], ['on_campus', 'hostel']]) {
    await assert.rejects(local.db.query('update status set label = $1, hotspot = $2, dot_lat = 1, dot_lon = 1', [label, hotspot]), /dot_only_in_public/)
  }
})
test('setup link: works until his phone reports, and only with the right code', async () => {
  const ask = async (code: string) => { const r = await handleStatus(new Request('http://x', { headers: { 'x-setup': code } }), deps); return [r.status, await r.json()] }
  const good = [200, { passcode: env.STATUS_PASSCODE, id: env.OWNTRACKS_PASSWORD }]
  assert.deepEqual(await ask('ABCD-EFGH-JKMN'), good)
  assert.deepEqual(await ask('abcdefghjkmn'), good)
  for (const bad of ['', '-', 'ABCD-EFGH', 'ABCD-EFGH-JKMX']) assert.deepEqual(await ask(bad), [401, { error: 'setup' }])
  await traccar(AH8, NOW)
  assert.deepEqual(await ask('ABCD-EFGH-JKMN'), [410, { error: 'used' }])
  const off = { ...deps, config: () => ({ ...config, setupCode: null }) }
  assert.equal((await handleStatus(new Request('http://x', { headers: { 'x-setup': '' } }), off)).status, 401)
})
test('the real campus outline holds every place on the list', () => {
  for (const p of [AH8, ...Object.values(HOTSPOTS), ...HOSTELS]) assert.equal(distanceOutsideM(p, CAMPUS_BOUNDARY), 0)
})
