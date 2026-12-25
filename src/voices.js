// Which recordings each thing plays. c: take families cut by tools/sounds.py, r: playback speed, lp: soften, g: level.
// An entry may stack layers. Loops ['l_*', level, lowpass, speed] follow the finger. note: a recorded instrument.
import man from './sounds.json'

const s = (c, r = 1, g = 1, lp = 0) => [{ c: [].concat(c), r, g, lp }]
const mix = (...l) => l.flat()

// ---- squishies -------------------------------------------------------------------
const FEEL = {
  foam: { poke: mix(s('softhit', .9, .5, 2600), s('cloth', 1, .7)), press: s(['squeeze', 'cloth'], .85, .9, 4200), release: s(['cloth', 'rustle'], .75, .45, 3400), rub: ['l_cloth', .55, 3200, .9] },
  cake: { poke: mix(s('softhit', 1, .5, 3000), s('papertowel', .8, .35, 4500)), press: s(['papertowel', 'snow'], .82, .8, 5200), release: s('papertowel', .72, .4, 4000), rub: ['l_towel', .6, 5000, .9] },
  crisp: { poke: mix(s('softhit', 1, .4, 3000), s('snowdry', 1.1, .6)), press: s(['snow', 'snowdry', 'papertowel'], .95, .85, 7500), release: s('snowdry', .85, .4, 5200), rub: ['l_snow', .6, 6500, 1] },
  sticky: { poke: s(['towel', 'squish'], 1.05, .85), press: s(['squish', 'meat', 'slime'], 1, .95), release: s(['meat', 'squish'], 1.15, .65), rub: ['l_wet', .6, 6000, 1.1] },
  jelly: { poke: mix(s('bubble', 1.1, .7), s('towel', 1.2, .4)), press: s(['slime', 'mud', 'meat'], 1.12, .95), release: mix(s('bubble', 1.25, .7), s('meat', 1.3, .35)), rub: ['l_slime', .75, 7000, 1.15] },
  plush: { poke: mix(s('softhit', .85, .5, 1800), s('cloth', .9, .6)), press: s('cloth', .8, .9, 5000), release: s('cloth', .72, .5, 3800), rub: ['l_cloth', .75, 5200, .8] },
  powder: { poke: s('snow', 1.15, .8), press: s('snow', .95, .95), release: s('snow', .8, .5, 5500), rub: ['l_snow', .75, 8000, 1.1] },
}
const FEELS = { '慢回彈': 'foam', '棉花感': 'foam', '奶霜感': 'foam', '蛋白霜': 'cake', '蛋糕體': 'cake', '麵包體': 'cake', '酥軟': 'crisp', '絨布感': 'plush', '絨毛感': 'plush', '砂糖粉感': 'powder', '顆粒感': 'powder', '米粒感': 'crisp', 'Q 彈': 'sticky', '果凍': 'jelly', '布丁': 'jelly', '豆腐': 'jelly', '軟嫩': 'jelly' }

