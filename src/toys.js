// How each kind of object behaves under a finger. Sounds are triggered by what actually happens in the motion.
import * as THREE from 'three'
import { dress, layers, field, TOUCHES, softCPU } from './shader.js'
import { Chain, MID } from './chain.js'
import { Voice } from './audio.js'

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
const rnd = (a, b) => a + Math.random() * (b - a)
const b2g = a => V(a[0], a[2], -a[1]) // Blender axes -> glTF axes
const tmp = V(), tmp2 = V(), ray = new THREE.Raycaster(), Q = new THREE.Quaternion()
const partName = o => (o.userData.name || o.parent?.userData.name || o.name).replace(/^x_/, '')

class Toy {
  constructor(it, gltf) {
    this.it = it; this.voice = new Voice(it); this.group = new THREE.Group(); this.targets = []; this.presses = new Map(); this.tails = []; this.meshes = []
    this.size = V(it.box[1][0] - it.box[0][0], it.box[1][2] - it.box[0][2], it.box[1][1] - it.box[0][1])
    this.reach = Math.min(.46, Math.max(.2, Math.min(this.size.x, this.size.y, this.size.z) * .4)); this.deep = Math.min(.46, Math.min(this.size.x, this.size.y, this.size.z) * .42)
    if (gltf) { gltf.updateMatrixWorld(true); layers(it.id, gltf); this.build(gltf) }
  }
  gloss(env) { const s = new Set(); this.group.traverse(o => o.material?.userData && s.add(o.material)); for (const m of s) if (m.metalness > .5 || m.transmission > .5 || m.userData.layer === 'shell') { m.envMap = env; m.envMapIntensity = m.metalness > .5 ? 1.35 : 1.15; m.needsUpdate = true } }
  pan(p) { return Math.max(-1, Math.min(1, p.x * .75 * (this.flip || 1))) }
  cast(r, list = this.targets) { ray.ray.copy(r); ray.near = 0; ray.far = 60; const h = ray.intersectObjects(list, false)[0]; if (!h) return null; const n = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld) : r.direction.clone().negate(); if (n.dot(r.direction) > 0) n.negate(); return { p: h.point, n, o: h.object, i: h.instanceId } }
  pick(r) { return this.cast(r) }
  down() {} move() {} up() {} update() { return false } reset() {} wake() {}
  dispose() { this.voice.dispose(); field.uN.value = 0; this.group.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose?.() } }) }
  // finger dents ---------------------------------------------------------------
  dent(hit, r, id) {
    const A = r.direction.clone().multiplyScalar(.6).addScaledVector(hit.n, -.4).normalize()
    const t = { id, P: hit.p.clone(), A, D: 0, v: 0, S: V(), G: V(), R: this.reach * rnd(.94, 1.08), t: 0, held: true, start: hit.p.clone(), last: hit.p.clone(), speed: 0 }
    this.tails = this.tails.filter(x => x.held || x.D > .004); while (this.tails.length >= TOUCHES) this.tails.splice(this.tails.findIndex(x => !x.held), 1)
    this.tails.push(t); this.presses.set(id, t); return t
  }
  feed(dt) { // integrate dents and hand them to the shader
    const wob = this.wobble, rise = this.rise; let live = false
    for (const t of this.tails) {
      t.t += dt; if (t.defer && t.t > .13) { t.held = t.defer = false; t.t = 0; if (!this.wobble) t.v = 0 }
      if (t.held) { const g = this.deep * (.42 + .58 * Math.min(1, t.t / .55)) * (t.force || 1); t.v += ((g - t.D) * 300 - t.v * 27) * dt; t.D += t.v * dt; t.S.lerp(t.G, 1 - Math.exp(-dt * 18)); live = true }
      else if (wob) { t.v += (-t.D * 420 - t.v * 7.5) * dt; t.D += t.v * dt; t.sv ||= V(); t.sv.addScaledVector(t.S, -420 * dt).multiplyScalar(Math.exp(-7.5 * dt)); t.S.addScaledVector(t.sv, dt) }
      else { const tau = rise * (.12 + .3 * Math.min(1, t.t / (rise * .5))); t.D *= Math.exp(-dt / tau); t.S.multiplyScalar(Math.exp(-dt / (tau * .7))) }
    }
    this.tails = this.tails.filter(t => t.held || Math.abs(t.D) > .0025 || Math.abs(t.v) > .02 || t.S.lengthSq() > 1e-5)
    this.tails.forEach((t, i) => { field.uP.value[i].copy(t.P); field.uA.value[i].copy(t.A); field.uS.value[i].copy(t.S); field.uD.value[i].set(t.D, t.R) }); field.uN.value = this.tails.length
    return live || this.tails.length > 0
  }
}

