// What each thing sounds like. A voice is { poke, press, release, crack, click, up, rub, ... };
// every entry is a synth spec built from the item's material, size and its own seed.
import { rng } from './synth.js'

const WOOD = [1, 2.57, 4.1, 6.2], GLASS = [1, 2.32, 4.25, 6.63, 9.38], PLATE = [1, 1.58, 2.24, 2.92, 3.6, 5.1], CERAM = [1, 2.1, 3.9, 5.6], PLAST = [1, 1.9, 3.3], BAR = [1, 3.93, 9.2], BOWL = [1, 2.76, 5.25, 8.3], TINE = [1, 5.4, 9.1]
const one = (t, l, g = 1, lp) => ({ t, l, g, lp })
const hit = (f, r, d, o = {}) => one(o.t || Math.min(6, d * 5 + .05), [['modal', { f, r, d, tick: o.tick ?? .3, ak: o.ak, dk: o.dk, beat: o.beat, att: o.att }, 1], ...(o.l || [])], o.g || 1, o.lp)

// ---- squishies, by how they feel --------------------------------------------
const FEEL = {
  '慢回彈': q => ({
    poke: one(.22, [['thump', { f: 95 * q.p, d: .035, fuzz: 2 }, 1], ['puff', { f: 700 * q.p, to: 380, t: .14, e: 'fall', q: .7 }, .5]], .9, 5200),
    press: one(.75, [['puff', { f: 420 * q.p, to: 1250 * q.p, t: .62, e: 'slow', q: .8 }, 1], ['creak', { rate: [34, 60], f: [500 * q.p, 900 * q.p], d: .005, t: .5 }, .22 + .2 * q.a], ['thump', { f: 80 * q.p, d: .05 }, .5]], .8, 6000),
    release: one(1.5, [['puff', { f: 1500 * q.p, to: 520 * q.p, t: 1.4, e: 'swell', q: .7 }, 1], ['grains', { n: 26 + 30 * q.a, f: [900, 2600], d: [.001, .004], t: 1.2, e: 'bell' }, .2]], .55, 6500), rub: ['soft', 900 * q.p, .7, .5],
  }),
  'Q 彈': q => ({
    poke: one(.2, [['thump', { f: 150 * q.p, d: .03, drop: 1.8 }, 1], ['creak', { rate: 90, f: [900 * q.p, 1500 * q.p], d: .004, t: .05 }, .4]], .95, 7000),
    press: one(.5, [['creak', { rate: [60, 95], f: [650 * q.p, 1300 * q.p], d: .006, t: .4, bend: -1 }, 1], ['thump', { f: 120 * q.p, d: .05 }, .7], ['puff', { f: 900 * q.p, t: .3, q: 1.4 }, .3]], .8, 7000),
    release: one(.45, [['creak', { rate: [40, 70], f: [900 * q.p, 1900 * q.p], d: .004, t: .22, bend: 1 }, 1], ['bubbles', { n: 3 + 4 * q.a, f: [500 * q.p, 1100 * q.p], t: .18 }, .6]], .7, 8000), rub: ['dry', 1400 * q.p, 1.6, .55],
  }),
  '果凍': q => ({
    poke: one(.3, [['bubbles', { n: 2 + 3 * q.a, f: [320 * q.p, 720 * q.p], t: .06, rise: 1.4 }, 1], ['thump', { f: 170 * q.p, d: .04 }, .6]], .95, 7000),
    press: one(.6, [['bubbles', { n: 14 + 16 * q.a, f: [380 * q.p, 1500 * q.p], t: .45 }, 1], ['puff', { f: 500 * q.p, to: 1100 * q.p, t: .45, e: 'slow', q: 2 }, .5]], .85, 8000),
    release: one(.55, [['bubbles', { n: 8 + 8 * q.a, f: [600 * q.p, 1900 * q.p], t: .3, rise: 3 }, 1], ['thump', { f: 210 * q.p, d: .05, drop: .5 }, .5]], .75, 8500), rub: ['wet', 800 * q.p, 1.2, .7],
  }),
  '蛋糕體': q => ({
    poke: one(.2, [['grains', { n: 22, f: [700, 2600], d: [.001, .003], t: .1, noise: .5 }, 1], ['thump', { f: 90 * q.p, d: .03 }, .8]], .8, 7000),
    press: one(.7, [['grains', { n: 130 + 80 * q.a, f: [800 * q.p, 3200 * q.p], d: [.0008, .003], t: .6, e: 'bell', noise: .6 }, 1], ['puff', { f: 600 * q.p, to: 900, t: .55, e: 'slow' }, .7]], .75, 7500),
    release: one(.9, [['puff', { f: 1200 * q.p, to: 600, t: .8, e: 'swell' }, 1], ['grains', { n: 50, f: [1200, 3600], d: [.0008, .002], t: .7, e: 'bell', noise: .6 }, .5]], .55, 7500), rub: ['dry', 1800 * q.p, .9, .55],
  }),
  '絨毛感': q => ({
    poke: one(.25, [['puff', { f: 1600 * q.p, to: 800, t: .18, e: 'fall', q: .6 }, 1], ['thump', { f: 80 * q.p, d: .04 }, .8]], .75, 6500),
    press: one(.8, [['puff', { f: 900 * q.p, to: 1900 * q.p, t: .7, e: 'slow', q: .6 }, 1], ['grains', { n: 90, f: [2000, 5000], d: [.0006, .0014], t: .6, e: 'bell', noise: .9 }, .4]], .65, 7500),
    release: one(1.2, [['puff', { f: 1900 * q.p, to: 700, t: 1.1, e: 'swell', q: .6 }, 1]], .5, 7000), rub: ['hair', 2600 * q.p, .6, .6],
  }),
  '砂糖粉感': q => ({
    poke: one(.16, [['creak', { rate: 150, f: [1400 * q.p, 2100 * q.p], d: .003, t: .06 }, 1], ['thump', { f: 110 * q.p, d: .03 }, .7]], .85, 8000),
    press: one(.55, [['creak', { rate: [110, 170], f: [1200 * q.p, 2300 * q.p], d: .003, t: .45, bend: -.6 }, 1], ['grains', { n: 160, f: [2400, 6500], d: [.0005, .0015], t: .45, e: 'bell', noise: .5 }, .7]], .7, 9000),
    release: one(.7, [['grains', { n: 120, f: [2600, 7000], d: [.0005, .0014], t: .5, noise: .5 }, 1], ['puff', { f: 1400, t: .6, e: 'swell' }, .7]], .5, 9000), rub: ['grit', 2800 * q.p, 1, .55],
  }),
}
const FEELS = { '慢回彈': '慢回彈', '棉花感': '慢回彈', '蛋白霜': '蛋糕體', '奶霜感': '慢回彈', '蛋糕體': '蛋糕體', '麵包體': '蛋糕體', '酥軟': '蛋糕體', '絨布感': '絨毛感', '絨毛感': '絨毛感', '砂糖粉感': '砂糖粉感', 'Q 彈': 'Q 彈', '果凍': '果凍', '布丁': '果凍', '豆腐': '果凍', '軟嫩': '果凍', '顆粒感': '蛋糕體', '米粒感': '蛋糕體' }

