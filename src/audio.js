// Plays recorded MP3 takes. Nothing here generates sound: it picks a take, shifts its speed a little and places it left to right.
import { voiceFor, files, near, loopSecs } from './voices.js'

const VER = import.meta.env.VITE_VER || '1'
let ctx, master, dry, wet, out, analyser, fade, bed
const dec = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 44100), store = new Map(), order = []
function fetchTake(name) { // decoded once, shared by every item
  let e = store.get(name); if (e) return e
  e = { buf: null }; e.p = fetch(`/s/${name}.mp3?v=${VER}`).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer() }).then(a => new Promise((y, n) => { const q = dec.decodeAudioData(a, y, n); q?.catch?.(n) })).then(b => e.buf = name[1] === '_' && name[0] !== 'n' ? seamless(b, loopSecs(name)) : tight(b)).catch(() => { store.delete(name); return null })
  store.set(name, e); order.push(name); if (order.length > 420) { const o = order.shift(); if (o[1] !== '_') store.delete(o) } return e
}
function tight(b) { // MP3 adds a few milliseconds of silence; start exactly on the attack
  const d = b.getChannelData(0); let i = 0; while (i < d.length && Math.abs(d[i]) < .004) i++; i = Math.max(0, i - 40); if (i < 60) return b
  const o = new AudioBuffer({ length: d.length - i, sampleRate: b.sampleRate, numberOfChannels: 1 }); o.copyToChannel(d.subarray(i), 0); return o
}
function seamless(b, secs) { b.a = .5; b.z = .5 + secs; return b }

function wire() {
  const old = master; if (old) old.disconnect()
  master = ctx.createGain(); master.gain.value = audio.volume ** 2 * 1.7; fade = ctx.createGain()
  const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -9; lim.ratio.value = 6; lim.attack.value = .003; lim.release.value = .16
  dry = ctx.createGain(); wet = ctx.createGain(); wet.gain.value = .07; out = ctx.createGain()
  const rev = ctx.createConvolver(), n = ctx.sampleRate * .35 | 0, ir = ctx.createBuffer(2, n, ctx.sampleRate) // a small quiet room around the recording
  for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let lp = 0; for (let i = 0; i < n; i++) { const u = i / n; lp += (.45 - .38 * u) * ((Math.random() * 2 - 1) - lp); d[i] = lp * Math.exp(-7 * u) * Math.min(1, i / 300) } }
  rev.buffer = ir; dry.connect(out); dry.connect(rev); rev.connect(wet); wet.connect(out); out.connect(lim); lim.connect(fade); fade.connect(master); master.connect(ctx.destination)
  analyser = audio.analyser = ctx.createAnalyser(); analyser.fftSize = 1024; lim.connect(analyser); audio.epoch++
}
export const audio = {
  volume: .85, get ready() { return !!ctx && ctx.state === 'running' }, get ctx() { return ctx }, analyser: null, last: 0, epoch: 0,
  heal(x) { if (Number.isFinite(x)) return false; const k = bed?.kind, v = bed?.v; wire(); bed = null; if (k) setBed(k, v); return true }, // rebuild the chain should it ever break
  unlock() { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); try { navigator.audioSession.type = 'playback' } catch { /* only Safari has it: play even when the ring switch is off */ } wire() } if (ctx.state !== 'running') ctx.resume(); return ctx },
  setVolume(v) { this.volume = v; if (master) master.gain.setTargetAtTime(v * v * 1.7, ctx.currentTime, .03) },
  fadeOut(s) { if (ctx) { fade.gain.cancelScheduledValues(ctx.currentTime); fade.gain.setValueAtTime(fade.gain.value, ctx.currentTime); fade.gain.linearRampToValueAtTime(0, ctx.currentTime + s) } },
  fadeIn() { if (ctx) { fade.gain.cancelScheduledValues(ctx.currentTime); fade.gain.setTargetAtTime(1, ctx.currentTime, .4) } },
  missing: () => [...store].filter(([, e]) => !e.buf).map(([k]) => k),
}
const safe = (x, d) => Number.isFinite(x) ? x : d

