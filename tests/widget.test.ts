import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'

const root = join(import.meta.dirname, '..'), read = (f: string) => readFileSync(join(root, f), 'utf8')
const adoptium = 'C:/Program Files/Eclipse Adoptium'
const jdk = process.env.JAVA_HOME ?? (existsSync(adoptium) ? join(adoptium, readdirSync(adoptium).sort().at(-1)!) : '')

test('widget: the same heading and scene as the app, for every state and place', { skip: !jdk }, () => {
  const js = read('web/tracker.js'), part = js.slice(js.indexOf('const span ='), js.indexOf('/** The same little building'))
  const { PLACES, describe } = new Function('place', part + '; return { PLACES, describe }')({}) as
    { PLACES: Record<string, unknown>; describe: (d: object) => { head: string; scene: string } }
  const cases = ['waiting', 'ghost', 'at_ah8', 'at_home', 'off_campus', 'out_of_range', 'on_campus'].map((s) => [s, '']).concat(Object.keys(PLACES).map((p) => ['on_campus', p]))
  const out = mkdtempSync(join(tmpdir(), 'widget-'))
  execFileSync(join(jdk, 'bin/javac'), ['-d', out, join(root, 'android/src/in/ah8/isbro/Scene.java'), join(root, 'tests/java/in/ah8/isbro/SceneCheck.java')])
  const got = execFileSync(join(jdk, 'bin/java'), ['-cp', out, 'in.ah8.isbro.SceneCheck', ...cases.map((c) => c.join('/'))]).toString().trim().split(/\r?\n/)
  rmSync(out, { recursive: true, force: true })
  const want = cases.map(([state, place]) => { const s = describe({ state, place: place || null, seen_at: 1, distance_km: 5 }); return `${s.head.toUpperCase()}/${s.scene}` })
  assert.deepEqual(got, want)
  for (const w of want) assert.ok(existsSync(join(root, 'web/sprites', `mini-${w.split('/')[1]}.png`)), w)
})
test('widget: 40 tap animations, each with a caption, a speed and 8 frames, and every background', () => {
  const all = JSON.parse(read('android/fun/fun.json')) as Record<string, { say: string; speed: number }>
  assert.equal(Object.keys(all).length, 40)
  assert.equal(new Set(Object.values(all).map((a) => a.say)).size, 40)
  for (const [name, { say, speed }] of Object.entries(all)) {
    assert.ok(say && say.length <= 22 && speed > 0, name)
    const png = readFileSync(join(root, 'android/fun', name + '.png'))
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [46 * 8, 44], name)
  }
  for (let sky = 0; sky < 4; sky++) for (let i = 0; i < 12; i++) assert.ok(existsSync(join(root, `android/res/drawable/sky_${sky}_${i}.xml`)))
})
test('widget: every scene has a speed and 8 small frames', () => {
  for (const file of ['sprites.js', 'more.js']) {
    const text = read('web/sprites/' + file), speeds = JSON.parse(text.slice(text.indexOf('{'), text.lastIndexOf('}') + 1)) as Record<string, number>
    for (const [name, speed] of Object.entries(speeds)) {
      const png = readFileSync(join(root, 'web/sprites', `mini-${name}.png`))
      assert.ok(speed > 0); assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [46 * 8, 44], name)
    }
  }
})
