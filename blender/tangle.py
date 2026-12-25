"""Tangle sets: closed chains of quarter arcs joined by swivel joints.
Local frame of a segment: starts at the origin heading +z, bends toward +x, ends at (1,0,1) heading +x."""
from core import *
from core import _poly, _n

HP = PI / 2
R0 = .42


# ---- closed chain solver ---------------------------------------------------
E4 = np.array([[0, 0, 1, 1], [0, 1, 0, 0], [-1, 0, 0, 1], [0, 0, 0, 1]], float)


def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)


def chain(th):
    T4 = np.eye(4); out = []
    for a in th:
        out.append(T4); T4 = T4 @ E4 @ Rz(a)
    return out, T4


def solve_pose(n, rng, tries=60):
    best = None
    mid = np.array([[1 - math.cos(t), 0, math.sin(t), 1] for t in (.2, .8, 1.37)])
    for _ in range(tries):
        th = rng.choice([0, PI, HP, -HP, 2.2, -2.2, .7, -.7], n) + rng.normal(0, .25, n)
        ok = False
        for it in range(90):
            fr, Te = chain(th)
            e = np.concatenate([Te[:3, 3], .5 * np.array([Te[2, 1] - Te[1, 2], Te[0, 2] - Te[2, 0], Te[1, 0] - Te[0, 1]])])
            if np.trace(Te[:3, :3]) < 1:
                e[3:] *= 2
            if np.abs(e).max() < 1e-7:
                ok = np.trace(Te[:3, :3]) > 2.9; break
            J = np.zeros((6, n))
            for i in range(n):
                K = fr[i] @ E4; z = K[:3, 2]; J[:3, i] = np.cross(z, Te[:3, 3] - K[:3, 3]); J[3:, i] = z
            dt = J.T @ np.linalg.solve(J @ J.T + 1e-3 * np.eye(6), -e)
            th = th + np.clip(dt, -.4, .4)
        if not ok:
            continue
        P = np.concatenate([(f @ mid.T).T[:, :3] for f in fr]); m = len(P)
        D = np.linalg.norm(P[:, None] - P[None], axis=2)
        k = np.abs(np.arange(m)[:, None] - np.arange(m)[None]); k = np.minimum(k, m - k); D[k < 3] = 9
        sv = np.linalg.svd(P - P.mean(0), compute_uv=False) / math.sqrt(m)
        score = min(D.min(), R0 * 2.3) * 5 - .35 * sv[2] - .5 * sv[0] - .3 * sv[0] / sv[1]
        if best is None or score > best[0]:
            best = (score, th.copy(), float(D.min()))
    return best


def poses():
    f = os.path.join(os.path.dirname(__file__), 'poses.json')
    if not os.path.exists(f):
        rng = np.random.default_rng(7); out = {}
        for n in (10, 12, 14, 16):
            out[n] = []
            for k in range(12):
                b = solve_pose(n, rng); out[n].append([round(float(x), 6) for x in b[1]]); print(n, k, b[0], b[2], flush=True)
        json.dump(out, open(f, 'w'))
    return {int(k): v for k, v in json.load(open(f)).items()}


# ---- surface patterns: h(u, v, w) returns radius factor; u 0..1 along, v angle, w = u*4.1 length in radii ------
def edge(u, k=.055):
    return sstep(0, k, u) * sstep(1, 1 - k, u)


def tri(x):
    return np.abs((x % 1) * 2 - 1)


def _cell2(u, v, nu, nv, stag=True):
    a, b = u * nu, v / TAU * nv
    i = np.floor(a); b = b + (.5 * (i % 2) if stag else 0)
    return a % 1 - .5, b % 1 - .5, i, np.floor(b)


def wc(u, v, f, seed=0):
    P = np.stack([np.cos(v).ravel() * 1., np.sin(v).ravel() * 1., u.ravel() * 4.2], 1)
    a, b, c = cells(P, f, seed); s = u.shape
    return a.reshape(s), b.reshape(s), c.reshape(s)


def nz(u, v, f, seed=0, o=1):
    P = np.stack([np.cos(v).ravel(), np.sin(v).ravel(), u.ravel() * 4.2], 1)
    return (fbm(P, f, o, seed) if o > 1 else noise(P, f, seed)).reshape(u.shape)


def poly(v, n, k=.0):
    a = TAU / n; q = (v + a / 2) % a - a / 2
    r = math.cos(a / 2) / np.cos(q); return r * (1 - k) + k


def heartd(x, y):
    x = np.abs(x) * 1.15; y = y + .1; return x * x + (y - .62 * np.sqrt(x + 1e-6)) ** 2


