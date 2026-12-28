import { distanceM, type Point } from './geo.ts'

export const AH8 = { lat: 15.391567911706645, lon: 73.877002552222, radiusM: 90 }

// The edge of campus, within 8 m, from OpenStreetMap way 124552890. Map data (c) OpenStreetMap contributors, ODbL.
export const CAMPUS_BOUNDARY: Point[] = [
  { lat: 15.39416, lon: 73.88217 },
  { lat: 15.39340, lon: 73.88302 },
  { lat: 15.39319, lon: 73.88349 },
  { lat: 15.39318, lon: 73.88441 },
  { lat: 15.39266, lon: 73.88468 },
  { lat: 15.39227, lon: 73.88461 },
  { lat: 15.38886, lon: 73.87963 },
  { lat: 15.38662, lon: 73.87967 },
  { lat: 15.38713, lon: 73.87897 },
  { lat: 15.38738, lon: 73.87795 },
  { lat: 15.38726, lon: 73.87602 },
  { lat: 15.38751, lon: 73.87583 },
  { lat: 15.38749, lon: 73.87564 },
  { lat: 15.38726, lon: 73.87554 },
  { lat: 15.38716, lon: 73.87517 },
  { lat: 15.38771, lon: 73.87561 },
  { lat: 15.38855, lon: 73.87590 },
  { lat: 15.38886, lon: 73.87553 },
  { lat: 15.38835, lon: 73.87538 },
  { lat: 15.38732, lon: 73.87468 },
  { lat: 15.38726, lon: 73.87352 },
  { lat: 15.38693, lon: 73.87350 },
  { lat: 15.38676, lon: 73.87193 },
  { lat: 15.38686, lon: 73.87127 },
  { lat: 15.38706, lon: 73.87121 },
  { lat: 15.38728, lon: 73.87180 },
  { lat: 15.38797, lon: 73.87286 },
  { lat: 15.38887, lon: 73.87459 },
  { lat: 15.38929, lon: 73.87427 },
  { lat: 15.38999, lon: 73.87334 },
  { lat: 15.39098, lon: 73.87300 },
  { lat: 15.39111, lon: 73.87305 },
  { lat: 15.39136, lon: 73.87365 },
  { lat: 15.39359, lon: 73.87556 },
  { lat: 15.39445, lon: 73.87647 },
  { lat: 15.39487, lon: 73.87787 },
  { lat: 15.39390, lon: 73.87807 },
  { lat: 15.39442, lon: 73.87966 },
  { lat: 15.39540, lon: 73.87940 },
  { lat: 15.39555, lon: 73.87993 },
  { lat: 15.39550, lon: 73.88078 },
  { lat: 15.39455, lon: 73.88163 },
  { lat: 15.39367, lon: 73.88093 },
  { lat: 15.39293, lon: 73.88188 },
]