export class Voice {
  constructor(it) { this.v = voiceFor(it); this.stereo = it.stereo ? 1 : .55; this.cont = {}; this.lastT = {}; this.ready = Promise.all(files(this.v, it).map(f => fetchTake(f).p)) }
  has(n) { return !!this.v[n] }
  play(name, rate, g, lp, pan) {
    const e = fetchTake(name), go = () => {
      if (!e.buf || this.dead) return; const s = ctx.createBufferSource(); s.buffer = e.buf; s.playbackRate.value = rate; let n = s
      if (lp) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = lp; f.Q.value = .5; n.connect(f); n = f }
      const a = ctx.createGain(); a.gain.value = g; const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan * this.stereo * 1.4)); n.connect(a); a.connect(p); p.connect(dry); s.start(); audio.last = performance.now()
    }
    if (e.buf) go(); else { const t = performance.now(); e.p.then(() => { if (performance.now() - t < 900) go() }) } // first touch on a slow network
  }
  hit(name, { g = 1, pan = 0, rate = 1, semi = null } = {}) {
    const e = this.v[name]; if (!e) return; this.felt?.(name); audio.unlock(); g = safe(g, .7); pan = safe(pan, 0)
    if (e.n) { const m = e.base + (semi || 0), k = near(e.n, m); return this.play(`n_${e.n}-${k}`, 2 ** ((m - k) / 12), g * e.g, e.lp, pan) }
    e.forEach((l, i) => { if (l.note) { const k = near(l.note, l.midi); return this.play(`n_${l.note}-${k}`, 2 ** ((l.midi - k) / 12) * this.v.pitch, g * l.g, 0, pan) }
      let j = Math.random() * l.takes.length | 0; const id = name + i; if (j === this.lastT[id]) j = (j + 1) % l.takes.length; this.lastT[id] = j // never the same take twice in a row
      this.play(l.takes[j], l.r * rate * (.965 + Math.random() * .07), g * l.g * (.88 + Math.random() * .24), l.lp, pan) })
  }
  flow(name, level, pan = 0) { // a recorded texture whose level follows the finger
    if (!ctx) return; const e = this.v[name]; if (!e || typeof e[0] !== 'string') return; level = Math.min(1, Math.max(0, safe(level, 0))); pan = safe(pan, 0)
    if (this.epoch !== audio.epoch) { this.epoch = audio.epoch; this.cont = {} } let c = this.cont[name]; const [file, g, lp, sp] = e
    if (!c) { if (level < .01) return; const b = fetchTake(file).buf; if (!b) return; const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = b.a; s.loopEnd = b.z; const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = lp; f.Q.value = .4; const a = ctx.createGain(); a.gain.value = 0; const p = ctx.createStereoPanner(); s.connect(f); f.connect(a); a.connect(p); p.connect(dry); s.start(0, b.a + Math.random() * (b.z - b.a)); c = this.cont[name] = { s, f, a, p } }
    const t = ctx.currentTime; if (level > .02) audio.last = performance.now()
    c.a.gain.setTargetAtTime(Math.pow(level, 1.15) * g * 1.5, t, level > .01 ? .03 : .08); c.f.frequency.setTargetAtTime(lp * (.55 + .55 * level), t, .05); c.s.playbackRate.setTargetAtTime(sp * this.v.pitch * (.88 + .24 * level), t, .07); c.p.pan.setTargetAtTime(Math.max(-1, Math.min(1, pan * this.stereo * 1.4)), t, .03)
  }
  sing(level) { this.flow('sing', level) }
  dispose() { this.dead = true; for (const c of Object.values(this.cont)) { c.a.gain.setTargetAtTime(0, ctx.currentTime, .05); c.s.stop(ctx.currentTime + .4) } this.cont = {} }
}

// ---- background recordings -----------------------------------------------------------------
export function setBed(kind, vol = .5) {
  audio.unlock(); if (bed) { const b = bed; b.off = true; if (b.g) { b.g.gain.setTargetAtTime(0, ctx.currentTime, .5); b.s.stop(ctx.currentTime + 3) } bed = null } if (!kind) return
  const me = bed = { kind, v: vol }, e = fetchTake('b_' + kind)
  e.p.then(() => { if (me.off || !e.buf) return; const s = me.s = ctx.createBufferSource(), g = me.g = ctx.createGain(); s.buffer = e.buf; s.loop = true; s.loopStart = e.buf.a; s.loopEnd = e.buf.z; g.gain.value = 0; s.connect(g); g.connect(out); s.start(0, e.buf.a); g.gain.setTargetAtTime(me.v, ctx.currentTime, .9) })
}
export function bedVolume(v) { if (bed) { bed.v = v; bed.g?.gain.setTargetAtTime(v, ctx.currentTime, .05) } }
