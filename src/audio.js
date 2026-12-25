import { render, loop } from './synth.js'
import { voiceFor } from './voices.js'

let ctx, master, dry, wet, out, analyser, fade
const loops = {}
function wire() {
  const old = master; if (old) old.disconnect()
  master = ctx.createGain(); master.gain.value = audio.volume ** 2 * 1.15; fade = ctx.createGain()
  const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 3; comp.attack.value = .004; comp.release.value = .18
  const shelf = ctx.createBiquadFilter(); shelf.type = 'highshelf'; shelf.frequency.value = 7500; shelf.gain.value = -3
  const warm = ctx.createBiquadFilter(); warm.type = 'lowshelf'; warm.frequency.value = 190; warm.gain.value = 3
  dry = ctx.createGain(); wet = ctx.createGain(); wet.gain.value = .16; out = ctx.createGain()
  const rev = ctx.createConvolver(), n = ctx.sampleRate * .7 | 0, ir = ctx.createBuffer(2, n, ctx.sampleRate)
  for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let lp = 0; for (let i = 0; i < n; i++) { const u = i / n; lp += (.5 - .42 * u) * ((Math.random() * 2 - 1) - lp); d[i] = lp * Math.exp(-7 * u) * Math.min(1, i / 300) } }
  rev.buffer = ir; dry.connect(out); dry.connect(rev); rev.connect(wet); wet.connect(out)
  out.connect(warm); warm.connect(shelf); shelf.connect(comp); comp.connect(fade); fade.connect(master); master.connect(ctx.destination)
  analyser = audio.analyser = ctx.createAnalyser(); analyser.fftSize = 1024; comp.connect(analyser)
  audio.epoch++
}
export const audio = {
  volume: .85, get ready() { return !!ctx && ctx.state === 'running' }, get ctx() { return ctx }, analyser: null, last: 0, epoch: 0,
  // a filter fed a non-number stays broken for good, so rebuild the chain if that ever happens
  heal(x) { if (Number.isFinite(x)) return false; const k = bed?.kind; wire(); bed = null; if (k) setBed(k); return true },
  unlock() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); try { navigator.audioSession.type = 'playback' } catch { /* only Safari has it: play even when the ring switch is off */ }
      wire()
    }
    if (ctx.state !== 'running') ctx.resume()
    return ctx
  },
  setVolume(v) { this.volume = v; if (master) master.gain.setTargetAtTime(v * v * 1.15, ctx.currentTime, .03) },
  fadeOut(s) { if (ctx) { fade.gain.cancelScheduledValues(ctx.currentTime); fade.gain.setValueAtTime(fade.gain.value, ctx.currentTime); fade.gain.linearRampToValueAtTime(0, ctx.currentTime + s) } },
  fadeIn() { if (ctx) { fade.gain.cancelScheduledValues(ctx.currentTime); fade.gain.setTargetAtTime(1, ctx.currentTime, .4) } },
}
function loopBuf(kind, secs) {
  if (loops[kind]) return loops[kind]
  const bed = secs > 4, b = ctx.createBuffer(bed ? 2 : 1, ctx.sampleRate * (secs || 3) | 0, ctx.sampleRate)
  for (let c = 0; c < b.numberOfChannels; c++) b.copyToChannel(loop(ctx.sampleRate, kind, 5 + c * 71, secs || 3), c)
  return loops[kind] = b
}