SH = {
    'smooth': lambda u, v: 1 + 0 * u,
    'rib': lambda u, v: 1 + .085 * np.cos(u * TAU * 7),
    'finerib': lambda u, v: 1 + .035 * np.cos(u * TAU * 17),
    'ring': lambda u, v: .9 + .16 * sstep(.35, .75, np.cos(u * TAU * 5 + PI) * .5 + .5),
    'bamboo': lambda u, v: .93 + .16 * np.exp(-((u * 3 % 1 - .5) / .09) ** 2) - .05 * np.exp(-((u * 3 % 1 - .5) / .02) ** 2),
    'bead': lambda u, v: .52 + .56 * np.sqrt(np.clip(1 - (2 * (u * 4 % 1) - 1) ** 2, 0, 1)),
    'bigbead': lambda u, v: .55 + .56 * np.sqrt(np.clip(1 - (2 * (u * 2 % 1) - 1) ** 2, 0, 1)),
    'hex': lambda u, v: 1.07 * poly(v, 6, .12),
    'square': lambda u, v: 1.16 * poly(v, 4, .3),
    'tri': lambda u, v: 1.3 * poly(v, 3, .42),
    'oct': lambda u, v: 1.05 * poly(v, 8),
    'flute': lambda u, v: .98 + .085 * np.abs(np.cos(v * 4)) ** .7,
    'gear': lambda u, v: .92 + .12 * sstep(.3, .7, .5 + .5 * np.cos(v * 12)),
    'star': lambda u, v: .9 + .19 * np.abs(np.cos(v * 2.5)) ** 1.6,
    'twist': lambda u, v: .97 + .1 * np.cos(6 * v + u * TAU * 1.5),
    'candy': lambda u, v: .97 + .13 * np.abs(np.cos(1.5 * v + u * TAU * .75)) ** .7,
    'rope': lambda u, v: .82 + .24 * np.abs(np.sin(1.5 * v + u * TAU * 1.5)) ** .6,
    'screw': lambda u, v: .92 + .14 * tri(u * 8 + v / TAU),
    'dhelix': lambda u, v: 1 - .13 * np.exp(-(((u * 3 + v / TAU) % 1 - .5) / .1) ** 2) - .13 * np.exp(-(((u * 3 - v / TAU) % 1 - .5) / .1) ** 2),
    'square_twist': lambda u, v: 1.14 * poly(v + u * HP * 1.0, 4, .25),
    'hex_twist': lambda u, v: 1.07 * poly(v + u * TAU / 3, 6, .08),
    'scale': lambda u, v: (lambda a, b, i, j: .94 + .15 * (a + .5) * sstep(.56, .46, np.hypot(a * .9 - .0, b)))(*_cell2(u, v, 8, 9)),
    'fish': lambda u, v: (lambda a, b, i, j: 1 - .08 * np.exp(-((np.hypot(a + .5, b) - .62) / .07) ** 2) + .03 * (a + .5))(*_cell2(u, v, 9, 10)),
    'dot': lambda u, v: (lambda a, b, i, j: .97 + .13 * np.sqrt(np.clip(1 - (np.hypot(a, b) / .32) ** 2, 0, 1)))(*_cell2(u, v, 7, 8)),
    'dent': lambda u, v: (lambda a, b, i, j: 1.03 - .13 * np.sqrt(np.clip(1 - (np.hypot(a, b) / .36) ** 2, 0, 1)))(*_cell2(u, v, 7, 8)),
    'waffle': lambda u, v: .93 + .12 * np.minimum(sstep(.12, .3, np.abs((u * 7) % 1 - .5) * 2 - 0), sstep(.12, .3, np.abs((v / TAU * 9) % 1 - .5) * 2)),
    'diamond': lambda u, v: .94 + .15 * np.clip(1 - 2 * np.maximum(np.abs((v / TAU * 7 + u * 5) % 1 - .5), np.abs((v / TAU * 7 - u * 5) % 1 - .5)), 0, 1),
    'pineapple': lambda u, v: .92 + .17 * np.clip(1 - 2 * np.maximum(np.abs((v / TAU * 6 + u * 4) % 1 - .5), np.abs((v / TAU * 6 - u * 4) % 1 - .5)), 0, 1) ** .45,
    'brick': lambda u, v: (lambda a, b, i, j: .95 + .09 * sstep(.5, .4, np.abs(a)) * sstep(.5, .44, np.abs(b)))(*_cell2(u, v, 8, 5)),
    'honey': lambda u, v: (lambda f: .94 + .1 * sstep(.05, .16, f))((lambda w: w[1] - w[0])(_hexd(u, v))),
    'comb': lambda u, v: (lambda f: 1.03 - .12 * sstep(.06, .15, f))((lambda w: w[1] - w[0])(_hexd(u, v))),
    'pebble': lambda u, v: (lambda w: .9 + .16 * sstep(0, .34, w[1] - w[0]))(wc(u, v, 1.7, 3)),
    'crackle': lambda u, v: (lambda w: 1.02 - .07 * sstep(.09, .02, w[1] - w[0]))(wc(u, v, 1.9, 5)),
    'vein': lambda u, v: (lambda w: .96 + .1 * sstep(.13, .03, w[1] - w[0]))(wc(u, v, 1.5, 8)),
    'crater': lambda u, v: (lambda w: 1.02 - .14 * sstep(.36, .12, w[0]) + .05 * np.exp(-((w[0] - .37) / .05) ** 2))(wc(u, v, 1.6, 11)),
    'bubble': lambda u, v: (lambda w: .93 + .19 * np.sqrt(np.clip(1 - (w[0] / .52) ** 2, 0, 1)))(wc(u, v, 1.8, 14)),
    'cloud': lambda u, v: .97 + .15 * nz(u, v, 1.5, 4),
    'bark': lambda u, v: .98 + .09 * np.abs(nz(u * .35, v * 1., 3.4, 6)) + .03 * nz(u, v, 7),
    'hammer': lambda u, v: (lambda w: .98 + .09 * w[0] ** 2)(wc(u, v, 1.9, 21)),
    'coral': lambda u, v: .95 + .13 * sstep(-.1, .15, np.sin(6 * nz(u, v, 1.6, 9, 2) * 2.4)),
    'zig': lambda u, v: .96 + .1 * np.cos(u * TAU * 7 + 1.6 * np.abs(((v / TAU * 5) % 1) * 2 - 1) * 2.4),
    'chevron': lambda u, v: .95 + .11 * tri(u * 6 + .9 * np.abs(((v / TAU * 3) % 1) * 2 - 1)),
    'wave': lambda u, v: .98 + .1 * np.sin(v * 4 + 1.8 * np.sin(u * TAU * 2)),
    'moire': lambda u, v: .98 + .08 * np.sin(u * TAU * 5) * np.cos(v * 5),
    'heart': lambda u, v: (lambda a, b, i, j: .96 + .13 * sstep(.17, .09, heartd(b * 1.9, a * 1.9) * .8))(*_cell2(u, v, 5, 5)),
    'starb': lambda u, v: (lambda a, b, i, j: .96 + .13 * sstep(.02, -.05, np.hypot(a, b) - (.24 + .11 * np.cos(5 * np.arctan2(b, a)))))(*_cell2(u, v, 5, 5)),
    'flower': lambda u, v: (lambda a, b, i, j: .96 + .12 * sstep(.03, -.05, np.hypot(a, b) - (.28 + .1 * np.cos(6 * np.arctan2(b, a)))) - .12 * sstep(.1, .05, np.hypot(a, b)))(*_cell2(u, v, 5, 5)),
    'moonb': lambda u, v: (lambda a, b, i, j: .96 + .13 * sstep(.33, .26, np.hypot(a, b)) * sstep(.24, .31, np.hypot(a - .1, b - .14)))(*_cell2(u, v, 5, 5)),
    'drop': lambda u, v: (lambda a, b, i, j: .97 + .15 * np.sqrt(np.clip(1 - (np.hypot(a, b * (1.35 + 1.5 * (a + .3))) / .34) ** 2, 0, 1)))(*_cell2(u, v, 5, 6)),
    'lantern': lambda u, v: (.62 + .46 * np.sin(PI * u) ** .7) * (1 + .06 * np.abs(np.cos(v * 6))),
    'hour': lambda u, v: 1.08 - .34 * np.sin(PI * u) ** 2,
    'bulb': lambda u, v: .66 + .46 * np.sin(PI * u) ** 1.0,
    'pumpkin': lambda u, v: (.6 + .5 * np.sin(PI * u) ** .55) * (.93 + .13 * np.abs(np.cos(v * 4)) ** .6),
    'spine': lambda u, v: .78 + .28 * np.exp(-((u * 6 % 1 - .5) / .2) ** 4) * (1 + .12 * np.cos(v * 3)),
    'corn': lambda u, v: (lambda a, b, i, j: .92 + .14 * (np.clip(1 - (2 * a) ** 4, 0, 1) * np.clip(1 - (2 * b) ** 4, 0, 1)) ** .5)(*_cell2(u, v, 10, 11, False)),
    'knit': lambda u, v: (lambda a, b: .93 + .15 * np.abs(np.sin(PI * (a + .55 * np.abs(b * 2 - 1)))) ** .7 * np.abs(np.sin(PI * (b * 2 % 1))) ** .4)(u * 9 % 1, v / TAU * 7 % 1),
    'weave': lambda u, v: .95 + .1 * np.where((np.floor(u * 8) + np.floor(v / TAU * 10)) % 2 > 0, np.abs(np.sin(PI * (u * 8 % 1))), np.abs(np.sin(PI * (v / TAU * 10 % 1)))) ** .6,
    'braid': lambda u, v: .84 + .24 * np.maximum(np.abs(np.sin(v + u * TAU * 1.25)) ** 1.6, np.abs(np.sin(v - u * TAU * 1.25)) ** 1.6),
    'shell': lambda u, v: (.88 + .2 * ((u * 5) % 1) ** 1.4) * (1 + .03 * np.cos(v * 16)),
    'pagoda': lambda u, v: .82 + .26 * (1 - (u * 4) % 1) ** 1.2,
    'cactus': lambda u, v: .96 + .1 * np.cos(v * 9) + .07 * np.exp(-(((u * 9) % 1 - .5) / .16) ** 2) * sstep(.75, 1, np.cos(v * 9)),
    'lotus': lambda u, v: (lambda a: (.7 + .4 * np.sqrt(np.clip(1 - (2 * a - 1) ** 2, 0, 1))) * (1 + .05 * np.cos(v * 9 + .3)))(u * 3 % 1),
    'maze': lambda u, v: .97 + .1 * sstep(-.08, .08, np.sin(u * TAU * 5 + 2.6 * np.sign(np.sin(v * 5))) * .6 + .4 * np.sin(v * 5)),
    'sand': lambda u, v: .98 + .05 * np.sin(u * TAU * 8 + 3 * nz(u, v, 1.3, 3)),
    'snowf': lambda u, v: (lambda a, b, i, j: .96 + .12 * np.maximum(sstep(.05, .02, np.abs(np.sin(3 * np.arctan2(b, a))) * np.hypot(a, b)) * sstep(.42, .36, np.hypot(a, b)), sstep(.03, .0, np.abs(np.hypot(a, b) - .2))))(*_cell2(u, v, 4, 5)),
    'tentacle': lambda u, v: 1 + .16 * np.where(np.cos(v) > .35, np.exp(-((np.hypot((u * 6 % 1 - .5) * .7, (np.abs(np.angle(np.exp(1j * v))) - .42) * .55) - .2) / .07) ** 2), 0),
    'slot': lambda u, v: 1 - .13 * sstep(.6, .8, np.cos(v * 6)) * sstep(.12, .2, u) * sstep(.88, .8, u),
    'step': lambda u, v: .84 + .22 * np.floor(4 * (1 - np.abs(u * 2 - 1)) + .3) / 4,
}


