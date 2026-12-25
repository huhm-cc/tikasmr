import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { makeToy } from './toys.js'
import { audio } from './audio.js'

const FOV = 24, rad = Math.PI / 180, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z)
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)

function studio(r, flags) { // soft boxes in a grey room, baked to an environment map
  const s = new THREE.Scene(), box = (w, h, x, y, z, i, c = '#ffffff') => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m) }
  const room = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){float t=p.y*.5+.5;gl_FragColor=vec4(mix(vec3(.34,.34,.35),vec3(.9,.91,.94),smoothstep(.15,.95,t)),1.);}' })); s.add(room)
  box(7, 6, -7, 9, 6, 6.5, '#fff8f0'); box(2, 8, 10, 3, 1, 4.5, '#f2f6ff'); box(8, 2.4, 1, 7, -10, 5.5); box(5, 1.2, 0, 2.2, 12, 1.1)
  if (flags) { box(3, 14, -11, 0, -1, .015); box(3, 14, 11, -2, 2, .02); box(16, 2.6, 0, -6, 9, .03); box(1.6, 12, -4, 2, -11, .02); box(1.2, 12, 6, 0, -10, .02); box(9, 1.2, 0, 11, 2, .03) } // black flags draw the edges of glass and metal
  const p = new THREE.PMREMGenerator(r), t = p.fromScene(s, .02).texture; p.dispose(); return t
}

