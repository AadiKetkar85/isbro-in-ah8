export interface Point { lat: number; lon: number }

const M_PER_DEG = 111_195
const rad = (deg: number) => (deg * Math.PI) / 180

/** Flat-earth metres from origin. Error is negligible at campus scale. */
function project(p: Point, origin: Point) {
  return {
    x: (p.lon - origin.lon) * M_PER_DEG * Math.cos(rad(origin.lat)),
    y: (p.lat - origin.lat) * M_PER_DEG,
  }
}

export function distanceM(a: Point, b: Point): number {
  const { x, y } = project(a, b)
  return Math.hypot(x, y)
}

/** 0 when inside the polygon, otherwise metres to its nearest edge. */
export function distanceOutsideM(p: Point, polygon: Point[]): number {
  const pts = polygon.map((c) => project(c, p))
  let inside = false
  let best = Infinity
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i]
    const b = pts[(i + 1) % pts.length]
    if (a.y > 0 !== b.y > 0 && a.x + ((0 - a.y) * (b.x - a.x)) / (b.y - a.y) > 0) inside = !inside
    const dx = b.x - a.x
    const dy = b.y - a.y
    const len2 = dx * dx + dy * dy
    const t = len2 === 0 ? 0 : Math.max(0, Math.min(1, -(a.x * dx + a.y * dy) / len2))
    best = Math.min(best, Math.hypot(a.x + t * dx, a.y + t * dy))
  }
  return inside ? 0 : best
}
