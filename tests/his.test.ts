import assert from 'node:assert/strict'
import { before, beforeEach, test } from 'node:test'
import { AH8, loadConfig } from '../supabase/functions/_shared/config.ts'
import { handleIngest, handleStatus, type Deps } from '../supabase/functions/_shared/handlers.ts'
import { statsOf } from '../supabase/functions/_shared/stats.ts'
import { localDb } from './local-db.ts'

const env: Record<string, string> = {   // a made-up home
  HOME_LAT: String(AH8.lat + 0.003), HOME_LON: String(AH8.lon), HOME_RADIUS_M: '80',
  OWNTRACKS_USER: 'resident', OWNTRACKS_PASSWORD: 'p'.repeat(24), STATUS_PASSCODE: 'c'.repeat(12), SETUP_CODE: 'ABCD-EFGH-JKMN',
}
const config = loadConfig((k) => env[k]), T = 1_800_000_000
let now = T, local: Awaited<ReturnType<typeof localDb>>, deps: Deps
before(async () => { local = await localDb(); deps = { config: () => config, store: () => local.store, now: () => now } })
beforeEach(async () => { now = T; await local.db.exec('delete from visits; delete from status; insert into status default values') })

const report = (p: { lat: number; lon: number }, tst = now) => handleIngest(new Request('http://x', {
  method: 'POST', headers: { authorization: 'Basic ' + btoa(`resident:${env.OWNTRACKS_PASSWORD}`) }, body: JSON.stringify({ _type: 'location', ...p, acc: 10, tst }) }), deps)
const group = async () => (await handleStatus(new Request('http://x', { headers: { 'x-passcode': env.STATUS_PASSCODE } }), deps)).json()
const his = async (change?: unknown, code = env.SETUP_CODE) => {
  const r = await handleStatus(new Request('http://x', { headers: { 'x-mine': code }, ...(change !== undefined && { method: 'POST', body: JSON.stringify(change) }) }), deps)
  return { status: r.status, ...(await r.json()) }
}
const HOUR = 3600