export interface Hotspot extends Circle { name: string; besideAh8?: boolean }
/** Public places. JV Shetty (shops), Gaja and A Mess are so close to AH8 that only a sharp GPS fix counts. */
export const HOTSPOTS: Record<string, Hotspot> = {
  bdome: { name: 'B Dome', lat: 15.39268, lon: 73.88028, radiusM: 60 },
  library: { name: 'Library', lat: 15.39156, lon: 73.88039, radiusM: 50 },
  dspine: { name: 'D Spine', lat: 15.39228, lon: 73.88205, radiusM: 50 },
  nab: { name: 'NAB', lat: 15.39146, lon: 73.88244, radiusM: 55 },
  amess: { name: 'A Mess', lat: 15.39148, lon: 73.87776, radiusM: 35, besideAh8: true },
  cmess: { name: 'C Mess', lat: 15.39038, lon: 73.87891, radiusM: 45 },
  dmess: { name: 'D Mess', lat: 15.39283, lon: 73.88428, radiusM: 50 },
  // Between AH3 and A Mess. The nearest centre wins where the circles overlap.
  gaja: { name: 'Gaja', lat: 15.39124, lon: 73.87756, radiusM: 18, besideAh8: true },
  shops: { name: 'JV Shetty', lat: 15.392, lon: 73.87644, radiusM: 35, besideAh8: true },
  sac: { name: 'SAC', lat: 15.39215, lon: 73.87558, radiusM: 50 },
  basketball: { name: 'Basketball', lat: 15.39256, lon: 73.87535, radiusM: 35 },
  cricket: { name: 'Cricket', lat: 15.39295, lon: 73.87633, radiusM: 60 },
  football: { name: 'Football', lat: 15.39343, lon: 73.87729, radiusM: 55 },
}
/** Every other hostel counts as one place, 'hostel', so nobody learns whose room he is visiting. */
const hostel = (lat: number, lon: number, besideAh8 = false): Hotspot => ({ name: 'Another hostel', lat, lon, radiusM: besideAh8 ? 30 : 40, besideAh8 })
export const HOSTELS: Hotspot[] = [
  hostel(15.39103, 73.87738, true), hostel(15.39071, 73.87705, true), hostel(15.39219, 73.87759, true), // AH3, AH4, AH7
  hostel(15.3922, 73.87859), hostel(15.39188, 73.87826), hostel(15.39038, 73.87671), hostel(15.39005, 73.87637), hostel(15.3898, 73.87609), // AH1, 2, 5, 6, 9
  hostel(15.39052, 73.8806), hostel(15.39114, 73.87973), hostel(15.39072, 73.87946), hostel(15.38989, 73.87843), hostel(15.38942, 73.87792), hostel(15.38962, 73.87921), // CH1 to 5, 7
  hostel(15.39278, 73.88307), hostel(15.39292, 73.88363), hostel(15.39258, 73.88372), hostel(15.39243, 73.88317), hostel(15.39179, 73.88331), hostel(15.39205, 73.88389), // DH1 to 6
]
export const HOTSPOT_ACCURACY_M = 50
export const BESIDE_AH8_ACCURACY_M = 25

export const RANGE_M = 5000
export const MAX_ACCURACY_M = 150
// Reports near his home or AH8 must be sharper, so one is never taken for the other.
export const NEAR_ACCURACY_M = 75
export const NEAR_M = 400

export interface Circle extends Point { radiusM: number }
export interface Places { ah8: Circle; home: Circle; campus: Point[] }
export interface Config {
  places: Places
  user: string
  password: string
  passcode: string
  /** His own code. It opens his setup until his phone first reports, and after that his own page. Null when there is no link. */
  setupCode: string | null
}

/** Throws if anything is missing. Without a valid home, home reports would look like "on campus". */
export function loadConfig(env: (key: string) => string | undefined): Config {
  const text = (key: string, min: number) => {
    const v = env(key)?.trim() ?? ''
    if (v.length < min) throw new Error(`${key} missing or too short`)
    return v
  }
  const num = (key: string) => {
    const v = Number(text(key, 1))
    if (!Number.isFinite(v)) throw new Error(`${key} is not a number`)
    return v
  }
  const home = { lat: num('HOME_LAT'), lon: num('HOME_LON'), radiusM: num('HOME_RADIUS_M') }
  const gap = distanceM(home, AH8)
  if (home.radiusM < 30 || gap > RANGE_M || gap <= home.radiusM + AH8.radiusM) {
    throw new Error('HOME settings are out of range or overlap AH8')
  }
  return {
    places: { ah8: AH8, home, campus: CAMPUS_BOUNDARY },
    user: text('OWNTRACKS_USER', 1),
    password: text('OWNTRACKS_PASSWORD', 24),
    passcode: text('STATUS_PASSCODE', 12),
    setupCode: env('SETUP_CODE')?.trim() ? text('SETUP_CODE', 12) : null,
  }
}