// ---- squeeze ------------------------------------------------------------------
const WOBBLY = /果凍|布丁|豆腐|軟嫩/
export class Squish extends Toy {
  build(g) {
    this.wobble = WOBBLY.test(this.it.feel || ''); this.rise = this.it.rise || 1.4; this.keep = this.rise > 15; if (this.keep) this.rise = 1e6
    g.traverse(o => {
      if (!o.isMesh) return; o.frustumCulled = false; const soft = partName(o).startsWith('soft')
      if (this.keep && soft) this.unpack(o)
      dress(o.material, { deform: soft, bristle: partName(o).startsWith('bris') }); this.meshes.push(o); if (soft) this.targets.push(o); else (this.hard ||= []).push(o)
    }); this.group.add(g)
  }
  unpack(o) { // kneadable things keep their dents, so their vertices live in plain world space
    const p = o.geometry.attributes.position, n = o.geometry.attributes.normal, N = p.count, a = new Float32Array(N * 3), b = new Float32Array(N * 3), nm = new THREE.Matrix3().getNormalMatrix(o.matrixWorld)
    for (let i = 0; i < N; i++) { tmp.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).toArray(a, i * 3); tmp.fromBufferAttribute(n, i).applyMatrix3(nm).normalize().toArray(b, i * 3) }
    o.geometry.setAttribute('position', new THREE.BufferAttribute(a, 3)); o.geometry.setAttribute('normal', new THREE.BufferAttribute(b, 3)); o.geometry.boundingSphere = null
    let q = o; while (q) { q.position.set(0, 0, 0); q.quaternion.identity(); q.scale.set(1, 1, 1); q = q.parent } o.userData.rest = [a.slice(), b.slice()]
  }
  bake(t) {
    const i = this.tails.indexOf(t); if (i < 0) return; this.tails = [t]; this.feed(0)
    const a = V(), b = V(), c = V(), T = V(), B = V(), N = V(), p = V()
    for (const o of this.targets) {
      const P = o.geometry.attributes.position, K = o.geometry.attributes.normal, R2 = (t.R * 2.6) ** 2
      for (let j = 0; j < P.count; j++) {
        p.fromBufferAttribute(P, j); tmp2.copy(p).sub(t.P); const along = tmp2.dot(t.A); if (tmp2.lengthSq() - along * along > R2) continue
        N.fromBufferAttribute(K, j); T.crossVectors(N, Math.abs(N.y) < .9 ? a.set(0, 1, 0) : a.set(1, 0, 0)).normalize(); B.crossVectors(N, T)
        softCPU(p, a); softCPU(tmp2.copy(p).addScaledVector(T, .02), b); softCPU(tmp2.copy(p).addScaledVector(B, .02), c); N.crossVectors(b.sub(a), c.sub(a)).normalize()
        P.setXYZ(j, a.x, a.y, a.z); K.setXYZ(j, N.x, N.y, N.z)
      }
      P.needsUpdate = K.needsUpdate = true; o.geometry.boundingSphere = null
    }
    this.tails = []; this.feed(0)
  }
  reset() { this.tails = []; this.presses.clear(); if (this.keep) for (const o of this.targets) { const [a, b] = o.userData.rest; o.geometry.attributes.position.array.set(a); o.geometry.attributes.normal.array.set(b); o.geometry.attributes.position.needsUpdate = o.geometry.attributes.normal.needsUpdate = true; o.geometry.boundingSphere = null } }
  down(id, hit, r) { this.dent(hit, r, id); this.voice.hit('poke', { pan: this.pan(hit.p), g: .95 }) }
  move(id, p, dt) {
    const t = this.presses.get(id); if (!t) return; const d = tmp.copy(p).sub(t.last); t.speed = Math.max(t.speed, d.length() / Math.max(dt, .008)); t.last.copy(p)
    t.G.copy(p).sub(t.start); const m = this.reach * 1.5; if (t.G.length() > m) { const over = t.G.length() - m; t.G.setLength(m); t.start.addScaledVector(t.G, over / m * .5); t.P.addScaledVector(t.G, over / m * .5) }
  }
  up(id) {
    const t = this.presses.get(id); if (!t) return; this.presses.delete(id); const dur = t.t; if (dur < .13 && !this.keep) t.defer = true; else { t.held = false; t.v = this.wobble ? t.v : 0; t.t = 0 }
    this.voice.hit('release', { pan: this.pan(t.P), g: Math.min(1, .35 + dur * .9) }); if (this.keep) this.bake(t)
  }
  update(dt) {
    let sp = 0, pan = 0
    for (const t of this.presses.values()) { if (t.t < .16 && t.t + dt >= .16) this.voice.hit('press', { pan: this.pan(t.P), g: .85 }); if (t.speed > 2.2 && t.t - (t.again || 0) > .5) { t.again = t.t; this.voice.hit('press', { pan: this.pan(t.P), g: .55 }) } sp = Math.max(sp, t.speed); pan = this.pan(t.last); t.speed *= Math.exp(-dt * 10) }
    this.voice.flow('rub', Math.min(1, sp * .28), pan); return this.feed(dt)
  }
}

