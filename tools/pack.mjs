// build/raw/*.glb + build/png/*.png + build/meta/*.json  ->  public/m, public/t, src/catalog.json
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'
import { dedup, prune, reorder, quantize } from '@gltf-transform/functions'
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'
import sharp from 'sharp'
import fs from 'node:fs'
import path from 'node:path'

const root = path.resolve(import.meta.dirname, '..')
const B = root + '/build'
const only = process.argv.slice(2)
await MeshoptEncoder.ready
await MeshoptDecoder.ready
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder })
io.setLogger?.({ debug() {}, info() {}, warn() {}, error: console.error })

const newer = (a, b) => !fs.existsSync(b) || fs.statSync(a).mtimeMs > fs.statSync(b).mtimeMs

// Thin tubes and beads can come out inside-out. Check every connected piece: winding must agree
// with its normals, and a closed piece must enclose a positive volume.
function faceOutward(d) {
  for (const mesh of d.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const shell = /shell/.test(mesh.getName()) && p.getAttribute('POSITION').getCount() > 6000
    const P = p.getAttribute('POSITION').getArray(), Na = p.getAttribute('NORMAL'), N = Na.getArray(), Ia = p.getIndices(), I = Ia.getArray(), nv = P.length / 3
    if (shell) continue
    const par = new Int32Array(nv).map((_, i) => i), find = a => { while (par[a] !== a) a = par[a] = par[par[a]]; return a }
    const key = new Map(), rep = new Int32Array(nv)
    for (let i = 0; i < nv; i++) { const k = `${Math.round(P[i * 3] * 2e4)},${Math.round(P[i * 3 + 1] * 2e4)},${Math.round(P[i * 3 + 2] * 2e4)}`; const j = key.get(k); if (j === undefined) { key.set(k, i); rep[i] = i } else { rep[i] = j; par[find(i)] = find(j) } }
    for (let t = 0; t < I.length; t += 3) { const a = find(I[t]); par[find(I[t + 1])] = a; par[find(I[t + 2])] = find(a) }
    const C = new Map()
    for (let i = 0; i < nv; i++) { const r = find(i); let c = C.get(r); if (!c) C.set(r, c = { n: 0, x: 0, y: 0, z: 0, agree: 0, vol: 0, area: 0 }); c.n++; c.x += P[i * 3]; c.y += P[i * 3 + 1]; c.z += P[i * 3 + 2] }
    const each = f => { for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2]; f(t, a, b, c, uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx, C.get(find(I[t]))) } }
    each((t, a, b, c, x, y, z, o) => { o.agree += x * (N[a] + N[b] + N[c]) + y * (N[a + 1] + N[b + 1] + N[c + 1]) + z * (N[a + 2] + N[b + 2] + N[c + 2]); o.area += Math.hypot(x, y, z) / 2; o.vol += (x * ((P[a] + P[b] + P[c]) / 3 - o.x / o.n) + y * ((P[a + 1] + P[b + 1] + P[c + 1]) / 3 - o.y / o.n) + z * ((P[a + 2] + P[b + 2] + P[c + 2]) / 3 - o.z / o.n)) / 6 })
    let any = false
    for (const o of C.values()) { o.w = o.agree < 0; if (o.w) o.vol = -o.vol; o.f = o.vol < -.004 * o.area ** 1.5; any ||= o.w || o.f }
    if (!any) continue
    for (let t = 0; t < I.length; t += 3) { const o = C.get(find(I[t])); if (o.w !== o.f) { const k = I[t + 1]; I[t + 1] = I[t + 2]; I[t + 2] = k } }
    const A = p.getAttribute('_AO')?.getArray()
    for (let i = 0; i < nv; i++) if (C.get(find(i)).f) { N[i * 3] *= -1; N[i * 3 + 1] *= -1; N[i * 3 + 2] *= -1; if (A && A[i] < .75) A[i] = .9 }
    Na.setArray(N); Ia.setArray(I); if (A) p.getAttribute('_AO').setArray(A)
  }
}

async function model(id) {
  const src = `${B}/raw/${id}.glb`, out = `${root}/public/m/${id}.glb`
  if (!newer(src, out)) return
  const d = await io.read(src)
  d.setLogger({ debug() {}, info() {}, warn() {}, error: console.error })
  d.getRoot().getAsset().generator = 'Blender 5.3 + TikASMR pipeline'
  faceOutward(d)
  await d.transform(dedup(), prune(), reorder({ encoder: MeshoptEncoder }),
    quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeColor: 8, quantizeGeneric: 12 }))
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER })
  await io.write(out, d)
}

// the shadow catcher leaves a faint veil over the whole floor; keep only the contact shadow
async function thumb(id) {
  const src = `${B}/png/${id}.png`, out = `${root}/public/t/${id}.webp`
  if (!newer(src, out)) return
  const { data, info } = await sharp(src).ensureAlpha().raw().toBuffer({ resolveWithObject: true })
  const { width: w, height: h } = info
  for (let i = 0, p = 0; p < w * h; p++, i += 4) {
    const a = data[i + 3] / 255
    if (a < .97 && data[i] + data[i + 1] + data[i + 2] < 26) {
      const x = p % w, y = (p / w) | 0
      const e = Math.min(x, w - 1 - x, h - 1 - y) / (w * .16)
      const k = Math.max(0, (a - .13) / .87) * Math.min(1, Math.max(0, e))
      data[i] = data[i + 1] = data[i + 2] = 0
      data[i + 3] = Math.round(k * 200)
    }
  }
  await sharp(data, { raw: { width: w, height: h, channels: 4 } }).webp({ quality: 82, alphaQuality: 88, effort: 5 }).toFile(out)
}

const sets = ['squish', 'crispy', 'frost', 'glass', 'asmr']
const cat = [], views = JSON.parse(fs.readFileSync(B + '/views.json'))
for (const s of sets) for (let i = 1; i <= 100; i++) {
  const id = `${s}-${String(i).padStart(3, '0')}`
  const f = `${B}/meta/${id}.json`
  if (!fs.existsSync(f) || !fs.existsSync(`${B}/raw/${id}.glb`)) continue
  const m = JSON.parse(fs.readFileSync(f))
  if (!only.length || only.includes(id)) { await model(id); await thumb(id) }
  const { verts, id: _, ...r } = m
  const [az, el] = views[id] || [0, 46]
  cat.push({ id, set: s, ...r, az, el })
}
fs.writeFileSync(root + '/src/catalog.json', '[\n' + cat.map(c => JSON.stringify(c)).join(',\n') + '\n]\n')
const mb = d => (fs.readdirSync(d).reduce((a, f) => a + fs.statSync(d + '/' + f).size, 0) / 1e6).toFixed(1)
console.log(cat.length, 'items', mb(root + '/public/m'), 'MB models', mb(root + '/public/t'), 'MB thumbs')