// ---- crispy shells: what breaks, what tinkles down, what the core feels like --------
const sh = (crack, crunch, fall, core = 'foam', poke = s('woodtap', 1.1, .5)) => ({ crack, crunch, fall, poke, press: FEEL[core].press, release: FEEL[core].release, softpoke: FEEL[core].poke, coat: s(['rustle', 'coffee', 'chipbag'], .9, .6), rub: ['l_chips', .3, 7000, .9] })
const glassy = mix(s('crunch', 1.25, .8), s('shard', 1.15, .4))
const SHELL = {
  sugar: sh(glassy, mix(s('crunch', 1.1, .9), s('shard', 1, .5)), s('glasstap', 1.3, .45), 'jelly', s('glasstap', .9, .5)),
  glaze: sh(s(['crunch', 'chipbag'], 1.08, .95), mix(s('crunch', .95, 1), s('chipbag', 1, .4)), s(['stationery', 'gravel'], 1.1, .5), 'cake', s('cup', .9, .45)),
  ice: sh(mix(s('shard', 1.2, .6), s('crunch', 1.35, .6)), mix(s('shard', 1, .7), s('rock', 1.25, .6)), s(['glasstap', 'icecup'], 1.1, .5), 'jelly', s('glasstap', .85, .55)),
  ceramic: sh(mix(s('ceramic', 1.2, .5), s('twig', 1.3, .6)), mix(s('shard', .9, .6), s('ceramic', .95, .5)), s('ceramic', 1.35, .5), 'jelly', s('ceramic', 1, .55)),
  choco: sh(s(['apple', 'brick', 'twig'], .92, 1), mix(s('twig', .8, .9), s('apple', .85, .6)), s('brick', .85, .55), 'foam', s('brick', .8, .5)),
  crumb: sh(s(['crunch', 'chipbag'], 1, 1), mix(s('crunch', .88, 1), s('papertowel', 1, .4)), s(['snowdry', 'gravel'], 1.1, .5), 'cake', s('crunch', 1.2, .4)),
  plaster: sh(s(['twig', 'rock'], 1.15, .9), mix(s('rock', 1, 1), s('gravel', 1, .5)), s(['rock', 'gravel'], 1.3, .5), 'foam', s('woodtap', 1.25, .5)),
  chalk: sh(s(['snowdry', 'twig'], 1.2, .95), mix(s('snowdry', 1, .9), s('rock', 1.2, .5)), s('gravel', 1.3, .5), 'foam', s('stationery', .9, .5)),
  wax: sh(s(['peel', 'apple'], .95, 1), mix(s('peel', .85, 1), s('apple', .85, .7)), s('brick', .8, .4, 5000), 'sticky', s('softhit', 1.2, .6)),
  eggshell: sh(s(['chipbag', 'crunch'], 1.28, .9), mix(s('crunch', 1.2, .9), s('chipbag', 1.1, .6)), s('stationery', 1.2, .45), 'jelly', s('ceramic', 1.4, .4)),
  bisque: sh(mix(s('rock', 1.25, .8), s('ceramic', 1.1, .4)), mix(s('rock', 1, .9), s('ceramic', .9, .5)), s(['ceramic', 'rock'], 1.25, .5), 'foam', s('ceramic', .85, .5)),
  stone: sh(s('rock', .95, 1), mix(s('rock', .8, 1), s('gravel', .9, .6)), s('rock', 1.1, .55), 'jelly', s('rock', 1.2, .5)),
  mud: sh(s(['snowdry', 'rock'], .85, 1), mix(s('rock', .8, .8), s('mud', .8, .5)), s('gravel', .85, .5), 'jelly', s('softhit', .9, .7)),
  wood: sh(s('twig', 1, 1), mix(s('twig', .82, 1), s('nuts', 1, .4)), s(['woodtap', 'nuts'], 1.2, .5), 'foam', s('woodtap', 1, .6)),
  lacquer: sh(s('twig', 1.12, 1), mix(s('twig', .92, 1), s('crunch', .9, .4)), s('woodtap', 1.3, .5), 'cake', s('woodtap', 1.1, .6)),
  sand: sh(s(['snowdry', 'gravel'], .95, 1), mix(s('snowdry', .82, 1), s('coffee', .9, .5)), s('gravel', 1, .45), 'powder', s('snowdry', 1.1, .5)),
  powder: sh(s('snow', 1.1, 1), mix(s('snow', .85, 1), s('snowdry', .9, .5)), s('snowdry', 1.2, .4), 'powder', s('snow', 1.25, .5)),
  gold: sh(mix(s('tin', 1.2, .5), s('chipbag', 1.1, .8)), mix(s('chipbag', .95, 1), s('tin', 1, .5)), s('steel', 1.2, .4), 'foam', s('tin', 1.1, .5)),
  skin: sh(s(['peel', 'twig'], 1.05, 1), mix(s('peel', .9, 1), s('apple', .9, .6)), s('brick', .9, .4), 'jelly', s('apple', 1, .5)),
  leather: sh(s(['peel', 'squeeze'], .95, 1), mix(s('peel', .85, 1), s('apple', .85, .6)), s('leather', 1, .5), 'jelly', s('leather', 1, .6)),
  fabric: sh(s(['cloth', 'papertowel'], 1.05, 1), mix(s('papertowel', .9, .9), s('cloth', .9, .7)), s('cloth', 1.1, .4), 'plush', s('cloth', 1.1, .6)),
}
SHELL.matte = SHELL.plaster; SHELL.foam = { ...SHELL.powder, crack: s('snow', 1.2, 1), crunch: mix(s('snow', .95, 1), s('papertowel', .8, .5)) }