// ---- crispy shells -----------------------------------------------------------
// f: fracture band, d: how long a shard rings, body: thunk under the snap, n: how many fragments, noise: dry vs glassy
const SHELL = {
  sugar: [3200, 9500, .002, .012, 380, 26, .08, 11000], glaze: [2200, 7000, .0015, .007, 300, 30, .2, 10000], ice: [2600, 8000, .002, .018, 240, 20, .05, 11000], ceramic: [2400, 6800, .003, .016, 420, 16, .05, 10500],
  choco: [1100, 3800, .0015, .005, 190, 16, .3, 7500], crumb: [1500, 6200, .0007, .003, 200, 60, .55, 9500], plaster: [1300, 4800, .0009, .004, 240, 40, .45, 8500], chalk: [1700, 5600, .0006, .002, 210, 70, .7, 8500],
  wax: [700, 2400, .002, .006, 160, 12, .25, 6000], eggshell: [2600, 7600, .0009, .004, 320, 30, .25, 10000], bisque: [1500, 4600, .0018, .008, 330, 20, .2, 9000], stone: [900, 3200, .001, .004, 150, 34, .5, 7000],
  mud: [600, 2400, .001, .003, 130, 50, .65, 6000], wood: [800, 2600, .002, .008, 260, 12, .3, 7000], lacquer: [1000, 3400, .002, .008, 300, 14, .25, 7500], sand: [1400, 5000, .0005, .0016, 140, 90, .85, 8000],
  powder: [900, 3200, .0006, .002, 120, 80, .9, 6000], gold: [2600, 6400, .006, .03, 480, 10, .05, 10000], leather: [500, 1800, .002, .005, 140, 14, .45, 5500], skin: [500, 1800, .002, .005, 140, 14, .45, 5500], fabric: [900, 2800, .0008, .002, 120, 60, .8, 6500], matte: [1200, 4200, .001, .004, 220, 30, .4, 8000],
}
function shellVoice(mat, q) {
  const [lo, hi, d0, d1, body, n, noise, lp] = SHELL[mat] || SHELL.plaster, f = [lo * q.p, hi * q.p], d = [d0, d1], soft = FEEL[q.a > .6 ? '果凍' : '慢回彈'](q)
  return {
    poke: one(.16, [['modal', { f: body * 2.4 * q.p, r: PLAST, d: .014, tick: .4 }, 1], ['grains', { n: 3, f, d, t: .03, noise }, .4]], .7, lp),
    crack: one(.34, [['grains', { n: [n * .6, n * 1.3], f, d, t: .16, bias: 3, noise }, 1], ['thump', { f: body * q.p, d: .018, fuzz: 2 }, .55]], 1, lp),
    crunch: one(.6, [['grains', { n: [n * 2, n * 3.4], f, d, t: .42, bias: 1.6, noise }, 1], ['thump', { f: body * .8 * q.p, d: .035, fuzz: 2.4 }, .6]], 1, lp),
    fall: one(.2, [['modal', { f: [lo * .8 * q.p, lo * 1.5 * q.p], r: PLATE, d: d1 * 1.8, tick: .4 }, 1], ['grains', { n: 5, f, d, t: .06, noise }, .6]], .5, lp),
    press: soft.press, release: soft.release, softpoke: soft.poke, coat: one(1.1, [['grains', { n: 220, f, d, t: 1, e: 'bell', noise }, 1], ['puff', { f: 700, to: 1600, t: 1, e: 'bell' }, .5]], .5, lp), rub: ['crinkle', (lo + hi) / 2 * q.p, .7, .45],
  }
}

