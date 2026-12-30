// Local demo: the real handlers on an in-memory database, filled with a made-up day.
import { existsSync, readFileSync } from 'node:fs'
import { createServer } from 'node:http'
import { AH8, loadConfig } from '../supabase/functions/_shared/config.ts'
import { handleIngest, handleStatus, type Deps } from '../supabase/functions/_shared/handlers.ts'
import { localDb } from '../tests/local-db.ts'

const PASSCODE = 'demo-passcode'
const PASSWORD = 'local-demo-password-only'
// His real home comes from the git-ignored file when it is there. Otherwise a made-up spot.
const envFile = new URL('../supabase/functions/.env', import.meta.url)
const home = existsSync(envFile) ? Object.fromEntries([...readFileSync(envFile, 'utf8').matchAll(/^(HOME_\w+)=(.*)$/gm)].map((m) => [m[1], m[2].trim()])) : {}
const config = loadConfig((k) => ({
  HOME_LAT: String(AH8.lat + 0.003), HOME_LON: String(AH8.lon), HOME_RADIUS_M: '80', ...home,
  OWNTRACKS_USER: 'demo', OWNTRACKS_PASSWORD: PASSWORD, STATUS_PASSCODE: PASSCODE, SETUP_CODE: 'DEMO-DEMO-DEMO',
} as Record<string, string>)[k])
const { db, store } = await localDb()
await db.exec('update status set show_home = true, show_card = true')
const deps: Deps = { config: () => config, store: () => store, now: () => Math.floor(Date.now() / 1000) }

const send = (desc: string, event: string, hoursAgo: number) =>
  handleIngest(new Request('http://localhost/ingest', {
    method: 'POST',
    headers: { authorization: 'Basic ' + btoa(`demo:${PASSWORD}`) },
    body: JSON.stringify({ _type: 'transition', desc, event, tst: deps.now() - hoursAgo * 3600 }),
  }), deps)
if (!process.argv.includes('--fresh')) {   // --fresh: no reports yet, for trying the setup link /bro#DEMO-DEMO-DEMO
  await send('AH8', 'enter', 30)
  await send('AH8', 'leave', 21)
  await send('Home', 'enter', 20)
  await send('Home', 'leave', 9)
  await send('AH8', 'enter', 8)
}

const TYPES: Record<string, string> = { html: 'text/html', css: 'text/css', js: 'text/javascript', woff2: 'font/woff2', png: 'image/png', webmanifest: 'application/manifest+json', apk: 'application/vnd.android.package-archive' }
createServer(async (req, res) => {
  // The demo can hold his real home, so only this computer's own page may read it: no other host name, no other site.
  if (!/^(localhost|127\.0\.0\.1):8787$/.test(req.headers.host ?? '')) return res.writeHead(403).end()
  const file = /^\/((?:(?:fonts|sprites)\/)?[a-z0-9-]+\.(html|css|js|woff2|png|apk|webmanifest))$/.exec(req.url === '/bro' ? '/setup.html' : (req.url ?? '').split('?')[0])
  if (file) {
    try {
      return res.setHeader('content-type', TYPES[file[2]]).end(readFileSync(new URL('../web/' + file[1], import.meta.url)))
    } catch {
      return res.writeHead(404).end()
    }
  }
  if (req.url === '/') return res.writeHead(302, { location: '/tracker.html' }).end()
  if (req.url === '/ingest' && req.method === 'POST') {   // a pretend phone, for trying the setup screen
    let body = ''
    for await (const part of req) body += part
    const r = await handleIngest(new Request('http://localhost/ingest', { method: 'POST', body, headers: { authorization: req.headers.authorization ?? '', 'content-type': req.headers['content-type'] ?? '' } }), deps)
    return res.writeHead(r.status).end(await r.text())
  }
  if (!/^\/status(\?card=1)?$/.test(req.url ?? '')) return res.writeHead(404).end()
  let sent = ''
  for await (const part of req) sent += part
  const r = await handleStatus(new Request('http://localhost' + req.url, {
    method: req.method, ...(sent && { body: sent }), headers: { 'x-passcode': String(req.headers['x-passcode'] ?? ''), ...(req.headers['x-mine'] !== undefined && { 'x-mine': String(req.headers['x-mine']) }), ...(req.headers['x-setup'] !== undefined && { 'x-setup': String(req.headers['x-setup']) }) },
  }), deps)
  res.writeHead(r.status, Object.fromEntries([...r.headers].filter(([k]) => !k.startsWith('access-control-')))).end(await r.text())
}).listen(8787, '127.0.0.1', () => console.log(`http://localhost:8787  passcode: ${PASSCODE}`))