// ---- tangles -----------------------------------------------------------------------
function tangle(it) {
  const glass = it.set === 'glass', smooth = /smooth|gem|dia|cut|hex|oct|square/.test(it.shape[0]), tiny = /bead|pearl|confetti|glitter|gold|silver|star|crystal|sand|mille/.test(it.inc || '')
  return glass ? { poke: s(['glasstap', 'vial'], 1, .7), click: mix(s(['vial', 'glasstap'], 1.08, .75), tiny ? s('pills', 1.35, .25) : []), release: s('glasstap', .9, .35), rub: ['l_glass', .22, 6500, .85] }
    : { poke: s(['brick', 'button'], .95, .75), click: s(['brick', 'stationery', 'mech'], 1, .85), release: s('brick', .85, .4), rub: [smooth ? 'l_cloth' : 'l_scrape', smooth ? .35 : .16, 4500, .9] }
}

// ---- livestream desk ------------------------------------------------------------------
const key = (c, r, g = 1, up = .5) => ({ click: s(c, r, g), up: s(c, r * 1.22, up * .8), poke: s('softhit', 1.1, .6), rub: ['l_cloth', .3, 3000, 1] })
const F = (k, o = {}) => ({ ...FEEL[k], ...o })
const THING = {
  mic: { poke: s(['softhit', 'steel'], .8, .9, 3800), rub: ['l_scrape', .3, 4200, .9] }, ear: F('sticky', { poke: s('softhit', 1, .95, 4000), press: s(['squeeze', 'towel'], .9, .8, 5000), rub: ['l_cloth', .8, 3400, .8] }), fluff: { poke: s('cloth', .8, .8, 4000), rub: ['l_cloth', 1, 4200, .75] },
  foam: F('cake'), leather: F('foam', { press: s('squeeze', .9, 1), rub: ['l_leather', .7, 5000, .9] }), mesh: { poke: s('tin', 1.1, .5, 6000), rub: ['l_scrape', .4, 8000, 1.1] }, click: key(['mech', 'button'], 1.05), brush: { poke: s('rustle', 1.2, .6), rub: ['l_brush', .9, 7500, .85] },
  comb: { poke: s('woodtap', 1.1, .7), rub: ['l_comb', .55, 6500, .85] }, feather: { poke: s('cloth', 1.1, .5), rub: ['l_cloth', .8, 6500, 1.05] }, tick: { poke: s(['stationery', 'woodtap'], 1.25, .7), rub: ['l_scrape', .3, 6000, 1.1] },
  metal: { click: s('scissorsteel', 1.3, .5), up: s('steel', 1.3, .35), poke: s('steel', 1.15, .5), rub: ['l_scrape', .3, 9000, 1.15] }, wood: { poke: s('woodtap', .9, 1), rub: ['l_scrape', .25, 3800, .8] }, woodfish: { note: { n: 'woodblock', base: 60, g: 1 }, poke: s('woodtap', .72, .9), rub: ['l_scrape', .22, 3200, .75] },
  bowl: { poke: [{ note: 'tubular_bells', midi: 60, g: .7 }, ...s('gong', 1.5, .35)], sing: ['l_gong', .6, 2600, 1.5], rub: ['l_scrape', .08, 2500, .8] }, chime: { poke: s(['vial', 'glasstap'], 1.2, .75), shake: s('vial', 1.15, .8), rub: ['l_glass', .3, 9000, 1.1] },
  xylo: { note: { n: 'xylophone', base: 72, g: 1 }, poke: s('woodtap', 1, .6), rub: ['l_cloth', .3, 3000, 1] }, kalimba: { note: { n: 'kalimba', base: 60, g: 1.1 }, poke: s('woodtap', .85, .7), rub: ['l_cloth', .3, 3000, 1] }, tongue: { note: { n: 'steel_drums', base: 53, g: 1, lp: 2600 }, poke: s('steel', .8, .4), rub: ['l_cloth', .3, 3000, 1] },
  rain: { poke: s('woodtap', .9, .7), shake: s(['coffee', 'pills'], 1, .8), pour: ['l_coffee', .9, 9000, 1], rub: ['l_cloth', .3, 3000, 1] }, shaker: { shake: s('coffee', 1.1, 1), poke: s('coffee', 1.25, .7), rub: ['l_cloth', .3, 3000, 1] },
  triangle: { poke: s('bell', 1.2, .6), rub: ['l_scrape', .15, 9000, 1.2] }, gong: { poke: s('gong', .8, .95), rub: ['l_cloth', .3, 2500, .9] }, fork: { poke: [{ note: 'vibraphone', midi: 69, g: .8 }], rub: ['l_scrape', .12, 5000, 1] },
  tamb: { shake: s('jingle', 1.1, .7), poke: mix(s('towel', .8, .9), s('jingle', 1.15, .4)), rub: ['l_cloth', .5, 4000, .9] }, musicbox: { note: { n: 'music_box', base: 72, g: 1 }, poke: s('woodtap', .9, .7), rub: ['l_cloth', .3, 3000, 1] }, bell: { click: s('bell', 1, .8), up: s('mech', 1.2, .3), poke: s('steel', 1, .5), rub: ['l_scrape', .12, 9000, 1.2] },
  thock: { click: s('keys_mech', .9, 1), up: s('keys_mech', 1.35, .28), poke: s('softhit', 1, .7), rub: ['l_cloth', .35, 3500, 1] }, dial: { click: s('ratchet', .95, .6), poke: s('cup', .8, .6), rub: ['l_cloth', .3, 3000, 1] }, bubble: { click: s('pop', 1, 1), poke: s('plasticbag', 1.1, .5), rub: ['l_chips', .3, 6500, .9] },
  pop: { click: s('poppit', 1, 1), up: s('poppit', 1.3, .5), poke: s('softhit', 1.2, .6), rub: ['l_cloth', .4, 3000, 1] }, spinner: { poke: s('steel', 1.1, .5), spin: ['l_spin', .9, 12000, 1], rub: ['l_cloth', .2, 4000, 1] }, shutter: { click: s('camera', 1, 1), up: s('mech', 1.2, .35), poke: s('tin', 1, .5), rub: ['l_leather', .4, 4000, 1] },
  switch: { click: s('button', .8, 1), poke: s('brick', .8, .6), rub: ['l_cloth', .3, 3000, 1] }, arcade: { click: s(['button', 'mech'], .75, 1), up: s('button', 1.05, .5), poke: s('woodtap', .8, .7), rub: ['l_cloth', .3, 3000, 1] },
  glass: { poke: s('glasstap', .9, .85), rub: ['l_glass', .25, 7500, 1] }, ice: { poke: s('icecup', 1.1, .8), shake: s('icecup', 1, 1), rub: ['l_boil', .4, 9000, 1.2] }, marble: { poke: s('marbles', 1.1, .8), shake: s('marbles', 1, 1), rub: ['l_glass', .5, 9000, 1] }, ceramic: { poke: s(['ceramic', 'cup'], .95, .85), rub: ['l_scrape', .22, 5000, .9] },
  match: { poke: s(['stationery', 'paper'], 1, .7), rub: ['l_scrape', .6, 9500, 1.15], flick: s('match', 1, 1) }, fire: { poke: s('glasstap', .85, .7), rub: ['l_glass', .22, 6000, .9] }, sandfall: { poke: s('woodtap', 1, .7), pour: ['l_coffee', .7, 11000, 1.25], rub: ['l_cloth', .3, 3000, 1] }, spray: { click: s('spray', 1, 1), up: s('mech', .9, .3), poke: s('plasticbag', 1, .5), rub: ['l_cloth', .3, 4000, 1] },
  foil: { poke: s('chipbag', 1.1, .7), press: mix(s('chipbag', .95, 1), s('crumple', 1.1, .5)), release: s('chipbag', .9, .4), rub: ['l_chips', .9, 12000, 1.05] }, cork: { click: mix(s('cork', 1, 1), s('corktwist', 1, .4)), up: s('corktwist', .95, .7), poke: s('glasstap', .9, .7), rub: ['l_glass', .2, 6000, .9] },
  bead: { poke: s('pills', 1.3, .7), shake: s('pills', 1.2, .9), rub: ['l_glass', .6, 9000, 1.05] }, woodbead: { poke: s('dice', 1, .8), shake: s('dice', .95, 1), rub: ['l_wood', .7, 5000, 1.05] }, paper: { poke: s('paper', 1, .7), flick: s('page', 1, 1), rub: ['l_paper', .7, 8000, 1] }, crinkle: { poke: s('paper', 1.1, .7), press: s('crumple', .95, 1), release: s('papertowel', .9, .4), rub: ['l_crumple', .8, 9500, 1] },
  pencil: { poke: s('stationery', 1, .7), rub: ['l_pencil', 1, 10000, 1] }, tape: { click: s('ratchet', 1.2, .35), poke: s('brick', .9, .6), spin: ['l_velcro', .8, 9000, 1], rub: ['l_cloth', .3, 4000, 1] }, fluff2: F('plush'), zip: { poke: s('leather', 1, .7), rub: ['l_comb', .9, 9000, 1.15], flick: s('zip', 1, .8) }, velvet: F('plush'),
  honey: F('jelly', { press: s(['slime', 'meat'], .82, 1), rub: ['l_slime', .8, 4500, .8] }), slime: F('jelly', { rub: ['l_slime', 1, 7000, 1] }), clay: F('sticky', { press: s(['squeeze', 'meat'], .85, .9, 4500), release: s('peel', .9, .4) }), sponge: F('cake', { press: s(['towelflop', 'meat', 'mud'], .95, .9), release: s('towelflop', 1.15, .5), rub: ['l_wet', .7, 6000, 1] }), sand: F('powder', { rub: ['l_coffee', .7, 7500, .85] }),
  orbeez: F('jelly', { poke: s(['bubble', 'mud'], 1.2, .8), rub: ['l_slime', .9, 8000, 1.25] }), icecrack: SHELL.ice, soap: SHELL.wax, foamcrush: SHELL.foam, snap: SHELL.choco, fizz: { poke: s(['fizz', 'glasstap'], 1, .8), rub: ['l_boil', .8, 13000, 1.4] },
  snip: { click: s('snip', 1, 1), up: s('scissorsteel', 1.4, .35), poke: s('steel', 1.2, .4), rub: ['l_scrape', .2, 9000, 1.2] }, clipper: { click: s('button', 1, .9), poke: s('softhit', 1, .7), hum: ['l_motor', .7, 5200, 1.05], rub: ['l_cloth', .3, 3000, 1] }, claw: { poke: s('steel', 1.4, .35), rub: ['l_cloth', .8, 5000, .9] }, jade: { poke: s('ceramic', .85, .8), click: s('ceramic', 1.3, .25), spin: ['l_scrape', .3, 3200, .75], rub: ['l_cloth', .3, 3000, 1] },
  magnet: { click: s(['steel', 'marbles'], 1.25, .7), up: s('steel', 1.5, .3), poke: s('steel', 1.2, .5), rub: ['l_glass', .35, 9000, 1.1] }, rake: { poke: s('gravel', 1.1, .7), rub: ['l_coffee', .95, 9000, .9] }, guiro: { poke: s('woodtap', .85, .9), rub: ['l_comb', 1, 4200, .62] }, abacus: { click: s(['dice', 'woodtap'], 1.2, .8), up: s('woodtap', 1.4, .35), poke: s('woodtap', 1, .7), rub: ['l_wood', .8, 6000, 1.15] },
  cards: { poke: s('cards', 1, .8), flick: s('riffle', 1, 1), rub: ['l_paper', .6, 8000, 1.1] }, sequin: { poke: s('chipbag', 1.2, .5), rub: ['l_chips', .7, 11000, 1.2] }, tin: { shake: s(['pills', 'tin'], 1.05, .9), poke: s('tin', 1, .8), rub: ['l_scrape', .22, 7000, 1] }, cradle: { click: s('steel', 1.35, .7), poke: s('steel', 1.1, .5), rub: ['l_scrape', .1, 9000, 1.2] },
}

