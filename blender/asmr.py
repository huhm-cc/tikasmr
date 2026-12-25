"""100 things you meet in a sleep livestream. Parts are tagged so the site knows what moves:
btn* presses, spin* turns, hinge* opens, bris bends, soft squishes, shell shatters."""
from core import *
from core import _poly, _n
from squish import finish, leafs, sq as _sq

ITEMS = []


def am(name, snd, verb, kind='tap', pitch=1., el=18, az=0, size=2.):
    def d(fn): ITEMS.append((name, snd, verb, kind, pitch, el, az, size, fn)); return fn
    return d


def build(i, it, key, out, res, spp, noexp):
    name, snd, verb, kind, pitch, el, az, size, fn = it
    M = Model(i + 900); fn(M)
    return finish(M, key, out, res, spp, noexp, name, dict(mat=snd, verb=verb, kind=kind, pitch=pitch, **M.meta), az, el, size, True, 1.06)


# ---- helpers ---------------------------------------------------------------
ns = lambda f, a, s=0: (lambda P: noise(P, f, s) * a)
wd = lambda a='#c99a63', b='#9c6a3a', ax=0, f=1.: (lambda V: mixc(a, b, np.clip(.5 + .5 * np.sin((V[:, (ax + 1) % 3] + V[:, (ax + 2) % 3] * .7) * 16 * f + 3 * noise(V * np.where(np.arange(3) == ax, .5, 2.2), 1.5)) * .7 + .25 * noise(V * np.where(np.arange(3) == ax, .8, 9), 3), 0, 1)))
vz = lambda a, b, z0, z1: (lambda P: mixc(a, b, sstep(z0, z1, P[:, 2])))
ang = lambda P: np.arctan2(P[:, 1], P[:, 0])


def field(M, node, mat, n=80, grp='body', main=False):
    return M.body(node, mat, n, grp, main)


def cyl(r, h, b=.02, seg=64, z=0., r2=None):
    r2 = r if r2 is None else r2; c = lambda t: (1 - math.cos(t)) * b; s = lambda t: math.sin(t) * b
    pr = [(0, 0)] + [(r - b + b * math.sin(t), b - b * math.cos(t)) for t in np.linspace(0, HPI, 6)] + [(r2 - b + b * math.cos(t), h - b + b * math.sin(t)) for t in np.linspace(0, HPI, 6)] + [(0, h)]
    return tf(lathe(pr, seg), None, (0, 0, z))


HPI = PI / 2


def L(M, prof, mat, col, seg=72, smooth=0, grp='body', at=(0, 0, 0), R=None, s=1.):
    return M.part(tf(lathe(prof, seg, smooth), R, at, s), mat, col, grp)


def put(M, m, mat, col, at=(0, 0, 0), R=None, s=1., grp='body'):
    return M.part(tf(m, R, at, s), mat, col, grp)


def btn(M, k, m, mat, col, at, axis=(0, 0, -1), travel=.06, R=None):
    g = f'btn{k:02d}'; M.pivots[g] = dict(at=[float(x) for x in at], axis=[float(x) for x in axis], travel=float(travel)); M.part(tf(m, R, at), mat, col, g); return g


def hairs(M, n, root, tip, r=.006, col='#e8d2b8', tipc=None, seg=6, grp='bris', jit=.0, mat='bristle', curl=0.):
    """root(k), tip(k) give end points for hair k"""
    Vs, Ts, Cs, Bs, Ns = [], [], [], [], []; o = 0; t = np.linspace(0, 1, seg); a = np.arange(3) * TAU / 3
    ca, cb = lin(col), lin(tipc or col)
    for k in range(n):
        p, q = np.array(root(k), float), np.array(tip(k), float); d = q - p; F3 = frame(d)
        side = F3[:, 0] * M.rng.normal(0, 1) + F3[:, 1] * M.rng.normal(0, 1); c = p + t[:, None] * d + (np.sin(t * PI) * curl * np.linalg.norm(d))[:, None] * side
        w = r * (1 - .75 * t ** 2); ring = F3[:, 0][None] * np.cos(a)[:, None] + F3[:, 1][None] * np.sin(a)[:, None]
        V = c[:, None] + w[:, None, None] * ring[None]; Vs.append(V.reshape(-1, 3)); Ns.append(np.broadcast_to(ring, (seg, 3, 3)).reshape(-1, 3))
        i, j = np.meshgrid(np.arange(seg - 1), np.arange(3), indexing='ij'); A = i * 3 + j; B2 = i * 3 + (j + 1) % 3
        Ts.append(np.concatenate([np.stack([A, B2, B2 + 3], -1).reshape(-1, 3), np.stack([A, B2 + 3, A + 3], -1).reshape(-1, 3)]) + o); o += seg * 3
        s = M.rng.uniform(.82, 1.1); Cs.append(np.repeat((ca * (1 - t[:, None] ** 1.5) + cb * t[:, None] ** 1.5) * s, 3, 0)); Bs.append(np.repeat(t ** 1.6, 3))
    return M.part((np.concatenate(Vs), np.concatenate(Ns), np.concatenate(Ts)), mat, np.clip(np.concatenate(Cs), 0, 1), grp, {'_bend': np.concatenate(Bs)})


def disc(k, n, r=1.):
    a = k * 2.39996; q = r * math.sqrt((k + .5) / n); return q * math.cos(a), q * math.sin(a), q / r


def mesh_ball(M, r, at=(0, 0, 0), sz=(1, 1, 1), n=26, col='#dfe4e8', w=.012, mat='metal'):
    """woven wire dome"""
    ms = []
    for i in range(n):
        a = i * PI / n; ms.append(tube([(r * math.sin(t) * math.cos(a), r * math.sin(t) * math.sin(a), r * math.cos(t)) for t in np.linspace(0, TAU, 56, endpoint=False)], w, 5, True))
    for j in range(1, n):
        z = math.cos(PI * j / n) * r; q = math.sin(PI * j / n) * r; ms.append(tube([(q * math.cos(t), q * math.sin(t), z) for t in np.linspace(0, TAU, 56, endpoint=False)], w, 5, True))
    m = cat(ms); put(M, m, mat, col, at, None, sz)


def shatter(M, node, mat, col, **k):
    import crispy; crispy.shell(M, node, mat, col, **k)


exec(open(os.path.join(os.path.dirname(__file__), 'asmr_items.py'), encoding='utf-8').read())
