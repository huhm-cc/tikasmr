// A closed ring of quarter arcs joined by swivel joints, posed by its joint angles.
// Local frame: starts at the origin heading +Y, bends toward +X, ends at (1,1,0) heading +X.
import { Matrix4, Vector3, Quaternion } from 'three'

const E = new Matrix4().set(0, 1, 0, 1, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1)
const _m = new Matrix4(), _v = new Vector3(), _w = new Vector3(), _x = new Vector3(), _q = new Quaternion()
export const MID = [.16, .5, .84].map(u => { const t = u * Math.PI / 2; return new Vector3(1 - Math.cos(t), Math.sin(t), 0) })

// solve A x = b in place, A symmetric positive definite n x n
function solve(A, b, n) {
  for (let i = 0; i < n; i++) {
    const p = A[i * n + i]
    for (let r = i + 1; r < n; r++) { const f = A[r * n + i] / p; if (f) { for (let c = i; c < n; c++) A[r * n + c] -= f * A[i * n + c]; b[r] -= f * b[i] } }
  }
  for (let i = n - 1; i >= 0; i--) { let s = b[i]; for (let c = i + 1; c < n; c++) s -= A[i * n + c] * b[c]; b[i] = s / A[i * n + i] }
  return b
}

export class Chain {
  constructor(angles, k) {
    this.n = angles.length; this.th = Float64Array.from(angles); this.vel = new Float64Array(this.n); this.k = k
    this.fr = Array.from({ length: this.n + 1 }, () => new Matrix4()); this.root = 0
    this.base = new Matrix4() // world frame of segment `root`, unit scale
    this.grab = null; this.turn = new Float64Array(this.n)
    this.forward()
  }
  forward() { // frames of segments root, root+1 ... in world, ending with the frame that must coincide with root
    const n = this.n; this.fr[this.root].copy(this.base); let prev = this.base
    for (let i = 0; i < n; i++) {
      const s = (this.root + i) % n, t = i === n - 1 ? this.fr[n] : this.fr[(s + 1) % n]
      t.copy(prev).multiply(E).multiply(_m.makeRotationY(this.th[s])); prev = t
    }
  }
  reroot(r) { if (r === this.root) return; this.base.copy(this.fr[r]); this.root = r; this.forward() }
  point(seg, local, out) { return out.copy(local).applyMatrix4(this.fr[seg]) }

