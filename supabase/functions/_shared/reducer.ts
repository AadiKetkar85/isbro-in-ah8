import { HOTSPOTS } from './config.ts'
import type { Point } from './geo.ts'
import type { Label, Placement } from './zones.ts'

/** 'ah8', 'home' or a hotspot id. */
export type Zone = string
/** Everything stored about him. Labels, times and the latest public dot, never a private position. Times are epoch seconds. */
export interface State {
  label: Label | null
  hotspot: string | null
  dot: Point | null
  distanceKm: number | null
  since: number | null
  seenAt: number | null
  evidenceAt: number | null
  outsideSince: number | null
  crossedZone: Zone | null
  crossedEvent: 'enter' | 'leave' | null
  crossedAt: number | null
  ghost: boolean
  ghostUntil: number | null
  showHome: boolean
  showCard: boolean
  version: number
}

export type Observation =
  | { kind: 'location'; at: number; ping: boolean; place: Placement | null }
  | { kind: 'crossing'; at: number; zone: Zone; event: 'enter' | 'leave'; place: Placement | null }

export interface Change { state: State; visitEntered: number | null; visitLeft: number | null }

export const EMPTY: State = {
  label: null, hotspot: null, dot: null, distanceKm: null, since: null, seenAt: null, evidenceAt: null, outsideSince: null,
  crossedZone: null, crossedEvent: null, crossedAt: null, ghost: false, ghostUntil: null, showHome: false, showCard: false, version: 0,
}

const labelOf = (zone: Zone): Label => (zone === 'ah8' ? 'at_ah8' : zone === 'home' ? 'at_home' : 'on_campus')
const spotOf = (zone: Zone) => (zone in HOTSPOTS ? zone : null)
const isIn = (zone: Zone, at: { label: Label | null; hotspot?: string | null }) => at.label === labelOf(zone) && (at.hotspot ?? null) === spotOf(zone)
/** The phone sends a position alongside each crossing, and it can still be on the wrong side of the line. */
const CROSSING_HOLD_S = 120

/** Returns the new state, or null when the report should change nothing. */
export function next(prev: State, obs: Observation): Change | null {
  if (prev.ghost) return null
  if (prev.evidenceAt !== null && obs.at < prev.evidenceAt) return null

  const seen: State = { ...prev, seenAt: Math.max(prev.seenAt ?? 0, obs.at) }
  const keep = (state: State): Change => ({ state, visitEntered: null, visitLeft: null })
  const become = (base: State, label: Label, distanceKm: number | null, hotspot: string | null, dot: Point | null): Change => {
    const state = { ...base, label, distanceKm, hotspot, dot, evidenceAt: obs.at, outsideSince: null }
    if (label === prev.label) return keep(hotspot === prev.hotspot ? state : { ...state, since: obs.at })
    // The first outside report is when he actually left; the second only confirmed it.
    const at = prev.label === 'at_ah8' ? prev.outsideSince ?? obs.at : obs.at
    return {
      state: { ...state, since: at },
      visitEntered: label === 'at_ah8' ? at : null,
      visitLeft: prev.label === 'at_ah8' ? at : null,
    }
  }

  if (obs.kind === 'crossing') {
    // Next door to AH8, a region alarm alone is not proof. The position has to agree.
    if (HOTSPOTS[obs.zone]?.besideAh8 && obs.event === 'enter' && obs.place?.hotspot !== obs.zone) return keep(seen)
    const crossed: State = {
      ...seen, evidenceAt: obs.at, crossedZone: obs.zone, crossedEvent: obs.event, crossedAt: obs.at,
    }
    if (obs.event === 'enter') return become(crossed, labelOf(obs.zone), null, spotOf(obs.zone), null)
    if (prev.label !== null && !isIn(obs.zone, prev)) return keep(crossed)
    // Every zone is on campus, so that is the answer unless the position clearly says otherwise.
    const place = obs.place && !isIn(obs.zone, obs.place) ? obs.place : null
    return become(crossed, place?.label ?? 'on_campus', place?.distanceKm ?? null, place?.hotspot ?? null, place?.dot ?? null)
  }

  const { place } = obs
  // Pings repeat the last known position with a fresh time, so they only prove the phone is alive.
  if (obs.ping || place === null) return keep(seen)

  if (prev.crossedZone && prev.crossedAt !== null && obs.at - prev.crossedAt <= CROSSING_HOLD_S) {
    const inZone = isIn(prev.crossedZone, place)
    if (inZone !== (prev.crossedEvent === 'enter')) return keep(seen)
  }

  if (prev.label === 'at_ah8' && place.label !== 'at_ah8' && !place.clearOfAh8) {
    if (prev.outsideSince === null) return keep({ ...seen, evidenceAt: obs.at, outsideSince: obs.at })
    if (obs.at <= prev.outsideSince) return null
  }
  // Too rough to name a place: keep the one already known.
  const known = prev.label === 'on_campus' && place.label === 'on_campus' ? prev.hotspot : null
  return become(seen, place.label, place.distanceKm, place.hotspot === undefined ? known : place.hotspot, place.dot)
}
