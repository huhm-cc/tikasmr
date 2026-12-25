import './style.css'
import items from './catalog.json'
import { Stage } from './stage.js'
import { audio, setBed, bedVolume } from './audio.js'

const VER = import.meta.env.VITE_VER || '1'
const $ = s => document.querySelector(s), el = (t, p = {}, ...c) => { const n = Object.assign(document.createElement(t), p); n.append(...c); return n }
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem('tik.' + k)) ?? d } catch { return d } }, set(k, v) { try { localStorage.setItem('tik.' + k, JSON.stringify(v)) } catch { /* private mode */ } } }
const SETS = [['squish', '捏捏'], ['crispy', '脆皮捏捏'], ['frost', '磨砂 Tangle'], ['glass', '玻璃 Tangle'], ['asmr', '助眠小物']]
const byId = new Map(items.map(i => [i.id, i])), thumb = i => `/t/${i.id}.webp?v=${VER}`
const favs = new Set(store.get('fav', []))
let cur = null, tab = 'squish', auto = false, sleepAt = 0, bed = ''

const HINT = { squish: { 'Q 彈': '按住捏下去，放開立刻彈回來', '果凍': '戳一下，看它晃', '布丁': '戳一下，看它晃', '豆腐': '輕輕戳，很軟', '軟嫩': '輕輕戳，很軟' }, crispy: '壓下去，把脆皮一片片壓碎', frost: '拉著任一節轉動', glass: '拉著任一節轉動', asmr: { squish: '按住慢慢壓', press: '按按看', pop: '一顆一顆按下去', spin: '用手指撥動', brush: '來回刷過', comb: '來回刮過', scrape: '來回劃過', shake: '拉著它搖晃', snip: '按住開合', crack: '用力壓碎', bowl: '輕敲，或沿著缽緣畫圈', flip: '點一下翻轉', hum: '點一下開關', tap: '輕輕敲' } }
function hint(i) { if (i.set === 'squish') return HINT.squish[i.feel] || '按住捏下去，放開慢慢回彈'; if (i.set === 'asmr') return i.verb && i.verb.length > 3 ? i.verb : HINT.asmr[i.kind] || i.verb; return HINT[i.set] }

// ---- stage --------------------------------------------------------------------
const ghost = $('#ghost')
let stage
try {
  stage = new Stage($('#stage'), {
    touch() { audio.unlock(); closePops() }, grab() { $('#hint').style.opacity = ''; if (auto) pauseAuto(6000) },
    ready() { ghost.style.opacity = 0; setTimeout(() => { if (ghost.style.opacity === '0') ghost.hidden = true }, 340) },
    fail() { $('#hint').textContent = '這個物件載入失敗，請檢查網路後換一個試試' },
    shed() { $('#reset').classList.add('call'); if (auto) later(() => { $('#reset').click() }, 1800) }, frame: drawWave,
  })
} catch (e) { $('#name').textContent = '需要支援 WebGL 的瀏覽器'; $('#hint').textContent = '請更新瀏覽器，或在設定中開啟硬體加速'; throw e }

function select(id, push = true) {
  const it = byId.get(id) || items[0]; if (cur === it) return; cur = it
  $('#name').textContent = it.name; $('#hint').textContent = hint(it); document.title = `${it.name} | TikASMR`
  $('#fav').setAttribute('aria-pressed', favs.has(it.id)); $('#fav').setAttribute('aria-label', favs.has(it.id) ? '取消收藏' : '收藏')
  const rs = $('#reset'); rs.classList.remove('call'); rs.lastElementChild.textContent = it.set === 'crispy' ? '重新裹上' : '復原'
  ghost.hidden = false; ghost.style.opacity = 1; ghost.src = thumb(it); fitGhost(); stage.load(it, VER)
  if (tab !== 'fav' && tab !== it.set) setTab(it.set); mark(); if (push) history[push === 'swap' ? 'replaceState' : 'pushState'](0, '', '/' + it.id); store.set('last', it.id)
  const l = list(tab), n = l[(l.indexOf(it) + 1) % l.length]; if (n && n !== it) (window.requestIdleCallback || (f => setTimeout(f, 900)))(() => fetch(`/m/${n.id}.glb?v=${VER}`, { priority: 'low' }).catch(() => {}))
}
const list = t => t === 'fav' ? items.filter(i => favs.has(i.id)) : items.filter(i => i.set === t)
function step(d) { let l = list(tab); if (!l.length) l = items; const i = l.indexOf(cur); select(l[(i + d + l.length) % l.length].id) }
function fitGhost() { const b = stage.box, s = cur ? stage.ghost(cur) : b.s; Object.assign(ghost.style, { width: s + 'px', height: s + 'px', left: (stage.w - s) / 2 + 'px', top: b.y - s / 2 + 'px' }) }
function layout() { const d = $('#dock').getBoundingClientRect(), t = $('#top').getBoundingClientRect(); stage.insets(t.bottom - 4, innerHeight - d.top - (innerWidth > 760 ? 56 : 4)); fitGhost() }