  // one relaxation step; target pulls the grabbed point, clearance keeps the tube from passing through itself
  step(dt, radius) {
    const { n, th, vel, fr } = this, g = this.grab, rows = g ? 9 : 6
    const damp = Math.exp(-dt * (g ? 14 : 5)); let moved = 0
    const want = new Float64Array(n)
    for (let i = 0; i < n; i++) { vel[i] *= damp; want[i] = vel[i] * dt }
    // joint axes and positions in chain order
    const ax = [], jp = []
    for (let i = 0; i < n; i++) { const s = (this.root + i) % n, f = fr[s].elements; ax.push(new Vector3(f[0], f[1], f[2])); jp.push(new Vector3(1, 1, 0).applyMatrix4(fr[s])) }
    // clearance
    const pts = []
    for (let i = 0; i < n; i++) for (const m of MID) pts.push([i, _v.copy(m).applyMatrix4(fr[(this.root + i) % n]).clone()])
    const lim = radius * 2.06
    for (let a = 0; a < pts.length; a++) for (let b = a + 1; b < pts.length; b++) {
      const [ia, pa] = pts[a], [ib, pb] = pts[b]; if (ib - ia < 2 || ia + n - ib < 2) continue
      const dx = pb.x - pa.x; if (dx > lim || dx < -lim) continue
      _w.copy(pb).sub(pa); const d = _w.length(); if (d >= lim || d < 1e-4) continue
      _w.multiplyScalar((lim - d) * .5 / d)
      for (let j = ia; j < ib; j++) { _x.copy(pb).sub(jp[j]); const c = _x.cross(_w); want[j] += -(ax[j].dot(c)) * -.35 }
    }
    const J = new Float64Array(rows * n), e = new Float64Array(rows)
    for (let it = 0; it < 3; it++) {
      const end = fr[n].elements, b0 = this.base.elements
      const px = end[12], py = end[13], pz = end[14]
      e[0] = b0[12] - px; e[1] = b0[13] - py; e[2] = b0[14] - pz
      // rotation error: end -> base
      let rx = 0, ry = 0, rz = 0
      for (let c = 0; c < 3; c++) { const a = c * 4; rx += end[a + 1] * b0[a + 2] - end[a + 2] * b0[a + 1]; ry += end[a + 2] * b0[a] - end[a] * b0[a + 2]; rz += end[a] * b0[a + 1] - end[a + 1] * b0[a] }
      e[3] = rx / 2; e[4] = ry / 2; e[5] = rz / 2
      let gi = -1
      if (g) { gi = (g.seg - this.root + n) % n; this.point(g.seg, g.local, _v); e[6] = g.target.x - _v.x; e[7] = g.target.y - _v.y; e[8] = g.target.z - _v.z; const l = Math.hypot(e[6], e[7], e[8]), m = .22; if (l > m) { e[6] *= m / l; e[7] *= m / l; e[8] *= m / l } }
      for (let i = 0; i < n; i++) {
        const s = (this.root + i) % n, f = fr[s].elements, zx = f[0], zy = f[1], zz = f[2] // joint axis = segment end heading (+X)
        _w.set(1, 1, 0).applyMatrix4(fr[s])
        const lx = px - _w.x, ly = py - _w.y, lz = pz - _w.z
        J[i] = zy * lz - zz * ly; J[n + i] = zz * lx - zx * lz; J[2 * n + i] = zx * ly - zy * lx; J[3 * n + i] = zx; J[4 * n + i] = zy; J[5 * n + i] = zz
        if (g) { const on = i < gi ? 1 : 0, gx = _v.x - _w.x, gy = _v.y - _w.y, gz = _v.z - _w.z; J[6 * n + i] = on * (zy * gz - zz * gy); J[7 * n + i] = on * (zz * gx - zx * gz); J[8 * n + i] = on * (zx * gy - zy * gx) }
      }
      const A = new Float64Array(rows * rows), b = new Float64Array(rows)
      for (let r = 0; r < rows; r++) {
        for (let c = r; c < rows; c++) { let v = 0; for (let i = 0; i < n; i++) v += J[r * n + i] * J[c * n + i]; A[r * rows + c] = A[c * rows + r] = v }
        A[r * rows + r] += r < 6 ? 2e-4 : .05
        let v = e[r] * (r < 6 ? 1 : .7); if (it === 0) for (let i = 0; i < n; i++) v -= J[r * n + i] * want[i]; b[r] = v
      }
      solve(A, b, rows)
      for (let i = 0; i < n; i++) {
        let d = it === 0 ? want[i] : 0; for (let r = 0; r < rows; r++) d += J[r * n + i] * b[r]
        d = Math.max(-.22, Math.min(.22, d)); const s = (this.root + i) % n; th[s] += d; this.turn[s] += d; moved += Math.abs(d)
        if (it === 0) vel[i] = 0; vel[i] += d / dt
      }
      this.forward()
    }
    for (let i = 0; i < n; i++) vel[i] = Math.max(-9, Math.min(9, vel[i]))
    return moved
  }
  centroid(out) { out.set(0, 0, 0); for (let i = 0; i < this.n; i++) out.add(_v.copy(MID[1]).applyMatrix4(this.fr[i])); return out.multiplyScalar(1 / this.n) }
  shift(v) { this.base.elements[12] += v.x; this.base.elements[13] += v.y; this.base.elements[14] += v.z; this.forward() }
}
