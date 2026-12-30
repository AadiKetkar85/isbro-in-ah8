import { HOTSPOTS, type Config } from './config.ts'
import { next, type Observation, type State, type Zone } from './reducer.ts'
import { statsOf } from './stats.ts'
import type { HisChange, Store } from './store.ts'
import { classify } from './zones.ts'

export interface Deps { config: () => Config; store: () => Store; now: () => number }

/** Ghost mode ends by itself when its time is over. */
async function current(store: Store, now: number): Promise<State> {
  const s = await store.read()
  if (!s.ghost || s.ghostUntil === null || s.ghostUntil > now) return s
  await store.change({ what: 'expire' }, now)
  return store.read()
}

const FUTURE_SLACK_S = 300
const WALKING_KMH = 2
const REGIONS: Record<string, Zone> = {
  ah8: 'ah8', home: 'home', ...Object.fromEntries(Object.entries(HOTSPOTS).map(([id, h]) => [h.name.toLowerCase(), id])),
}

const json = (body: unknown, status = 200, headers: Record<string, string> = {}) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...headers },
  })

/** Compares hashes so the time taken says nothing about how much of a guess was right. */
async function same(a: string, b: string): Promise<boolean> {
  const hash = async (s: string) =>
    new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))
  const [x, y] = await Promise.all([hash(a), hash(b)])
  return x.reduce((diff, byte, i) => diff | (byte ^ y[i]), 0) === 0
}

async function authorised(req: Request, config: Config): Promise<boolean> {
  const [scheme, encoded] = (req.headers.get('authorization') ?? '').split(' ')
  if (scheme?.toLowerCase() !== 'basic' || !encoded) return false
  try {
    return await same(atob(encoded), `${config.user}:${config.password}`)
  } catch {
    return false
  }
}

function parse(body: string, config: Config, now: number): Observation | null {
  let m: Record<string, unknown>
  try {
    m = JSON.parse(body)
  } catch {
    return null
  }
  if (m === null || typeof m !== 'object') return null
  const at = m.tst
  if (typeof at !== 'number' || !Number.isInteger(at) || at <= 0 || at > now + FUTURE_SLACK_S) return null

  const { lat, lon, acc } = m
  const valid = typeof lat === 'number' && typeof lon === 'number' && typeof acc === 'number' &&
    Math.abs(lat) <= 90 && Math.abs(lon) <= 180
  const place = valid ? classify({ lat, lon }, acc, config.places) : null
  // Walking past a hostel is not visiting it.
  if (place?.hotspot === 'hostel' && typeof m.vel === 'number' && m.vel > WALKING_KMH) place.hotspot = null

  if (m._type === 'location') return { kind: 'location', at, ping: m.t === 'p', place }
  if (m._type === 'transition') {
    const zone = REGIONS[String(m.desc ?? '').trim().toLowerCase()]
    if (!zone || (m.event !== 'enter' && m.event !== 'leave')) return null
    return { kind: 'crossing', at, zone, event: m.event, place }
  }
  return null
}

/** Traccar Client sends a form, with its device id as the password. Rewritten here as the same message OwnTracks sends. */
function fromTraccar(form: URLSearchParams): string {
  const num = (key: string) => (form.get(key) ? Number(form.get(key)) : undefined)
  return JSON.stringify({ _type: 'location', tst: num('timestamp'), lat: num('lat'), lon: num('lon'), acc: num('accuracy'), vel: (num('speed') ?? 0) * 1.852 })
}

/** Receives OwnTracks and Traccar Client reports. Never log the request: it holds his position. */
export async function handleIngest(req: Request, deps: Deps): Promise<Response> {
  try {
    const config = deps.config()
    if (req.method !== 'POST') return json({ error: 'method' }, 405)
    const traccar = req.headers.get('content-type')?.startsWith('application/x-www-form-urlencoded')
      ? new URLSearchParams(await req.text()) : null
    if (!(traccar ? await same(traccar.get('id') ?? '', config.password) : await authorised(req, config))) {
      return json({ error: 'auth' }, 401, { 'www-authenticate': 'Basic realm="ingest"' })
    }
    const observation = parse(traccar ? fromTraccar(traccar) : await req.text(), config, deps.now())
    if (!observation) return json([])

    const store = deps.store()
    for (let attempt = 0; attempt < 5; attempt++) {
      const change = next(await current(store, deps.now()), observation)
      if (!change || (await store.apply(change))) return json([])
    }
    return json({ error: 'busy' }, 503)
  } catch {
    console.error('ingest failed: check the function secrets and database')
    return json({ error: 'server' }, 500)
  }
}

