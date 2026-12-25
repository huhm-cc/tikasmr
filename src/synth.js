// Pure synthesis: every function writes into a Float32Array. No DOM, so it also runs in Node for tests.
export function rng(seed) { let s = seed | 0 || 1; return () => { s = Math.imul(s ^ (s >>> 15), 1 | s); s = s + Math.imul(s ^ (s >>> 7), 61 | s) ^ s; return ((s ^ (s >>> 14)) >>> 0) / 4294967296 } }
const TAU = Math.PI * 2
const pick = (r, v) => Array.isArray(v) ? v[0] * Math.pow(v[1] / v[0], r()) : v

// two pole resonator sweep over noise
function bandnoise(out, sr, r, t0, dur, f0, f1, q, amp, env) {
  // trapezoidal state variable filter: stays stable at any frequency and resonance
  let z1 = 0, z2 = 0; const i0 = t0 * sr | 0, n = dur * sr | 0, k = 1 / q
  for (let i = 0; i < n && i0 + i < out.length; i++) {
    const u = i / n, f = Math.min(f0 * Math.pow(f1 / f0, u), sr * .45), g = Math.tan(Math.PI * f / sr), a1 = 1 / (1 + g * (g + k)), a2 = g * a1
    const v3 = (r() * 2 - 1) - z2, v1 = a1 * z1 + a2 * v3, v2 = z2 + a2 * z1 + g * a2 * v3; z1 = 2 * v1 - z1; z2 = 2 * v2 - z2
    out[i0 + i] += v1 * amp * env(u)
  }
}
const ENV = {
  fall: u => Math.exp(-4.5 * u) * Math.min(1, u * 90), bell: u => Math.sin(Math.PI * u) ** 2, slow: u => Math.min(1, u * 4) * Math.exp(-2.2 * u) * (1 - u),
  swell: u => u * u * (1 - u) * 5.5, flat: u => Math.min(1, u * 12, (1 - u) * 12),
}

export const layers = {
  // struck solid: partials with their own decay plus a contact tick
  modal(out, sr, r, p) {
    const f = pick(r, p.f) * (1 + (r() - .5) * .03), t0 = (p.at || 0) * sr | 0
    for (let k = 0; k < p.r.length; k++) {
      const fk = f * p.r[k] * (1 + (r() - .5) * .012); if (fk > sr * .45) continue
      const d = p.d * Math.pow(p.dk ?? .72, k), a = Math.pow(p.ak ?? .62, k) * (.75 + r() * .5), ph = r() * TAU, w = TAU * fk / sr, dec = Math.exp(-1 / (d * sr)); let e = a
      const w2 = p.beat ? TAU * (fk + p.beat * (1 + k * .4)) / sr : 0
      for (let i = t0; i < out.length; i++) { const j = i - t0; const s = Math.sin(w * j + ph); out[i] += e * Math.min(1, j / (sr * (p.att || .0006))) * (w2 ? .6 * s + .4 * Math.sin(w2 * j) : s); e *= dec; if (e < 1e-5) break }
    }
    if (p.tick) bandnoise(out, sr, r, p.at || 0, .012, f * 3, f * 2, 1.2, p.tick * 1.6, ENV.fall)
  },
  // moving air
  puff(out, sr, r, p) { bandnoise(out, sr, r, p.at || 0, pick(r, p.t), pick(r, p.f), pick(r, p.to || p.f), p.q || 1.1, p.a || 1, ENV[p.e || 'bell']) },
  // many tiny fractures: crackle, crunch, rustle, crumble
  grains(out, sr, r, p) {
    const n = Math.round(pick(r, p.n)), T = p.t
    for (let g = 0; g < n; g++) {
      const u = p.e === 'flat' ? r() : p.e === 'bell' ? (r() + r() + r()) / 3 : Math.pow(r(), p.bias || 2.2), i0 = ((p.at || 0) + u * T) * sr | 0
      const f = pick(r, p.f), d = pick(r, p.d), a = Math.pow(r(), 1.6) * (1 - u * .5), w = TAU * f / sr, dec = Math.exp(-1 / (d * sr)); let e = a, ns = p.noise || 0, lp = 0
      for (let i = i0, j = 0; i < out.length; i++, j++) { const x = r() * 2 - 1; lp += .5 * (x - lp); out[i] += e * (Math.sin(w * j) * (1 - ns) + (x - lp) * ns * 1.5); e *= dec; if (e < .002) break }
    }
  },
  // wet: rising bubble chirps
  bubbles(out, sr, r, p) {
    const n = Math.round(pick(r, p.n))
    for (let g = 0; g < n; g++) {
      const i0 = ((p.at || 0) + Math.pow(r(), 1.3) * p.t) * sr | 0, f0 = pick(r, p.f), d = .004 + 14 / f0 * (.6 + r() * .8), a = .4 + r() * .6, rise = p.rise ?? 2.2; let ph = 0
      const L = d * 5 * sr | 0
      for (let j = 0; j < L && i0 + j < out.length; j++) { const u = j / L; ph += TAU * f0 * (1 + rise * u * u) / sr; out[i0 + j] += Math.sin(ph) * a * Math.exp(-u * 5) * Math.min(1, j / 40) }
    }
  },
  // soft body hit
  thump(out, sr, r, p) {
    const f = pick(r, p.f), n = Math.min(out.length, p.d * 6 * sr | 0); let ph = 0, lp = 0
    for (let i = 0; i < n; i++) { const t = i / sr; ph += TAU * f * (1 + (p.drop ?? 1.2) * Math.exp(-t * 60)) / sr; lp += .06 * ((r() * 2 - 1) - lp); out[i] += (Math.sin(ph) + lp * (p.fuzz ?? 1.4)) * Math.exp(-t / p.d) * Math.min(1, i / 60) }
  },
  // stick-slip: rubber peel, leather, wood creak
  creak(out, sr, r, p) {
    let t = p.at || 0; const end = t + p.t; let gap = 1 / pick(r, p.rate)
    while (t < end) { const u = (t - (p.at || 0)) / p.t, f = pick(r, p.f), d = p.d || .006, i0 = t * sr | 0, a = Math.sin(Math.PI * Math.min(1, u + .08)) * (.5 + r() * .5); for (let j = 0; j < d * 6 * sr && i0 + j < out.length; j++) out[i0 + j] += a * Math.sin(TAU * f * j / sr) * Math.exp(-j / (d * sr)); gap *= 1 + (r() - .5) * .25 + (p.bend || 0) * .03; gap = Math.max(.0028, Math.min(.06, gap)); t += gap }
  },
}