def _hexd(u, v):
    a = u * 8; b = v / TAU * 10; d1 = np.full(u.shape, 9.); d2 = d1.copy()
    a0 = np.floor(a)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            ci = a0 + i; o = .5 * (ci % 2); cj = np.floor(b - o) + j + .5 + o
            d = np.hypot((a - ci - .5) * .866, b - cj); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.where(d < d1, d, d1)
    return d1, d2


# flat shaded cuts: (rings, sides, stagger, radius list)
FACET = {
    'gem': (5, 8, True, None), 'lowpoly': (6, 6, True, None), 'rock': (7, 7, True, 'rand'), 'cut': (3, 10, False, [1., 1.1, 1.1, 1.]), 'prismcut': (8, 5, True, None),
    'emerald': (4, 4, False, [.92, 1.2, 1.2, 1.2, .92]), 'dia': (4, 12, True, [.9, 1.12, .96, 1.12, .9]), 'shard': (4, 5, True, 'rand'), 'disco': (12, 14, False, None), 'kite': (2, 8, True, [.86, 1.18, .86]),
}


def arcp(u, v, r):
    t = u * HP; q = R0 * r
    cx, cz = 1 - np.cos(t), np.sin(t)
    # radial dir (toward centre is +n): n = (cos t, 0, -sin t); b = y
    return np.stack([cx + q * np.cos(v) * np.cos(t), q * np.sin(v), cz - q * np.cos(v) * np.sin(t)], -1)


