import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, mkdtempSync, readdirSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { after, before, test } from 'node:test'

const root = join(import.meta.dirname, '..'), adoptium = 'C:/Program Files/Eclipse Adoptium'
const jdk = process.env.JAVA_HOME ?? (existsSync(adoptium) ? join(adoptium, readdirSync(adoptium).sort().at(-1)!) : ''), skip = !jdk
let out = ''
before(() => {
  if (skip) return
  out = mkdtempSync(join(tmpdir(), 'news-'))
  execFileSync(join(jdk, 'bin/javac'), ['-encoding', 'UTF-8', '-d', out, join(root, 'android/src/in/ah8/isbro/News.java'), join(root, 'tests/java/in/ah8/isbro/NewsCheck.java')])
})
after(() => { if (out) rmSync(out, { recursive: true, force: true }) })
const run = (...args: (string | number)[]) => execFileSync(join(jdk, 'bin/java'), ['-cp', out, 'in.ah8.isbro.NewsCheck', ...args.map(String)]).toString().trim().split(/\r?\n/)
const H = 3600, T = 1_800_000_000

test('news: only AH8 or not counts, and never while he hides or nothing is known', { skip }, () => {
  assert.deepEqual(run('sides', 'at_ah8', 'at_home', 'on_campus', 'off_campus', 'out_of_range', 'ghost', 'waiting'), ['in', 'out', 'out', 'out', 'out', 'null', 'null'])
})
test('news: told once per change, not at night, and at most every 20 minutes', { skip }, () => {
  const cases: [string, string, number, number, number][] = [
    ['-', 'in', 0, T, 15], ['in', 'in', 0, T, 15], ['out', 'in', 0, T, 15], ['in', 'out', 0, T, 15],
    ['out', 'in', 0, T, 3], ['out', 'in', 0, T, 7], ['in', 'out', T - 19 * 60, T, 15], ['in', 'out', T - 20 * 60, T, 15],
  ]
  assert.deepEqual(run('ready', ...cases.flat()), ['false', 'false', 'true', 'true', 'false', 'true', 'false', 'true'])
})
test('news: the lines fit the visit', { skip }, () => {
  const [day, back, short, long, unknown, late, early] = run('lines', 'in', 15, H, 'in', 15, 4 * 24 * H, 'out', 15, 25 * 60, 'out', 15, 9 * H, 'out', 15, 0, 'in', 23, H, 'in', 8, H)
  assert.match(back, /First time in 4 days/); assert.match(short, /Stayed 25 min/); assert.match(long, /Stayed 9 hours/)
  for (const all of [day, unknown]) assert.doesNotMatch(all.replaceAll('AH8', ''), /\d/, 'no made-up times')
  assert.match(late, /At this hour/); assert.match(early, /Before 10 AM/); assert.doesNotMatch(day, /At this hour|Before 10 AM/)
  for (const all of [day, back, short, long, unknown, late, early]) for (const line of all.split('|')) assert.ok(!/[{}!]/.test(line) && line.length <= 45, line)
  const [all, pack, pairs, closest] = run('pick')
  assert.deepEqual([all, pack, pairs], ['130', 'true', '0'], 'all 130 turn up, a whole pack goes by without a repeat, and no two special ones in a row')
  assert.ok(+closest >= 5, `the closest repeat was ${closest} messages apart`)
})