export class Stage {
  constructor(canvas, hooks) {
    this.c = canvas; this.on = hooks; this.az = 0; this.el = 16; this.taz = 0; this.tel = 16; this.zoom = 1; this.tz = 1; this.top = 0; this.bottom = 0; this.ptr = new Map(); this.ray = new THREE.Raycaster(); this.idle = 0; this.slow = 0
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = .96; this.dpr = Math.min(devicePixelRatio || 1, 2)
    this.scene = new THREE.Scene(); this.scene.environment = studio(r); this.env2 = studio(r, true); this.scene.environmentIntensity = .82; this.scene.background = new THREE.Color('#f2f2f3')
    this.cam = new THREE.PerspectiveCamera(FOV, 1, .1, 60)
    const k = new THREE.DirectionalLight('#fff4e8', 1.7); k.position.set(-3, 5, 3.4); const rim = new THREE.DirectionalLight('#eef3ff', .8); rim.position.set(2, 3, -4); this.scene.add(k, rim); this.shadowSetup(); this.bind(); this.resize(); addEventListener('resize', () => this.resize())
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = true }); canvas.addEventListener('webglcontextrestored', () => { this.lost = false; this.kick() })
  }
  shadowSetup() {
    const n = 256, o = { depthBuffer: true }; this.sa = new THREE.WebGLRenderTarget(n, n, o); this.sb = new THREE.WebGLRenderTarget(n, n, { depthBuffer: false }); this.scam = new THREE.OrthographicCamera(-1.9, 1.9, 1.9, -1.9, 0, 1.6); this.scam.position.y = -.02; this.scam.lookAt(0, 1, 0)
    this.depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, blending: THREE.NoBlending, vertexShader: `varying float z; void main(){ vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
p=instanceMatrix*p;
#endif
p=modelViewMatrix*p; z=-p.z; gl_Position=projectionMatrix*p; }`, fragmentShader: 'varying float z; void main(){ float a=clamp(1.-z/1.35,0.,1.); gl_FragColor=vec4(a*a,0.,0.,1.); }' })
    const q = this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { t: { value: null }, d: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform sampler2D t;uniform vec2 d;varying vec2 u;void main(){float s=0.,w=0.;for(int i=-7;i<=7;i++){float g=exp(-float(i*i)/18.);s+=g*texture2D(t,u+d*float(i)).r;w+=g;}gl_FragColor=vec4(s/w,0.,0.,1.);}', depthTest: false, depthWrite: false })); q.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(q)
    this.floor = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 3.8), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: this.sa.texture }, k: { value: .5 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D t;uniform float k;varying vec2 u;void main(){float s=texture2D(t,vec2(u.x,u.y)).r;vec2 e=smoothstep(vec2(0.),vec2(.12),u)*smoothstep(vec2(1.),vec2(.88),u);gl_FragColor=vec4(0.,0.,0.,s*k*e.x*e.y);}' })); this.floor.rotation.x = -Math.PI / 2; this.floor.position.y = .001; this.floor.renderOrder = -1; this.scene.add(this.floor)
  }
  shadow() {
    const { r, scene } = this, bg = scene.background, env = scene.environment; this.floor.visible = false; scene.background = null; scene.environment = null; scene.overrideMaterial = this.depth; const cc = new THREE.Color(), ca = r.getClearAlpha(); r.getClearColor(cc); r.setClearColor(0, 1)
    r.setRenderTarget(this.sa); r.clear(); r.render(scene, this.scam); scene.overrideMaterial = null; const m = this.quad.material
    for (const s of [1.6, .8]) { m.uniforms.t.value = this.sa.texture; m.uniforms.d.value.set(s / 256, 0); r.setRenderTarget(this.sb); r.render(this.qs, this.cam); m.uniforms.t.value = this.sb.texture; m.uniforms.d.value.set(0, s / 256); r.setRenderTarget(this.sa); r.render(this.qs, this.cam) }
    r.setRenderTarget(null); r.setClearColor(cc, ca); scene.background = bg; scene.environment = env; this.floor.visible = true
  }
  theme(bg, dark) { this.scene.background.set(bg); this.dark = dark; this.floor.material.uniforms.k.value = dark ? .75 : .42; this.scene.environmentIntensity = dark ? .66 : .82; this.kick() }
  insets(top, bottom) { this.top = top; this.bottom = bottom; this.resize() }
  resize() { const w = this.c.clientWidth || innerWidth, h = this.c.clientHeight || innerHeight; this.w = w; this.h = h; this.r.setPixelRatio(this.dpr); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.frame(); this.kick() }
  get box() { const h = Math.max(120, this.h - this.top - this.bottom); return { s: Math.min(this.w, h), h, y: this.top + h / 2 } }
  frame() {
    const { h, y } = this.box, t = Math.tan(FOV * rad / 2), [x, Y, z] = this.sz || [2, 2, 2], e = (this.home || 16) * rad, wide = Math.max(x, z * .8), tall = Y * Math.cos(e) + Math.max(z, x * .5) * Math.sin(Math.abs(e))
    this.dist = Math.max(tall / 2 / (t * h / this.h * .92), wide / 2 / (t * this.w / this.h * .86)) + z * .5
    this.cam.setViewOffset(this.w, this.h, 0, this.h / 2 - y, this.w, this.h); this.cam.updateProjectionMatrix()
  }
  fit(it) { const b = it.box, sz = this.sz = [b[1][0] - b[0][0], b[1][2] - b[0][2], b[1][1] - b[0][1]]; this.mid = V(0, sz[1] / 2, 0); this.home = it.el ?? 16; this.frame() }
  // pixel size of the thumbnail square that lines up with the framed object
  ghost(it) { this.fit(it); const r = Math.hypot(...this.sz) / 2 * ({ frost: .9, glass: .9, crispy: .95, asmr: .92 }[it.set] || .84); return r * 1.02 / Math.cos(12 * rad) * 2 * this.h / (2 * Math.tan(FOV * rad / 2) * this.dist) }
  async load(it, v) {
    const token = this.token = {}; this.clear(); let g
    try { g = await loader.loadAsync(`/m/${it.id}.glb?v=${v}`) } catch (e) { if (this.token === token) this.on.fail?.(it); return }
    if (this.token !== token) { g.scene.traverse(o => o.geometry?.dispose()); return }
    this.fit(it)
    this.az = this.taz = it.az || 0; this.el = this.tel = it.el ?? 16; this.zoom = 1.06; this.tz = 1; this.frame()
    const t = this.toy = makeToy(it, g.scene); t.gloss(this.env2); t.voice.felt = n => { if (/crack|crunch|click|poke|note/.test(n) && [...this.ptr.keys()].some(k => typeof k === 'number')) this.on.buzz?.(n) }; t.onShed = () => this.on.shed?.(); this.scene.add(t.group); this.floor.material.uniforms.k.value = (this.dark ? .75 : .42) * (it.set === 'glass' ? .4 : 1); this.kick(); if (audio.ctx) setTimeout(() => t.voice.warm(['poke', 'press', 'crack', 'click']), 60); this.on.ready?.(it)
  }
  clear() { if (this.toy) { this.scene.remove(this.toy.group); this.toy.dispose(); this.toy = null } this.ptr.clear(); this.kick() }
  kick() { this.idle = 0; if (!this.raf) { this.last = performance.now(); this.raf = requestAnimationFrame(t => this.tick(t)) } }
  tick(now) {
    this.raf = 0; if (this.lost) return; const dt = Math.min(.04, Math.max(.001, (now - this.last) / 1000)), gap = now - this.last; this.last = now; let live = false
    const e = 1 - Math.exp(-dt * 9); if (Math.abs(this.taz - this.az) + Math.abs(this.tel - this.el) + Math.abs(this.tz - this.zoom) * 40 > .02) live = true; this.az += (this.taz - this.az) * e; this.el += (this.tel - this.el) * e; this.zoom += (this.tz - this.zoom) * e
    if (this.toy) { const n = dt > .02 ? 2 : 1; for (let i = 0; i < n; i++) live = this.toy.update(dt / n, now) || live } if (this.auto?.(now, dt)) live = true
    const a = this.az * rad, l = this.el * rad, d = this.dist * this.zoom, m = this.mid || V(0, .8, 0); this.cam.position.set(m.x + Math.sin(a) * Math.cos(l) * d, m.y + Math.sin(l) * d, m.z + Math.cos(a) * Math.cos(l) * d); this.cam.lookAt(m)
    this.shadow(); this.r.render(this.scene, this.cam); this.on.frame?.(now)
    if (live || this.ptr.size) { this.idle = 0; if (gap < 200) { this.slow = this.slow * .92 + gap * .08; if (this.slow > 27 && this.dpr > .8 && ++this.sc > 24) { this.dpr = Math.max(.8, this.dpr * .8); this.sc = 0; this.slow = 16; this.resize() } else if (this.slow <= 27) this.sc = 0 } }
    if (++this.idle < 14) this.raf = requestAnimationFrame(t => this.tick(t)); else this.slow = 16
  }
  toRay(x, y) { const b = this.c.getBoundingClientRect(); this.cam.updateMatrixWorld(); this.ray.setFromCamera({ x: (x - b.left) / b.width * 2 - 1, y: 1 - (y - b.top) / b.height * 2 }, this.cam); return this.ray.ray }
  touch(id, x, y) { // returns true when something was grabbed
    if (!this.toy) return false; const r = this.toRay(x, y).clone(), h = this.toy.pick(r); if (!h) return false
    this.toy.down(id, h, r); this.ptr.set(id, { plane: new THREE.Plane().setFromNormalAndCoplanarPoint(this.cam.getWorldDirection(V()), h.p), t: performance.now(), n: 0 }); this.kick(); return true
  }
  drag(id, x, y) {
    const p = this.ptr.get(id); if (!p?.plane || !this.toy) return; const r = this.toRay(x, y).clone(), q = r.intersectPlane(p.plane, V()); if (!q) return; const now = performance.now(), dt = (now - p.t) / 1000; p.t = now
    const want = this.toy.kind === 'press' || this.toy.kind === 'pop' || this.toy.slide; let hit = null; if (want && ++p.n % 2 === 0) hit = this.toy.pick(r)
    this.toy.move(id, q, dt, r, hit); if (this.toy.slide && hit) this.toy.slide(id, hit); this.kick()
  }
  release(id) { const p = this.ptr.get(id); this.ptr.delete(id); if (p?.plane && this.toy) this.toy.up(id); this.kick() }
  bind() {
    const c = this.c, spin = new Map(); let pinch = 0
    const lift = e => { if (spin.delete(e.pointerId)) { pinch = 0; this.kick() } this.release(e.pointerId) }
    c.addEventListener('pointerdown', e => { if (e.button) return; this.on.touch?.(); c.setPointerCapture(e.pointerId); if (!this.touch(e.pointerId, e.clientX, e.clientY)) spin.set(e.pointerId, [e.clientX, e.clientY]); else this.on.grab?.(); c.classList.add('hold') })
    c.addEventListener('pointermove', e => {
      const s = spin.get(e.pointerId)
      if (s) { if (spin.size === 2) { s[0] = e.clientX; s[1] = e.clientY; const [a, b] = [...spin.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.tz = Math.min(1.7, Math.max(.55, this.tz * pinch / d)); pinch = d } else { this.taz -= (e.clientX - s[0]) * .38; this.tel = Math.min(86, Math.max(-4, this.tel + (e.clientY - s[1]) * .3)); s[0] = e.clientX; s[1] = e.clientY } this.kick() }
      else if (this.ptr.has(e.pointerId)) for (const q of (e.getCoalescedEvents?.() || [e]).slice(-3)) this.drag(e.pointerId, q.clientX, q.clientY)
    })
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) c.addEventListener(n, e => { lift(e); if (!this.ptr.size) c.classList.remove('hold') })
    c.addEventListener('wheel', e => { e.preventDefault(); this.tz = Math.min(1.7, Math.max(.55, this.tz * Math.exp(e.deltaY * .0011))); this.kick() }, { passive: false }); c.addEventListener('contextmenu', e => e.preventDefault())
  }
  // screen position of a random reachable spot on the object
  spot() {
    if (!this.toy) return null; const b = this.box
    if (this.toy.btn?.size) { const list = [...this.toy.btn.values()].filter(x => !x.latched); if (list.length) { const p = list[Math.random() * list.length | 0].m[0][0]; p.geometry.computeBoundingBox(); const q = p.geometry.boundingBox.getCenter(V()).applyMatrix4(p.matrixWorld).project(this.cam); const s = [(q.x + 1) / 2 * this.w, (1 - q.y) / 2 * this.h]; if (this.toy.pick(this.toRay(...s).clone())) return s } }
    for (let i = 0; i < 18; i++) { const a = Math.random() * 6.283, q = Math.sqrt(Math.random()) * b.s * .36, x = this.w / 2 + Math.cos(a) * q, y = b.y + Math.sin(a) * q; if (this.toy.pick(this.toRay(x, y).clone())) return [x, y] } return null
  }
}