def seg_mesh(shape, nu=88, nv=80):
    if shape in FACET:
        ru, rv, st, rad = FACET[shape]; rng = np.random.default_rng(len(shape) * 7 + ru)
        u = np.concatenate([[0, .035], np.linspace(.09, .91, ru + 1), [.965, 1]]); rr = np.ones(len(u)) * 1.04
        if isinstance(rad, list): rr[2:-2] = rad
        rr[[0, -1]] = .74; rr[[1, -2]] = .84
        G = []
        for i, a in enumerate(u):
            vv = (np.arange(rv) + (.5 * (i % 2) if st else 0)) * TAU / rv; r = np.full(rv, rr[i])
            if rad == 'rand' and 1 < i < len(u) - 2: r = r * rng.uniform(.86, 1.14, rv)
            G.append(arcp(np.full(rv, a), vv, r))
        G = np.array(G); V, _, T3 = grid_mesh(G, False, True)
        if st:   # alternate diagonals follow the stagger
            T = []; 
            for i in range(len(u) - 1):
                for j in range(rv):
                    a, b, c, d = i * rv + j, (i + 1) * rv + j, (i + 1) * rv + (j + 1) % rv, i * rv + (j + 1) % rv
                    T += ([[a, b, d], [b, c, d]] if i % 2 == 0 else [[a, b, c], [a, c, d]])
            T3 = np.array(T)
        V = V.reshape(-1, 3); V, N, _, T3 = flatten(V, None, T3)
    else:
        u = np.linspace(0, 1, nu); u = .5 - .5 * np.cos(u * PI) * .35 - .65 * (.5 - u) if 0 else u
        v = np.linspace(0, TAU, nv, endpoint=False); U_, V_ = np.meshgrid(u, v, indexing='ij')
        r = SH[shape](U_, V_); md = (r.min() + r.max()) / 2; r = md + (r - md) * (1.3 if r.max() - r.min() < .34 else 1.); e = edge(U_, .05); r = r * e + (.74 + .1 * sstep(0, .02, np.minimum(U_, 1 - U_))) * (1 - e)
        V, N, T3 = grid_mesh(arcp(U_, V_, r), False, True)
    # make sure normals point out
    c = arcp(np.array([.5]), np.array([0.]), np.array([0.]))[0]
    k = np.argmax(V[:, 1]); 
    if N[k, 1] < 0: N = -N; T3 = T3[:, ::-1]
    # end caps
    ms = [(V, N, T3)]
    for a, s in ((0., -1), (1., 1)):
        vv = np.linspace(0, TAU, 40, endpoint=False); P = arcp(np.full(40, a), vv, np.full(40, .74)); ct = arcp(np.array([a]), np.array([0.]), np.array([0.]))
        W = np.concatenate([ct, P]); n = np.array([0, 0, -1.]) if s < 0 else np.array([1., 0, 0]); t = np.stack([np.zeros(40, int), 1 + np.arange(40), 1 + (np.arange(40) + 1) % 40], 1)
        if np.cross(W[t[0, 1]] - W[0], W[t[0, 2]] - W[0]) @ n < 0: t = t[:, ::-1]
        ms.append((W.astype(np.float32), np.broadcast_to(n, W.shape).astype(np.float32), t))
    return cat(ms)


def joint_mesh():
    """thin collar sitting on the joint plane (origin, axis z)"""
    r = R0 * .74; return lathe([(r * .5, -.02), (r * .93, -.022), (r, -.012), (r * 1.02, 0), (r, .012), (r * .93, .022), (r * .5, .02), (r * .5, -.02)], 40)


# ---- things inside the glass ----------------------------------------------
def inside(rng, n, r=.7, u0=.07, u1=.93):
    u = rng.uniform(u0, u1, n); v = rng.uniform(0, TAU, n); q = r * np.sqrt(rng.uniform(0, 1, n)); return arcp(u, v, q)


def scatter_in(rng, m, n, r=.68, size=(.7, 1.2), dirs=True):
    return cat([tf(m, rotm(*rng.uniform(0, 360, 3)) if dirs else None, p, rng.uniform(*size)) for p in inside(rng, n, r)])


def helix(r, k, ph=0, th=.02, n=70, seg=6):
    u = np.linspace(.045, .955, n); return tube(arcp(u, u * TAU * k + ph, np.full(n, r)), th, seg)


def ribbon(r0, r1, k, ph=0, n=60, w=.012):
    u = np.linspace(.05, .95, n); G = []
    for (r, s) in ((r0, 1), (r1, 1), (r1, -1), (r0, -1)):
        G.append(arcp(u, u * TAU * k + ph, np.full(n, r)) + np.array([0, s * w, 0]))
    return grid_mesh(np.stack(G, 1), False, True)


def leafy(L, W):
    return tf(blade(L, W, .008, L * .2, nu=9, nv=6), None, (0, 0, -L / 2))


