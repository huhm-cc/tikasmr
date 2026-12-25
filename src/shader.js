// Adds three things to Blender's exported materials: soft-body deformation,
// baked occlusion, and triplanar micro texture (no UVs needed).
import * as THREE from 'three'

export const TOUCHES = 6

export const field = {
  uN: { value: 0 },
  uP: { value: Array.from({ length: TOUCHES }, () => new THREE.Vector3()) },
  uA: { value: Array.from({ length: TOUCHES }, () => new THREE.Vector3(0, 0, -1)) },
  uS: { value: Array.from({ length: TOUCHES }, () => new THREE.Vector3()) },
  uD: { value: Array.from({ length: TOUCHES }, () => new THREE.Vector2(0, .4)) },
  uWind: { value: new THREE.Vector3() },
  uKey: { value: new THREE.Vector3(-.5, .75, .45).normalize() },
}

const DEFORM = /* glsl */`
uniform int uN;
uniform vec3 uP[${TOUCHES}], uA[${TOUCHES}], uS[${TOUCHES}];
uniform vec2 uD[${TOUCHES}];
uniform vec3 uWind;
float dentAt(vec3 p){ float a=0.; for(int i=0;i<6;i++){ if(i>=uN) break; vec3 q=p-uP[i]; float t=dot(q,uA[i]); vec3 r=q-t*uA[i]; a+=max(uD[i].x,0.)*exp(-dot(r,r)/(uD[i].y*uD[i].y)*1.7)*exp(-max(t,0.)*1.6/(uD[i].y+.4)); } return clamp(a*1.55,0.,.62); }
vec3 soft(vec3 p){
  vec3 d = vec3(0.);
  for(int i=0;i<${TOUCHES};i++){
    if(i>=uN) break;
    float D=uD[i].x, R=uD[i].y;
    vec3 q=p-uP[i]; float t=dot(q,uA[i]); vec3 r=q-t*uA[i]; float r2=dot(r,r)/(R*R);
    float f=exp(-r2), near=exp(-max(t,0.)*1.05/(R+.5));
    d+=uA[i]*D*f*near;
    d-=uA[i]*D*.3*exp(-r2*.5)*smoothstep(.5,1.7,t);
    float b=r2*exp(-r2*.52);
    d+=r/(length(r)+1e-4)*D*.42*b*exp(-abs(t-.25)*1.1);
    d+=uS[i]*exp(-r2*.6)*near;
  }
  vec3 o=p+d; if(p.y>=0.) o.y=max(o.y,0.);
  return o;
}`

// same maths on the CPU, for shards and stickers riding on the soft body
const _q = new THREE.Vector3(), _r = new THREE.Vector3()
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }
export function softCPU(p, out) {
  let dx = 0, dy = 0, dz = 0
  for (let i = 0; i < field.uN.value; i++) {
    const D = field.uD.value[i].x, R = field.uD.value[i].y, A = field.uA.value[i], S = field.uS.value[i]
    _q.copy(p).sub(field.uP.value[i]); const t = _q.dot(A); _r.copy(_q).addScaledVector(A, -t)
    const r2 = _r.lengthSq() / (R * R), f = Math.exp(-r2), n = Math.exp(-Math.max(t, 0) * 1.05 / (R + .5))
    const a = D * f * n - D * .3 * Math.exp(-r2 * .5) * ss(.5, 1.7, t)
    const b = D * .42 * r2 * Math.exp(-r2 * .52) * Math.exp(-Math.abs(t - .25) * 1.1) / (_r.length() + 1e-4)
    const s = Math.exp(-r2 * .6) * n
    dx += A.x * a + _r.x * b + S.x * s; dy += A.y * a + _r.y * b + S.y * s; dz += A.z * a + _r.z * b + S.z * s
  }
  return out.set(p.x + dx, p.y >= 0 ? Math.max(0, p.y + dy) : p.y + dy, p.z + dz)
}

