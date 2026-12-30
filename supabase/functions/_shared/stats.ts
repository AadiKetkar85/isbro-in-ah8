import type { Visit } from './store.ts'

const DAY = 86400, IST = 5.5 * 3600, GAP = 15 * 60
export interface Stats { nights: number; month: number; streak: number; best: number; visits: number; longest_s: number; total_s: number }

/** A night counts when he was in AH8 from 2 to 5 AM in India. Gaps under 15 minutes don't matter. */
export function statsOf(visits: Visit[], now: number): Stats {
  const stays: [number, number][] = []
  for (const v of [...visits].sort((a, b) => Date.parse(a.entered_at) - Date.parse(b.entered_at))) {
    const from = Date.parse(v.entered_at) / 1000, to = v.left_at ? Date.parse(v.left_at) / 1000 : Math.max(from, now), last = stays.at(-1)
    if (last && from - last[1] < GAP) last[1] = Math.max(last[1], to); else stays.push([from, to])
  }
  const nights = new Set<number>()                       // days since 1970, by India's calendar
  for (const [from, to] of stays) {
    for (let d = Math.floor((from + IST) / DAY); d * DAY - IST <= to; d++) if (from <= d * DAY - IST + 2 * 3600 && to >= d * DAY - IST + 5 * 3600) nights.add(d)
  }
  const run = (d: number) => { let n = 0; while (nights.has(d - n)) n++; return n }
  const lastNight = Math.floor((now + IST - 5 * 3600) / DAY)   // the latest night that is over
  const monthOf = (d: number) => new Date(d * DAY * 1000).toISOString().slice(0, 7), today = monthOf(Math.floor((now + IST) / DAY))
  const long = stays.map(([from, to]) => Math.round(to - from))
  return {
    nights: nights.size, month: [...nights].filter((d) => monthOf(d) === today).length, streak: run(lastNight), best: Math.max(0, ...[...nights].map(run)),
    visits: stays.length, longest_s: Math.max(0, ...long), total_s: long.reduce((sum, s) => sum + s, 0),
  }
}
