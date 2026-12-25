"""100 squishies"""
from core import *
from core import _poly, _n

ITEMS = []


def sq(name, mat='mochi', feel='慢回彈', rise=2.2, az=0, el=16):
    def deco(fn):
        ITEMS.append((name, mat, feel, rise, az, el, fn)); return fn
    return deco


def finish(M, key, out, res, spp, noexp, name, extra, az=0, el=16, size=2., ground=True, pad=1.0):
    M.settle(size, ground)
    obs = build_objects(M)
    A = np.concatenate([p['V'] for p in M.parts])
    lo, hi = A.min(0), A.max(0); c = (lo + hi) / 2
    r = float(np.sqrt(((A - c) ** 2).sum(1)).max())
    render(f'{out}/png/{key}.png', c, r * .93 * pad, az, el, res, spp)
    if not noexp:
        export(obs, f'{out}/raw/{key}.glb')
    return dict(id=key, name=name, verts=int(len(A)), box=[[round(float(x), 3) for x in lo], [round(float(x), 3) for x in hi]], **extra)


def build(i, it, key, out, res, spp, noexp):
    name, mat, feel, rise, az, el, fn = it
    M = Model(i); M.mat = mat
    fn(M)
    return finish(M, key, out, res, spp, noexp, name, dict(mat=mat, feel=feel, rise=rise, **M.meta), az, el)


exec(open(os.path.join(os.path.dirname(__file__), 'squish_items.py'), encoding='utf-8').read())