export function rng(seed) { let q = seed | 0 || 1; return () => { q = Math.imul(q ^ (q >>> 15), 1 | q); q = q + Math.imul(q ^ (q >>> 7), 61 | q) ^ q; return ((q ^ (q >>> 14)) >>> 0) / 4294967296 } }
export function voiceFor(it) {
  let h = 0; for (const c of it.id + it.name) h = Math.imul(h, 31) + c.charCodeAt(0) | 0
  const r = rng(h), b = it.box, size = b ? Math.cbrt((b[1][0] - b[0][0]) * (b[1][1] - b[0][1]) * (b[1][2] - b[0][2])) : 1.4
  const v = it.set === 'squish' ? FEEL[FEELS[it.feel] || 'foam'] : it.set === 'crispy' ? SHELL[it.mat] || SHELL.plaster : it.set === 'asmr' ? (it.name === '雕花木魚' ? THING.woodfish : THING[it.mat] || THING.wood) : tangle(it)
  // each item owns its takes and its size: big things play lower, small things higher
  const p = Math.min(1.16, Math.max(.86, Math.pow(1.45 / size, .35))) * (.93 + r() * .14) * (it.set === 'asmr' ? Math.pow(it.pitch || 1, .35) : 1), out = { pitch: p }
  for (const [k, e] of Object.entries(v)) {
    if (!Array.isArray(e) || typeof e[0] === 'string') { out[k] = e; continue }
    out[k] = e.map(l => { if (l.note) return l; const all = l.c.flatMap(c => Array.from({ length: man.shot[c] || 0 }, (_, i) => `${c}-${i}`)), n = Math.min(all.length, 5), pick = []; while (pick.length < n) pick.push(all.splice(r() * all.length | 0, 1)[0]); return { takes: pick, r: l.r * p, g: l.g, lp: l.lp } })
  }
  return out
}
export function files(v, it) { // everything an item can play, most urgent first
  const f = new Set(), notes = (n, semis) => { for (const m of semis) f.add(`n_${n}-${near(n, m)}`) }
  for (const k of ['poke', 'crack', 'click', 'press', 'crunch', 'release', 'up', 'fall', ...Object.keys(v)]) { const e = v[k]; if (!e || k === 'pitch') continue; if (e.n) { const tune = it.tune ? [0, 2, 4, 5, 7, 9, 11, 12, 14] : it.scale || [0]; notes(e.n, tune.map(q => e.base + q)) } else if (typeof e[0] === 'string') f.add(e[0]); else for (const l of e) l.note ? notes(l.note, [l.midi]) : l.takes.forEach(t => f.add(t)) }
  return [...f]
}
export const near = (n, m) => man.note[n].reduce((a, b) => Math.abs(b - m) < Math.abs(a - m) ? b : a)
export const loopSecs = k => man.loop[k]
export const families = { FEEL, SHELL, THING, FEELS }