INC = {
    'bubbles': lambda r, c: [(scatter_in(r, ball(.03, nu=10, nv=7), 60, .74, (.3, 1.5)), 'cglass', c[0])],
    'gold': lambda r, c: [(scatter_in(r, tf(prism(ngon2(5, .035), .004, 0), None), 90, .78, (.4, 1.4)), 'gold', '#f2c14e')],
    'silver': lambda r, c: [(scatter_in(r, tf(prism(ngon2(6, .03), .004, 0), None), 100, .78, (.4, 1.4)), 'metal', '#e8edf2')],
    'glitter': lambda r, c: [(scatter_in(r, prism(ngon2(6, .02), .004, 0), 70, .8, (.6, 1.3)), 'metal', x) for x in c],
    'stars': lambda r, c: [(scatter_in(r, prism(star2(5, .07, .03), .014, 0), 16, .66, (.7, 1.2)), 'gold', '#ffe08a'), (scatter_in(r, ball(.012, nu=6, nv=4), 50, .8), 'plastic', '#ffffff')],
    'hearts': lambda r, c: [(scatter_in(r, prism(heart2(.06, 24), .02, .004, 1), 17, .66, (.7, 1.3)), 'gloss', c[-1])],
    'petals': lambda r, c: [(scatter_in(r, leafy(.15, .06), 22, .66), 'silicone', c[-1]), (scatter_in(r, leafy(.1, .045), 14, .7), 'silicone', c[0])],
    'leaves': lambda r, c: [(scatter_in(r, leafy(.18, .045), 20, .62), 'silicone', '#4f9a4a'), (scatter_in(r, ball(.018, nu=8, nv=6), 24, .74), 'cglass', '#ffffff')],
    'snow': lambda r, c: [(scatter_in(r, ball(.017, nu=8, nv=6), 150, .8, (.5, 1.4)), 'plastic', '#ffffff')],
    'pearl': lambda r, c: [(cat([tf(ball(.085, nu=18, nv=12), None, p) for p in arcp(np.linspace(.12, .88, 6), np.zeros(6), np.zeros(6))]), 'ceramic', '#fff4ea')],
    'beads': lambda r, c: [(scatter_in(r, ball(.045, nu=12, nv=8), 14, .66, (.7, 1.2)), 'gloss', x) for x in c],
    'swirl': lambda r, c: [(ribbon(.08, .72, .75, i * TAU / 3), 'gloss', c[i % len(c)]) for i in range(3)],
    'cateye': lambda r, c: [(ribbon(.0, .62, .4, i * TAU / 4), 'gloss', c[i % len(c)]) for i in range(4)],
    'thread': lambda r, c: [(cat([helix(.74, 1.0, i * TAU / 10, .012) for i in range(10)]), 'plastic', c[-1]), (cat([helix(.45, -1.4, i * TAU / 5, .012) for i in range(5)]), 'plastic', '#ffffff')],
    'lattice': lambda r, c: [(cat([helix(.76, .8, i * TAU / 8, .011) for i in range(8)] + [helix(.72, -.8, i * TAU / 8, .011) for i in range(8)]), 'plastic', c[-1])],
    'core': lambda r, c: [(tube(arcp(np.linspace(.04, .96, 40), np.zeros(40), np.zeros(40)), R0 * .36, 24), 'gloss', c[-1])],
    'spring': lambda r, c: [(helix(.6, 7, 0, .016, 220, 8), 'metal', '#dfe5ea')],
    'copper': lambda r, c: [(helix(.62, 5, 0, .02, 180, 8), 'metal', '#e08a5a')],
    'fishes': lambda r, c: [(cat([tf(cat([ball(1, .07, .025, .035, 12, 8), tf(prism([(-.02, 0), (.05, .04), (.05, -.04)], .01, 0), rotm(90, 0, 0), (.08, 0, 0))]), rotm(0, r.uniform(-40, 40), r.uniform(0, 360)), p) for p in inside(r, 5, .5)]), 'gloss', '#ff7a2a'), (scatter_in(r, ball(.018, nu=8, nv=6), 22, .74), 'cglass', '#ffffff')],
    'smoke': lambda r, c: [(cat([tube(arcp(np.linspace(.06, .94, 60), np.linspace(0, 5, 60) + i * 2.1 + .8 * np.sin(np.linspace(0, 9, 60) + i), .34 + .2 * np.sin(np.linspace(0, 7, 60) + i * 2)), .018 + .05 * np.abs(np.sin(np.linspace(0, 8, 60) + i)), 10) for i in range(3)]), 'gel', c[-1])],
    'mille': lambda r, c: [(cat([tf(prism([(.055 * (1 + .35 * math.cos(6 * a)) * math.cos(a), .055 * (1 + .35 * math.cos(6 * a)) * math.sin(a)) for a in np.linspace(0, TAU, 36, endpoint=False)], .03, .005, 1), rotm(*r.uniform(0, 360, 3)), p) for p in inside(r, 13, .66)]), 'gloss', c[0]), (scatter_in(r, ball(.024, nu=8, nv=6), 20, .7), 'gloss', c[-1])],
    'sandline': lambda r, c: [(scatter_in(r, ball(.012, nu=6, nv=4), 200, .55, (.6, 1.5)), 'matte', x) for x in c[:2]],
    'confetti': lambda r, c: [(scatter_in(r, rbox(.05, .05, .008, .002, 1), 18, .72, (.6, 1.3)), 'gloss', x) for x in c],
    'dna': lambda r, c: [(helix(.52, 1.5, 0, .026, 80, 8), 'gloss', c[0]), (helix(.52, 1.5, PI, .026, 80, 8), 'gloss', c[-1]), (cat([tube(np.array([arcp(np.array([u]), np.array([u * TAU * 1.5]), np.array([.52]))[0], arcp(np.array([u]), np.array([u * TAU * 1.5 + PI]), np.array([.52]))[0]]), .013, 6) for u in np.linspace(.08, .92, 14)]), 'plastic', '#ffffff')],
    'planets': lambda r, c: [(cat([cat([tf(ball(.06, nu=14, nv=10), None, p), tf(tube([(math.cos(a) * .1, math.sin(a) * .1, 0) for a in np.linspace(0, TAU, 24, endpoint=False)], .009, 6, True), rotm(*r.uniform(-60, 60, 3)), p)]) for p in inside(r, 5, .42)]), 'gloss', c[-1]), (scatter_in(r, ball(.01, nu=6, nv=4), 60, .8), 'plastic', '#ffffff')],
    'crystal': lambda r, c: [(scatter_in(r, (lambda V, N, C, T: (V, N, T))(*flatten(*(lambda m: (m[0], None, m[2]))(lathe([(0, -.08), (.03, -.05), (.03, .05), (0, .08)], 6)))), 18, .64, (.6, 1.4)), 'gloss', c[-1])],
}