// ---- tileable micro textures, built on first use ---------------------------
const cache = {}
function height(kind, n) {
  const h = new Float32Array(n * n)
  let seed = 7; for (const c of kind) seed = seed * 31 + c.charCodeAt(0) | 0
  const rnd = () => { seed = seed * 1664525 + 1013904223 | 0; return (seed >>> 0) / 4294967296 }
  const add = (cx, cy, amp) => { // tileable value noise with cx * cy cells
    const g = Float32Array.from({ length: cx * cy }, rnd)
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const u = x / n * cx, v = y / n * cy, i = u | 0, j = v | 0
      let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b)
      const i1 = (i + 1) % cx, j1 = (j + 1) % cy
      h[y * n + x] += amp * ((g[j * cx + i] * (1 - a) + g[j * cx + i1] * a) * (1 - b) + (g[j1 * cx + i] * (1 - a) + g[j1 * cx + i1] * a) * b)
    }
  }
  const cells = (c, fn) => {
    const px = Float32Array.from({ length: c * c }, rnd), py = Float32Array.from({ length: c * c }, rnd)
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const u = x / n * c, v = y / n * c, i = u | 0, j = v | 0; let d1 = 9, d2 = 9
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) {
        const k = ((j + b + c) % c) * c + (i + a + c) % c
        const d = Math.hypot(i + a + px[k] - u, j + b + py[k] - v); if (d < d1) { d2 = d1; d1 = d } else if (d < d2) d2 = d
      }
      h[y * n + x] += fn(d1, d2)
    }
  }
  if (kind === 'fine') { add(128, 128, .6); add(64, 64, .5); add(24, 24, .25) }
  else if (kind === 'grain') { add(8, 8, 1); add(17, 17, .6); add(40, 40, .35); add(90, 90, .2) }
  else if (kind === 'pore') { cells(18, (a) => Math.min(a * 1.7, .8)); add(70, 70, .12) }
  else if (kind === 'crease') { cells(7, (a, b) => Math.min(1, (b - a) * 1.6)); cells(15, (a, b) => Math.min(.5, (b - a) * .8)) }
  else if (kind === 'wood') { add(3, 60, 1); add(6, 128, .6); add(2, 20, .5) }
  else if (kind === 'brush') { add(2, 128, 1); add(4, 90, .5) }
  else if (kind === 'weave') { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * 24, v = y / n * 24, k = ((u | 0) + (v | 0)) % 2; h[y * n + x] = k ? Math.sin(Math.PI * (u % 1)) : Math.sin(Math.PI * (v % 1)) } add(90, 90, .3) }
  return h
}
export function micro(kind) {
  if (cache[kind]) return cache[kind]
  const n = 256, h = height(kind, n), d = new Uint8Array(n * n * 4)
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const i = y * n + x
    const dx = h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n], dy = h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]
    d[i * 4] = Math.max(0, Math.min(255, 128 - dx * 200)); d[i * 4 + 1] = Math.max(0, Math.min(255, 128 - dy * 200)); d[i * 4 + 2] = Math.max(0, Math.min(255, h[i] * 110)); d[i * 4 + 3] = 255
  }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true
  return cache[kind] = t
}

