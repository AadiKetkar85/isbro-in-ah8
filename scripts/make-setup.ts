// Makes Bro's private setup link: node scripts/make-setup.ts https://where-the-app-is
// It saves a new code as SETUP_CODE in supabase/functions/.env and the link in setup/bro-link.txt, both git-ignored.
// The link works only after the new code is on the server (see README), and only until his phone first reports.
import { randomInt } from 'node:crypto'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'

const app = (process.argv[2] ?? '').replace(/\/$/, '')
if (!app.startsWith('https://')) throw new Error('Give the app address, starting with https://')
const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'                  // no 0, 1, I, L or O, which look alike
const code = Array.from({ length: 12 }, (_, i) => (i && i % 4 === 0 ? '-' : '') + LETTERS[randomInt(LETTERS.length)]).join('')
const root = new URL('../', import.meta.url), env = new URL('supabase/functions/.env', root)
const rest = readFileSync(env, 'utf8').split('\n').filter((l) => !l.startsWith('SETUP_CODE=')).join('\n').trimEnd()
writeFileSync(env, `${rest}\nSETUP_CODE=${code}\n`)
mkdirSync(new URL('setup/', root), { recursive: true })
writeFileSync(new URL('setup/bro-link.txt', root), `${app}/bro#${code}\n`)
console.log('New link saved in setup/bro-link.txt')