// ---- tangles -----------------------------------------------------------------
function tangleVoice(it, q) {
  const glass = it.set === 'glass', rough = !/smooth|gem|dia|cut|hex|oct|square/.test(it.shape[0]), inc = it.inc && it.inc !== 'none'
  const tiny = inc && /bead|pearl|confetti|glitter|gold|silver|star|crystal|sand|mille/.test(it.inc)
  return glass ? {
    poke: hit(1900 * q.p, GLASS, .09 + .1 * q.a, { tick: .35, ak: .55, g: .8 }),
    click: one(.3, [['modal', { f: [2300 * q.p, 3100 * q.p], r: GLASS, d: .035 + .05 * q.a, ak: .5, tick: .5 }, 1], ['modal', { f: 760 * q.p, r: PLAST, d: .008, at: .004 }, .5], ...(tiny ? [['grains', { n: 9, f: [3500, 8000], d: [.003, .012], t: .12 }, .4]] : [])], .75, 10500),
    release: hit(1500 * q.p, GLASS, .06, { g: .5 }), rub: [rough ? 'glass' : 'soft', 2600 * q.p, rough ? 1.2 : 2.5, .35],
  } : {
    poke: one(.12, [['modal', { f: 620 * q.p, r: PLAST, d: .016 + .012 * q.a, tick: .3 }, 1], ['thump', { f: 170 * q.p, d: .02 }, .5]], .85, 5600),
    click: one(.14, [['modal', { f: [900 * q.p, 1250 * q.p], r: PLAST, d: .012 + .012 * q.a, tick: .5 }, 1], ['modal', { f: 1700 * q.p, r: PLAST, d: .006, at: .009 }, .55]], .85, 6500),
    release: one(.12, [['modal', { f: 520 * q.p, r: PLAST, d: .014 }, 1]], .5, 5000), rub: [rough ? 'comb' : 'soft', (rough ? 1500 : 1900) * q.p, .8, rough ? .3 : .45],
  }
}