// ---- crack ----------------------------------------------------------------------
export class Crispy extends Toy {
  build(g) {
    this.rise = 1.8; const S = 256; this.data = new Float32Array(S * 3 * 4); const tex = this.tex = new THREE.DataTexture(this.data, S, 3, THREE.RGBAFormat, THREE.FloatType); tex.needsUpdate = true
    const sum = new Map(); const col = new THREE.Color(.9, .9, .9)
    g.traverse(o => {
      if (!o.isMesh) return; o.frustumCulled = false; const n = partName(o); this.meshes.push(o)
      if (n.startsWith('shell')) {
        const c = o.geometry.attributes._chunk, p = o.geometry.attributes.position, k = o.geometry.attributes.normal, cc = o.geometry.attributes.color, main = c.count > 6000
        for (let i = 0; i < c.count; i++) { const id = Math.floor(c.getX(i) * 256); let s = sum.get(id); if (!s) sum.set(id, s = { id, c: V(), n: V(), m: 0, deco: V(), dm: 0 }); tmp.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); if (main) { s.c.add(tmp); s.m++ } else { s.deco.add(tmp); s.dm++ } }
        if (main && cc) col.setRGB(cc.getX(9), cc.getY(9), cc.getZ(9)); dress(o.material, { chunks: { tex, size: S } }); (this.shells ||= []).push(o)
      } else { const soft = n.startsWith('soft'); dress(o.material, { deform: soft }); if (soft) this.targets.push(o) }
    })
    const mid = V(0, this.size.y / 2, 0)
    this.ch = [...sum.values()].map(s => { const c = s.m ? s.c.multiplyScalar(1 / s.m) : s.deco.multiplyScalar(1 / s.dm); return { id: s.id, c, p: c.clone(), q: new THREE.Quaternion(), v: V(), w: V(), n: V(), s: 0, st: 0, sc: 1 } })
    // outward direction: away from the nearest core point, approximated by the local neighbourhood
    for (const h of this.ch) { const near = this.ch.filter(o => o !== h).sort((a, b) => a.c.distanceToSquared(h.c) - b.c.distanceToSquared(h.c)).slice(0, 12); tmp.set(0, 0, 0); near.forEach(o => tmp.add(o.c)); tmp.multiplyScalar(1 / near.length); h.n.copy(h.c).sub(tmp).normalize().multiplyScalar(.8).add(tmp2.copy(h.c).sub(mid).normalize().multiplyScalar(.7)).normalize(); this.arm(h) }
    this.left = this.ch.length; this.group.add(g)
    const geo = new THREE.TetrahedronGeometry(.018); this.dust = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color: col, roughness: .8 }), 120); this.dust.frustumCulled = false; this.dust.count = 120; this.grit = Array.from({ length: 120 }, () => ({ p: V(0, -9, 0), v: V(), t: 9, s: 1 })); this.di = 0; this.group.add(this.dust); this.write()
  }
  arm(h) { h.th1 = rnd(.05, .15); h.th2 = rnd(.24, .62) }
  spray(p, n, k) { for (let i = 0; i < k; i++) { const g = this.grit[this.di = (this.di + 1) % 120]; g.p.copy(p).add(tmp.set(rnd(-.06, .06), rnd(-.06, .06), rnd(-.06, .06))); g.v.copy(n).multiplyScalar(rnd(.3, 1.3)).add(tmp.set(rnd(-.5, .5), rnd(.1, .9), rnd(-.5, .5))); g.t = 0; g.s = rnd(.4, 1.3) } }
  write() {
    const d = this.data, S = 256
    for (const h of this.ch) { const i = h.id * 4, a = i + S * 4, b = a + S * 4; d[i] = h.p.x; d[i + 1] = h.p.y; d[i + 2] = h.p.z; d[i + 3] = h.sc; d[a] = h.q.x; d[a + 1] = h.q.y; d[a + 2] = h.q.z; d[a + 3] = h.q.w; d[b] = h.c.x; d[b + 1] = h.c.y; d[b + 2] = h.c.z; d[b + 3] = 1 }
    this.tex.needsUpdate = true
  }
  down(id, hit, r) {
    const t = this.dent(hit, r, id); t.fresh = 1; let bare = true
    for (const h of this.ch) if (h.s < 2 && h.c.distanceTo(hit.p) < this.reach * .8) { bare = false; break }
    this.voice.hit(bare ? 'softpoke' : 'poke', { pan: this.pan(hit.p), g: bare ? 1 : .6 }); t.bare = bare
    if (!bare) for (const h of this.ch) { const d = h.c.distanceTo(hit.p) / (this.reach * .95); h.st += Math.exp(-d * d) * rnd(.13, .26) } // even a quick tap starts a crack
  }
  move(id, p, dt) { const t = this.presses.get(id); if (!t) return; const d = tmp.copy(p).sub(t.last); t.speed = Math.max(t.speed, d.length() / Math.max(dt, .008)); t.last.copy(p); t.G.copy(p).sub(t.start); const m = this.reach * .55; if (t.G.length() > m) { const o = t.G.length() - m; t.G.setLength(m); t.start.addScaledVector(t.G, o / m); t.P.addScaledVector(t.G, o / m); t.slid = true } }
  slide(id, hit) { const t = this.presses.get(id); if (t && hit) t.P.lerp(hit.p, .5) }
  up(id) { const t = this.presses.get(id); if (!t) return; this.presses.delete(id); if (t.t < .13) t.defer = true; else { t.held = false; t.t = 0 } if (t.bare) this.voice.hit('release', { pan: this.pan(t.P), g: .8 }) }
  update(dt, now) {
    if (this.coat) return this.recoat(dt)
    let broke = 0, crunch = 0, bx = 0, sp = 0, pan = 0, live = this.feed(dt)
    for (const t of this.tails) {
      if (!t.held) continue
      sp = Math.max(sp, t.speed); pan = this.pan(t.last); t.speed *= Math.exp(-dt * 10); if (t.bare && t.t < .16 && t.t + dt >= .16) this.voice.hit('press', { pan, g: .85 })
      const R = this.reach * 1.02
      for (const h of this.ch) {
        if (h.s > 1) continue; const d = h.c.distanceTo(t.P); if (d > R * 2.1) continue
        h.st += Math.exp(-(d * d) / (R * R)) * t.D * dt * 5.2 * (1 + t.speed * .25)
        if (h.s === 0 && h.st > h.th1) { h.s = 1; broke++; bx += h.c.x; Q.setFromAxisAngle(tmp.set(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalize(), rnd(.05, .17)); h.q.copy(Q); h.lift = rnd(.008, .026); this.spray(h.c, h.n, 2) }
        else if (h.s === 1 && h.st > h.th2) { h.s = 2; crunch++; bx += h.c.x; this.left--; h.v.copy(h.n).multiplyScalar(rnd(.5, 1.5)).add(tmp.set(rnd(-.4, .4), rnd(.4, 1.3), rnd(-.4, .4))); h.w.set(rnd(-7, 7), rnd(-7, 7), rnd(-7, 7)); h.land = 0; this.spray(h.c, h.n, 4) }
      }
    }
    if ((broke || crunch) && now - (this.lastSnd || 0) > 42) { this.lastSnd = now; const n = broke + crunch, p = Math.max(-1, Math.min(1, bx / n * .75)); this.voice.hit(crunch > 1 || n > 3 ? 'crunch' : 'crack', { pan: p, g: Math.min(1, .55 + n * .12) }); live = true }
    for (const h of this.ch) {
      if (h.s < 2) { softCPU(h.c, h.p); if (h.s === 1) h.p.addScaledVector(h.n, h.lift) }
      else if (h.s === 2) {
        live = true; h.v.y -= 7.5 * dt; h.p.addScaledVector(h.v, dt); const w = h.w.length(); if (w > .01) h.q.premultiply(Q.setFromAxisAngle(tmp.copy(h.w).divideScalar(w), w * dt)).normalize()
        const f = .03; if (h.p.y < f && h.v.y < 0) { h.p.y = f; if (!h.land) { h.land = 1; if (now - (this.lastFall || 0) > 55) { this.lastFall = now; this.voice.hit('fall', { pan: this.pan(h.p), g: Math.min(.7, -h.v.y * .22) }) } } h.v.y *= -.26; h.v.x *= .6; h.v.z *= .6; h.w.multiplyScalar(.45); if (Math.abs(h.v.y) < .25) { h.s = 3; tmp.copy(h.n).applyQuaternion(h.q); Q.setFromUnitVectors(tmp, tmp2.set(rnd(-.15, .15), tmp.y > 0 ? 1 : -1, rnd(-.15, .15)).normalize()); h.fq = Q.clone().multiply(h.q); h.ft = 0 } }
      } else if (h.fq && h.ft < 1) { h.ft += dt * 6; h.q.slerp(h.fq, Math.min(1, h.ft)); live = true }
    }
    this.crumbs(dt) && (live = true); this.voice.flow('rub', this.left ? Math.min(1, sp * .22) : 0, pan); if (live) this.write()
    if (this.left <= this.ch.length * .06 && !this.told) { this.told = true; this.onShed?.() } return live
  }
  crumbs(dt) { let live = false; const m = new THREE.Matrix4(); this.grit.forEach((g, i) => { if (g.t < 3) { g.t += dt; live = true; g.v.y -= 6 * dt; g.p.addScaledVector(g.v, dt); if (g.p.y < .012) { g.p.y = .012; g.v.set(0, 0, 0) } } const s = g.t < 3 ? g.s * Math.min(1, (3 - g.t) * 2) : 0; m.makeScale(s, s, s).setPosition(g.p); this.dust.setMatrixAt(i, m) }); this.dust.instanceMatrix.needsUpdate = true; return live }
  reset() { this.presses.clear(); this.tails = []; this.coat = 0.0001; for (const h of this.ch) { h.p0 = h.p.clone(); h.q0 = h.q.clone(); h.dl = rnd(0, .45) } this.voice.hit('coat', { g: .8 }) }
  recoat(dt) {
    this.coat += dt; field.uN.value = 0
    for (const h of this.ch) { const u = Math.min(1, Math.max(0, (this.coat - h.dl) / .6)), e = 1 - Math.pow(1 - u, 3); h.p.lerpVectors(h.p0, h.c, e).addScaledVector(h.n, Math.sin(Math.PI * e) * .22); h.q.copy(h.q0).slerp(Q.identity(), e) }
    this.crumbs(dt); this.write(); if (this.coat > 1.1) { this.coat = 0; this.told = false; this.left = this.ch.length; for (const h of this.ch) { h.s = 0; h.st = 0; h.p.copy(h.c); h.q.identity(); this.arm(h) } this.write() } return true
  }
  dispose() { super.dispose(); this.tex.dispose() }
}

