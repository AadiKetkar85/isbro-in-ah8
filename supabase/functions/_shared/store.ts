import type { Change, State } from './reducer.ts'

export interface Visit { entered_at: string; left_at: string | null }
/** ghost: hide until a time, or for good. show: come back. expire: come back if the time is over. */
export type HisChange =
  | { what: 'ghost'; until: number | null } | { what: 'show' } | { what: 'expire' } | { what: 'home' | 'card'; yes: boolean } | { what: 'delete' }
export interface Store {
  read(): Promise<State>
  /** False when someone else saved first. Throws when the write failed. */
  apply(change: Change): Promise<boolean>
  /** The latest visits, newest first. */
  visits(limit?: number): Promise<Visit[]>
  change(change: HisChange, now: number): Promise<void>
}

type Row = Record<string, unknown>
const seconds = (v: unknown) => (v == null ? null : Math.round(new Date(v as string).getTime() / 1000))

export function rowToState(r: Row): State {
  return {
    label: r.label as State['label'],
    hotspot: r.hotspot as string | null,
    dot: r.dot_lat == null ? null : { lat: r.dot_lat as number, lon: r.dot_lon as number },
    distanceKm: r.distance_km as number | null,
    since: seconds(r.since),
    seenAt: seconds(r.seen_at),
    evidenceAt: seconds(r.evidence_at),
    outsideSince: seconds(r.outside_since),
    crossedZone: r.crossed_zone as State['crossedZone'],
    crossedEvent: r.crossed_event as State['crossedEvent'],
    crossedAt: seconds(r.crossed_at),
    ghost: r.ghost as boolean,
    ghostUntil: seconds(r.ghost_until),
    showHome: r.show_home as boolean,
    showCard: r.show_card === true,
    version: r.version as number,
  }
}
