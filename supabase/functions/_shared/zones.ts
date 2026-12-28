import { BESIDE_AH8_ACCURACY_M, HOSTELS, HOTSPOT_ACCURACY_M, HOTSPOTS, MAX_ACCURACY_M, NEAR_ACCURACY_M, NEAR_M, RANGE_M, type Places } from './config.ts'
import { distanceM, distanceOutsideM, type Point } from './geo.ts'

const SPOTS = [...Object.entries(HOTSPOTS), ...HOSTELS.map((h) => ['hostel', h] as const)]

export type Label = 'at_ah8' | 'on_campus' | 'at_home' | 'off_campus' | 'out_of_range'
export interface Placement {
  label: Label
  distanceKm: number | null
  /** A place id, null for none, undefined when the position is too rough to say. */
  hotspot: string | null | undefined
  /** Far enough from AH8 that this cannot be GPS wobble at its edge. */
  clearOfAh8: boolean
  /** His position, only where the group may see it: on campus, away from his home and from other hostels. */
  dot: Point | null
}

/** Turns a position into a label, or null when it is too vague to trust. Coordinates stop here, except the dot. */
export function classify(p: Point, accuracyM: number, places: Places): Placement | null {
  if (!(accuracyM >= 0 && accuracyM <= MAX_ACCURACY_M)) return null
  const toHome = distanceM(p, places.home)
  const toAh8 = distanceM(p, places.ah8)
  if (Math.min(toHome, toAh8) < NEAR_M && accuracyM > NEAR_ACCURACY_M) return null
  const couldBeHome = toHome - accuracyM <= places.home.radiusM
  const couldBeAh8 = toAh8 - accuracyM <= places.ah8.radiusM
  // Checked before the AH8 rules: a sharp fix at the shops next door is not AH8.
  const spot = (beside: boolean) => {
    if (accuracyM > (beside ? BESIDE_AH8_ACCURACY_M : HOTSPOT_ACCURACY_M)) return undefined
    const near = SPOTS.filter(([, h]) => !!h.besideAh8 === beside)
      .map(([id, h]) => ({ id, away: distanceM(p, h), radiusM: h.radiusM })).filter((h) => h.away <= h.radiusM)
      .sort((a, b) => a.away - b.away)[0]
    return near?.id ?? null
  }
  const beside = spot(true)
  if (couldBeHome && couldBeAh8 && !beside) return null

  const maybeHostel = HOSTELS.some((h) => distanceM(p, h) - accuracyM <= h.radiusM)
  const dot = (label: Label) => {
    const open = label === 'at_ah8' || (label === 'on_campus' && !maybeHostel)
    return open && !couldBeHome && accuracyM <= HOTSPOT_ACCURACY_M ? { lat: +p.lat.toFixed(5), lon: +p.lon.toFixed(5) } : null
  }
  const placed = (label: Label, distanceKm: number | null = null, hotspot?: Placement['hotspot']): Placement =>
    ({ label, distanceKm, hotspot, dot: dot(label), clearOfAh8: toAh8 > places.ah8.radiusM + 500 })

  if (toHome <= places.home.radiusM) return placed('at_home', null, null)
  if (beside) return placed('on_campus', null, beside)
  if (toAh8 <= places.ah8.radiusM) return placed('at_ah8', null, null)
  const hotspot = spot(false)
  if (hotspot) return placed('on_campus', null, hotspot)
  const outside = distanceOutsideM(p, places.campus)
  if (outside === 0) return placed('on_campus', null, hotspot)
  if (outside <= RANGE_M) return placed('off_campus', Math.max(0.5, Math.round(outside / 500) / 2), null)
  return placed('out_of_range', null, null)
}