// ---- livestream objects ------------------------------------------------------
const key = (f, d, body, lp, up = .8) => q => ({ click: one(.16, [['modal', { f: f * q.p, r: PLAST, d, tick: .6 }, 1], ['thump', { f: body * q.p, d: .02, fuzz: 1 }, .7]], .95, lp), up: one(.1, [['modal', { f: f * 1.35 * q.p, r: PLAST, d: d * .7, tick: .4 }, 1]], .5 * up, lp), poke: one(.12, [['modal', { f: f * .6 * q.p, r: PLAST, d }, 1]], .6, lp), rub: ['soft', 1500, .8, .3] })
const solid = (f, r, d, o = {}, rub = ['soft', 2000, .8, .4]) => q => ({ poke: hit(f * q.p, r, d, o), rub })
const brush = (kind, f, qv, g = .8, tap) => q => ({ poke: one(.25, [['puff', { f: f * .7 * q.p, to: f * .5, t: .2, e: 'fall', q: .6 }, 1], ['grains', { n: 40, f: [f * .8, f * 2], d: [.0005, .0015], t: .14, noise: .8 }, .5]], .7, 9500), rub: [kind, f * q.p, qv, g], ...(tap || {}) })
const note = (f, r, d, o = {}) => q => ({ note: s => hit(f * q.p * Math.pow(2, s / 12), r, d, o), poke: hit(f * .5 * q.p, WOOD, .04, { g: .6 }), rub: ['soft', 1800, .8, .25] })
const feel = (name, over = {}) => q => ({ ...FEEL[name](q), ...over })
const crush = (mat) => q => shellVoice(mat, q)

