// Decides when to say "Bro is near you". It runs on the friend's own phone, and their position goes nowhere.
// android/src/in/ah8/isbro/Near.java is the same rule for when the app is closed. tests/near.test.ts checks that they agree.
const NEAR = {
  alertM: 100,        // this close counts as near
  apartM: 250,        // they must have been this far apart before it can count again
  gapS: 30 * 60,      // and never more often than this
  freshS: 45 * 60,    // his phone goes quiet while he sits still, so an older spot is still good for a while
  accuracyM: 100,     // a rougher fix of the friend's own position is ignored
  wakeHour: 7,        // nothing from midnight until then
}
function metresApart(a, b) {
  const x = (b.lon - a.lon) * 111195 * Math.cos(a.lat * Math.PI / 180), y = (b.lat - a.lat) * 111195
  return Math.sqrt(x * x + y * y)
}
/** True when it is time for an alert. `memory` is { near, last } and is updated. No dot means he is somewhere private. */
function nearStep(memory, dot, seenAt, me, now, hour) {
  if (!dot || !me || now - seenAt > NEAR.freshS || !(me.acc <= NEAR.accuracyM)) return false
  const d = metresApart(dot, me)
  if (d > NEAR.apartM) memory.near = false
  if (d > NEAR.alertM || memory.near) return false
  memory.near = true
  if (hour < NEAR.wakeHour || now - memory.last < NEAR.gapS) return false
  memory.last = now
  return true
}