# ---- catalogue -------------------------------------------------------------
P = {  # palettes
    'mint': ('#a8e6cf', '#6fcfb0', '#ffffff'), 'peach': ('#ffc9b0', '#ff9f8a', '#fff1e6'), 'lav': ('#cbb8f0', '#a58be0', '#f1eaff'), 'sky': ('#a9d4f5', '#6fb0e8', '#eef7ff'), 'butter': ('#ffe59a', '#ffcf55', '#fffbe8'),
    'rose': ('#f7a8b8', '#e8738f', '#ffe7ec'), 'milk': ('#fbf6ee', '#e9dfd0', '#ffffff'), 'ink': ('#3c4250', '#23262f', '#8c96aa'), 'sage': ('#b7c9a4', '#8aa777', '#eef3e6'), 'sea': ('#5cb8b2', '#2b8a94', '#cdeeea'),
    'coral': ('#ff8b73', '#f2604a', '#ffd9cc'), 'berry': ('#a63a6b', '#72264d', '#f0b3cf'), 'choco': ('#8a5a3c', '#5e3a26', '#e8cdb2'), 'lemon': ('#f3ee7a', '#d8d23c', '#fdfbd6'), 'ice': ('#d9eef7', '#b3d9ec', '#ffffff'),
    'sakura': ('#ffd3dd', '#ffb0c4', '#fff4f7'), 'forest': ('#4f8a5b', '#2f5f40', '#bfe0c0'), 'grape': ('#7b5bb5', '#543a8c', '#d8c8f2'), 'amber': ('#e8a13a', '#b86f1a', '#ffe2ae'), 'smoke': ('#a7adb5', '#7a828c', '#e9ecef'),
    'candy': ('#ff9ecb', '#8fd0ff', '#fff2a8'), 'tri': ('#ff8a7a', '#ffd76a', '#7ac7e0'), 'soda': ('#7fd4f0', '#ffffff', '#ff9fb5'), 'matcha': ('#a9bf5e', '#7a9438', '#f2f0d4'), 'clay': ('#cf8d6b', '#a8674a', '#f0d3c1'), 'night': ('#2f3f74', '#1c274d', '#ffd98a'), 'red': ('#d8343f', '#a11f2c', '#ffc7c4'), 'lime': ('#bfe86a', '#93cc36', '#f6ffd9'), 'teal': ('#2fa79a', '#1d7a74', '#c6f0ea'), 'mono': ('#f4f4f4', '#2b2b2f', '#9a9aa2'), 'aqua': ('#8ce4e0', '#4cc3cc', '#eafffd'), 'orange': ('#ff9a3d', '#f07818', '#ffe3c2'),
}

FROST = """
薄荷霜竹節|bamboo|smooth|mint|18
蜜桃霜圓珠|bead|smooth|peach|16
薰衣草螺旋|twist|twist|lav|18
晴空細羅紋|finerib|smooth|sky|18
奶油鬆餅格|waffle|waffle|butter|16
玫瑰花瓣稜|flute|bulb|rose|18
牛奶糖扭結|candy|candy|milk|16
墨黑六角柱|hex|hex|ink|18
鼠尾草樹皮|bark|bark|sage|14
海玻璃光面|smooth|smooth|sea|18
珊瑚礁紋路|coral|bubble|coral|16
莓果釘珠|dot|rib|berry|18
可可磚牆|brick|brick|choco|16
檸檬凹點|dent|smooth|lemon|18
冰晶切面|lowpoly|lowpoly|ice|16
櫻花浮雕|flower|smooth|sakura|18
森林藤脈|vein|vein|forest|16
葡萄魚鱗|fish|fish|grape|18
琥珀蜂巢|honey|honey|amber|16
灰霧鵝卵石|pebble|pebble|smoke|14
糖果雙色環|ring|smooth|candy|20
三原色齒輪|gear|gear|tri|18
汽水泡泡|bubble|smooth|soda|18
抹茶波浪|wave|wave|matcha|18
陶土陶輪紋|sand|sand|clay|16
夜空凸星|starb|smooth|night|18
朱紅燈籠|lantern|lantern|red|16
萊姆鳳梨皮|pineapple|pineapple|lime|14
湖綠鱗甲|scale|scale|teal|18
黑白棋盤編|weave|weave|mono|16
水藍雙螺旋|dhelix|dhelix|aqua|18
暖橘南瓜|pumpkin|pumpkin|orange|14
薄荷毛線|knit|knit|mint|16
蜜桃愛心|heart|smooth|peach|18
薰衣草麻花|braid|braid|lav|16
天空雲朵|cloud|cloud|sky|14
奶油玉米粒|corn|corn|butter|16
玫瑰鋸齒|zig|zig|rose|18
牛奶脊骨|spine|spine|milk|16
墨色裂紋|crackle|crackle|ink|18
鼠尾草仙人掌|cactus|cactus|sage|16
海藍貝殼|shell|shell|sea|16
珊瑚方柱|square|square|coral|16
莓果繩索|rope|rope|berry|18
可可月球坑|crater|crater|choco|16
檸檬三角柱|tri|tri|lemon|14
冰霜雪花|snowf|smooth|ice|18
櫻花藕節|lotus|lotus|sakura|14
森林寶塔|pagoda|pagoda|forest|16
葡萄圓八角|oct|bead|grape|18
琥珀沙漏|hour|bulb|amber|16
灰霧錘目|hammer|hammer|smoke|18
糖果人字紋|chevron|chevron|candy|18
三色大珠|bigbead|bigbead|tri|14
汽水螺絲|screw|smooth|soda|18
抹茶菱格|diamond|diamond|matcha|16
陶土階梯|step|step|clay|14
夜空月牙|moonb|smooth|night|18
朱紅星柱|star|star|red|16
萊姆水滴|drop|smooth|lime|18
湖綠迷宮|maze|maze|teal|16
黑白斑馬環|rib|finerib|mono|20
水藍蜂窩孔|comb|smooth|aqua|16
暖橘吸盤|tentacle|smooth|orange|18
薄荷交錯波|moire|moire|mint|18
蜜桃扭方|square_twist|square_twist|peach|16
薰衣草寶石|gem|smooth|lav|18
天空直槽|slot|slot|sky|16
奶油小燈泡|bulb|bulb|butter|14
玫瑰扭六角|hex_twist|hex_twist|rose|18
牛奶岩塊|rock|rock|milk|14
墨黑鑽切|dia|dia|ink|16
鼠尾草竹珠|bamboo|bead|sage|18
海玻璃浪環|rib|wave|sea|18
珊瑚點與環|dot|ring|coral|16
莓果花與稜|flower|flute|berry|18
可可餅乾格|waffle|dent|choco|16
檸檬葉脈|vein|smooth|lemon|18
冰柱碎角|shard|shard|ice|14
櫻花心與星|heart|starb|sakura|16
森林松果|scale|bark|forest|16
葡萄串珠|bubble|bead|grape|18
琥珀蜂窩雙面|honey|comb|amber|16
灰霧隕石|crater|rock|smoke|14
糖果扭扭棒|candy|rope|candy|18
三色階梯環|step|ring|tri|16
汽水鏡球|disco|smooth|soda|18
抹茶編籃|weave|bamboo|matcha|16
陶土繩紋陶|rope|sand|clay|18
夜空星月|starb|moonb|night|20
朱紅鼓身|cut|cut|red|16
萊姆軟刺|cactus|dot|lime|18
湖綠鱗與浪|fish|wave|teal|18
黑白骨節|spine|smooth|mono|16
水藍冰裂|crackle|pebble|aqua|18
暖橘燈籠果|lantern|bulb|orange|14
薄荷風箏切|kite|kite|mint|16
蜜桃棉花雲|cloud|smooth|peach|18
牛奶編髮|braid|knit|milk|16
薰衣草雪|snowf|flower|lav|20
""".strip().split('\n')

