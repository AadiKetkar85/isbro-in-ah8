// Writes web/campus-map.js, the shapes the tracker screen draws, from an OpenStreetMap export: node scripts/build-map.ts export.json
// Map data (c) OpenStreetMap contributors, ODbL. The credit on the screen must stay.
import { readFileSync, writeFileSync } from 'node:fs'
import { AH8 } from '../supabase/functions/_shared/config.ts'
import type { Point } from '../supabase/functions/_shared/geo.ts'

interface Element {
  type: string; id: number; lat?: number; lon?: number; tags?: Record<string, string>
  geometry?: Point[]; members?: { role: string; geometry?: Point[] }[]
}
const elements: Element[] = JSON.parse(readFileSync(process.argv[2], 'utf8')).elements
const CAMPUS_WAY = 124552890
const boundary = elements.find((e) => e.id === CAMPUS_WAY)!.geometry!.slice(0, -1)

// Metres from AH8, turned clockwise so the hostel rows lie across the screen.
const TURN = (30 * Math.PI) / 180
function turned(p: Point): [number, number] {
  const e = (p.lon - AH8.lon) * 111_195 * Math.cos((AH8.lat * Math.PI) / 180)
  const n = (p.lat - AH8.lat) * 111_195
  return [e * Math.cos(TURN) + n * Math.sin(TURN), -(n * Math.cos(TURN) - e * Math.sin(TURN))]
}
const PAD = 60
// The group asked for the long western tail to be left off: cut 394 m to the left of AH8.
const CUT = -394
const edge = boundary.map(turned).flatMap((b, i, all): [number, number][] => {
  const a = all.at(i - 1)!
  const cross: [number, number] = [CUT, a[1] + ((b[1] - a[1]) * (CUT - a[0])) / (b[0] - a[0])]
  return [...(a[0] < CUT !== b[0] < CUT ? [cross] : []), ...(b[0] >= CUT ? [b] : [])]
})
const minX = Math.min(...edge.map((p) => p[0])) - PAD
const minY = Math.min(...edge.map((p) => p[1])) - PAD
const W = Math.round(Math.max(...edge.map((p) => p[0])) + PAD - minX)
const H = Math.round(Math.max(...edge.map((p) => p[1])) + PAD - minY)
const xy = (p: Point) => { const [x, y] = turned(p); return [x - minX, y - minY] }
const path = (pts: Point[], close = false) =>
  'M' + pts.map((p) => xy(p).map((v) => v.toFixed(1)).join(' ')).join('L') + (close ? 'Z' : '')

const inCampus = (p: Point) => {
  const [x, y] = turned(p)
  let inside = false
  for (let i = 0, j = edge.length - 1; i < edge.length; j = i++) {
    const [ax, ay] = edge[i], [bx, by] = edge[j]
    if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) inside = !inside
  }
  return inside
}
const rings = (e: Element) => e.geometry ? [e.geometry] : (e.members ?? []).flatMap((m) => m.geometry ? [m.geometry] : [])
const centre = (e: Element): Point => {
  if (e.lat !== undefined) return { lat: e.lat, lon: e.lon! }
  const all = rings(e).flat(), lat = all.map((p) => p.lat), lon = all.map((p) => p.lon)
  return { lat: (Math.min(...lat) + Math.max(...lat)) / 2, lon: (Math.min(...lon) + Math.max(...lon)) / 2 }
}
const inside = elements.filter((e) => e.id !== CAMPUS_WAY && (rings(e).length || e.lat !== undefined) && inCampus(centre(e)))
const shapes = (test: (t: Record<string, string>) => unknown, close = true) =>
  inside.filter((e) => rings(e).length && test(e.tags ?? {})).map((e) => rings(e).map((r) => path(r, close)).join('')).join('')

const isAh8 = (t: Record<string, string>) => t.name === 'AH-8'
// kind picks the pin. Never add his home here.
const SPOTS: Record<string, [string, string]> = {
  'AH-8': ['AH8', 'bed'], 'A-Mess': ['A MESS', 'food'], 'C-Mess': ['C MESS', 'food'], 'D-Mess': ['D MESS', 'food'],
  'B-Dome': ['B DOME', 'book'], 'Shopping Complex': ['JV SHETTY', 'food'], Library: ['LIBRARY', 'book'],
  'SAC (Student activity center)': ['SAC', 'ball'], 'Football Ground': ['FOOTBALL', 'ball'], 'Cricket Grounds': ['CRICKET', 'ball'],
}
// Named by the group, where OpenStreetMap has no single building to use.
const EXTRA = [
  { text: 'D SPINE', kind: 'book', lat: 15.39228, lon: 73.88205 },
  { text: 'BASKETBALL', kind: 'ball', lat: 15.39256, lon: 73.87535 },
  { text: 'NAB', kind: 'book', lat: 15.39146, lon: 73.88244 },
  { text: 'GAJA', kind: 'food', lat: 15.39124, lon: 73.87756 },
]
const done = new Set<string>()
const places = inside.flatMap((e) => {
  const name = e.tags?.name ?? ''
  const [text, kind] = SPOTS[name] ?? (/^[ACD]H-\d$/.test(name) ? [name.replace('-', ''), 'label'] : ['', ''])
  if (!text || done.has(text)) return []
  done.add(text)
  const [x, y] = xy(centre(e))
  return [{ text, kind, x: Math.round(x), y: Math.round(y) }]
}).concat(EXTRA.map(({ text, kind, ...p }) => {
  const [x, y] = xy(p)
  return { text, kind, x: Math.round(x), y: Math.round(y) }
}))
const main = ['trunk', 'secondary', 'residential', 'unclassified']
const map = {
  w: W, h: H, places,
  // Turns a real position into map metres; see turned() above.
  origin: { lat: AH8.lat, lon: AH8.lon, turn: TURN, x: minX, y: minY },
  land: 'M' + edge.map(([x, y]) => `${(x - minX).toFixed(1)} ${(y - minY).toFixed(1)}`).join('L') + 'Z',
  green: shapes((t) => ['pitch', 'garden'].includes(t.leisure) || t.landuse === 'grass'),
  water: shapes((t) => t.natural === 'water' || t.landuse === 'reservoir'),
  roads: shapes((t) => main.includes(t.highway), false),
  lanes: shapes((t) => t.highway === 'service', false),
  paths: shapes((t) => ['footway', 'path', 'steps'].includes(t.highway), false),
  buildings: shapes((t) => t.building && !isAh8(t)),
  ah8: shapes(isAh8),
}
const out = `// Made by scripts/build-map.ts. Map data (c) OpenStreetMap contributors, ODbL.\nconst CAMPUS = ${JSON.stringify(map)}\n`
writeFileSync(new URL('../web/campus-map.js', import.meta.url), out)
console.log(`${W} x ${H} m, ${(out.length / 1024).toFixed(0)} KB, places: ${[...done].join(', ')}`)