// ---- twist ------------------------------------------------------------------------
export class Tangle extends Toy {
  build(g) {
    const it = this.it, n = it.n; this.R = .42; this.chain = new Chain(it.angles, 1); const w = it.W
    // Blender world matrix -> glTF axes
    const B = new THREE.Matrix4().set(w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9], w[10], w[11], 0, 0, 0, 1), C = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1)
    this.W = C.clone().multiply(B).multiply(C.clone().invert()); this.W0 = this.W.clone(); this.k = Math.hypot(w[0], w[4], w[8]); this.Wi = this.W.clone().invert()
    this.parts = []; g.traverse(o => {
      if (!o.isMesh) return; const m = partName(o).match(/^v(\w+)_(\d+)/); if (!m) return; dress(o.material, { deform: false })
      const list = []; for (let i = 0; i < n; i++) if (m[1] === 'j' || i % it.nv === +m[1]) list.push(i)
      const im = new THREE.InstancedMesh(o.geometry, o.material, list.length); im.frustumCulled = false; im.userData = { list, local: o.matrixWorld.clone(), joint: m[1] === 'j' }; this.group.add(im); this.parts.push(im)
    })
    // light proxies for picking
    const pts = []; for (let i = 0; i <= 5; i++) { const t = i / 5 * Math.PI / 2; pts.push(V(1 - Math.cos(t), Math.sin(t), 0)) }
    const pg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 6, this.R * 1.04, 8); this.proxy = new THREE.InstancedMesh(pg, new THREE.MeshBasicMaterial(), n); this.proxy.frustumCulled = false; this.targets = [this.proxy]; this.proxy.matrixAutoUpdate = false
    this.home = 1; this.place()
  }
  place() {
    const m = new THREE.Matrix4()
    for (const im of this.parts) { im.userData.list.forEach((s, j) => { m.multiplyMatrices(this.W, this.chain.fr[s]).multiply(im.userData.local); im.setMatrixAt(j, m) }); im.instanceMatrix.needsUpdate = true }
    for (let i = 0; i < this.chain.n; i++) this.proxy.setMatrixAt(i, m.multiplyMatrices(this.W, this.chain.fr[i])); this.proxy.instanceMatrix.needsUpdate = true; this.proxy.boundingSphere = null; this.proxy.boundingBox = null
  }
  down(id, hit) {
    this.voice.hit('poke', { pan: this.pan(hit.p) }); if (this.presses.size) return; const s = hit.i, c = this.chain; c.vel.fill(0); c.reroot((s + (c.n >> 1)) % c.n)
    const L = hit.p.clone().applyMatrix4(this.Wi); const inv = new THREE.Matrix4().copy(c.fr[s]).invert(); c.grab = { seg: s, local: L.clone().applyMatrix4(inv), target: L.clone() }; this.presses.set(id, { last: hit.p.clone(), speed: 0 })
  }
  move(id, p, dt) { const t = this.presses.get(id); if (!t || !this.chain.grab) return; t.speed = Math.max(t.speed, t.last.distanceTo(p) / Math.max(dt, .008)); t.last.copy(p); this.chain.grab.target.copy(p).applyMatrix4(this.Wi); this.awake = 1.6 }
  up(id) { if (!this.presses.delete(id)) return; this.chain.grab = null; this.voice.hit('release', { g: .5 }); this.awake = 1.6 }
  update(dt, now) {
    const c = this.chain; let sp = 0, pan = 0; for (const t of this.presses.values()) { sp = t.speed; pan = this.pan(t.last); t.speed *= Math.exp(-dt * 10) }
    this.voice.flow('rub', Math.min(1, sp * .2), pan); if (!this.presses.size && !(this.awake > 0)) return false
    this.awake = this.presses.size ? 1.6 : this.awake - dt; c.step(Math.min(dt, .033), this.R)
    for (let i = 0; i < c.n; i++) { const st = .42; if (Math.abs(c.turn[i]) > st) { const v = Math.abs(c.vel[(i - c.root + c.n) % c.n]); c.turn[i] = 0; if (now - (this.lc || 0) > 28) { this.lc = now; tmp.setFromMatrixPosition(c.fr[(i + 1) % c.n]).applyMatrix4(this.W); this.voice.hit('click', { pan: this.pan(tmp), g: Math.min(1, .3 + v * .12) }) } } }
    // drift back to centre stage and stay on the floor
    let lo = 9; const m = V(); for (let i = 0; i < c.n; i++) for (const q of MID) { tmp.copy(q).applyMatrix4(c.fr[i]).applyMatrix4(this.W); lo = Math.min(lo, tmp.y); m.add(tmp) } lo -= this.R * this.k; m.multiplyScalar(1 / (c.n * 3))
    const e = this.presses.size ? (lo < 0 ? 1 - Math.exp(-dt * 8) : 0) : 1 - Math.exp(-dt * 3.4), dx = this.presses.size ? 0 : -m.x * e, dz = this.presses.size ? 0 : -m.z * e, dy = -lo * e
    this.W.elements[12] += dx; this.W.elements[13] += dy; this.W.elements[14] += dz; this.Wi.copy(this.W).invert(); this.place(); return true
  }
  reset() { this.presses.clear(); this.chain = new Chain(this.it.angles, 1); this.W.copy(this.W0); this.Wi.copy(this.W).invert(); this.place(); this.voice.hit('click', { g: .6 }) }
}