$('#all').lastElementChild.textContent = `全部 ${items.length} 種`

// ---- shelf ----------------------------------------------------------------------
function tabs(root, get, set) { root.replaceChildren(...[...SETS, ['fav', '收藏']].map(([k, n]) => el('button', { textContent: n, role: 'tab', onclick: () => set(k) }))); root.sync = () => [...root.children].forEach((b, i) => b.setAttribute('aria-selected', (SETS[i]?.[0] || 'fav') === get())) }
function setTab(t) { tab = t; $('#tabs').sync(); $('#tabs').querySelector('[aria-selected="true"]')?.scrollIntoView({ block: 'nearest', inline: 'nearest' }); strip() }
function strip() {
  const s = $('#strip'), l = list(tab); s.replaceChildren(...(l.length ? l.map(i => { const b = el('button', { className: 'th', title: i.name, onclick: () => { audio.unlock(); select(i.id) } }, el('img', { src: thumb(i), alt: i.name, loading: 'lazy', decoding: 'async', width: 64, height: 64 })); b.dataset.id = i.id; return b }) : [el('p', { textContent: '按名稱旁的愛心，喜歡的就會收在這裡', style: 'color:var(--text2);height:72px;display:flex;align-items:center' })])); mark(true)
}
function mark(jump) { for (const b of document.querySelectorAll('#strip .th')) { const on = b.dataset.id === cur?.id; if (on) { b.setAttribute('aria-current', 'true'); const s = $('#strip'), x = b.offsetLeft - s.clientWidth / 2 + 36; s.scrollTo({ left: x, behavior: jump ? 'instant' : 'smooth' }) } else b.removeAttribute('aria-current') } }
tabs($('#tabs'), () => tab, t => { setTab(t); const l = list(t); if (t !== 'fav' && l.length && cur?.set !== t) select(l[0].id) })

// ---- library ----------------------------------------------------------------------
const lib = $('#lib'); let ltab = ''
const LT = [['', '全部'], ...SETS, ['fav', '收藏']]
$('#lib-tabs').replaceChildren(...LT.map(([k, n]) => el('button', { textContent: n, role: 'tab', onclick: () => { ltab = k; grid() } })))
function grid() {
  [...$('#lib-tabs').children].forEach((b, i) => b.setAttribute('aria-selected', LT[i][0] === ltab)); const q = $('#q').value.trim().toLowerCase()
  const l = (ltab === 'fav' ? list('fav') : ltab ? list(ltab) : items).filter(i => !q || i.name.toLowerCase().includes(q)); const g = $('#grid')
  g.replaceChildren(...(l.length ? l.map(i => { const b = el('button', { className: 'card', onclick: () => { audio.unlock(); lib.close(); select(i.id) } }, el('img', { src: thumb(i), alt: '', loading: 'lazy', decoding: 'async' }), el('span', { textContent: i.name })); if (i === cur) b.setAttribute('aria-current', 'true'); return b }) : [el('p', { className: 'none', textContent: ltab === 'fav' && !q ? '還沒有收藏' : '找不到符合的物件' })])); g.scrollTop = 0
}
$('#all').onclick = () => { ltab = ''; $('#q').value = ''; grid(); lib.showModal(); $('#grid').querySelector('[aria-current]')?.scrollIntoView({ block: 'center' }); if (matchMedia('(pointer: coarse)').matches) document.activeElement?.blur() }
$('#lib-x').onclick = () => lib.close(); $('#q').oninput = grid