test('his page: only his code opens it, and only after his phone is set up', async () => {
  assert.deepEqual(await his(), { status: 409, error: 'setup' })
  await report(AH8)
  for (const bad of ['', '-', 'ABCD-EFGH-JKMX', env.STATUS_PASSCODE, env.OWNTRACKS_PASSWORD]) {
    assert.deepEqual(await his(undefined, bad), { status: 401, error: 'code' })
    assert.deepEqual(await his({ what: 'ghost', until: null }, bad), { status: 401, error: 'code' })
  }
  assert.equal((await group()).state, 'at_ah8', 'nobody else could hide him')
  const page = await his(undefined, 'abcdefghjkmn')
  assert.deepEqual(page.group, await group()); assert.equal(page.status, 200)
  assert.ok(!JSON.stringify(page).includes(env.OWNTRACKS_PASSWORD), "his phone's id is not sent again")
  const off = { ...deps, config: () => ({ ...config, setupCode: null }) }
  assert.equal((await handleStatus(new Request('http://x', { headers: { 'x-mine': '' } }), off)).status, 401)
  assert.equal((await handleStatus(new Request('http://x', { method: 'POST', headers: { 'x-passcode': env.STATUS_PASSCODE } }), deps)).status, 405)
})
test('ghost: hides at once, keeps nothing, and ends by itself', async () => {
  await report(AH8); now += HOUR
  const on = await his({ what: 'ghost', until: now + HOUR })
  assert.deepEqual([on.ghost, on.ghost_until, on.group], [true, now + HOUR, { state: 'ghost' }])
  assert.deepEqual(await group(), { state: 'ghost' })
  now += 600; await report(AH8)
  const row = (await local.db.query<Record<string, unknown>>('select label, hotspot, dot_lat, since from status')).rows[0]
  assert.deepEqual(row, { label: null, hotspot: null, dot_lat: null, since: null })
  assert.ok((await local.store.visits())[0].left_at, 'the visit ends when he hides')
  const hidden = now
  now = T + 2 * HOUR + 60
  assert.equal((await group()).state, 'waiting', 'back, but nothing is known until his next report')
  await report(AH8, hidden); assert.equal((await group()).state, 'waiting', 'a late report from while he was hidden is ignored')
  await report(AH8); assert.equal((await group()).state, 'at_ah8')
  assert.equal((await group()).ah8_visits.length, 2)
})
test('ghost: a report after the end time is taken, even if nobody looked first', async () => {
  await report(AH8); await his({ what: 'ghost', until: now + 60 }); now += 61
  await report(AH8); assert.equal((await group()).state, 'at_ah8')
})
test('ghost: without an end it stays until he comes back', async () => {
  await report(AH8); await his({ what: 'ghost', until: null }); now += 30 * 24 * HOUR
  assert.deepEqual(await group(), { state: 'ghost' })
  assert.equal((await his({ what: 'show' })).ghost, false)
  now += 5; await report(AH8); assert.equal((await group()).state, 'at_ah8')
})
test('his switches: his building, and deleting everything', async () => {
  await report(AH8)
  assert.ok((await his({ what: 'home', yes: true })).group.home); assert.ok((await group()).home)
  assert.equal((await his({ what: 'home', yes: false })).group.home, undefined)
  now += HOUR
  const gone = await his({ what: 'delete' })
  assert.deepEqual([gone.group.state, gone.stats.visits, (await local.store.visits()).length], ['waiting', 0, 0])
  assert.equal((await handleStatus(new Request('http://x', { headers: { 'x-setup': env.SETUP_CODE } }), deps)).status, 410, 'deleting does not open the setup again')
  await report(AH8, now - 60); assert.equal((await group()).state, 'waiting', 'an old report brings nothing back')
  now += 5; await report(AH8); assert.equal((await group()).ah8_visits.length, 1)
})
test('his report card: nobody sees it until he shares it, and never in Ghost mode', async () => {
  const card = async (code = env.STATUS_PASSCODE) => (await handleStatus(new Request('http://x/?card=1', { headers: { 'x-passcode': code } }), deps)).json()
  await report(AH8)
  assert.deepEqual(await card(), { card: null }, 'off to begin with')
  assert.equal((await his({ what: 'card', yes: true })).show_card, true)
  assert.deepEqual((await card()).card, { nights: 0, month: 0, streak: 0, best: 0, visits: 1, longest_s: 0 })
  assert.deepEqual(await card('wrong'), { error: 'passcode' })
  await his({ what: 'ghost', until: null }); assert.deepEqual(await card(), { card: null })
  await his({ what: 'show' }); assert.equal((await card()).card.visits, 1)
  await his({ what: 'delete' }); assert.equal((await card()).card.visits, 0)
  await his({ what: 'card', yes: false }); assert.deepEqual(await card(), { card: null })
  assert.equal((await his({ what: 'card' })).status, 400)
})
test('his switches: nonsense changes nothing', async () => {
  await report(AH8)
  for (const bad of [null, 1, {}, { what: 'x' }, { what: 'expire' }, { what: 'home' }, { what: 'ghost' }, { what: 'ghost', until: now }, { what: 'ghost', until: '9' }, { what: 'ghost', until: now + 8 * 24 * HOUR }]) {
    assert.equal((await his(bad)).status, 400)
  }
  assert.equal((await group()).state, 'at_ah8')
})
test('stats: nights from 2 to 5 AM in India, streaks, short gaps', () => {
  const v = (a: string, b: string | null) => ({ entered_at: a + '+05:30', left_at: b && b + '+05:30' }), at = (s: string) => Date.parse(s + '+05:30') / 1000
  const s = statsOf([
    v('2027-01-31T23:00', '2027-02-01T08:00'), v('2027-02-01T22:00', '2027-02-02T03:00'), v('2027-02-02T03:10', '2027-02-02T09:00'),
    v('2027-02-03T01:59', '2027-02-03T04:59'), v('2027-02-04T02:01', '2027-02-04T10:00'), v('2027-02-05T01:00', null),
  ], at('2027-02-05T06:00'))
  assert.equal(s.month, 3); assert.equal(statsOf([v('2027-01-31T01:00', '2027-01-31T10:00'), v('2027-02-01T01:00', '2027-02-01T10:00')], at('2027-02-05T06:00')).month, 1, 'only this month')
  assert.deepEqual([s.nights, s.streak, s.best, s.visits, s.longest_s], [3, 1, 2, 5, 11 * HOUR])
  assert.equal(statsOf([v('2027-02-04T01:00', '2027-02-04T10:00')], at('2027-02-05T04:00')).streak, 1, 'tonight is not over yet')
  assert.equal(statsOf([v('2027-02-04T01:00', '2027-02-04T10:00')], at('2027-02-05T05:01')).streak, 0)
  assert.deepEqual(statsOf([], T), { nights: 0, month: 0, streak: 0, best: 0, visits: 0, longest_s: 0, total_s: 0 })
})
