// Changes the group passcode: node scripts/set-passcode.ts
// It asks for the new one without showing it, puts it on the live server and checks that it works. The old one then stops working.
// With --try it only checks what you type and changes nothing.
import { spawnSync } from 'node:child_process'
import { readFileSync, writeFileSync } from 'node:fs'
import { createInterface } from 'node:readline'
import { Writable } from 'node:stream'

/** What is wrong with a passcode, or '' if it is fine. The app drops spaces, so they don't count. */
export function problem(p: string): string {
  if (p.length < 12) return `Use at least 12 characters. That was ${p.length}, not counting spaces.`
  if (p.length > 64) return 'Use at most 64 characters.'
  if (!/^[A-Za-z0-9_-]+$/.test(p)) return 'Use only English letters, numbers, - and _.'
  if (new Set(p.toLowerCase()).size < 6) return 'Too easy to guess: use more different characters.'
  if (/^(?:[A-Z0-9]{4}-){2}[A-Z0-9]{4}$/i.test(p)) return "That looks like Bro's setup code. Use another shape."
  if (/password|passcode|123456|abcdef|qwerty/i.test(p)) return 'Too easy to guess: leave out "password" and runs like 123456.'
  if (/ah8|isbro/i.test(p) && p.length < 18) return `With the name of the app in it, use at least 18 characters. That was ${p.length}.`
  return ''
}

async function main() {
  const tryOnly = process.argv.includes('--try'), root = new URL('../', import.meta.url), file = new URL('supabase/functions/.env', root)
  const keys = createInterface({ input: process.stdin, output: new Writable({ write: (_c, _e, done) => done() }), terminal: process.stdin.isTTY }), lines = keys[Symbol.asyncIterator]()
  const ask = async (question: string) => {
    process.stdout.write(question)
    const { value, done } = await lines.next()
    process.stdout.write('\n')
    if (done) process.exit(1)
    return (value as string).replace(/\s+/g, '')
  }
  console.log('At least 12 letters or numbers. Four random words work well. What you type stays hidden.')
  let next = ''
  for (;;) {
    next = await ask('New group passcode: ')
    const wrong = problem(next)
    if (wrong) { console.log(wrong); continue }
    if (await ask('Type it again: ') === next) break
    console.log("Those two don't match. Start again.")
  }
  keys.close()                                           // process.exit() after a web request makes Node complain on Windows, so it ends by itself
  if (tryOnly) return console.log('That passcode is fine. Nothing was changed.')

  const before = readFileSync(file, 'utf8')
  if (!/^STATUS_PASSCODE=/m.test(before)) throw new Error('STATUS_PASSCODE is missing from supabase/functions/.env')
  writeFileSync(file, before.replace(/^STATUS_PASSCODE=[^\r\n]*/m, `STATUS_PASSCODE=${next}`))
  const project = readFileSync(new URL('supabase/.temp/project-ref', root), 'utf8').trim()
  if (!/^[a-z]{20}$/.test(project)) throw new Error('Unexpected project name')
  const sent = spawnSync(`npx supabase secrets set --env-file supabase/functions/.env --remote=${project}`, { cwd: root, shell: true, stdio: 'inherit' })
  if (sent.status !== 0) {
    writeFileSync(file, before)
    console.log('The server was not changed, so the old passcode still works.')
    process.exitCode = 1
    return
  }
  for (let i = 0; i < 10; i++) {
    const r = await fetch(`https://${project}.supabase.co/functions/v1/status`, { headers: { 'x-passcode': next, connection: 'close' } }).catch(() => null)
    if (r?.status === 200) { console.log('Done. The new passcode works, and the old one no longer does. Send it to the group.'); return }
    await new Promise((later) => setTimeout(later, 3000))
  }
  console.log("Saved, but the server doesn't accept it yet. Wait a minute, then try it in the app.")
  process.exitCode = 1
}
if (import.meta.main) await main()
