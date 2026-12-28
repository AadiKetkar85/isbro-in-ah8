import assert from 'node:assert/strict'
import { test } from 'node:test'
import { problem } from '../scripts/set-passcode.ts'

test('passcode: takes strong ones and refuses weak or unusable ones', () => {
  for (const good of ['mangoscooterrainlamp', 'Tiger-Plane_42-Soup', 'isbroinah8tonightmaybe']) assert.equal(problem(good), '')
  for (const bad of ['', 'short1', 'aaaaaaaaaaaaaa', 'isbroinah8today', 'mypassword2026x', 'ABCD-EFGH-JKMN', 'mango scooter rain', 'mangoscooter#rain', 'आमस्कूटरबारिशदीया', 'x1y2z3'.repeat(11)])
    assert.notEqual(problem(bad), '', bad)
})