const letters = (s: string) => s.toUpperCase().replace(/[^A-Z0-9]/g, '')
const CORS = {
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'GET, POST, OPTIONS',
  'access-control-allow-headers': 'x-passcode, x-setup, x-mine, content-type',
}

/** Exactly what the group gets to see. His own page shows him the same. */
async function groupView(s: State, store: Store, config: Config) {
  if (s.ghost) return { state: 'ghost' }
  const { home } = config.places
  return {
    state: s.label ?? 'waiting',
    place: s.hotspot,
    dot: s.dot,
    distance_km: s.distanceKm,
    since: s.since,
    seen_at: s.seenAt,
    ah8_visits: await store.visits(),
    // His building, only while he allows it. This never depends on where he is.
    ...(s.showHome && { home: { lat: +home.lat.toFixed(5), lon: +home.lon.toFixed(5) } }),
  }
}

/** His report card for the group: only while he shares it, and never in Ghost mode. */
async function cardView(s: State, store: Store, now: number) {
  if (s.ghost || !s.showCard) return { card: null }
  const { total_s: _, ...card } = statsOf(await store.visits(1000), now)
  return { card }
}

const LONGEST_GHOST_S = 7 * 86400
function parseChange(body: string, now: number): HisChange | null {
  let m: Record<string, unknown>
  try { m = JSON.parse(body) } catch { return null }
  if (m === null || typeof m !== 'object') return null
  if (m.what === 'show' || m.what === 'delete') return { what: m.what }
  if ((m.what === 'home' || m.what === 'card') && typeof m.yes === 'boolean') return { what: m.what, yes: m.yes }
  if (m.what === 'ghost' && (m.until === null || (Number.isInteger(m.until) && (m.until as number) > now && (m.until as number) <= now + LONGEST_GHOST_S))) {
    return { what: 'ghost', until: m.until as number | null }
  }
  return null
}

/** His own page: what the group sees, his numbers and his switches. Only his code opens it; the group passcode does not. */
async function handleHis(req: Request, code: string, config: Config, deps: Deps): Promise<Response> {
  if (!config.setupCode || !(await same(letters(code), letters(config.setupCode)))) return json({ error: 'code' }, 401, CORS)
  const store = deps.store(), now = deps.now()
  if ((await store.read()).seenAt === null) return json({ error: 'setup' }, 409, CORS)   // his phone isn't set up yet
  if (req.method === 'POST') {
    const change = parseChange(await req.text(), now)
    if (!change) return json({ error: 'change' }, 400, CORS)
    await store.change(change, now)
  }
  const s = await current(store, now)
  return json({
    group: await groupView(s, store, config), place_name: s.hotspot && HOTSPOTS[s.hotspot]?.name,
    ghost: s.ghost, ghost_until: s.ghostUntil, show_home: s.showHome, show_card: s.showCard, seen_at: s.seenAt,
    stats: statsOf(await store.visits(1000), now), passcode: config.passcode,
  }, 200, CORS)
}

/** What the group sees. Anyone without the passcode gets nothing. */
export async function handleStatus(req: Request, deps: Deps): Promise<Response> {
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS })
  try {
    const config = deps.config(), { passcode, password, setupCode } = config, mine = req.headers.get('x-mine')
    if (req.method !== 'GET' && !(mine !== null && req.method === 'POST')) return json({ error: 'method' }, 405, CORS)
    if (mine !== null) return await handleHis(req, mine, config, deps)
    const setup = req.headers.get('x-setup')
    if (setup !== null) {   // his link: it gives his phone its id, and closes for good once a phone has reported
      if (!setupCode || !(await same(letters(setup), letters(setupCode)))) return json({ error: 'setup' }, 401, CORS)
      return (await deps.store().read()).seenAt === null ? json({ passcode, id: password }, 200, CORS) : json({ error: 'used' }, 410, CORS)
    }
    if (!(await same(req.headers.get('x-passcode') ?? '', passcode))) {
      return json({ error: 'passcode' }, 401, CORS)
    }
    const store = deps.store(), now = deps.now(), s = await current(store, now)
    return json(new URL(req.url).searchParams.has('card') ? await cardView(s, store, now) : await groupView(s, store, config), 200, CORS)
  } catch {
    console.error('status failed: check the function secrets and database')
    return json({ error: 'server' }, 500, CORS)
  }
}