// ---- everything on the livestream desk ------------------------------------------------
export class Prop extends Squish {
  build(g) {
    const it = this.it; this.rise = it.rise || 1.4; this.wobble = /slime|honey|orbeez/.test(it.mat); this.keep = this.rise > 15; if (this.keep) this.rise = 1e6; this.btn = new Map(); this.piv = {}; this.hard = []; this.tilt = { x: 0, z: 0, vx: 0, vz: 0 }; this.pos = V(); this.pv = V(); this.goal = V(); const all = []; g.traverse(o => o.isMesh && all.push(o))
    this.body = new THREE.Group(); this.body.add(g); this.group.add(this.body)
    for (const o of all) {
      o.frustumCulled = false; const n = partName(o), kind = n.match(/^[a-z]+/i)[0], ud = o.userData.axis ? o.userData : o.parent.userData; this.meshes.push(o)
      if (kind === 'soft') { if (this.keep) this.unpack(o); dress(o.material); this.targets.push(o); continue }
      if (kind === 'bris') { dress(o.material, { bristle: true, deform: false }); this.hard.push(o); this.bris = true; continue }
      dress(o.material, { deform: false }); this.hard.push(o); const key = n.split('.')[0]
      if (kind === 'btn' && ud.axis) { let b = this.btn.get(key); if (!b) this.btn.set(key, b = { key, i: +key.slice(3), m: [], ax: b2g(ud.axis), tr: ud.travel, x: 0, v: 0, on: false, latched: false }); b.m.push([o, o.position.clone(), o.scale.y, b2g(ud.p).y]); o.userData.btn = b }
      if ((kind === 'spin' || kind === 'spinB' || kind.startsWith('hinge')) && ud.p) { let p = this.piv[key]; if (!p) { p = this.piv[key] = new THREE.Group(); p.position.copy(b2g(ud.p)); this.body.add(p); p.updateMatrixWorld(true); p.userData = { ax: b2g(ud.axis).normalize(), ang: ud.ang || 0, a: 0, w: 0, k: 0 } } p.attach(o); o.userData.piv = p }
    }
    this.hinges = Object.values(this.piv).filter(p => p.userData.ang); this.spins = Object.values(this.piv).filter(p => !p.userData.ang); this.targets = this.targets.concat(this.hard); this.kind = it.kind
  }
  isSoft(o) { return partName(o).startsWith('soft') }
  down(id, hit, r) {
    const pan = this.pan(hit.p), b = hit.o.userData.btn, k = this.kind, t = { p0: hit.p.clone(), last: hit.p.clone(), n: hit.n, speed: 0, path: 0, t: 0, ang: null }
    if (this.isSoft(hit.o)) return super.down(id, hit, r)
    this.act ||= new Map(); this.act.set(id, t)
    if (this.bris) { t.D = { id, P: hit.p.clone(), A: r.direction.clone(), D: .2, v: 0, S: V(), G: V(), R: .42, t: 0, held: true, start: hit.p.clone(), last: hit.p.clone(), speed: 0, force: .8 }; this.tails.push(t.D); if (this.tails.length > TOUCHES) this.tails.shift() }
    if (b) { this.press(b, pan); t.b = b } else if (hit.o.userData.piv && this.spins.includes(hit.o.userData.piv)) { t.spin = hit.o.userData.piv; t.spin.userData.w *= .3; this.voice.hit('poke', { pan, g: .7 }) }
    else if (k === 'snip') { this.hinges.forEach(h => h.userData.k = 1); this.voice.hit('click', { pan }); t.snip = true }
    else if (k === 'flip') { this.turned = !this.turned; this.voice.hit('poke', { pan }); this.pour = 9 }
    else if (k === 'hum') { this.humming = !this.humming; this.voice.hit('click', { pan }) }
    else if (k === 'shake') { t.shake = true; this.voice.hit('poke', { pan }) }
    else if (this.voice.has('note')) this.voice.hit('poke', { pan }); else if (this.voice.has('poke')) this.voice.hit('poke', { pan })
    if (!b) { this.tilt.vz += -hit.p.x * 1.1; this.tilt.vx += (hit.p.z > 0 ? 1 : -1) * .5 * -1 }
  }
  press(b, pan = 0, g = 1) {
    if (this.kind === 'pop' && b.latched) return; b.on = true; this.awake = 1
    const s = this.it.scale; if (this.voice.has('note')) this.voice.hit('note', { semi: s ? s[b.i % s.length] : 0, pan, g }); else this.voice.hit('click', { pan, g })
    if (this.kind === 'pop') { b.latched = true; if ([...this.btn.values()].every(x => x.latched)) this.onShed?.() }
    if (this.it.mat === 'cradle') this.swing = { side: b.i < 2 ? 0 : 4, a: 1, ph: 0 }
  }
  letgo(b) { if (!b.on) return; b.on = false; if (this.kind !== 'pop') this.voice.hit('up', { pan: this.pan(b.m[0][0].getWorldPosition(tmp)), g: .8 }) }
  move(id, p, dt, r, hit) {
    if (this.presses.has(id)) return super.move(id, p, dt); const t = this.act?.get(id); if (!t) return
    const d = tmp.copy(p).sub(t.last), v = d.length() / Math.max(dt, .008); t.speed = Math.max(t.speed, v); t.path += d.length()
    if (t.D) { t.D.G.copy(p).sub(t.D.last).multiplyScalar(5).clampLength(0, .5); t.D.last.copy(p); t.D.P.copy(p) }
    if (t.b || this.kind === 'pop') { const b = hit?.o.userData.btn; if (b && b !== t.b) { t.b && this.letgo(t.b); t.b = b; this.press(b, this.pan(p), .85) } }
    if (t.spin) { const u = t.spin.userData, c = t.spin.getWorldPosition(tmp2), ax = u.ax, a = V().copy(t.last).sub(c), b = V().copy(p).sub(c); a.addScaledVector(ax, -a.dot(ax)); b.addScaledVector(ax, -b.dot(ax)); let w; if (Math.abs(ax.dot(r.direction)) > .45 && a.length() > .04 && b.length() > .04) w = Math.atan2(tmp2.crossVectors(a, b).dot(ax), a.dot(b)); else w = d.dot(V().crossVectors(ax, r.direction).normalize()) * -2.6; u.a += w; u.w = u.w * .6 + w / Math.max(dt, .008) * .4; u.held = true }
    if (t.shake) this.goal.copy(p).sub(t.p0).clampLength(0, .55)
    if (this.it.mat === 'bowl') { const a = Math.atan2(p.x, p.y - .8); if (t.ang !== null) { let q = a - t.ang; q = Math.atan2(Math.sin(q), Math.cos(q)); this.ringing = Math.min(1, (this.ringing || 0) + Math.abs(q) * .12) } t.ang = a }
    if (this.voice.has('flick') && t.path > .7) { t.path = 0; this.voice.hit('flick', { pan: this.pan(p) }) } t.last.copy(p); this.awake = 1
  }
  up(id) {
    if (this.presses.has(id)) return super.up(id); const t = this.act?.get(id); if (!t) return; this.act.delete(id); if (t.b) this.letgo(t.b); if (t.spin) t.spin.userData.held = false
    if (t.snip) { this.hinges.forEach(h => h.userData.k = 0); this.voice.hit('up', { pan: this.pan(t.last) }) } if (t.D) t.D.held = false; this.goal.set(0, 0, 0); this.awake = 1
  }
  update(dt, now) {
    let live = false; const T = this.tilt; if (this.presses.size || (this.tails.length && !this.bris)) live = super.update(dt) || live; else if (this.bris) { this.rise = .5; this.wobble = false; for (const t of this.tails) if (t.held) t.G.multiplyScalar(Math.exp(-dt * 6)); live = this.feed(dt) || live }
    let sp = 0, pan = 0; for (const t of this.act?.values() || []) { live = true; t.t += dt; if (t.speed > sp) { sp = t.speed; pan = this.pan(t.last) } t.speed *= Math.exp(-dt * 11) } if (!this.presses.size) this.voice.flow('rub', this.act?.size && !this.shaking ? Math.min(1, sp * .3) : 0, pan)
    for (const b of this.btn.values()) { const g = (b.on || b.latched) ? 1 : 0; if (Math.abs(g - b.x) > .001 || Math.abs(b.v) > .01) { b.v += ((g - b.x) * 1500 - b.v * 52) * dt; b.x += b.v * dt; live = true } for (const [m, p, sy, py] of b.m) if (this.kind === 'pop') { const f = 1 - .84 * Math.min(1, Math.max(0, b.x)); m.scale.y = sy * f; m.position.y = py + (p.y - py) * f } else m.position.copy(p).addScaledVector(b.ax, b.x * b.tr) }
    for (const p of this.spins) { const u = p.userData; if (!u.held) u.a += u.w * dt; const fr = this.it.mat === 'spinner' ? .22 : 2.4; u.w *= Math.exp(-dt * fr); if (this.it.mat === 'dial' && !u.held) { u.w += (-u.a * 26 - u.w * 5) * dt } const st = this.it.mat === 'dial' ? .52 : this.it.mat === 'musicbox' ? .5 : .55; if (Math.abs(u.a - (u.c || 0)) > st) { u.c = u.a; if (Math.abs(u.w) > .5 || u.held) { if (this.it.tune) { const song = [0, 4, 7, 12, 7, 4, 5, 9, 12, 9, 5, 2, 7, 11, 14, 11, 7, 4]; this.voice.hit('note', { semi: song[this.si = ((this.si ?? -1) + 1) % song.length], g: .85 }) } else this.voice.hit('click', { g: Math.min(.8, .2 + Math.abs(u.w) * .04) }) } } this.voice.flow('spin', Math.min(1, Math.abs(u.w) * (this.it.mat === 'spinner' ? .03 : .12)), 0); p.quaternion.setFromAxisAngle(u.ax, u.a); if (Math.abs(u.w) > .03 || u.held) live = true }
    for (const h of this.hinges) { const u = h.userData; if (Math.abs(u.k - u.a) > .001) { u.a += (u.k - u.a) * (1 - Math.exp(-dt * 26)); live = true } h.quaternion.setFromAxisAngle(u.ax, u.ang * u.a) }
    if (this.swing) { live = true; const s = this.swing; s.ph += dt * 5.2; s.a *= Math.exp(-dt * .09); const c = Math.cos(s.ph), was = s.c ?? 1; if (was * c < 0) this.voice.hit('click', { g: s.a, pan: c > 0 ? -.3 : .3 }); s.c = c; for (const b of this.btn.values()) { const L = b.i === 0 ? Math.max(0, s.side ? -c : c) : b.i === 4 ? Math.max(0, s.side ? c : -c) : 0; for (const [m, p] of b.m) { const a = L * s.a * .7; m.position.copy(p); m.position.x += (b.i === 0 ? -1 : 1) * Math.sin(a) * .8; m.position.y += (1 - Math.cos(a)) * .8 } } if (s.a < .05) this.swing = null }
    // carried by the hand: a loose spring, contents rattle on every change of direction
    const pv = tmp2.copy(this.pv); this.pv.addScaledVector(tmp.copy(this.goal).sub(this.pos), 190 * dt).multiplyScalar(Math.exp(-dt * 11)); this.pos.addScaledVector(this.pv, dt); const jerk = pv.sub(this.pv).length() / dt; if (this.pos.lengthSq() > 1e-6 || this.pv.lengthSq() > 1e-5) live = true
    if (this.kind === 'shake') { this.sh = Math.max((this.sh || 0) * Math.exp(-dt * 9), jerk); if (jerk > 7 && now - (this.ls || 0) > 95) { this.ls = now; this.voice.hit(this.voice.has('shake') ? 'shake' : 'poke', { pan: this.pan(this.pos), g: Math.min(1, .25 + jerk * .035) }); } this.voice.flow('pour', Math.min(1, Math.abs(this.pos.x) * 2.2 + this.pv.length() * .15), this.pan(this.pos)) }
    T.vx += (-T.x * 160 - T.vx * 9) * dt; T.vz += (-T.z * 160 - T.vz * 9) * dt; T.x += T.vx * dt; T.z += T.vz * dt; if (Math.abs(T.x) + Math.abs(T.z) + Math.abs(T.vx) * .1 + Math.abs(T.vz) * .1 > .002) live = true
    this.body.position.copy(this.pos); this.body.rotation.set(T.x * .35 + this.pos.y * -.25 * 0, 0, T.z * .35 - this.pos.x * .7)
    if (this.kind === 'flip') { this.fa = (this.fa || 0) + ((this.turned ? Math.PI : 0) - (this.fa || 0)) * (1 - Math.exp(-dt * 7)); const h = this.size.y / 2; this.body.rotation.z += this.fa; this.body.position.x += Math.sin(this.fa) * h; this.body.position.y += h - Math.cos(this.fa) * h; if (Math.abs((this.turned ? Math.PI : 0) - this.fa) > .002) live = true }
    if (this.pour > 0) { this.pour -= dt; live = true; this.voice.flow('pour', Math.min(1, this.pour * .6), 0) }
    if (this.humming) { this.voice.flow('hum', .55 + (this.act?.size ? Math.min(.45, sp * .3) : 0), pan); this.body.position.x += rnd(-.003, .003); live = true } else if (this.voice.has('hum')) this.voice.flow('hum', 0)
    if (this.ringing > .003) { this.ringing *= Math.exp(-dt * (this.act?.size ? .7 : 1.4)); this.voice.sing(this.ringing); live = true } else if (this.it.mat === 'bowl') this.voice.sing(0)
    return live
  }
  reset() { super.reset(); this.swing = null; let any = false; for (const b of this.btn.values()) { any ||= b.latched; b.latched = b.on = false } if (any) this.voice.hit('up'); for (const p of this.spins) { p.userData.a = p.userData.w = 0 } this.humming = false }
}

export function makeToy(it, scene) {
  if (it.set === 'crispy' || it.kind === 'crack') return new Crispy(it, scene)
  if (it.set === 'frost' || it.set === 'glass') return new Tangle(it, scene)
  return it.set === 'asmr' ? new Prop(it, scene) : new Squish(it, scene)
}