// ---- controls -----------------------------------------------------------------------
$('#prev').onclick = () => { audio.unlock(); step(-1) }; $('#next').onclick = () => { audio.unlock(); step(1) }
$('#reset').onclick = () => { audio.unlock(); stage.toy?.reset(); $('#reset').classList.remove('call'); stage.taz = cur.az || 0; stage.tel = cur.el ?? 16; stage.tz = 1; stage.kick() }
$('#fav').onclick = () => { favs.has(cur.id) ? favs.delete(cur.id) : favs.add(cur.id); store.set('fav', [...favs]); const on = favs.has(cur.id); $('#fav').setAttribute('aria-pressed', on); $('#fav').setAttribute('aria-label', on ? '取消收藏' : '收藏'); if (tab === 'fav') strip() }
$('#auto').onclick = () => { audio.unlock(); setAuto(!auto) }

const timers = new Set(); const later = (f, ms) => { const t = setTimeout(() => { timers.delete(t); f() }, ms); timers.add(t); return t }
const finger = $('#finger'), wait = ms => new Promise(r => later(r, ms)); let run = 0, hold = 0, swapAt = 0, lock = null
function setAuto(on) {
  auto = on; const b = $('#auto'); b.setAttribute('aria-pressed', on); b.querySelector('use').setAttribute('href', on ? '#i-pause' : '#i-play'); b.lastElementChild.textContent = on ? '暫停' : '自動播放'
  if (on) { swapAt = Date.now() + 90000; play(++run); navigator.wakeLock?.request('screen').then(l => lock = l).catch(() => {}) } else { run++; timers.forEach(clearTimeout); timers.clear(); stage.release('auto'); finger.hidden = true; lock?.release(); lock = null }
}
function pauseAuto(ms) { hold = Date.now() + ms }
const rand = (a, b) => a + Math.random() * (b - a)
// an unhurried hand: press, sometimes knead or drag, rest, repeat
async function play(id) {
  const R = 'auto'
  while (auto && id === run) {
    await wait(rand(260, 1300)); if (id !== run) return; if (Date.now() < hold || document.hidden || !stage.toy || lib.open) { await wait(500); continue }
    if (Date.now() > swapAt) { swapAt = Date.now() + rand(70000, 110000); const l = list(tab).length ? list(tab) : items; select(l[Math.random() * l.length | 0].id, 'swap'); await wait(1800); continue }
    const s = stage.spot(); if (!s) { await wait(400); if (stage.toy?.left === 0 || cur.kind === 'pop') $('#reset').click(); continue }
    let [x, y] = s; if (!stage.touch(R, x, y)) continue; const mv = () => finger.style.transform = `translate(${x}px,${y}px)`; mv(); finger.hidden = false; finger.style.opacity = ''
    const k = cur.kind, S = stage.box.s, tw = cur.set === 'frost' || cur.set === 'glass', rub = tw || /brush|comb|scrape|shake|bowl|spin/.test(k), dur = k === 'press' || k === 'pop' ? rand(70, 240) : rub ? rand(1400, 3400) : rand(500, 1900), a0 = rand(0, 6.28), amp = S * (tw ? .3 : k === 'shake' ? .12 : k === 'bowl' ? .24 : rub ? .16 : rand(0, .05)), hz = k === 'shake' ? 1.7 : k === 'bowl' ? .55 : tw ? .26 : rub ? rand(.5, .95) : .35, x0 = x, y0 = y, t0 = performance.now(), lin = rub && k !== 'bowl' && !tw
    while (id === run) { const t = performance.now() - t0; if (t > dur) break; const p = t / 1000 * hz * 6.283, g = Math.min(1, t / 260); x = x0 + g * amp * (lin ? Math.sin(p) * Math.cos(a0 * .3) : Math.cos(a0 + p) - Math.cos(a0)); y = y0 + g * amp * (lin ? Math.sin(p) * .25 * Math.sin(a0) : Math.sin(a0 + p) - Math.sin(a0)); if (amp > 1) stage.drag(R, x, y); mv(); await new Promise(r => requestAnimationFrame(r)) }
    stage.release(R); finger.style.opacity = 0; if (cur.set === 'squish') await wait(rand(300, 1100))
  }
}