GLASS = """
清透純玻璃|smooth|smooth|ice|none|18
金箔流光|smooth|smooth|milk|gold|18
深海氣泡|smooth|smooth|sea|bubbles|18
彈珠貓眼|smooth|smooth|tri|cateye|16
威尼斯拉絲|smooth|smooth|sky|thread|18
櫻花封存|smooth|smooth|sakura|petals|18
初雪水晶球|smooth|smooth|ice|snow|18
銀河星屑|smooth|smooth|night|stars|18
糖果旋風|smooth|smooth|candy|swirl|16
綠葉標本|smooth|smooth|sage|leaves|16
珍珠項鍊|smooth|smooth|milk|pearl|18
亮片派對|smooth|smooth|candy|glitter|18
金魚缸|smooth|smooth|aqua|fishes|14
銅線圈|smooth|smooth|amber|copper|16
不鏽鋼彈簧|smooth|smooth|smoke|spring|16
墨煙|smooth|smooth|ink|smoke|18
千花玻璃|smooth|smooth|soda|mille|16
愛心漂流瓶|smooth|smooth|rose|hearts|18
彩色糖珠|smooth|smooth|tri|beads|18
雙螺旋基因|smooth|smooth|grape|dna|16
行星軌道|smooth|smooth|night|planets|14
紫水晶簇|smooth|smooth|lav|crystal|16
彩紙慶典|smooth|smooth|tri|confetti|18
細沙時光|smooth|smooth|amber|sandline|16
蕾絲網格|smooth|smooth|milk|lattice|18
糖心琉璃|smooth|smooth|coral|core|18
鑽石切割|gem|gem|ice|none|16
祖母綠方切|emerald|emerald|forest|none|14
紅寶石星芒|dia|dia|red|none|16
藍寶石碎切|rock|rock|night|none|14
黃水晶稜鏡|prismcut|prismcut|lemon|none|16
紫晶六角|hex|hex|grape|none|18
冰柱八角|oct|oct|ice|none|16
鏡球切面|disco|disco|smoke|none|18
玫瑰石英|lowpoly|lowpoly|rose|none|16
橄欖石風箏切|kite|kite|lime|none|16
冰塊方條|square|square|ice|bubbles|14
玻璃竹|bamboo|bamboo|forest|none|18
琉璃葫蘆|bigbead|bigbead|amber|gold|14
露珠串|bead|bead|aqua|none|18
錘目水杯|hammer|hammer|sky|none|16
雨窗水滴|drop|drop|ice|none|18
螺旋糖玻璃|twist|twist|peach|none|18
麻花玻璃棒|rope|rope|candy|none|16
復古條紋杯|flute|flute|mint|none|18
釘珠牛奶杯|dot|dot|milk|none|16
復古格紋杯|waffle|waffle|amber|none|16
菱格香水瓶|diamond|diamond|sakura|gold|16
冰裂琉璃|crackle|crackle|aqua|none|18
蜂蜜罐|honey|honey|amber|bubbles|16
海浪玻璃|wave|wave|sea|bubbles|18
星星燈飾|starb|smooth|butter|glitter|16
愛心糖罐|heart|heart|rose|none|16
雪花水晶|snowf|smooth|ice|snow|18
沙漏琉璃|hour|hour|sky|sandline|16
燈泡鎢絲|bulb|bulb|butter|copper|14
南瓜燈罩|pumpkin|pumpkin|orange|none|14
貝殼虹彩|shell|shell|sakura|pearl|16
水管冷凝|rib|rib|smoke|bubbles|18
彈珠汽水|smooth|bead|soda|beads|18
碧海金沙|smooth|wave|teal|gold|18
薄荷冰塊|square|lowpoly|mint|bubbles|16
焦糖琥珀|smooth|hammer|amber|leaves|14
草莓果凍杯|flute|smooth|coral|hearts|18
藍莓氣泡|bubble|bubble|grape|bubbles|16
檸檬蘇打|smooth|finerib|lemon|bubbles|18
西瓜拉糖|candy|smooth|red|beads|18
極光拉絲|twist|smooth|aqua|thread|18
流星雨|smooth|star|night|silver|18
香檳氣泡|smooth|oct|butter|bubbles|18
聖誕玻璃球|bulb|smooth|red|snow|16
冰川裂隙|crackle|shard|ice|none|14
螢火蟲瓶|smooth|lantern|forest|stars|16
湖底鵝卵石|pebble|pebble|teal|none|16
糖衣繽紛|dot|smooth|candy|confetti|18
白瓷青花線|smooth|smooth|sky|lattice|20
楓葉琥珀|smooth|hex|orange|petals|16
夜光海藻|smooth|vein|teal|smoke|18
水母漂浮|smooth|bulb|lav|smoke|14
黑曜石|rock|cut|ink|none|16
透明魚鱗|fish|fish|aqua|none|18
玻璃脊骨|spine|spine|ice|none|16
千層拉糖|ring|ring|peach|core|16
雙色彈珠|bigbead|bead|tri|cateye|16
櫻桃蘇打|smooth|bead|red|bubbles|18
奶油拉花|smooth|smooth|choco|swirl|18
紫藤花瀑|smooth|flute|lav|petals|18
青蘋果糖|twist|square_twist|lime|none|16
星空基因|smooth|gem|night|dna|14
玻璃雲朵|cloud|cloud|sky|none|14
松針標本|smooth|smooth|forest|leaves|20
銀箔月光|smooth|moonb|smoke|silver|18
沙灘拾貝|smooth|shell|butter|sandline|16
蜜桃珍珠|smooth|bulb|peach|pearl|16
霓虹螺絲|screw|screw|candy|none|18
玫瑰金線圈|smooth|smooth|sakura|copper|18
彩虹千花|smooth|dent|tri|mille|16
琉璃寶塔|pagoda|pagoda|amber|none|16
萬花筒|dia|gem|candy|crystal|14
宇宙塵埃|smooth|smooth|ink|planets|16
""".strip().split('\n')

