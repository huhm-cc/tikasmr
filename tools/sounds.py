"""Cut real recordings into the site's MP3 library.

usage: python3 tools/sounds.py <folder with the downloaded packs>
  oga/  the CC0 packs from OpenGameArt (github.com/zuujis-cc0 mirrors them)
  esc/  CC0 clips from ESC-50 (github.com/karolpiczak/ESC-50)
  ken/  Kenney's CC0 recordings (npm: game-sound-effects)
  gm/   FluidR3 instrument samples (github.com/gleitz/midi-js-soundfonts), CC BY 3.0
Every take is a slice of a recording: found by its onset, trimmed, rumble removed, levelled. Nothing is generated.
"""
import sys, os, re, json, subprocess, shutil, hashlib
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter, sosfilt
SR = 44100
SRC = os.path.abspath(sys.argv[1]); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 's')
ALL = [os.path.relpath(os.path.join(d, f), SRC) for d, _, fs in os.walk(SRC, followlinks=True) for f in fs if re.search(r'\.(wav|ogg|flac|mp3)$', f, re.I) and '.git' not in d and 'preview' not in f]
ALL.sort()

# category: (pattern, longest take in s, number of takes, options)  lp/hp = filters in Hz
SHOT = {
    'cloth':      (r'ken/.*/cloth\d|cloth-pouch-shake|202-more.*/Cloth_', .7, 12, {}),
    'towel':      (r'wet_towel_on_body', .45, 14, {'lp': 5200}),
    'towelflop':  (r'wet_towel_on_floor', .6, 8, {'lp': 6500}),
    'squeeze':    (r'(quiver-leather|sheath)-squeeze', .9, 16, {}),
    'softhit':    (r'impactSoft_(medium|heavy)', .4, 10, {'lp': 5000}),
    'squish':     (r'squish-sounds-effects/squish_0|impactsplat0', .7, 12, {}),
    'meat':       (r'fresh_meat_0', .7, 16, {}),
    'slime':      (r'10-slimewater.*slime\.', .8, 10, {}),
    'mud':        (r'mud-steps|25-cc0-mud', .7, 16, {}),
    'bubble':     (r'bubbles-single|water-splash-slime.*bubble_0|esc/water_drops', .5, 12, {}),
    'snow':       (r'snow_step_wet', .6, 9, {}),
    'snowdry':    (r'Walking_on_snow|41-snow', .6, 14, {}),
    'papertowel': (r'crunchingpapertowels', .8, 14, {}),
    'crunch':     (r'crunch-sounds-cucumber|7-eating-crunches|58-random.*Crunch_0', .55, 20, {}),
    'apple':      (r'apple-cut|cut_pumpkin|kitchencuttingboard', .4, 12, {}),
    'peel':       (r'peel_pumpkin', .7, 6, {}),
    'twig':       (r'wood-twigs-break|crack\d\d\.mp3|wood_cracking', .6, 16, {}),
    'rock':       (r'rock_(breaking|falling|hit)', .6, 12, {}),
    'gravel':     (r'different-steps.*(gravel|stone)|footstep_(concrete|grass)', .5, 10, {}),
    'shard':      (r'glass_(falling|breaking)', 1.0, 10, {'ring': 1}),
    'chipbag':    (r'chips-bag', .7, 12, {}),
    'plasticbag': (r'plastic-bag|202-more.*Plastic_(0[1-9]|1[0-2])', .7, 12, {}),
    'crumple':    (r'Paper_Crunch|paper_crushed|Paper Crushed', .9, 8, {}),
    'paper':      (r'paper_sound|Paper Sound|cover-paper', .7, 8, {}),
    'page':       (r'book-page|10-book-page|book-flip|bookFlip', .9, 12, {}),
    'brick':      (r'lego-bricks', .4, 10, {}),
    'stationery': (r'Stationery_(0[1-8]|1[0-1]|16|2[2-9]|3[0-2]|34|4[0-2])', .5, 16, {}),
    'glasstap':   (r'Spoon_On_Glass|impactGlass_light|vial-glass-small-drop|clangingglass01', 1.1, 16, {'ring': 1}),
    'vial':       (r'vials-glass-rattle|vial-glass-square-empty-close', 1.0, 10, {'ring': 1}),
    'cup':        (r'Spoon_On_Cup|impactPlate_light|forkonplate', 1.1, 14, {'ring': 1}),
    'ceramic':    (r'impactPlate_(medium|light)|ken/freesound/porcelain', 1.0, 12, {'ring': 1}),
    'cork':       (r'glass-uncork|clay-uncork|round-uncork', .6, 10, {}),
    'corktwist':  (r'cork-twist', .6, 6, {}),
    'pills':      (r'bottle-pills-shake|container-nuts', .7, 14, {}),
    'coffee':     (r'bottle-coffee-shake', .8, 6, {}),
    'nuts':       (r'wood-bowl-drop-(nuts|grain)', .9, 10, {}),
    'dice':       (r'dice-(many-shake|two-roll|shake)', .8, 9, {}),
    'marbles':    (r'metal-pot-drop-nuts|chips-(collide|handle)', .8, 10, {}),
    'woodtap':    (r'wood-bowl-(hit|put|drop-wood)|Something_On_Wood|impactWood_light', .5, 14, {}),
    'keys_mech':  (r'keypress-0', .3, 24, {}),
    'click':      (r'mouseclicking0|esc/mouse_click', .22, 20, {}),
    'button':     (r'16-button-clicks|10-clicks-and-switches/', .3, 18, {}),
    'mech':       (r'mechanical_(clicks|button)|lightclunk|squeakyclick', .4, 12, {}),
    'typewriter': (r'typewriter-sounds', .35, 10, {}),
    'ratchet':    (r'workshop - ratchet', .35, 10, {}),
    'pop':        (r'poppingbubbles', .3, 22, {}),
    'poppit':     (r'3-pop-sounds|58-random.*Pop_0|bubbles-pop', .3, 6, {}),
    'camera':     (r'202-more.*Camera_0|ken/opengameart/camera', .7, 6, {}),
    'spray':      (r'spray-bottle\.wav|Nasal_Spray', .6, 10, {}),
    'zip':        (r'bag-zipper', .9, 6, {}),
    'velcro':     (r'Velcro_0', .9, 3, {}),
    'snip':       (r'hair_scissors|Scissors_Snip|scissors-close', .4, 7, {}),
    'cards':      (r'card-(slide|place|shove)|Card_Swipe', .5, 14, {}),
    'riffle':     (r'Riffle_Shuffle|card-(shuffle|fan)', 1.2, 4, {}),
    'pencil':     (r'pencil_write|ken/opengameart/pencil-1', .4, 6, {}),
    'match':      (r'match-light|lighter-light|Cigarette_Lighter', .9, 5, {}),
    'fizz':       (r'58-random.*Fizz|esc/can_opening', .9, 6, {}),
    'icecup':     (r'shaking_cup|stiring_cup', 1.0, 12, {'ring': 1}),
    'jingle':     (r'workshop - jingle|keys-rattle|coins-shake', 1.1, 12, {'ring': 1}),
    'bell':       (r'bell_ding\d|ken/opengameart/ding-', 3.2, 6, {'ring': 1}),
    'gong':       (r'gong_0', 6, 2, {'ring': 1}),
    'steel':      (r'impactMetal_light|metalClick|impactBell_heavy', 1.1, 11, {'ring': 1}),
    'tin':        (r'impactTin_medium', 0.8, 5, {'ring': 1}),
    'scissorsteel': (r'sharpeningknives', 0.9, 8, {'ring': 1}),
    'pages2':     (r'paper_rustling', .8, 3, {}),
    'creak':      (r'wood_squeak|ken/rpg-audio/creak', .7, 5, {}),
    'chimewood':  (r'chimes-wood-rattle', 1.4, 14, {'ring': 1}),
    'leather':    (r'handleSmallLeather|boots-leather', .5, 6, {}),
    'rustle':     (r'20-rustles', .9, 10, {}),
}
# textures that follow the finger; quiet gaps are removed and pieces joined with long crossfades
LOOP = {
    'l_cloth':   (r'20-rustles.*rustle(0[2-6])', 6, {'lp': 5000}), 'l_brush': (r'esc/brushing_teeth-[1-6]', 6, {'hp': 700}), 'l_towel': (r'crunchingpapertowels', 6, {'lp': 6500}),
    'l_chips':   (r'chips-bag.*digging', 5, {}), 'l_crumple': (r'Paper_Crunch|paper_crushed|Paper Crushed', 5, {}), 'l_paper': (r'paper_rustling|paper_sound', 5, {}), 'l_pencil': (r'pencil_write', 4, {}),
    'l_coffee':  (r'shakingcoffeegrounds', 6, {}), 'l_wet': (r'fresh_meat_00[1-7]', 6, {}), 'l_slime': (r'10-slimewater', 6, {}), 'l_glass': (r'stiring_cup_long', 5, {}), 'l_comb': (r'ratchet|bag-zipper', 5, {'hp': 300}),
    'l_scrape':  (r'(knife|fork)-scrape|workshop - quiet scrape', 5, {}), 'l_wood': (r'chimes-wood-rattle', 7, {}), 'l_spin': (r'Fidget_Spinner2', 7, {}), 'l_boil': (r'boilingwater01', 7, {}), 'l_motor': (r'electriccanopener', 6, {}),
    'l_leather': (r'(quiver-leather|sheath)-squeeze', 5, {}), 'l_snow': (r'snow_step_wet|Walking_on_snow', 6, {}), 'l_velcro': (r'Velcro', 2.2, {}), 'l_gong': (r'gong_0', 4, {'sus': 1}),
    'b_rain':    (r'esc/rain-[1-8]|amb_rain|rain_on_window', 24, {'bed': 1}), 'b_fire': (r'esc/crackling_fire-[1-8]|fire-1', 24, {'bed': 1}), 'b_sea': (r'esc/sea_waves|wave_0', 28, {'bed': 1}), 'b_night': (r'esc/crickets-[1-8]', 24, {'bed': 1}), 'b_stream': (r'kitchensink04|water-splash-slime.*loop_water', 24, {'bed': 1, 'lp': 7000}),
}
NOTE = ['kalimba', 'music_box', 'xylophone', 'steel_drums', 'tubular_bells', 'tinkle_bell', 'woodblock', 'vibraphone']