// ---- popovers -------------------------------------------------------------------------
function closePops() { for (const p of document.querySelectorAll('.pop')) p.hidden = true; for (const b of document.querySelectorAll('[data-pop]')) b.setAttribute('aria-expanded', 'false') }
for (const b of document.querySelectorAll('[data-pop]')) { b.setAttribute('aria-expanded', 'false'); b.onclick = () => { const p = document.getElementById(b.dataset.pop), o = p.hidden; closePops(); audio.unlock(); if (o) { p.hidden = false; b.setAttribute('aria-expanded', 'true') } } }
const press = (root, f) => [...root.children].forEach(b => b.setAttribute('aria-pressed', f(b)))
const BEDS = [['', '無'], ['rain', '雨聲'], ['fire', '柴火'], ['sea', '海浪'], ['night', '夜晚'], ['stream', '流水']]
$('#beds').append(...BEDS.map(([k, n]) => { const b = el('button', { textContent: n, onclick: () => { bed = k; setBed(k, +$('#bedvol').value); syncBed() } }); b.dataset.v = k; return b }))
function syncBed() { press($('#beds'), b => b.dataset.v === bed); const t = $('[data-pop="p-bed"]'); t.classList.toggle('lit', !!bed) } syncBed()
const fill = r => r.style.setProperty('--p', (r.value - r.min) / (r.max - r.min) * 100 + '%')
$('#bedvol').oninput = e => { fill(e.target); bedVolume(+e.target.value) }; fill($('#bedvol'))
const vol = $('#vol'); vol.value = store.get('vol', .85); audio.setVolume(+vol.value); fill(vol); vol.oninput = () => { fill(vol); audio.setVolume(+vol.value); store.set('vol', +vol.value) }
$('#times').append(...[0, 15, 30, 45, 60, 90].map(m => { const b = el('button', { textContent: m ? m + ' 分' : '關閉', onclick: () => { sleepAt = m ? Date.now() + m * 60000 : 0; fading = false; syncTimer(); audio.fadeIn() } }); b.dataset.v = m; return b }))
let picked = 0, fading = false; $('#times').addEventListener('click', e => { if (e.target.dataset.v) { picked = +e.target.dataset.v; syncTimer() } })
function syncTimer() { press($('#times'), b => +b.dataset.v === picked); const t = $('[data-pop="p-timer"]'), left = sleepAt - Date.now(); t.classList.toggle('lit', !!sleepAt); t.classList.toggle('on', !!sleepAt); $('#timer-label').textContent = sleepAt ? `${Math.max(1, Math.ceil(left / 60000))} 分後` : '睡眠定時' } syncTimer()
setInterval(() => { if (!sleepAt) { fading = false; return } const left = sleepAt - Date.now(); syncTimer(); if (left < 40000 && !fading) { fading = true; audio.fadeOut(Math.max(1, left / 1000)) } if (left <= 0) { sleepAt = 0; picked = 0; fading = false; syncTimer(); setAuto(false); closePops(); lib.open && lib.close(); if (bed) { bed = ''; setBed(''); syncBed() } $('#night').hidden = false } }, 1000)
$('#night').onclick = () => { $('#night').hidden = true; audio.fadeIn() }
const hapt = $('#hapt'); if (!navigator.vibrate || !matchMedia('(pointer: coarse)').matches) $('#hapt-row').hidden = true; hapt.checked = store.get('hapt', true); hapt.onchange = () => store.set('hapt', hapt.checked)
{ let last = 0; stage.on.buzz = name => { const P = /crunch|crack|click/.test(name) ? 14 : 7; const n = performance.now(); if (hapt.checked && navigator.vibrate && n - last > 60) { last = n; navigator.vibrate(P) } } }

