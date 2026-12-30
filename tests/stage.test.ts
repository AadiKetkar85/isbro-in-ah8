import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { runInNewContext } from 'node:vm'

const read = (p: string) => readFileSync(new URL('../web/' + p, import.meta.url), 'utf8')
const load = (more: string) => runInNewContext(`${read('sprites/acts.js')}\n${read('stage.js')}\n;${more}`, { setInterval: () => 0 })

test('scenes: 12, each with real poses and props, and nobody is left inside Curie', () => {
  const { SCENES, POSES, PROPS } = load('({ SCENES, POSES, PROPS })')
  assert.equal(SCENES.length, 12); assert.equal(new Set(SCENES.map((s: { name: string }) => s.name)).size, 12)
  for (const { name, line, beats, eats } of SCENES) {
    assert.ok(line && beats.length > 3, name)
    for (const [seconds, word, ...actors] of beats) {
      assert.ok(seconds > .2 && seconds < 4 && typeof word === 'string' && actors.length, name)
      for (const [what, x] of actors) {
        const [who, pose] = what.split('.')
        assert.ok(who === 'p' ? PROPS[pose] : POSES[who]?.[pose], `${name}: ${what}`)
        for (const v of [x].flat()) assert.ok(v >= -30 && v <= 180, `${name}: ${what} at ${v}`)
      }
    }
    if (eats) assert.ok(beats.at(-1).slice(2).some(([w]: [string]) => w.startsWith('s.')), `${name}: he comes out again`)
  }
})
test('scenes: she only eats him when he has sat still, and then first', () => {
  const [calm, first, still] = load(`[Array.from({ length: 60 }, () => pickScene(false).eats), pickScene(true).eats,
    [{ state: 'at_ah8', since: Date.now() / 1000 - 9000 }, { state: 'on_campus', place: 'nab', since: Date.now() / 1000 - 60 }, { state: 'on_campus', since: 1 }, { state: 'ghost' }, null].map((d) => stillFor(d) > HUNGRY_AFTER)]`)
  assert.ok(calm.every((e: boolean) => !e)); assert.equal(first, true); assert.deepEqual([...still], [true, false, false, false, false])
})