def load(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SRC, p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-t', '150', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


def filt(x, o):
    if len(x) < 2000: return np.zeros(0)
    x = sosfilt(butter(3, o.get('hp', 70), 'high', fs=SR, output='sos'), x)
    return sosfilt(butter(2, o['lp'], 'low', fs=SR, output='sos'), x) if 'lp' in o else x


def env(x, w=256):
    n = len(x) // w; return np.sqrt((x[:n * w].reshape(-1, w) ** 2).mean(1) + 1e-14), w


def takes(x, dur, ring=False):
    """slices that start at an onset and end when the sound has died away"""
    e, w = env(x); 
    if not len(e): return []
    top, floor = np.percentile(e, 99.7), np.percentile(e, 12); th = max(top * .09, min(floor * 2.6, top * .5)); out = []; i = 0
    while i < len(e):
        if e[i] < th: i += 1; continue
        a = max(0, i - 2); j = i; quiet = 0; lim = int(dur * SR / w)
        while j < len(e) and j - a < lim and quiet < 14: quiet = quiet + 1 if e[j] < max(th * (.07 if ring else .55), floor * 1.5 if ring else 0) else 0; j += 1
        s = x[a * w:j * w]
        if len(s) > SR * .025 and e[i:j].max() > top * .16: out.append(s)
        i = j + 2
        while i < len(e) and e[i] > th and i < j + 10: i += 1
    return out


def level(s, target=.11):
    s = np.array(s); w = int(SR * .03); r = np.sqrt(np.convolve(s * s, np.ones(w) / w, 'same').max() + 1e-14); s *= min(target / r, .92 / (np.abs(s).max() + 1e-9)); return s


def fades(s, a=.0012, b=.03):
    n, m = int(a * SR), min(int(b * SR), len(s) // 3); s[:n] *= np.linspace(0, 1, n); s[-m:] *= np.linspace(1, 0, m) ** 1.5; return s


def mp3(s, name, q=4, lim=None):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', str(q), os.path.join(OUT, name + '.mp3')], input=s.astype(np.float32).tobytes(), check=True)


def shot(item):
    k, (pat, dur, n, o) = item; fs = [f for f in ALL if re.search(pat, f, re.I)]; seen = set(); per = []
    for f in fs:
        b = re.sub(r'(\.mp3)?\.\w+$', '', os.path.basename(f)).lower().replace(' ', '_')
        if b in seen: continue
        seen.add(b); t = takes(filt(load(f), o), dur, o.get('ring'))
        t.sort(key=lambda s: -np.abs(s).max()); per.append([(f, s) for s in t[:n * 2]])
    pick = []; r = 0  # round robin so every source recording is represented
    while len(pick) < n and any(len(p) > r for p in per): pick += [p[r] for p in per if len(p) > r]; r += 1
    pick = pick[:n]
    for i, (f, s) in enumerate(pick): mp3(fades(level(s), b=.18 if o.get('ring') else .03), f'{k}-{i}')
    return k, len(pick), sorted({f for f, _ in pick}), float(np.median([len(s) for _, s in pick]) / SR) if pick else 0


def loop(item):
    k, (pat, secs, o) = item; fs = [f for f in ALL if re.search(pat, f, re.I)]; seen = set(); segs = []; used = []
    for f in fs:
        b = re.sub(r'(\.mp3)?\.\w+$', '', os.path.basename(f)).lower()
        if b in seen: continue
        seen.add(b); x = filt(load(f), o)
        if o.get('sus'): x = x[int(.5 * SR):int(3.5 * SR)]; e, w = env(x, 2048); x = x / np.interp(np.arange(len(x)), np.arange(len(e)) * w, e)
        elif o.get('bed'): x = x[int(.2 * SR):int(min(len(x) / SR, 26) * SR)]; x = x / (np.sqrt((x ** 2).mean()) + 1e-9)
        else:
            e, w = env(x); th = np.percentile(e, 95) * .16; g = np.convolve(e > th, np.ones(9), 'same') > 0; m = np.repeat(g, w); x = x[:len(m)][m]; e2, w2 = env(x, 4096)
            if len(e2) > 2: x = x / np.interp(np.arange(len(x)), np.arange(len(e2)) * w2, np.maximum(np.convolve(np.pad(e2, 1, 'edge'), [.25, .5, .25], 'valid'), e2.max() * .2))
        if len(x) > SR * .25: segs.append(x[:int(secs * SR * 1.2)]); used.append(f)
    if not segs: return k, 0, [], 0
    fade = int(SR * (1.4 if o.get('bed') else .06)); out = segs[0]; i = 1; tot = int((secs + 1.5) * SR)
    while len(out) < tot:
        s = segs[i % len(segs)]; i += 1; f = min(fade, len(s) // 3, len(out) // 3); u = np.linspace(0, 1, f); out = np.concatenate([out[:-f], out[-f:] * np.sqrt(1 - u) + s[:f] * np.sqrt(u), s[f:]])
    n = int(secs * SR); f = int(SR * (1.4 if o.get('bed') else .12)); out = out[:n + f]; u = np.sqrt(np.linspace(0, 1, f)); out[:f] = out[:f] * u + out[n:n + f] * u[::-1]; out = out[:n]
    out = out * min(.1 / np.sqrt((out ** 2).mean()), .92 / np.abs(out).max() * (1.8 if o.get('bed') else 1.3)); out = np.tanh(out * 1.02)
    # half a second of wrap on both ends hides the MP3 encoder's padding
    w = SR // 2; mp3(np.concatenate([out[-w:], out, out[:w]]), k, 5 if o.get('bed') else 4); return k, 1, used, secs


if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); man = {'shot': {}, 'loop': {}, 'note': {}}; cred = {}
    with ThreadPoolExecutor(3) as ex:
        for k, n, src, d in ex.map(shot, SHOT.items()): man['shot'][k] = n; cred[k] = src; print(f'{k:13s} {n:3d} takes  {d:.2f}s  from {len(src)} recordings')
        for k, n, src, d in ex.map(loop, LOOP.items()): man['loop'][k] = d; cred[k] = src; print(f'{k:13s} loop {d}s from {len(src)}')
    semis = {n: i for i, n in enumerate(['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'])}
    for i in NOTE:
        man['note'][i] = []
        for f in sorted(x for x in ALL if x.startswith(f'gm/{i}/')):
            m = re.search(r'/([A-G]b?)(\d)\.mp3', f); midi = semis[m[1]] + 12 * (int(m[2]) + 1); x = filt(load(f), {'hp': 40}); e = np.nonzero(np.abs(x) > np.abs(x).max() * .01)[0]; x = x[max(0, e[0] - 60):min(len(x), int(3.4 * SR))]; mp3(fades(level(x), b=.5), f'n_{i}-{midi}', 5); man['note'][i].append(midi)
        man['note'][i].sort()
    json.dump(man, open(os.path.join(OUT, '..', '..', 'src', 'sounds.json'), 'w'), separators=(',', ':')); json.dump(cred, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sound-sources.json'), 'w'), indent=1, ensure_ascii=False)