export function render(sr, seed, spec) {
  const { t, l } = spec, out = new Float32Array(Math.ceil(t * sr)), r = rng(seed)
  for (const [name, p, g = 1] of l) {
    const b = l.length > 1 ? new Float32Array(out.length) : out
    layers[name](b, sr, r, p); let m = 1e-9; for (let i = 0; i < b.length; i++) m = Math.max(m, Math.abs(b[i]))
    if (b !== out) for (let i = 0; i < b.length; i++) out[i] += b[i] / m * g; else for (let i = 0; i < b.length; i++) out[i] *= g / m
  }
  for (let i = 0; i < out.length; i++) if (!Number.isFinite(out[i])) out[i] = 0 // one bad sample would silence the whole mixer
  // gentle top end, no clicks at the edges, even loudness
  let lp = 0, lp2 = 0, hp = 0, prev = 0, m = 1e-9; const c = 1 - Math.exp(-TAU * (spec.lp || 11000) / sr), h = Math.exp(-TAU * 45 / sr)
  for (let i = 0; i < out.length; i++) { lp += c * (out[i] - lp); lp2 += c * (lp - lp2); hp = h * (hp + lp2 - prev); prev = lp2; out[i] = hp * Math.min(1, i / 24, (out.length - i) / 400); m = Math.max(m, Math.abs(out[i])) }
  const w = Math.max(64, sr * .02 | 0); let best = 0, acc = 0
  for (let i = 0; i < out.length; i++) { acc += out[i] * out[i]; if (i >= w) acc -= out[i - w] * out[i - w]; best = Math.max(best, acc) }
  const k = Math.min(.9 / m, .2 / Math.sqrt(best / w + 1e-12)) * (spec.g || 1)
  for (let i = 0; i < out.length; i++) out[i] *= k
  return out
}