// ---- theme --------------------------------------------------------------------------------
const mq = matchMedia('(prefers-color-scheme: dark)')
function theme() { const t = document.documentElement.dataset.theme || '', dark = t ? t === 'dark' : mq.matches, bg = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim(); stage.theme(bg, dark); press($('#theme'), b => b.dataset.v === t); waveColor = getComputedStyle(document.body).color; if (t) document.querySelectorAll('meta[name="theme-color"]').forEach(m => m.content = bg) }
$('#theme').onclick = e => { const v = e.target.dataset.v; if (v === undefined) return; if (v) document.documentElement.dataset.theme = v; else delete document.documentElement.dataset.theme; try { v ? localStorage.setItem('tik.theme', v) : localStorage.removeItem('tik.theme') } catch { /* private mode */ } theme() }
mq.addEventListener('change', theme)

// ---- the line above the shelf is the actual sound --------------------------------------------
const wc = $('#wave'), wx = wc.getContext('2d'); let waveColor = '#17181a', flat = false, buf
function drawWave(now) {
  const w = wc.clientWidth, h = wc.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (wc.width !== w * d | 0) { wc.width = w * d | 0; wc.height = h * d | 0; flat = false }
  const a = audio.analyser; let peak = 0; if (a) { buf ||= new Float32Array(a.fftSize); a.getFloatTimeDomainData(buf); if (audio.heal(buf[0] + buf[buf.length - 1])) { buf = null; return } for (let i = 0; i < buf.length; i += 4) peak = Math.max(peak, Math.abs(buf[i])) }
  if (peak < .0015 && flat) return; flat = peak < .0015; wx.setTransform(d, 0, 0, d, 0, 0); wx.clearRect(0, 0, w, h); wx.strokeStyle = waveColor; wx.lineWidth = 1; wx.globalAlpha = .14 + Math.min(.6, peak * 2.4); wx.beginPath(); const m = h / 2 + .5
  if (flat) { wx.moveTo(0, m); wx.lineTo(w, m) } else { const n = 512; let s = 0; while (s < 400 && !(buf[s] <= 0 && buf[s + 1] > 0)) s++; for (let i = 0; i <= n; i++) { const u = i / n, e = Math.sin(Math.PI * u) ** 1.5, y = m - Math.max(-1, Math.min(1, buf[Math.min(buf.length - 1, s + i)] * 1.9)) * e * (h / 2 - 2); i ? wx.lineTo(u * w, y) : wx.moveTo(0, y) } } wx.stroke()
}
(function loop() { if (audio.ready && !document.hidden && (!stage.raf) && (performance.now() - audio.last < 7000 || !flat || bed)) drawWave(performance.now()); setTimeout(() => requestAnimationFrame(loop), stage.raf ? 200 : 40) })()

// ---- keyboard, history, start ---------------------------------------------------------------------
addEventListener('keydown', e => {
  if (e.key === 'Escape') return closePops(); if (lib.open || e.metaKey || e.ctrlKey || e.altKey || /INPUT/.test(e.target.tagName) && e.target.type !== 'checkbox') return
  if (e.key === 'ArrowRight') return step(1); if (e.key === 'ArrowLeft') return step(-1); const b = stage.toy?.btn
  if ((e.key === ' ' || e.key === 'Enter') && document.activeElement === stage.c && !e.repeat) { e.preventDefault(); audio.unlock(); const q = stage.spot(); if (q) { stage.touch('key', ...q); addEventListener('keyup', () => stage.release('key'), { once: true }) } return }
  if (b?.size && cur.mat === 'thock' && e.key.length === 1 && !e.repeat) { audio.unlock(); const L = [...b.values()], n = L[(e.key.toLowerCase().charCodeAt(0) * 7 + 3) % L.length]; if (e.key === ' ') e.preventDefault(); stage.toy.press(n); stage.kick(); setTimeout(() => { stage.toy?.letgo?.(n); stage.kick() }, 90) }
})
addEventListener('popstate', () => select(location.pathname.slice(1), false)); addEventListener('resize', layout); document.fonts?.ready.then(layout)
document.addEventListener('visibilitychange', () => { if (!document.hidden && auto && !lock) navigator.wakeLock?.request('screen').then(l => lock = l).catch(() => {}) })
const want = location.pathname.slice(1), start = byId.get(want) || byId.get(store.get('last', '')) || items[0]; tab = start.set; setTab(tab); theme(); layout(); select(start.id, false); layout()
if (import.meta.env.DEV || location.search.includes('debug')) window.tik = { stage, audio, select, items, setAuto }