JOINTS = [('metal', '#e9edf1'), ('gold', '#f1cf8a'), ('gloss', '#ffffff'), ('metal', '#f0c3ad')]


def build(i, it, key, out, res, spp, noexp, kind='frost'):
    f = it.split('|'); name, a, b, pal = f[:4]; n = int(f[-1]) - 4; inc = f[4] if kind == 'glass' else None
    c = P[pal]; rng = np.random.default_rng(i * 31 + (0 if kind == 'frost' else 5000))
    ps = poses()[n]; th = list(ps[(i * 5 + (3 if kind == 'glass' else 0)) % len(ps)]); fr, _ = chain(th)
    mt = 'frost' if kind == 'frost' else 'glass'
    M = Model(i); meshes = {}
    # colours along each segment
    three = pal in ('candy', 'tri', 'soda', 'mono')
    def colr(j):
        if kind == 'glass':
            base = lin(c[j % 3] if three else c[j % 2]); base = base * .82 + .18 * np.ones(3)
            if pal in ('ink',): base = lin(c[j % 2]) * .9
            return lambda V: base * np.ones((len(V), 3))
        A, B2 = (c[j % 3], c[j % 3]) if three else ((c[0], c[1]) if j % 2 == 0 else (c[1], c[0]))
        if (i % 3) == 0 and not three:
            return lambda V: mixc(A, B2, sstep(.1, .9, np.arctan2(V[:, 2], 1 - V[:, 0]) / HP))
        if (i % 3) == 1 and not three:
            return lambda V: mixc(A, c[2], np.clip(.35 * noise(V, 1.8, i) + .3, 0, 1))
        return A
    nvar = 3 if three else 2
    variants = []
    for j in range(nvar):
        shape = a if j % 2 == 0 else b
        if three and j == 2: shape = a
        ms = seg_mesh(shape); parts = [(ms, mt, colr(j))]
        if inc and inc != 'none':
            parts += INC[inc](np.random.default_rng(i * 7 + j), c)
        variants.append(parts)
    jm, jc = JOINTS[i % 4]
    # bake AO per variant alone, joints separately
    obs = []; data = {}
    for j, parts in enumerate(variants):
        V0, N0, T0 = parts[0][0]; ao = bake_ao(V0, T0, 24, .5) if kind == 'frost' else np.ones(len(V0))
        for k, (m, mat, col) in enumerate(parts):
            C = np.asarray(col(m[0]) if callable(col) else np.broadcast_to(lin(col), (len(m[0]), 3)), np.float32)
            data[(j, k)] = (m, mat, C, ao if k == 0 else np.ones(len(m[0])))
    J = joint_mesh()
    pts = np.concatenate([(np.asarray(variants[q % nvar][0][0][0][::7]) @ fr[q][:3, :3].T + fr[q][:3, 3]) for q in range(n)])
    cen = pts.mean(0); _, _, Vt = np.linalg.svd(pts - cen, full_matrices=False)
    if np.linalg.det(Vt) < 0: Vt[2] *= -1
    Rw = Vt                                    # lay the flattest direction upright
    q = (pts - cen) @ Rw.T; lo, hi = q.min(0), q.max(0); k = 2.3 / max(hi - lo); sh = -(lo + hi) / 2; sh[2] = -lo[2]
    W = np.eye(4); W[:3, :3] = Rw * k; W[:3, 3] = (-Rw @ cen + sh) * k
    verts = 0; me = {}
    for (j, kk), (m, mat, C, ao) in data.items():
        ob = make_object(f'x_tmp{j}_{kk}', *m[:2], m[2], C, material(mat), ao); me[(j, kk)] = ob.data; bpy.data.objects.remove(ob); verts += len(m[0])
    jo = make_object('x_tmpj', *J[:2], J[2], np.broadcast_to(lin(jc), (len(J[0]), 3)), material(jm), np.ones(len(J[0]))); jme = jo.data; bpy.data.objects.remove(jo)
    for q in range(n):
        Mx = Matrix((W @ fr[q]).tolist())
        for (j, kk), d in me.items():
            if j == q % nvar:
                o = bpy.data.objects.new(f'x_s{q:02d}v{j}.{kk}', d); bpy.context.scene.collection.objects.link(o); o.matrix_world = Mx; obs.append(o)
        o = bpy.data.objects.new(f'x_j{q:02d}', jme); bpy.context.scene.collection.objects.link(o); o.matrix_world = Mx; obs.append(o)
    bpy.context.view_layer.update()
    P2 = (pts - cen) @ Rw.T * k + sh * k; c0 = (P2.min(0) + P2.max(0)) / 2; r = float(np.sqrt(((P2 - c0) ** 2).sum(1)).max())
    render(f'{out}/png/{key}.png', c0, r * .95, 0, 46, res, spp)
    if not noexp:
        # one of each part at the origin; the site strings them into the closed chain
        lib = []
        for (j, kk), d in list(me.items()) + [(('j', 0), jme)]:
            o = bpy.data.objects.new(f'x_v{j}_{kk}', d); bpy.context.scene.collection.objects.link(o); lib.append(o)
        bpy.context.view_layer.update(); export(lib, f'{out}/raw/{key}.glb')
    return dict(id=key, name=name, verts=verts, W=[round(float(x), 5) for x in W[:3].ravel()], mat=mt, n=n, nv=nvar, angles=[round(float(x), 5) for x in th], inc=inc, shape=[a, b], pal=pal, box=[[round(float(x), 3) for x in P2.min(0)], [round(float(x), 3) for x in P2.max(0)]])


if __name__ == '__main__':
    poses(); print(len(FROST), len(GLASS), len(set(FROST)), [f for f in FROST + GLASS for s in f.split('|')[1:3] if s not in SH and s not in FACET], [f for f in GLASS if f.split('|')[4] not in INC and 'none' not in f])