const THING = {
  mic: q => ({ poke: one(.2, [['thump', { f: 85 * q.p, d: .045, fuzz: 1.2 }, 1], ['modal', { f: 1400 * q.p, r: PLATE, d: .02 }, .3]], 1, 6000), rub: ['grit', 1900 * q.p, .7, .6] }),
  ear: q => ({ ...FEEL['Q 彈'](q), poke: one(.18, [['thump', { f: 110 * q.p, d: .035, fuzz: 1.6 }, 1], ['bubbles', { n: 2, f: [500, 900], t: .04 }, .25]], 1, 5500), rub: ['soft', 1200, .6, .8] }),
  fluff: brush('soft', 1300, .5, .95), foam: feel('蛋糕體'), leather: q => ({ ...FEEL['慢回彈'](q), press: one(.6, [['creak', { rate: [30, 60], f: [350, 800], d: .008, t: .5 }, 1], ['puff', { f: 500, t: .5, e: 'slow' }, .7]], .8, 5000), rub: ['dry', 1100, 1, .5] }),
  mesh: brush('comb', 2600, 1.2, .5, { poke: one(.15, [['modal', { f: 1900, r: PLATE, d: .02 }, 1], ['thump', { f: 120, d: .03 }, .8]], .8, 8000) }), click: key(2100, .012, 260, 9000), brush: brush('hair', 3400, .5, .85), comb: brush('comb', 1900, .9, .8, { poke: hit(1300, WOOD, .03, { g: .8 }) }), feather: brush('soft', 3000, .5, .6),
  tick: solid(1500, WOOD, .022, { tick: .5, g: .8 }, ['dry', 2400, 1.2, .6]), metal: q => ({ poke: hit(2900 * q.p, PLATE, .06, { g: .6 }), click: one(.25, [['modal', { f: 3600 * q.p, r: PLATE, d: .045, tick: .5 }, 1]], .7), up: hit(2700 * q.p, PLATE, .03, { g: .35 }), rub: ['glass', 3800, 1.4, .3] }),
  wood: solid(520, WOOD, .06, { tick: .4, l: [['thump', { f: 190, d: .03 }, .5]] }, ['dry', 1300, .9, .45]),
  bowl: q => ({ poke: hit(196 * q.p / .6, BOWL, 2.4, { beat: 1.7, t: 7, dk: .62, ak: .5, tick: .06, att: .004, lp: 7000, g: .8 }), sing: 196 * q.p / .6, rub: ['soft', 900, .8, .15] }),
  chime: q => ({ poke: one(1.8, [['modal', { f: [2100 * q.p, 2700 * q.p], r: GLASS, d: .34, ak: .5, tick: .15 }, 1], ['modal', { f: 2500 * q.p, r: GLASS, d: .26, at: .11 }, .45]], .65), rub: ['glass', 3400, 1.2, .2] }),
  xylo: note(784, BAR, .42, { ak: .4, tick: .15, t: 1.6, g: .7 }), kalimba: note(262, TINE, .62, { ak: .28, dk: .3, tick: .1, t: 2.2, g: .85, lp: 6000 }), tongue: note(196, [1, 2, 3.01, 5.4], 1.05, { ak: .35, dk: .5, tick: .04, t: 3.6, att: .003, lp: 4500, g: .85 }),
  rain: q => ({ poke: solid(420, WOOD, .04)(q).poke, shake: one(1.8, [['grains', { n: 520, f: [1500, 5200], d: [.001, .005], t: 1.6, e: 'bell', noise: .15 }, 1]], .8, 9000), pour: ['fizz', 2600, .6, .9], rub: ['dry', 1500, .8, .3] }),
  shaker: q => ({ shake: one(.28, [['grains', { n: 240, f: [2600 * q.p, 6800 * q.p], d: [.0008, .0025], t: .16, e: 'bell', noise: .55 }, 1]], .85), poke: one(.2, [['grains', { n: 60, f: [2600, 6500], d: [.0008, .002], t: .1, noise: .5 }, 1]], .6), rub: ['dry', 1600, .8, .25] }),
  triangle: solid(1650, [1, 2.76, 5.4, 6.7], 1.5, { t: 5, dk: .8, tick: .08, beat: 2.4, g: .5 }, ['glass', 4200, 2, .2]), gong: solid(98, PLATE, 2.2, { t: 7, beat: 1.1, dk: .74, ak: .72, tick: .05, att: .01, lp: 3800, g: .85 }, ['soft', 700, .7, .4]), fork: solid(432, [1, 6.27], 2.6, { t: 7, ak: .12, dk: .12, tick: .08, att: .003, g: .7 }, ['soft', 1500, 1, .2]),
  tamb: q => ({ shake: one(.5, [['grains', { n: 70, f: [4200, 9500], d: [.006, .03], t: .2, noise: .05 }, 1]], .6), poke: one(.5, [['thump', { f: 150, d: .07 }, 1], ['grains', { n: 30, f: [4200, 9500], d: [.006, .03], t: .1 }, .35]], .85), rub: ['dry', 1900, .7, .4] }),
  musicbox: note(1047, TINE, .6, { ak: .2, dk: .3, tick: .06, t: 2.2, g: .6 }), bell: q => ({ click: hit(2350 * q.p, [1, 2.01, 2.8, 5.4], .75, { t: 3, beat: 3, tick: .3, g: .65 }), up: key(1500, .01, 200, 8000)(q).up, poke: hit(2350 * q.p, [1, 2.01, 2.8], .4, { g: .5 }), rub: ['glass', 3600, 2, .2] }),
  thock: q => ({ click: one(.16, [['modal', { f: [330 * q.p, 460 * q.p], r: PLAST, d: .016, tick: .35 }, 1], ['thump', { f: 140 * q.p, d: .022, fuzz: 1.5 }, .9]], 1, 5200), up: one(.1, [['modal', { f: [620, 800], r: PLAST, d: .009, tick: .4 }, 1]], .42, 6000), poke: one(.15, [['thump', { f: 120, d: .03 }, 1]], .7, 4000), rub: ['dry', 1200, .8, .35] }),
  dial: q => ({ click: one(.12, [['modal', { f: 1250 * q.p, r: PLATE, d: .009, tick: .5 }, 1], ['thump', { f: 210, d: .012 }, .4]], .8, 8000), poke: hit(480, CERAM, .04), rub: ['dry', 1200, 1.4, .25] }),
  bubble: q => ({ click: one(.16, [['thump', { f: [360, 560], d: .012, drop: 3, fuzz: 5 }, 1], ['puff', { f: 2600, to: 1200, t: .04, e: 'fall' }, .8]], 1, 9500), up: null, poke: one(.2, [['grains', { n: 30, f: [1500, 5000], d: [.001, .003], t: .1, noise: .5 }, 1]], .5), rub: ['crinkle', 3000, .7, .5] }),
  pop: q => ({ click: one(.15, [['thump', { f: [230 * q.p, 300 * q.p], d: .018, drop: 2.4, fuzz: 2 }, 1], ['bubbles', { n: 1, f: 520 * q.p, t: .01, rise: 2.6 }, .5]], 1, 7000), up: one(.12, [['thump', { f: 380 * q.p, d: .012, drop: 1.6 }, 1]], .6, 7000), poke: one(.15, [['thump', { f: 120, d: .03 }, 1]], .6), rub: ['soft', 1300, .9, .5] }),
  spinner: q => ({ click: one(.08, [['modal', { f: 3400 * q.p, r: PLATE, d: .006, tick: .6 }, 1]], .3), poke: hit(2100, PLATE, .12, { g: .6 }), spin: ['sand', 2600, 3, .4], rub: ['soft', 2400, 2, .3] }),
  shutter: q => ({ click: one(.2, [['modal', { f: 1500, r: PLATE, d: .012, tick: .8 }, 1], ['modal', { f: 980, r: PLATE, d: .02, at: .055, tick: .8 }, .9], ['grains', { n: 12, f: [2000, 6000], d: [.001, .003], t: .08, noise: .5 }, .5]], .9), up: key(1800, .008, 200, 8000)(q).up, poke: hit(640, PLATE, .02), rub: ['dry', 1500, 1, .4] }),
  switch: q => ({ click: one(.14, [['modal', { f: 1150 * q.p, r: PLAST, d: .014, tick: .7 }, 1], ['thump', { f: 230, d: .022 }, .9]], 1, 8000), up: null, poke: hit(560, PLAST, .02), rub: ['soft', 1500, .8, .3] }),
  arcade: q => ({ click: one(.16, [['thump', { f: 170 * q.p, d: .028, fuzz: 1.6 }, 1], ['modal', { f: 1700 * q.p, r: PLAST, d: .008, at: .012, tick: .5 }, .7]], 1, 7500), up: one(.12, [['modal', { f: 1400 * q.p, r: PLAST, d: .009 }, 1]], .5), poke: hit(300, WOOD, .04), rub: ['soft', 1400, .8, .3] }),
  glass: solid(2100, GLASS, .16, { ak: .5, tick: .5, g: .75 }, ['glass', 3000, 2, .4]), ice: q => ({ poke: one(.9, [['modal', { f: [2400, 3300], r: GLASS, d: .14, ak: .5, tick: .4 }, 1], ['modal', { f: 2900, r: GLASS, d: .1, at: .08 }, .5]], .7), shake: one(1, [['modal', { f: [2200, 3500], r: GLASS, d: .13, tick: .4 }, 1], ['modal', { f: [2300, 3300], r: GLASS, d: .1, at: .06 }, .7], ['bubbles', { n: 8, f: [500, 1300], t: .5 }, .35]], .7), rub: ['fizz', 5200, .7, .5] }),
  marble: q => ({ poke: one(.4, [['modal', { f: [3000, 4300], r: GLASS, d: .035, tick: .6 }, 1], ['modal', { f: [2900, 4100], r: GLASS, d: .03, at: .045 }, .6]], .7), shake: one(.7, [['grains', { n: 34, f: [2700, 5600], d: [.006, .02], t: .45, noise: .05 }, 1]], .75), rub: ['glass', 3500, 1, .5] }),
  ceramic: solid(1150, CERAM, .09, { tick: .5, g: .85 }, ['dry', 2200, 1.6, .45]), match: q => ({ poke: one(.25, [['grains', { n: 16, f: [1200, 3200], d: [.002, .006], t: .12, noise: .2 }, 1]], .8), rub: ['grit', 3600, .7, 1] }), fire: q => ({ poke: solid(1900, GLASS, .1, { g: .7 })(q).poke, rub: ['glass', 2600, 2, .3] }),
  sandfall: q => ({ poke: hit(740, WOOD, .04), pour: ['sand', 4200, .7, .8], rub: ['dry', 1700, 1, .35] }), spray: q => ({ click: one(.55, [['puff', { f: 5200, to: 6800, t: .34, e: 'slow', q: .6 }, 1], ['modal', { f: 900, r: PLAST, d: .012 }, .4]], .8, 13000), up: one(.2, [['creak', { rate: 50, f: [700, 1200], t: .1 }, 1]], .4), poke: hit(1300, PLAST, .03), rub: ['soft', 2000, 1, .35] }),
  foil: q => ({ poke: one(.3, [['grains', { n: 60, f: [2600, 8500], d: [.002, .009], t: .18, noise: .15 }, 1]], .7), press: one(.8, [['grains', { n: 260, f: [2200, 8500], d: [.0015, .008], t: .65, e: 'bell', noise: .2 }, 1]], .75), release: one(.6, [['grains', { n: 70, f: [2600, 8500], d: [.002, .008], t: .5, noise: .15 }, 1]], .45), rub: ['crinkle', 5200, .6, .8] }),
  cork: q => ({ click: one(.3, [['creak', { rate: [60, 110], f: [700, 1300], t: .12 }, .6], ['thump', { f: 420, d: .02, drop: 2.5, fuzz: 1 }, 1]], .95, 8000), up: one(.2, [['creak', { rate: 90, f: [600, 1000], t: .12 }, 1]], .5), poke: hit(1700, GLASS, .12, { g: .6 }), rub: ['glass', 2600, 2, .3] }),
  bead: q => ({ poke: one(.2, [['grains', { n: 9, f: [2600, 5200], d: [.003, .009], t: .09, noise: .05 }, 1]], .8), shake: one(.4, [['grains', { n: 36, f: [2600, 5200], d: [.003, .009], t: .3, noise: .05 }, 1]], .7), rub: ['glass', 3400, .8, .7] }), woodbead: q => ({ poke: one(.2, [['modal', { f: [900, 1200], r: WOOD, d: .022, tick: .4 }, 1], ['modal', { f: [900, 1300], r: WOOD, d: .02, at: .05 }, .6]], .85), shake: one(.4, [['grains', { n: 22, f: [800, 1700], d: [.006, .016], t: .3, noise: .05 }, 1]], .8), rub: ['comb', 1100, .9, .5] }),
  paper: q => ({ poke: one(.22, [['thump', { f: 130, d: .025 }, 1], ['grains', { n: 20, f: [1500, 5000], d: [.0006, .002], t: .08, noise: .8 }, .6]], .8), flick: one(.7, [['puff', { f: 2200, to: 4800, t: .45, e: 'swell', q: .6 }, 1], ['grains', { n: 90, f: [2000, 6500], d: [.0006, .002], t: .5, e: 'bell', noise: .8 }, .7]], .7), rub: ['soft', 3600, .5, .75] }),
  crinkle: q => ({ poke: one(.35, [['grains', { n: 70, f: [1400, 6000], d: [.001, .005], t: .22, noise: .4 }, 1]], .75, 9000), press: one(.9, [['grains', { n: 320, f: [1100, 6000], d: [.001, .005], t: .75, e: 'bell', noise: .4 }, 1], ['puff', { f: 900, t: .7, e: 'slow' }, .3]], .8, 9000), release: one(.9, [['grains', { n: 90, f: [1500, 6000], d: [.001, .005], t: .8, noise: .35 }, 1]], .45, 9000), rub: ['crinkle', 3400, .5, .85] }),
  pencil: q => ({ poke: one(.12, [['modal', { f: 1700, r: WOOD, d: .012, tick: .5 }, 1], ['thump', { f: 160, d: .02 }, .6]], .8), rub: ['grit', 2700, .8, .8] }), tape: q => ({ click: one(.1, [['creak', { rate: 160, f: [1200, 2600], d: .003, t: .06 }, 1]], .6), poke: hit(620, PLAST, .02), spin: ['crinkle', 2300, .7, 1.1], rub: ['dry', 1900, .8, .4] }),
  fluff2: feel('絨毛感'), zip: q => ({ poke: one(.2, [['thump', { f: 120, d: .03 }, 1], ['modal', { f: 3200, r: PLATE, d: .03 }, .3]], .8), rub: ['comb', 3300, 1.1, .9] }), velvet: feel('絨毛感'), honey: feel('果凍'), slime: feel('果凍'), clay: feel('Q 彈'), sponge: feel('蛋糕體', { press: one(.8, [['bubbles', { n: 26, f: [500, 1900], t: .6 }, 1], ['puff', { f: 700, to: 1100, t: .65, e: 'slow' }, .9]], .8, 8500) }), sand: feel('砂糖粉感', { rub: ['sand', 3600, .6, .8] }),
  orbeez: feel('果凍', { rub: ['wet', 1200, .9, .8] }), icecrack: crush('ice'), soap: crush('wax'), foamcrush: crush('chalk'), snap: crush('choco'), fizz: q => ({ poke: one(.5, [['modal', { f: 2600, r: GLASS, d: .2, ak: .5 }, 1], ['grains', { n: 120, f: [4000, 11000], d: [.0006, .002], t: .4, noise: .1 }, .4]], .65), rub: ['fizz', 6000, .6, .9] }),
  snip: q => ({ click: one(.3, [['puff', { f: 3200, to: 6400, t: .1, e: 'swell', q: 1.4 }, .8], ['modal', { f: 3900, r: PLATE, d: .035, at: .09, tick: .7 }, 1]], .8), up: one(.2, [['puff', { f: 5200, to: 3000, t: .13, e: 'bell', q: 1.4 }, 1]], .4), poke: hit(3300, PLATE, .08, { g: .5 }), rub: ['glass', 4400, 1, .3] }),
  clipper: q => ({ click: key(1300, .012, 200, 8000)(q).click, up: null, poke: one(.15, [['thump', { f: 130, d: .03 }, 1]], .8), hum: ['hum', 900, .4, .5], rub: ['dry', 1400, .8, .4] }), claw: q => ({ poke: hit(1150, [1, 2.3, 4.7], .3, { g: .5 }), rub: ['soft', 2200, .9, .6] }), jade: q => ({ poke: hit(1500, CERAM, .07, { g: .8 }), click: one(.1, [['modal', { f: 1800, r: CERAM, d: .014 }, 1]], .35), spin: ['dry', 900, 1.2, .5], rub: ['soft', 1200, .8, .3] }),
  magnet: q => ({ click: one(.14, [['modal', { f: [2500, 3300], r: PLATE, d: .02, tick: .7 }, 1], ['modal', { f: 2800, r: PLATE, d: .016, at: .018, tick: .5 }, .6]], .8), up: hit(3600, PLATE, .02, { g: .4 }), poke: hit(2700, PLATE, .03, { g: .6 }), rub: ['glass', 3300, 1, .4] }), rake: q => ({ poke: one(.2, [['grains', { n: 60, f: [2000, 6000], d: [.0005, .0015], t: .1, noise: .9 }, 1]], .7), rub: ['sand', 3200, .6, .95] }),
  guiro: q => ({ poke: hit(430, WOOD, .06, { l: [['thump', { f: 160, d: .03 }, .4]] }), rub: ['comb', 950, .8, .95] }), abacus: q => ({ click: one(.12, [['modal', { f: [1250, 1600], r: WOOD, d: .016, tick: .6 }, 1]], .85), up: hit(1050, WOOD, .012, { g: .4 }), poke: hit(480, WOOD, .04), rub: ['comb', 1500, .9, .5] }),
  cards: q => ({ poke: one(.14, [['thump', { f: 170, d: .02 }, 1], ['grains', { n: 14, f: [2000, 5000], d: [.0006, .0015], t: .04, noise: .8 }, .8]], .8), flick: one(.7, [['creak', { rate: [42, 60], f: [1500, 2600], d: .003, t: .55, bend: -1 }, 1], ['puff', { f: 3200, t: .6, e: 'bell' }, .5]], .85), rub: ['soft', 3200, .6, .6] }),
  sequin: brush('crinkle', 4600, .7, .7), tin: q => ({ shake: one(.5, [['grains', { n: 40, f: [1500, 4200], d: [.003, .012], t: .3, noise: .1 }, 1], ['modal', { f: 820, r: PLATE, d: .06 }, .35]], .8), poke: hit(780, PLATE, .09, { g: .8 }), rub: ['glass', 2300, 1.6, .35] }),
  cradle: q => ({ click: one(.3, [['modal', { f: 3700 * q.p, r: PLATE, d: .05, ak: .45, tick: .5 }, 1]], .7), up: null, poke: hit(2900, PLATE, .08, { g: .5 }), rub: ['glass', 4200, 2, .2] }),
}

export function voiceFor(it) {
  let h = 0; for (const c of it.id + it.name) h = Math.imul(h, 31) + c.charCodeAt(0) | 0
  const r = rng(h), size = it.box ? Math.cbrt((it.box[1][0] - it.box[0][0]) * (it.box[1][1] - it.box[0][1]) * (it.box[1][2] - it.box[0][2])) : 1.4
  const q = { p: (.8 + r() * .42) * Math.min(1.35, Math.max(.75, 1.5 / size)), a: r(), seed: h }
  let v
  if (it.set === 'squish') v = FEEL[FEELS[it.feel] || '慢回彈'](q)
  else if (it.set === 'crispy') v = shellVoice(it.mat, q)
  else if (it.set === 'asmr') { q.p = it.pitch * (.94 + r() * .12); v = (THING[it.mat] || THING.wood)(q) } else v = tangleVoice(it, q)
  return { ...v, seed: h }
}
export const known = m => m in THING
export const feelKnown = f => f in FEELS
export const shellKnown = m => m in SHELL