// kind: [micro texture, tiles per unit, strength, glow through the body]
const LOOK = {
  mochi: ['fine', 2.2, .16, .5], powder: ['fine', 2.4, .34, .35], silicone: ['fine', 1.6, .07, .45], gloss: ['fine', 1, .03, .4], jelly: [null, 1, 0, .5], gel: ['grain', .5, .03, .6],
  bread: ['grain', 1.3, .4, .3], sponge: ['pore', 1.3, .8, .25], foam: ['fine', 1.6, .55, .3], fuzz: ['fine', 3, .7, .3], skin: ['pore', 2.4, .22, .35], ink: [null, 1, 0, 0],
  plaster: ['grain', 1.6, .34, .1], chalk: ['fine', 2, .55, .1], wax: ['grain', .7, .12, .5], choco: ['grain', .6, .1, .12], sugar: ['grain', .5, .04, .4], glaze: ['grain', .6, .08, .2],
  ice: ['grain', .7, .22, .4], eggshell: ['pore', 2.6, .16, .2], mud: ['grain', 1.2, .75, 0], crumb: ['grain', 1.7, 1, .15], frost: ['fine', 3, .3, .55], glass: [null, 1, 0, 0], cglass: [null, 1, 0, 0],
  metal: ['fine', 1, .015, 0], brushed: ['brush', 1, .3, 0], gold: ['grain', .8, .08, 0], foil: ['crease', 1, .8, 0], plastic: ['fine', 2, .06, .12], matte: ['fine', 2.4, .14, .05], rubber: ['fine', 2, .2, .05],
  ceramic: ['grain', .4, .03, .12], bisque: ['fine', 2, .35, .05], wood: ['wood', .8, .4, 0], lacquer: ['wood', .8, .1, 0], paper: ['fine', 1.6, .3, .2], fabric: ['weave', 1.6, .42, .1], leather: ['pore', 2, .6, .02],
  felt: ['fine', 1.4, .8, .1], bristle: [null, 1, 0, .25], stone: ['grain', 1.2, .6, 0], sand: ['fine', 1.6, 1.3, .1], liquid: [null, 1, 0, 0], emit: [null, 1, 0, 0],
}
// how much light bends in from the room instead of straight through
const BEND = { glass: .62, cglass: .5, liquid: .42, frost: .34, ice: .4, jelly: .38, sugar: .3 }
const THICK = { glass: .22, cglass: .12, liquid: .25, frost: .2, ice: .3, jelly: .3, gel: .3, sugar: .12 }

// Refraction only sees solid things, so where see-through parts sit inside each other one stays refractive (the liquid),
// what floats in it turns solid, and the vessel around it becomes a thin blended shell drawn last.
const SHELL = { 'asmr-056': 'glass', 'asmr-057': 'glass', 'asmr-058': 'cglass', 'asmr-062': 'cglass', 'asmr-064': 'cglass', 'asmr-065': 'jelly', 'asmr-085': 'glass', 'asmr-088': 'glass' }, DEEP = ['liquid', 'glass', 'cglass', 'ice', 'sugar', 'jelly', 'gel']
export function layers(id, root) {
  const by = {}; root.traverse(o => { if (o.isMesh && o.material.transmission > 0) (by[o.material.userData.k] ||= []).push(o) })
  if (by.glass || by.cglass || by.liquid || by.sugar || by.ice || by.jelly) root.traverse(o => { if (o.isMesh) o.material.userData.lit = true }) // the bake treats glass as solid, so what is inside came out too dark
  if (Object.keys(by).length < 2 || id === 'asmr-042') return
  const top = DEEP.find(k => by[k] && k !== SHELL[id])
  for (const [k, l] of Object.entries(by)) for (const o of l) { if (k === SHELL[id]) { o.material.userData.layer = 'shell'; o.renderOrder = 2 } else if (k !== top) o.material.userData.layer = 'solid' }
}