// ---- seamless textures for rubbing and for background beds ------------------
export function loop(sr, kind, seed = 5, secs = 3) {
  const n = sr * secs | 0, x = sr * .25 | 0, o = new Float32Array(n + x), r = rng(seed)
  const grain = (rate, f, d, ns) => { const m = rate * (n + x) / sr; for (let g = 0; g < m; g++) { const i0 = r() * o.length | 0, fr = pick(r, f), dd = pick(r, d), a = Math.pow(r(), 2), w = TAU * fr / sr; for (let j = 0; j < dd * 6 * sr && i0 + j < o.length; j++) o[i0 + j] += a * Math.exp(-j / (dd * sr)) * (Math.sin(w * j) * (1 - ns) + (r() * 2 - 1) * ns) } }
  const noise = (tilt, amp, flutter, rate) => { let b = 0, e = 1, tg = 1; for (let i = 0; i < o.length; i++) { const w = r() * 2 - 1; b += (1 - tilt) * (w - b); if (i % (sr / rate | 0) === 0) tg = 1 - flutter * r(); e += .004 * (tg - e); o[i] += b * amp * e } }
  switch (kind) {
    case 'soft': noise(.35, 1, .7, 40); break
    case 'hair': noise(.1, .7, .8, 90); grain(700, [3500, 9000], [.0008, .002], .7); break
    case 'grit': noise(.2, .25, .5, 60); grain(900, [1800, 6000], [.0006, .0025], .5); break
    case 'dry': noise(.4, .5, .6, 50); grain(300, [900, 3200], [.001, .004], .4); break
    case 'crinkle': noise(.1, .08, .9, 30); grain(260, [2200, 8500], [.001, .006], .35); break
    case 'sand': noise(.15, .7, .3, 120); grain(1800, [3000, 9000], [.0004, .001], .8); break
    case 'fizz': grain(1300, [3500, 11000], [.0006, .002], .1); noise(.05, .06, .3, 40); break
    case 'wet': noise(.6, .5, .8, 24); grain(60, [500, 1500], [.004, .012], 0); break
    case 'glass': noise(.1, .25, .5, 50); grain(120, [2600, 5200], [.004, .012], .05); break
    case 'comb': for (let t = 0; t < o.length / sr; t += 1 / 46 * (.9 + r() * .2)) { const i0 = t * sr | 0, f = 1500 + r() * 900; for (let j = 0; j < .02 * sr && i0 + j < o.length; j++) o[i0 + j] += Math.exp(-j / (.0035 * sr)) * Math.sin(TAU * f * j / sr) * (.7 + r() * .06) } break
    case 'hum': { for (let i = 0; i < o.length; i++) { const t = i / sr, s = Math.sin(TAU * 118 * t); o[i] += Math.tanh(3 * s + 1.4 * Math.sin(TAU * 236 * t + .6)) * .5 + .12 * (r() * 2 - 1) } break }
    case 'brown': { let b = 0; for (let i = 0; i < o.length; i++) { b = (b + .02 * (r() * 2 - 1)) / 1.02; o[i] += b * 6 } break }
    case 'pink': { let a = 0, b = 0, c = 0; for (let i = 0; i < o.length; i++) { const w = r() * 2 - 1; a = .99765 * a + w * .099046; b = .963 * b + w * .2965164; c = .57 * c + w * 1.0526913; o[i] += (a + b + c + w * .1848) * .2 } break }
    case 'rain': { let b = 0, h = 0; for (let i = 0; i < o.length; i++) { const w = r() * 2 - 1; b += .35 * (w - b); h += .02 * (b - h); o[i] += (b - h) * .32 } grain(260, [1200, 6000], [.0008, .004], .3); grain(16, [500, 1400], [.005, .016], 0); break }
    case 'fire': { let b = 0; for (let i = 0; i < o.length; i++) { b = (b + .02 * (r() * 2 - 1)) / 1.02; o[i] += b * 3.2 } grain(16, [900, 4200], [.001, .007], .4); grain(3, [500, 1500], [.004, .014], .3); break }
    case 'sea': { let b = 0, c = 0; for (let i = 0; i < o.length; i++) { const t = i / sr, w = r() * 2 - 1, u = .5 - .5 * Math.cos(TAU * t / secs * Math.round(secs / 8)), k = .04 + .3 * u * u; b += k * (w - b); c = (c + .02 * w) / 1.02; o[i] += b * (.12 + .75 * Math.pow(u, 1.7)) + c * 1.1 } break }
    case 'night': { let b = 0; for (let i = 0; i < o.length; i++) { b = (b + .02 * (r() * 2 - 1)) / 1.02; o[i] += b * 1.6 } for (let t = 0; t < o.length / sr; t += .9 + r() * .5) for (let k = 0; k < 4; k++) { const i0 = (t + k * .055) * sr | 0; for (let j = 0; j < .04 * sr && i0 + j < o.length; j++) o[i0 + j] += .07 * Math.sin(TAU * 4300 * j / sr) * Math.sin(Math.PI * j / (.04 * sr)) } break }
  }
  const out = o.slice(0, n); for (let i = 0; i < x; i++) { const u = i / x; out[i] = o[i] * Math.sqrt(u) + o[n + i] * Math.sqrt(1 - u) }
  let e = 0; for (let i = 0; i < n; i++) e += out[i] * out[i]; const g = .12 / Math.sqrt(e / n + 1e-12); for (let i = 0; i < n; i++) out[i] = Math.max(-1, Math.min(1, out[i] * g)); return out
}