// one toy's instrument: short sounds are drawn from small pools so no two touches are identical
export class Voice {
  constructor(it) { this.v = voiceFor(it); this.pool = {}; this.cont = {}; this.stereo = it.stereo ? 1 : .55 }
  has(n) { return !!this.v[n] }
  buf(name, spec) {
    const p = this.pool[name] ||= [], N = name[0] === '#' ? 2 : 5
    if (p.length < N) { const d = render(ctx.sampleRate, this.v.seed + p.length * 977 + name.length * 13, spec), b = ctx.createBuffer(1, d.length, ctx.sampleRate); b.copyToChannel(d, 0); p.push(b); this.lastI = p.length - 1; return b }
    let i = Math.random() * N | 0; if (i === this.lastI) i = (i + 1) % N; this.lastI = i; return p[i]
  }
  warm(names) { if (ctx) for (const n of names) if (this.v[n] && typeof this.v[n] === 'object' && this.v[n].l) this.buf(n, this.v[n]) }
  hit(name, { g = 1, pan = 0, rate = 1, semi = null } = {}) {
    if (!Number.isFinite(g)) g = .6; if (!Number.isFinite(pan)) pan = 0
    if (!ctx || ctx.state !== 'running') return
    let spec = this.v[name]; if (!spec) return; let key = name
    if (typeof spec === 'function') { key = '#' + semi; spec = spec(semi || 0) }
    this.felt?.(name); const s = ctx.createBufferSource(); s.buffer = this.buf(key, spec); s.playbackRate.value = rate * (semi === null ? 1 + (Math.random() - .5) * .07 : 1)
    const a = ctx.createGain(); a.gain.value = g; const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan * this.stereo * 1.4))
    s.connect(a); a.connect(p); p.connect(dry); s.start(); audio.last = performance.now(); return s
  }
  // continuous sound whose level follows a 0..1 speed
  flow(name, level, pan = 0) {
    if (!ctx || ctx.state !== 'running') return
    const spec = this.v[name]; if (!Array.isArray(spec)) return; if (!Number.isFinite(level)) level = 0; if (!Number.isFinite(pan)) pan = 0
    if (this.epoch !== audio.epoch) { this.epoch = audio.epoch; this.cont = {}; this.bowl = null }
    let c = this.cont[name]
    if (!c) {
      if (level < .01) return
      const [kind, f, q, g] = spec, s = ctx.createBufferSource(); s.buffer = loopBuf(kind); s.loop = true
      const bp = ctx.createBiquadFilter(); bp.type = kind === 'hum' ? 'lowpass' : 'bandpass'; bp.frequency.value = f; bp.Q.value = q
      const a = ctx.createGain(); a.gain.value = 0; const p = ctx.createStereoPanner(); s.connect(bp); bp.connect(a); a.connect(p); p.connect(dry); s.start(0, Math.random() * 2)
      c = this.cont[name] = { s, bp, a, p, f, g }
    }
    const t = ctx.currentTime, l = Math.min(1, level); if (l > .02) audio.last = performance.now()
    c.a.gain.setTargetAtTime(Math.pow(l, 1.2) * c.g * 2.2, t, l > .01 ? .025 : .07); c.bp.frequency.setTargetAtTime(c.f * (.72 + .5 * l), t, .05); c.s.playbackRate.setTargetAtTime(.8 + .4 * l, t, .06); c.p.pan.setTargetAtTime(Math.max(-1, Math.min(1, pan * this.stereo * 1.4)), t, .03)
  }
  // singing bowl: rises slowly while the rim is rubbed
  sing(level) {
    if (!ctx || !this.v.sing) return
    if (!this.bowl) { if (level < .02) return; const a = ctx.createGain(); a.gain.value = 0; a.connect(dry); this.bowl = { a, o: [1, 1.0045, 2.76, 5.25].map((r, i) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = this.v.sing * r; g.gain.value = [.3, .26, .09, .02][i]; o.connect(g); g.connect(a); o.start(); return o }) } }
    this.bowl.a.gain.setTargetAtTime(level * .5, ctx.currentTime, level > .02 ? .7 : 1.6); if (level > .02) audio.last = performance.now()
  }
  dispose() { for (const c of Object.values(this.cont)) { c.a.gain.setTargetAtTime(0, ctx.currentTime, .05); c.s.stop(ctx.currentTime + .4) } if (this.bowl) { this.bowl.a.gain.setTargetAtTime(0, ctx.currentTime, .3); this.bowl.o.forEach(o => o.stop(ctx.currentTime + 2)) } this.cont = {}; this.bowl = null }
}

// ---- background beds ---------------------------------------------------------
let bed
export function setBed(kind, vol = .5) {
  audio.unlock()
  if (bed) { const b = bed; b.g.gain.setTargetAtTime(0, ctx.currentTime, .5); b.s.stop(ctx.currentTime + 3); bed = null }
  if (!kind) return
  const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = loopBuf(kind, kind === 'sea' ? 16 : 10); s.loop = true; g.gain.value = 0; s.connect(g); g.connect(out); s.start(); g.gain.setTargetAtTime(vol, ctx.currentTime, .9); bed = { s, g, kind }
}
export function bedVolume(v) { if (bed) bed.g.gain.setTargetAtTime(v, ctx.currentTime, .05) }