export function dress(m, { deform = true, chunks = null, bristle = false } = {}) {
  const k = m.userData.k || 'matte', [tex, tile, str, glow] = LOOK[k] || LOOK.matte, layer = m.userData.layer || ''
  if (layer) { m.transmission = 0; if (layer === 'shell') { m.transparent = true; m.depthWrite = false; m.roughness = .05 } }
  if (m.transmission > 0) { m.thickness = THICK[k] || .2; m.attenuationColor = new THREE.Color(1, 1, 1); if (k === 'glass') { m.ior = 1.46; m.envMapIntensity = 1.25 } }
  if (k === 'gel') m.transmission = Math.min(m.transmission, .35)
  if (k === 'emit') { m.emissiveIntensity = .9 }
  m.side = m.transmission > 0 || layer === 'shell' ? THREE.FrontSide : THREE.DoubleSide
  if (k === 'ink') { m.clearcoat = .3; m.envMapIntensity = .4 }
  if (m.metalness > .5) m.envMapIntensity = 1.55
  const u = { uTex: { value: tex ? micro(tex) : null }, uTile: { value: tile }, uStr: { value: str }, uGlow: { value: glow } }
  if (chunks) { u.uCh = { value: chunks.tex }; u.uChN = { value: chunks.size } }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, field, u)
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>
attribute float _ao; ${chunks ? 'attribute float _chunk; uniform sampler2D uCh; uniform float uChN;' : ''} ${bristle ? 'attribute float _bend;' : ''}
varying float vAo; varying vec3 vRest, vRestN;
${deform || bristle ? DEFORM : ''}
vec3 qrot(vec4 q, vec3 v){ return v + 2.*cross(q.xyz, cross(q.xyz, v)+q.w*v); }`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
vAo=_ao; vRest=position*vec3(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz),length(modelMatrix[2].xyz)); vRestN=normal;
vec3 gP=(modelMatrix*vec4(position,1.)).xyz, gN=normalize(mat3(modelMatrix)*normal);
${chunks ? `float ci=floor(_chunk*256.); vec4 c0=texture2D(uCh,vec2((ci+.5)/uChN,.17)), c1=texture2D(uCh,vec2((ci+.5)/uChN,.5)), c2=texture2D(uCh,vec2((ci+.5)/uChN,.83));
gP=qrot(c1,(gP-c2.xyz)*c0.w)+c0.xyz; gN=qrot(c1,gN);` : ''}
${bristle ? `{ vec3 d=uWind*_bend; for(int i=0;i<${TOUCHES};i++){ if(i>=uN) break; vec3 q=gP-uP[i]; float w=exp(-dot(q,q)/(uD[i].y*uD[i].y*1.6)); vec3 away=q-uA[i]*dot(q,uA[i]); d+=(uS[i]*1.5+uA[i]*uD[i].x*1.2+away*uD[i].x*1.4)*w*_bend; } gP+=d; }` : ''}
${deform && !chunks && !bristle ? `if(uN>0){ vec3 T=normalize(cross(gN,abs(gN.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.))), Bt=cross(gN,T); vec3 a=soft(gP), b=soft(gP+T*.012), c=soft(gP+Bt*.012); gN=normalize(cross(b-a,c-a)); vAo*=1.-dentAt(gP); gP=a; }` : ''}
#ifndef USE_INSTANCING
objectNormal=inverse(mat3(modelMatrix))*gN; objectNormal=normalize(transpose(mat3(modelMatrix))*gN);
#endif`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
#ifndef USE_INSTANCING
transformed=(inverse(modelMatrix)*vec4(gP,1.)).xyz;
#endif`)
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
uniform sampler2D uTex; uniform float uTile,uStr,uGlow; uniform vec3 uKey; varying float vAo; varying vec3 vRest,vRestN;`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
${tex ? `{ vec3 w=pow(abs(normalize(vRestN)),vec3(4.)); w/=w.x+w.y+w.z; vec3 p=vRest*uTile;
vec2 a=texture2D(uTex,p.zy).xy*2.-1., b=texture2D(uTex,p.xz).xy*2.-1., c=texture2D(uTex,p.xy).xy*2.-1.;
vec3 o=vec3(0.,a.y,a.x)*w.x+vec3(b.x,0.,b.y)*w.y+vec3(c.x,c.y,0.)*w.z;
normal=normalize(normal+(viewMatrix*vec4(o,0.)).xyz*uStr*faceDirection); }` : ''}`)
      .replace('#include <transmission_fragment>', `#include <transmission_fragment>
${BEND[k] && m.transmission > 0 ? `
#if defined(USE_TRANSMISSION) && defined(ENVMAP_TYPE_PMREM)
{ vec3 vd=normalize(vViewPosition), rv=refract(-vd,normal,.68), rd=normalize((vec4(rv,0.)*viewMatrix).xyz), rb=normalize((vec4(reflect(rv,normal),0.)*viewMatrix).xyz);
  float nv=clamp(dot(vd,normal),0.,1.), rim=pow(1.-nv,${k === 'frost' ? '1.9' : '1.35'}), mip=roughnessToMip(clamp(roughness*1.1,.02,1.));
  vec3 c=diffuseColor.rgb, room=textureLod(envMap,envMapRotation*rd,mip).rgb*envMapIntensity, back=textureLod(envMap,envMapRotation*rb,mip).rgb*envMapIntensity;
  // clear in the middle, colour gathers where the glass is deep
  totalDiffuse=mix(totalDiffuse/max(c,vec3(.18))*mix(vec3(1.),c,${k === 'frost' ? '.92' : '.6'}),totalDiffuse,smoothstep(0.,.6,rim));
  float w=${BEND[k].toFixed(2)}*smoothstep(.1,.85,rim);
  totalDiffuse=mix(totalDiffuse,pow(room,vec3(1.5))*1.2*mix(c,c*c,rim*.7),w);
  totalDiffuse+=min(pow(back,vec3(2.2)),vec3(3.))*c*${k === 'frost' ? '.05' : '.16'}*(1.-w); }
#endif` : ''}`)
      .replace('#include <opaque_fragment>', `${layer === 'shell' ? `
#ifdef ENVMAP_TYPE_PMREM
{ vec3 vd=normalize(vViewPosition), rd=normalize((vec4(refract(-vd,normal,.68),0.)*viewMatrix).xyz), c=diffuseColor.rgb;
  float rim=pow(1.-clamp(dot(vd,normal),0.,1.),2.2), hi=max(c.r,max(c.g,c.b)), sat=1.-min(c.r,min(c.g,c.b))/max(hi,.01);
  float a=clamp(.05+.6*sat+.55*rim,0.,.92), sp=clamp(max(totalSpecular.r,max(totalSpecular.g,totalSpecular.b)),0.,1.), al=clamp(a+sp*(1.-a),.001,1.);
  vec3 room=pow(textureLod(envMap,envMapRotation*rd,1.).rgb*envMapIntensity,vec3(1.4));
  outgoingLight=(mix(c,room*c,.55+.35*rim)*a+totalSpecular)/al; diffuseColor.a=al; }
#endif` : ''}
if(any(isnan(outgoingLight))||any(isinf(outgoingLight))) outgoingLight=diffuseColor.rgb; // some GPUs lose a pixel here and it spreads as a black patch
outgoingLight=clamp(outgoingLight,0.,60.);
#include <opaque_fragment>`)
      .replace('#include <aomap_fragment>', `
float ao=mix(${m.userData.lit ? '.66' : '.1'},1.,vAo);
reflectedLight.indirectDiffuse*=ao; reflectedLight.directDiffuse*=mix(1.,ao,.5);
reflectedLight.indirectSpecular*=mix(ao*ao,1.,.25); reflectedLight.directSpecular*=ao;
#ifdef USE_SHEEN
sheenSpecularIndirect*=ao;
#endif
{ vec3 L=normalize((viewMatrix*vec4(uKey,0.)).xyz); float nl=dot(normal,L); float wrap=clamp((nl+.55)/1.55,0.,1.)-clamp(nl,0.,1.);
  float back=pow(clamp(dot(normalize(vViewPosition),-normalize(L+normal*.35)),0.,1.),3.);
  vec3 warm=pow(diffuseColor.rgb,vec3(.82,1.02,1.06)); reflectedLight.directDiffuse+=warm*uGlow*(wrap*.85+back*.35)*mix(.45,1.,vAo); }`)
  }
  m.customProgramCacheKey = () => [k, tex, deform, !!chunks, bristle, layer, !!m.userData.lit].join()
  return m
}
