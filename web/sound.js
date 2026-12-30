// Short 8-bit sounds, made here from square waves. Off until someone turns them on.
let speaker = null
const isSoundOn = () => localStorage.getItem('sound') === 'on'
/** Plays notes one after another: [pitch, seconds, pitch it slides to]. */
function beep(notes, loud = .045) {
  if (!isSoundOn() || document.hidden) return
  try {
    speaker ??= new AudioContext()
    if (speaker.state === 'suspended') speaker.resume()
    let at = speaker.currentTime + .01
    for (const [pitch, length, slide] of notes) {
      if (pitch) {
        const o = speaker.createOscillator(), v = speaker.createGain()
        o.type = 'square'; o.frequency.setValueAtTime(pitch, at); if (slide) o.frequency.linearRampToValueAtTime(slide, at + length)
        v.gain.setValueAtTime(loud, at); v.gain.linearRampToValueAtTime(.0001, at + length)
        o.connect(v).connect(speaker.destination); o.start(at); o.stop(at + length)
      }
      at += length
    }
  } catch { /* no sound on this device */ }
}
function tune(name, n = 0) {
  if (name === 'tap') beep([[660, .05]])
  if (name === 'meow') beep([[620 + n * 35, .09, 880 + n * 35], [880 + n * 35, .2, 480 + n * 25]])
  if (name === 'hiss') beep([[900, .06, 300], [1100, .06, 350], [1300, .4, 180], [0, .1], [1400, .08, 400], [1200, .3, 160]], .05)
  if (name === 'burp') beep([[150, .08, 90], [95, .3, 60], [70, .15, 110]], .07)
  if (name === 'rumble') beep([[60, .12, 90], [0, .08], [85, .14, 55], [0, .1], [65, .2, 110]], .05)
  if (name === 'purr') beep([[520, .12, 760], ...Array.from({ length: 16 }, (_, i) => [i % 2 ? 62 : 78, .09])], .06)
  if (name === 'thud') beep([[300, .1, 420], [0, .14], [110, .16, 45], [330, .3, 210]], .07)
  if (name === 'on') beep([[523, .07], [784, .12]])
  if (name === 'ah8') beep([[392, .1], [523, .1], [659, .1], [784, .2], [659, .1], [784, .35]], .06)      // he made it
}
// Phones allow sound only after a touch, so the first one wakes the speaker for the tune later on.
addEventListener('pointerdown', () => { if (isSoundOn()) try { speaker ??= new AudioContext(); speaker.resume() } catch { /* silent */ } })
addEventListener('click', (e) => { if (e.target.closest?.('button, a') && !e.target.closest('.cat, #sound')) tune('tap') }, true)
{
  const key = document.getElementById('sound')
  key.setAttribute('aria-pressed', isSoundOn())
  key.onclick = () => {
    const on = !isSoundOn()
    localStorage.setItem('sound', on ? 'on' : 'off'); key.setAttribute('aria-pressed', on)
    tune('on'); toast(on ? 'Sound is on' : 'Sound is off')
  }
}
