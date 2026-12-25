"""TikASMR modelling core, runs inside Blender (bpy).

Soft shapes are sculpted as smooth distance fields and meshed onto the exact
surface. Hard shapes go through Blender meshes, curves and modifiers. Every
part ends up in one Model, gets ambient occlusion baked in Cycles, a thumbnail
rendered in Cycles, and is exported as GLB by Blender's glTF exporter.
"""
import bpy, bmesh, math, os, json
import numpy as np
from mathutils import Matrix, Vector

PI = math.pi
TAU = math.tau


# ------------------------------------------------------------------ colour
def lin(h):
    """sRGB hex -> linear rgb"""
    if not isinstance(h, str):
        return np.asarray(h, np.float32)
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    v = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4).astype(np.float32)


def mixc(a, b, t):
    a, b = lin(a), lin(b)
    t = np.clip(np.asarray(t, np.float32), 0, 1)
    if t.ndim:
        t = t[:, None]
    return a * (1 - t) + b * t


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- noise
def _hash(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 % 1000003 * 7919 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff).astype(np.float32) / 0xffffff


def noise(P, f=1., seed=0):
    """value noise, -1..1"""
    Q = np.asarray(P, np.float64) * f + 1000.
    I = np.floor(Q).astype(np.int64)
    t = (Q - I).astype(np.float32)
    t = t * t * t * (t * (t * 6 - 15) + 10)
    i, j, k = I.T
    x, y, z = t.T
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (x if a else 1 - x) * (y if b else 1 - y) * (z if c else 1 - z)
                r = r + w * _hash(i + a, j + b, k + c, seed)
    return r * 2 - 1


def fbm(P, f=1., o=3, seed=0):
    r, a = 0, 1.
    for i in range(o):
        r = r + a * noise(P, f * 2 ** i, seed + i * 17)
        a *= .5
    return r / (2 - 2 * a)


def cells(P, f=1., seed=0, jit=1.):
    """worley noise: (f1, f2, id 0..1)"""
    Q = np.asarray(P, np.float64) * f + 1000.
    I = np.floor(Q).astype(np.int64)
    n = len(Q)
    d1 = np.full(n, 9., np.float32); d2 = d1.copy(); ids = np.zeros(n, np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                i, j, k = I[:, 0] + a, I[:, 1] + b, I[:, 2] + c
                p = np.stack([i + .5 + jit * (_hash(i, j, k, seed) - .5),
                              j + .5 + jit * (_hash(i, j, k, seed + 1) - .5),
                              k + .5 + jit * (_hash(i, j, k, seed + 2) - .5)], 1)
                d = np.sqrt(((p - Q) ** 2).sum(1)).astype(np.float32)
                near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d))
                ids = np.where(near, _hash(i, j, k, seed + 3), ids)
                d1 = np.where(near, d, d1)
    return d1, d2, ids


# ------------------------------------------------------- distance field DSL
def rotm(rx, ry, rz):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return (Z @ Y @ X).astype(np.float32)


class F:
    """distance field node: f(P, want_colour) -> (d, colour | None)"""
    def __init__(s, f, col=None):
        s.f, s.col = f, col

    def __call__(s, P, w=False):
        d, c = s.f(P, w)
        if w and s.col is not None:
            if callable(s.col):
                c = np.asarray(s.col(P), np.float32)
                if c.ndim == 1:
                    c = np.broadcast_to(c, (len(P), 3))
            else:
                c = np.broadcast_to(s.col, (len(P), 3))
        if w and c is None:
            c = np.ones((len(P), 3), np.float32) * .8
        return d, c

    def c(s, h):
        return F(s.f if s.col is None else s.__call__, h if callable(h) else lin(h))

    def g(s, a, b, z0=-1, z1=1, ax=2):
        return s.c(lambda P: mixc(a, b, sstep(z0, z1, P[:, ax])))

    def at(s, x=0, y=0, z=0):
        o = np.array([x, y, z], np.float32)
        return F(lambda P, w: s(P - o, w))

    def rot(s, x=0, y=0, z=0):
        m = rotm(x, y, z)
        return F(lambda P, w: s(P @ m, w))

    def sc(s, k):
        def f(P, w):
            d, c = s(P / k, w)
            return d * k, c
        return F(f)

    def sq(s, x=1, y=1, z=1):
        v = np.array([x, y, z], np.float32); m = float(min(x, y, z))
        def f(P, w):
            d, c = s(P / v, w)
            return d * m, c
        return F(f)

    def mx(s):
        """mirror across x"""
        def f(P, w):
            Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0])
            return s(Q, w)
        return F(f)

    def my(s):
        def f(P, w):
            Q = P.copy(); Q[:, 1] = np.abs(Q[:, 1])
            return s(Q, w)
        return F(f)

    def pol(s, n, off=0.):
        """repeat n times around z; the child sits at +x"""
        def f(P, w):
            a = np.arctan2(P[:, 1], P[:, 0]) + off
            st = TAU / n
            a = a - st * np.round(a / st)
            r = np.hypot(P[:, 0], P[:, 1])
            return s(np.stack([r * np.cos(a), r * np.sin(a), P[:, 2]], 1), w)
        return F(f)

    def dsp(s, h):
        """push the surface outward by h(P)"""
        def f(P, w):
            d, c = s(P, w)
            return d - h(P).astype(np.float32), c
        return F(f)

    def grow(s, r):
        def f(P, w):
            d, c = s(P, w)
            return d - r, c
        return F(f)

    def warp(s, h):
        return F(lambda P, w: s(h(P).astype(np.float32), w))

    def bend(s, k):
        """curl along x, up at the ends when k > 0"""
        def h(P):
            a = k * P[:, 0]
            c, n = np.cos(a), np.sin(a)
            return np.stack([c * P[:, 0] + n * P[:, 2], P[:, 1], -n * P[:, 0] + c * P[:, 2]], 1)
        return s.warp(h)

    def twist(s, k):
        def h(P):
            a = k * P[:, 2]
            c, n = np.cos(a), np.sin(a)
            return np.stack([c * P[:, 0] + n * P[:, 1], -n * P[:, 0] + c * P[:, 1], P[:, 2]], 1)
        return s.warp(h)


def _n(v):
    return np.sqrt((v * v).sum(1))


def S(r=1., x=0, y=0, z=0):
    return F(lambda P, w: (_n(P) - r, None)).at(x, y, z)


def E(rx, ry, rz, x=0, y=0, z=0):
    r = np.array([rx, ry, rz], np.float32)
    def f(P, w):
        k0 = _n(P / r); k1 = _n(P / (r * r)) + 1e-6
        return k0 * (k0 - 1) / k1, None
    return F(f).at(x, y, z)


def B(hx, hy, hz, r=.1, x=0, y=0, z=0):
    h = np.array([hx - r, hy - r, hz - r], np.float32)
    def f(P, w):
        q = np.abs(P) - h
        return _n(np.maximum(q, 0)) + np.minimum(q.max(1), 0) - r, None
    return F(f).at(x, y, z)


def CY(r, h, rd=.05, x=0, y=0, z=0):
    """vertical cylinder, half height h"""
    def f(P, w):
        a = np.hypot(P[:, 0], P[:, 1]) - r + rd
        b = np.abs(P[:, 2]) - h + rd
        return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - rd, None
    return F(f).at(x, y, z)


def CAP(a, b, r1, r2=None):
    """capsule from a to b with radius blending r1 -> r2"""
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    r2 = r1 if r2 is None else r2
    ab = b - a; L = float(ab @ ab) + 1e-9
    def f(P, w):
        t = np.clip((P - a) @ ab / L, 0, 1)
        return _n(P - a - t[:, None] * ab) - (r1 + (r2 - r1) * t), None
    return F(f)


def PATH(pts, r):
    """tube through points; r is a number or one radius per point"""
    rs = [r] * len(pts) if np.isscalar(r) else r
    segs = [CAP(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)]
    def f(P, w):
        d = segs[0].f(P, False)[0]
        for s in segs[1:]:
            d = np.minimum(d, s.f(P, False)[0])
        return d, None
    return F(f)


def T(R, r, x=0, y=0, z=0):
    return F(lambda P, w: (np.hypot(np.hypot(P[:, 0], P[:, 1]) - R, P[:, 2]) - r, None)).at(x, y, z)


def _poly(x, y, V):
    V = np.asarray(V, np.float32); n = len(V)
    d = np.full(len(x), 1e9, np.float32); s = np.ones(len(x), np.float32)
    for i in range(n):
        a, b = V[i], V[i - 1]
        e = b - a
        wx, wy = x - a[0], y - a[1]
        t = np.clip((wx * e[0] + wy * e[1]) / (e @ e + 1e-12), 0, 1)
        d = np.minimum(d, (wx - e[0] * t) ** 2 + (wy - e[1] * t) ** 2)
        c1, c2, c3 = y >= a[1], y < b[1], e[0] * wy > e[1] * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


def RV(pts, rd=.04):
    """revolve a closed (r, z) polygon around z"""
    return F(lambda P, w: (_poly(np.hypot(P[:, 0], P[:, 1]), P[:, 2], pts) - rd, None))


def EX(pts, h, rd=.06):
    """extrude an (x, z) outline along y, half depth h, pillowy edge rd"""
    def f(P, w):
        a = _poly(P[:, 0], P[:, 2], pts) + rd * .0
        b = np.abs(P[:, 1]) - h + rd
        a = a + rd
        return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - rd, None
    return F(f)


def PUFF(pts, h, k=1.):
    """pillow: thickness swells toward the middle of an (x, z) outline"""
    def f(P, w):
        a = -_poly(P[:, 0], P[:, 2], pts)
        t = h * np.sqrt(np.clip(a / k, 0, 1) * (2 - np.clip(a / k, 0, 1)))
        return np.where(a > 0, np.maximum(np.abs(P[:, 1]) - t, -a) * .7, np.hypot(-a, P[:, 1])) - .02, None
    return F(f)


def U(*n, k=.08, sharp=.12):
    """smooth union, colours stay crisp at the seam"""
    def f(P, w):
        d, c = n[0](P, w)
        for m in n[1:]:
            e, g = m(P, w)
            if w:
                h = np.clip(.5 + .5 * (e - d) / max(k * sharp, .008), 0, 1)[:, None]
                c = g * (1 - h) + c * h
            if k > 0:
                h = np.clip(.5 + .5 * (e - d) / k, 0, 1)
                d = e * (1 - h) + d * h - k * h * (1 - h)
            else:
                d = np.minimum(d, e)
        return d, c
    return F(f)


def X(a, *bs, k=.05, paint=True):
    """carve bs out of a; the cut takes the cutter's colour when it has one"""
    def f(P, w):
        d, c = a(P, w)
        for b in bs:
            e, g = b(P, w and paint)
            if w and paint and (b.col is not None):
                h = np.clip(.5 + .5 * (-e - d) / .015, 0, 1)[:, None]
                c = c * (1 - h) + g * h
            h = np.clip(.5 - .5 * (d + e) / k, 0, 1)
            d = d * (1 - h) - e * h + k * h * (1 - h)
        return d, c
    return F(f)


def I(a, b, k=.03):
    def f(P, w):
        d, c = a(P, w); e, _ = b(P, False)
        h = np.clip(.5 - .5 * (e - d) / k, 0, 1)
        return e * (1 - h) + d * h + k * h * (1 - h), c
    return F(f)


# outlines -----------------------------------------------------------------
def star2(n=5, R=1., r=.5, rot=0.):
    return [((R if i % 2 == 0 else r) * math.sin(PI * i / n + rot), (R if i % 2 == 0 else r) * math.cos(PI * i / n + rot)) for i in range(2 * n)]


def heart2(s=1., n=56):
    o = []
    for i in range(n):
        t = TAU * i / n
        o.append((s * math.sin(t) ** 3 * .94, s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 + .12 * s))
    return o


def ngon2(n, R=1., rot=0.):
    return [(R * math.sin(TAU * i / n + rot), R * math.cos(TAU * i / n + rot)) for i in range(n)]


def spline2(pts, n=8):
    """closed catmull-rom through points"""
    o = []; m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = (np.array(pts[(i + j - 1) % m], float) for j in range(4))
        for k in range(n):
            t = k / n
            o.append(tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return o


def curve3(pts, n=10):
    """open catmull-rom in 3d"""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    o = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1:i + 3]
        for k in range(n):
            t = k / n
            o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    o.append(p[-2])
    return np.array(o)


# ------------------------------------------------------------------ meshing
def grad(node, V, h=.004):
    e = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], np.float32)
    g = sum(k[None] * node(V + k * h)[0][:, None] for k in e)
    return g / (_n(g)[:, None] + 1e-9)


def mesh_field(node, n=90, bound=2.2):
    """surface nets on a sparse band, then projected onto the true surface"""
    ax = np.linspace(-bound, bound, 45, dtype=np.float32)
    st = ax[1] - ax[0]
    G = np.stack(np.meshgrid(ax, ax, ax, indexing='ij'), -1).reshape(-1, 3)
    d = node(G)[0]
    near = G[d < st * 1.0]
    lo, hi = near.min(0) - st * .3, near.max(0) + st * .3
    step = float((hi - lo).max()) / n
    dim = np.ceil((hi - lo) / step).astype(int) + 3
    lo = lo - step
    # coarse pass
    q = 4
    cd = dim // q + 2
    C = np.stack(np.meshgrid(*[lo[i] + (np.arange(cd[i]) * q + q / 2 - .5) * step for i in range(3)], indexing='ij'), -1).astype(np.float32)
    dc = node(C.reshape(-1, 3))[0].reshape(cd)
    act = np.abs(dc) < step * q * 1.9
    full = np.repeat(np.repeat(np.repeat(dc, q, 0), q, 1), q, 2)[:dim[0], :dim[1], :dim[2]].astype(np.float32)
    mask = np.repeat(np.repeat(np.repeat(act, q, 0), q, 1), q, 2)[:dim[0], :dim[1], :dim[2]]
    ii = np.argwhere(mask)
    P = (lo + ii * step).astype(np.float32)
    out = np.empty(len(P), np.float32)
    for a in range(0, len(P), 200000):
        out[a:a + 200000] = node(P[a:a + 200000])[0]
    full[mask] = out
    D = full; sg = D < 0
    # cells crossing the surface
    nx, ny, nz = np.array(D.shape) - 1
    acc = np.zeros((nx, ny, nz, 3), np.float32); cnt = np.zeros((nx, ny, nz), np.float32)
    corners = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    def sub(A, o):
        return A[o[0]:o[0] + nx, o[1]:o[1] + ny, o[2]:o[2] + nz]
    for a in corners:
        for k in range(3):
            if a[k] == 0:
                b = list(a); b[k] = 1
                da, db = sub(D, a), sub(D, b)
                cr = (da < 0) != (db < 0)
                t = np.where(cr, da / np.where(da == db, 1, da - db), 0)
                for m in range(3):
                    acc[..., m] += np.where(cr, a[m] + (t if m == k else 0), 0)
                cnt += cr
    on = cnt > 0
    idx = np.full(on.shape, -1, np.int64); idx[on] = np.arange(on.sum())
    c = np.argwhere(on)
    V = (lo + (c + acc[on] / cnt[on][:, None]) * step).astype(np.float32)
    Q = []
    for k in range(3):
        u, v = (k + 1) % 3, (k + 2) % 3
        s0 = [slice(1, None)] * 3; s0[k] = slice(0, -1)
        s1 = [slice(1, None)] * 3; s1[k] = slice(1, None)
        A, Bq = sg[tuple(s0)], sg[tuple(s1)]
        cr = np.argwhere(A != Bq) + 1; cr[:, k] -= 1
        ok = np.all(cr < np.array([nx, ny, nz]), 1) & (cr[:, u] > 0) & (cr[:, v] > 0)
        cr = cr[ok]
        flip = sg[tuple(cr.T)]
        def at(du, dv):
            z = cr.copy(); z[:, u] += du; z[:, v] += dv
            return idx[tuple(z.T)]
        q4 = np.stack([at(-1, -1), at(0, -1), at(0, 0), at(-1, 0)], 1)
        q4 = np.where(flip[:, None], q4, q4[:, ::-1])
        Q.append(q4)
    Q = np.concatenate(Q); Q = Q[(Q >= 0).all(1)]
    # project and relax
    for it in range(3):
        g = grad(node, V)
        dv = node(V)[0]
        V = V - g * np.clip(dv, -step, step)[:, None]
        if it < 2:
            A = np.zeros_like(V); m = np.zeros(len(V), np.float32)
            for i in range(4):
                np.add.at(A, Q[:, i], V[Q[:, (i + 1) % 4]] + V[Q[:, (i + 3) % 4]]); np.add.at(m, Q[:, i], 2)
            L = A / np.maximum(m, 1)[:, None] - V
            L -= g * (L * g).sum(1)[:, None]
            V = V + .5 * L
    Nn = grad(node, V, step * .35)
    col = node(V, True)[1]
    T3 = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    # drop unused verts
    used = np.zeros(len(V), bool); used[T3] = True
    mp = np.cumsum(used) - 1
    return V[used], Nn[used], np.array(col[used], np.float32), mp[T3]


def grid_mesh(P, closeu=False, closev=False, flat=False):
    """quad grid (nu, nv, 3) -> V, N, T with smooth normals"""
    nu, nv = P.shape[:2]
    V = P.reshape(-1, 3)
    iu = np.arange(nu if closeu else nu - 1); iv = np.arange(nv if closev else nv - 1)
    a, b = np.meshgrid(iu, iv, indexing='ij')
    f = lambda i, j: ((i % nu) * nv + (j % nv)).ravel()
    q = np.stack([f(a, b), f(a + 1, b), f(a + 1, b + 1), f(a, b + 1)], 1)
    T3 = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    return V.astype(np.float32), vnormals(V, T3), T3


def vnormals(V, T3):
    n = np.cross(V[T3[:, 1]] - V[T3[:, 0]], V[T3[:, 2]] - V[T3[:, 0]])
    N = np.zeros_like(V, dtype=np.float64)
    for i in range(3):
        np.add.at(N, T3[:, i], n)
    return (N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)).astype(np.float32)


def flatten(V, C, T3):
    """split every triangle so it shades flat"""
    n = np.cross(V[T3[:, 1]] - V[T3[:, 0]], V[T3[:, 2]] - V[T3[:, 0]])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    W = V[T3].reshape(-1, 3)
    return W.astype(np.float32), np.repeat(n, 3, 0).astype(np.float32), (C[T3].reshape(-1, 3) if C is not None else None), np.arange(len(W)).reshape(-1, 3)


def tube(pts, r, seg=10, closed=False, prof=None):
    """tube along points; r scalar or per point; round caps when open"""
    P = np.asarray(pts, np.float64); n = len(P)
    R = np.full(n, r, float) if np.isscalar(r) else np.asarray(r, float)
    if closed:
        t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
    if not closed:
        # round caps: extra rings
        k = 4; pre = []; post = []
        for i in range(k):
            a = PI / 2 * i / k
            pre.append((P[0] - t[0] * R[0] * math.cos(a), max(R[0] * math.sin(a), 1e-4), t[0]))
            post.append((P[-1] + t[-1] * R[-1] * math.cos(a), max(R[-1] * math.sin(a), 1e-4), t[-1]))
        P = np.array([p[0] for p in pre] + list(P) + [p[0] for p in post[::-1]])
        R = np.array([p[1] for p in pre] + list(R) + [p[1] for p in post[::-1]])
        t = np.array([p[2] for p in pre] + list(t) + [p[2] for p in post[::-1]])
        n = len(P)
    u = np.cross(t[0], [0, 0, 1.]);
    if np.linalg.norm(u) < .1:
        u = np.cross(t[0], [1., 0, 0])
    u /= np.linalg.norm(u); Us = []
    for i in range(n):
        u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u) + 1e-12
        Us.append(u.copy())
    Us = np.array(Us)
    if closed:
        # spread the closing twist
        e = Us[-1] - t[0] * (Us[-1] @ t[0]); e /= np.linalg.norm(e)
        w = math.atan2(np.cross(e, Us[0]) @ t[0], e @ Us[0])
        a = w * np.arange(n) / n
        Us = Us * np.cos(a)[:, None] + np.cross(t, Us) * np.sin(a)[:, None]
    Wb = np.cross(t, Us)
    a = np.linspace(0, TAU, seg, endpoint=False)
    if prof is None:
        ca, sa = np.cos(a), np.sin(a)
    else:
        pr = np.array([prof(x) for x in a]); ca, sa = np.cos(a) * pr, np.sin(a) * pr
    G = P[:, None] + R[:, None, None] * (Us[:, None] * ca[None, :, None] + Wb[:, None] * sa[None, :, None])
    return grid_mesh(G, closed, True)


def lathe(prof, seg=64, smooth=0, arc=TAU):
    """revolve an (r, z) profile, listed from bottom to top outside"""
    p = np.array(prof, float)
    if smooth:
        q = curve3([(a, 0, b) for a, b in p], smooth); p = q[:, [0, 2]]; p[:, 0] = np.maximum(p[:, 0], 0)
    a = np.linspace(0, arc, seg, endpoint=arc < TAU - 1e-6)
    G = np.stack([p[:, 0][:, None] * np.cos(a), p[:, 0][:, None] * np.sin(a), np.repeat(p[:, 1][:, None], seg, 1)], -1)
    G = G.transpose(1, 0, 2)
    return grid_mesh(G, arc >= TAU - 1e-6, False)


def ball(r=1., sx=1, sy=1, sz=1, nu=20, nv=14):
    p = [(max(math.sin(PI * i / nv), 0) * r, -math.cos(PI * i / nv) * r) for i in range(nv + 1)]
    V, _, T3 = lathe(p, nu)
    s = np.array([sx, sy, sz])
    N = V / (s * s * 1.) * 1.
    V = (V * s).astype(np.float32); N = V / (s * s)
    return V, (N / (_n(N)[:, None] + 1e-9)).astype(np.float32), T3


def blade(L=1., W=.3, t=.04, bend=0., tip=1.6, base=.7, nu=22, nv=14, ridge=0., cup=0.):
    """leaf / petal / ear: grows along +z from the origin, faces -y"""
    u = np.linspace(0, 1, nu); a = np.linspace(0, TAU, nv, endpoint=False)
    w = W * (np.sin(PI * u ** base) ** (1 / tip)).clip(1e-3)
    w[0] = max(w[0], W * .12); w[-1] = W * .02
    th = t * (1 - .6 * u)
    X = w[:, None] * np.cos(a); q = np.cos(a)[None]
    Y = th[:, None] * np.sin(a) - bend * (u ** 2)[:, None] + cup * w[:, None] * q ** 2 - ridge * np.exp(-(q * 6) ** 2) * th[:, None]
    Z = np.repeat((u * L)[:, None], nv, 1)
    V, N, T3 = grid_mesh(np.stack([X, Y, Z], -1), False, True)
    # close the root
    c = len(V); V = np.concatenate([V, V[:nv].mean(0)[None]]); 
    T3 = np.concatenate([T3, np.stack([np.full(nv, c), (np.arange(nv) + 1) % nv, np.arange(nv)], 1)])
    N = vnormals(V, T3)
    if (N[nv * (nu // 2) + nv // 4 * 3] @ np.array([0, 1, 0])) > 0:
        T3 = T3[:, ::-1]; N = -N
    return V.astype(np.float32), N, T3


def frame(n, up=(0, 0, 1)):
    """3x3 with columns (u, v, n)"""
    n = np.asarray(n, float); n = n / (np.linalg.norm(n) + 1e-12)
    u = np.cross(up, n)
    if np.linalg.norm(u) < 1e-3:
        u = np.cross((0, 1, 0), n)
    u /= np.linalg.norm(u)
    return np.stack([u, np.cross(n, u), n], 1)


def tf(m, M=None, at=(0, 0, 0), s=1.):
    """transform a (V, N, T) tuple"""
    V, N, T3 = m
    if M is None:
        M = np.eye(3)
    s = np.broadcast_to(np.asarray(s, float), 3)
    W = (V * s) @ np.asarray(M).T + np.asarray(at)
    K = (N / s) @ np.asarray(M).T
    K /= _n(K)[:, None] + 1e-12
    if np.prod(s) * np.linalg.det(M) < 0:
        T3 = T3[:, ::-1]
    return W.astype(np.float32), K.astype(np.float32), T3


def cat(ms):
    V, N, T3, o = [], [], [], 0
    for v, n, t in ms:
        V.append(v); N.append(n); T3.append(t + o); o += len(v)
    return np.concatenate(V), np.concatenate(N), np.concatenate(T3)


# --------------------------------------------------------- Blender meshes
def from_obj(ob, keep=False):
    """evaluate modifiers, return (V, N, T) with split normals"""
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg); me = e.to_mesh()
    me.calc_loop_triangles()
    nl = len(me.loops)
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ln = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', ln); ln = ln.reshape(-1, 3)
    lt = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', lt); lt = lt.reshape(-1, 3)
    key = np.concatenate([lv[:, None], np.round(ln * 200).astype(np.int32)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    M = np.array(ob.matrix_world)
    V = co[lv[first]] @ M[:3, :3].T + M[:3, 3]
    K = ln[first] @ np.linalg.inv(M[:3, :3]); K /= _n(K)[:, None] + 1e-12
    e.to_mesh_clear()
    if not keep:
        bpy.data.objects.remove(ob, do_unlink=True)
    return V.astype(np.float32), K.astype(np.float32), inv.ravel()[lt]


def _link(name, me):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def bevelled(bm, width, seg=4, angle=30, sub=0):
    """bmesh -> bevel modifier -> arrays"""
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = _link('b', me)
    if sub:
        m = ob.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    if width > 0:
        m = ob.modifiers.new('v', 'BEVEL'); m.width = width; m.segments = seg; m.limit_method = 'ANGLE'
        m.angle_limit = math.radians(angle); m.harden_normals = True
    m = ob.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True
    return from_obj(ob)


def rbox(x, y, z, r=.05, seg=4):
    """rounded box, full sizes"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(x, y, z), verts=bm.verts)
    return bevelled(bm, min(r, x * .49, y * .49, z * .49), seg)


def prism(pts, h, r=.03, seg=4):
    """extrude an (x, y) outline by h along z, centred, bevelled rim"""
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], -h / 2)) for p in pts]
    f = bm.faces.new(vs)
    if f.normal.z > 0 or sum((pts[i][0] - pts[i - 1][0]) * (pts[i][1] + pts[i - 1][1]) for i in range(len(pts))) > 0:
        pass
    e = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=[v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bevelled(bm, r, seg, 40)


def text_mesh(s, size=.3, depth=.01, bevel=0.):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.bevel_depth = bevel
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 4
    return from_obj(_link('t', cu))


def boolean(a, b, op='DIFFERENCE'):
    """boolean on (V, N, T) meshes via Blender's exact solver"""
    obs = []
    for m in (a, b):
        me = bpy.data.meshes.new('m')
        V, inv = np.unique(np.round(m[0], 5), axis=0, return_inverse=True)
        t = inv.ravel()[m[2]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        me.from_pydata(V.tolist(), [], t.tolist()); obs.append(_link('m', me))
    md = obs[0].modifiers.new('b', 'BOOLEAN'); md.object = obs[1]; md.operation = op; md.solver = 'EXACT'
    for p in obs[0].data.polygons:
        p.use_smooth = True
    m = obs[0].modifiers.new('e', 'EDGE_SPLIT'); m.split_angle = math.radians(35)
    r = from_obj(obs[0]); bpy.data.objects.remove(obs[1], do_unlink=True)
    return r


# ---------------------------------------------------------------- materials
# rough, metal, transmission, ior, coat, coat_rough, sheen, sss, bump kind, bump scale, bump strength
MATS = {
    'mochi':    dict(r=.62, sheen=.35, sss=.22, b=('fine', 60, .10)),
    'powder':   dict(r=.88, sheen=.5, sss=.12, b=('fine', 90, .22)),
    'silicone': dict(r=.42, sss=.18, b=('fine', 40, .05)),
    'gloss':    dict(r=.2, coat=.6, cr=.08, sss=.12),
    'jelly':    dict(r=.09, tr=.72, ior=1.36, coat=.5, cr=.04, sss=.1),
    'gel':      dict(r=.16, tr=.45, ior=1.38, coat=.7, cr=.05, sss=.2),
    'bread':    dict(r=.72, sss=.1, b=('grain', 34, .30)),
    'sponge':   dict(r=.92, sss=.08, b=('pore', 26, .7)),
    'foam':     dict(r=.95, sss=.08, b=('fine', 50, .35)),
    'fuzz':     dict(r=.95, sheen=.9, sss=.08, b=('fine', 110, .4)),
    'skin':     dict(r=.4, coat=.25, cr=.3, sss=.14, b=('pore', 60, .12)),
    'ink':      dict(r=.12, coat=1., cr=.05),
    'plaster':  dict(r=.92, b=('grain', 46, .25)),
    'chalk':    dict(r=.98, b=('fine', 70, .35)),
    'wax':      dict(r=.34, coat=.25, cr=.3, sss=.25, b=('grain', 14, .06)),
    'choco':    dict(r=.3, coat=.35, cr=.2, b=('grain', 9, .05)),
    'sugar':    dict(r=.07, tr=.55, ior=1.48, coat=1., cr=.03),
    'glaze':    dict(r=.14, coat=1., cr=.05, b=('grain', 7, .04)),
    'ice':      dict(r=.2, tr=.82, ior=1.31, b=('grain', 8, .16)),
    'eggshell': dict(r=.58, b=('pore', 70, .12)),
    'mud':      dict(r=.86, b=('grain', 20, .5)),
    'crumb':    dict(r=.8, b=('grain', 30, .7)),
    'frost':    dict(r=.42, tr=.86, ior=1.4, sss=.15, b=('fine', 120, .3)),
    'glass':    dict(r=.03, tr=1., ior=1.5),
    'cglass':   dict(r=.08, tr=.88, ior=1.5),
    'metal':    dict(r=.24, m=1.),
    'brushed':  dict(r=.38, m=1., b=('brush', 60, .12)),
    'gold':     dict(r=.2, m=1., b=('grain', 12, .05)),
    'foil':     dict(r=.22, m=1., b=('crease', 7, .7)),
    'plastic':  dict(r=.34, b=('fine', 90, .03)),
    'matte':    dict(r=.6, b=('fine', 90, .08)),
    'rubber':   dict(r=.72, b=('fine', 80, .12)),
    'ceramic':  dict(r=.12, coat=.8, cr=.05),
    'bisque':   dict(r=.85, b=('fine', 60, .2)),
    'wood':     dict(r=.52, coat=.15, cr=.4, b=('wood', 10, .25)),
    'lacquer':  dict(r=.3, coat=.8, cr=.1, b=('wood', 10, .06)),
    'paper':    dict(r=.94, b=('fine', 70, .18)),
    'fabric':   dict(r=.95, sheen=.5, b=('weave', 46, .5)),
    'leather':  dict(r=.55, b=('pore', 40, .4)),
    'felt':     dict(r=.98, sheen=.8, b=('fine', 40, .5)),
    'bristle':  dict(r=.5, sheen=.3),
    'stone':    dict(r=.7, b=('grain', 16, .35)),
    'sand':     dict(r=.95, b=('fine', 90, .9)),
    'liquid':   dict(r=.02, tr=.9, ior=1.33),
    'emit':     dict(r=.5, emit=1.6),
}


def material(kind, tint=None, alt=''):
    p = MATS[kind]
    key = kind + ('' if tint is None else '_' + tint.strip('#')) + alt
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key); m['k'] = kind
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Color'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    s = lambda n, v: b.inputs[n].__setattr__('default_value', v) if n in b.inputs else None
    s('Roughness', p['r']); s('Metallic', p.get('m', 0.)); s('IOR', p.get('ior', 1.46))
    s('Transmission Weight', p.get('tr', 0.)); s('Coat Weight', p.get('coat', 0.)); s('Coat Roughness', p.get('cr', .1))
    s('Sheen Weight', p.get('sheen', 0.)); s('Sheen Roughness', .4)
    if p.get('sss') and not p.get('tr'):
        s('Subsurface Weight', p['sss']); s('Subsurface Radius', (.35, .18, .12)); s('Subsurface Scale', .25)
    if p.get('emit'):
        nt.links.new(ca.outputs['Color'], b.inputs['Emission Color']); s('Emission Strength', p['emit'])
    if 'b' in p:
        k, sc, st = p['b']
        tc = nt.nodes.new('ShaderNodeTexCoord'); bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = min(st, 1); bp.inputs['Distance'].default_value = .02
        if k in ('pore', 'crease'):
            t = nt.nodes.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value = sc * .5
            if k == 'crease':
                t.feature = 'DISTANCE_TO_EDGE'
            o = t.outputs['Distance']
        else:
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc * (.6 if k == 'fine' else .25)
            t.inputs['Detail'].default_value = 4; o = t.outputs[0]
        v = tc.outputs['Object']
        if k in ('wood', 'brush'):
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.12, 1, 1)
            nt.links.new(v, mp.inputs[0]); v = mp.outputs[0]
        nt.links.new(v, t.inputs['Vector']); nt.links.new(o, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
        if b.inputs.get('Coat Normal') is not None and p.get('coat', 0) and k == 'grain':
            nt.links.new(bp.outputs[0], b.inputs['Coat Normal'])
    return m


# -------------------------------------------------------------------- model
class Model:
    def __init__(s, seed=0):
        s.parts = []; s.B = None; s.rng = np.random.default_rng(seed); s.meta = {}; s.pivots = {}; s.inst = []

    def part(s, m, mat='mochi', col='#cccccc', grp='soft', attrs=None):
        V, N, T3 = m
        if grp != 'shell' and len(T3):
            # winding must agree with the normals, and closed parts must face outward
            a, b, c = V[T3[:, 0]], V[T3[:, 1]], V[T3[:, 2]]; g = np.cross(b - a, c - a)
            if (g * N[T3[:, 0]]).sum() < 0:
                T3 = T3[:, ::-1]; g = -g
            q = (a + b + c) / 3
            q = q - (q * np.linalg.norm(g, axis=1)[:, None]).sum(0) / (np.linalg.norm(g) + 1e-12) * 0 - np.median(V, 0)
            if len(V) < 9000 and (q * g).sum() / 6 < -1e-3 * np.linalg.norm(g, axis=1).sum() ** 1.5 * .1:
                T3 = T3[:, ::-1]; N = -np.asarray(N)
        if callable(col):
            c = np.asarray(col(V), np.float32)
            if c.ndim == 1:
                c = np.broadcast_to(c, (len(V), 3))
        elif isinstance(col, str):
            c = np.broadcast_to(lin(col), (len(V), 3))
        else:
            c = np.asarray(col, np.float32)
            if c.ndim == 1:
                c = np.broadcast_to(c, (len(V), 3))
        p = dict(V=np.array(V, np.float32), N=np.array(N, np.float32), T=np.asarray(T3), C=np.array(c, np.float32), mat=mat, grp=grp, attrs=attrs or {})
        s.parts.append(p)
        return p

    def body(s, node, mat='mochi', n=88, grp='soft', main=True):
        V, N, C, T3 = mesh_field(node, n)
        if main:
            s.B = node
        return s.part((V, N, T3), mat, C, grp)

    # surface helpers -------------------------------------------------------
    def hit(s, o, d, node=None):
        """march a ray to the body, return point and normal"""
        node = node or s.B
        o = np.array(o, np.float32); d = np.array(d, np.float32); d /= np.linalg.norm(d); t = 0.
        for _ in range(160):
            v = float(node((o + d * t)[None])[0][0])
            if v < .0006:
                break
            t += v * .7
            if t > 9:
                return None
        p = o + d * t
        return p, grad(node, p[None])[0]

    def front(s, x, z):
        return s.hit((x, -4, z), (0, 1, 0))

    def top(s, x, y):
        return s.hit((x, y, 4), (0, 0, -1))

    def dot(s, h, r, flat=.45, mat='ink', col='#1b1616', st=1., rot=0, sink=.0, grp='soft'):
        """glossy flattened bead lying on the surface at hit h"""
        if h is None:
            return
        p, n = h
        M = frame(n) @ rotm(0, 0, rot)
        s.part(tf(ball(1, nu=24, nv=16), M, p - n * r * sink, (r, r * st, r * flat)), mat, col, grp)

    def line(s, pts, r, mat='ink', col='#2a1c1c', side='front', taper=True, grp='soft', closed=False, lift=.2):
        """tube drawn on the surface through 2d points"""
        Q = [s.front(x, z) if side == 'front' else s.top(x, z) for x, z in pts]
        Q = [q for q in Q if q is not None]
        if len(Q) < 2:
            return
        P = np.array([p + n * r * lift for p, n in Q])
        R = r * (np.sqrt(np.clip(np.sin(np.linspace(.12, .88, len(P)) * PI), 0, 1)) if taper else np.ones(len(P)))
        s.part(tube(P, R, 10, closed), mat, col, grp)

    def paint(s, p, r, col, a=.75, pw=3, part=0):
        """soft blush on the body around point p"""
        if p is None:
            return
        q = s.parts[part]; d = _n(q['V'] - np.asarray(p))
        w = (a * np.exp(-(d / r) ** pw))[:, None]
        q['C'] = q['C'] * (1 - w) + lin(col) * w

    def eyes(s, x, z, r, style='dot', col='#1d1614', st=1.15):
        for sg in (-1, 1):
            if style == 'dot':
                h = s.front(sg * x, z); s.dot(h, r, .5, col=col, st=st)
                g = s.front(sg * x - r * .32, z + r * .42 * st)
                if g and h:
                    s.dot((g[0] - np.array([0, r * .42, 0]), g[1]), r * .27, .5, col='#ffffff')
            elif style in ('sleep', 'happy'):
                k = -1 if style == 'sleep' else 1
                s.line([(sg * x + r * 1.5 * math.cos(a), z + k * r * 1.05 * math.sin(a) - k * r * .5) for a in np.linspace(.12 * PI, .88 * PI, 15)], r * .3, col=col)
            elif style == 'line':
                s.line([(sg * x + r * 1.4 * t, z) for t in np.linspace(-1, 1, 9)], r * .3, col=col)

    def mouth(s, z, w, style='w', r=None, x=0, col='#3a2220'):
        r = r or w * .12
        if style == 'w':
            for sg in (-1, 1):
                s.line([(x + sg * w * .5 + w * .5 * math.cos(a), z - w * .55 * math.sin(a)) for a in np.linspace(0, PI, 13)], r, col=col)
        elif style == 'u':
            s.line([(x + w * .8 * math.cos(a), z - w * .6 * math.sin(a)) for a in np.linspace(.08 * PI, .92 * PI, 13)], r, col=col)
        elif style == 'o':
            s.dot(s.front(x, z), w * .45, .4, col=col, st=1.2)
        elif style == 'n':
            s.line([(x + w * .7 * math.cos(a), z + w * .4 * math.sin(a)) for a in np.linspace(.08 * PI, .92 * PI, 13)], r, col=col)

    def cheeks(s, x, z, r, col='#ff8f8f', a=.6):
        for sg in (-1, 1):
            h = s.front(sg * x, z)
            if h:
                s.paint(h[0], r, col, a)

    def face(s, x=.3, z=.05, r=.07, eyes='sleep', mouth='w', mw=None, mz=None, blush='#ff8d8d', bx=1.55, ba=.6):
        s.eyes(x, z, r, eyes)
        if mouth:
            s.mouth(z - r * 1.6 if mz is None else mz, mw or r * 1.25, mouth)
        if blush:
            s.cheeks(x * bx, z - r * 2.1, r * 1.9, blush, ba)

    def scatter(s, mesh, n, where=None, mat='mochi', col='#ffffff', size=(.8, 1.2), dist=.08, part=0, grp='soft', spin=True, sink=0., tilt=0.):
        """instance a little mesh (z up) over the body surface"""
        q = s.parts[part]; V, N = q['V'], q['N']
        ok = np.arange(len(V)) if where is None else np.nonzero(where(V, N))[0]
        if len(ok) == 0:
            return
        s.rng.shuffle(ok); pick = []
        for i in ok:
            if len(pick) >= n:
                break
            if not pick or np.min(((V[pick] - V[i]) ** 2).sum(1)) > dist * dist:
                pick.append(i)
        ms, cs = [], []
        cols = col if isinstance(col, (list, tuple)) else [col]
        for i in pick:
            nn = N[i] + s.rng.normal(0, tilt, 3) if tilt else N[i]
            M = frame(nn) @ rotm(0, 0, s.rng.uniform(0, 360) if spin else 0)
            k = s.rng.uniform(*size)
            m = tf(mesh, M, V[i] - N[i] * sink * k, k); ms.append(m)
            cs.append(np.broadcast_to(lin(cols[s.rng.integers(len(cols))]), (len(m[0]), 3)))
        m = cat(ms)
        s.part(m, mat, np.concatenate(cs), grp)

    # finishing -------------------------------------------------------------
    def settle(s, size=2., ground=True):
        """scale to a common size and put the base on z = 0"""
        A = np.concatenate([p['V'] for p in s.parts])
        lo, hi = A.min(0), A.max(0)
        k = size / max(hi - lo)
        o = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] if ground else (lo[2] + hi[2]) / 2])
        for p in s.parts:
            p['V'] = ((p['V'] - o) * k).astype(np.float32)
        for g, v in s.pivots.items():
            v['at'] = [float(x) for x in (np.array(v['at']) - o) * k]
            if 'travel' in v:
                v['travel'] *= float(k)
        s.k = float(k); s.o = o
        return s


# ----------------------------------------------------------- scene / render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'; c.use_denoising = True
    try:
        c.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    c.max_bounces = 8; c.transmission_bounces = 8; c.transparent_max_bounces = 8; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3
    sc.render.film_transparent = True; c.film_transparent_glass = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    for v in ('Khronos PBR Neutral', 'AgX', 'Standard'):
        try:
            sc.view_settings.view_transform = v; break
        except Exception:
            pass
    w = bpy.data.worlds.new('w'); sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree; bg = nt.nodes['Background']
    # soft studio gradient
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
    e = rp.color_ramp.elements
    e[0].position = 0; e[0].color = (.42, .42, .44, 1); e[1].position = 1; e[1].color = (1, 1, 1, 1)
    bg.inputs[1].default_value = .55
    def area(loc, size, power, sy=None):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size
        if sy:
            l.shape = 'RECTANGLE'; l.size_y = sy
        o = _link('a', l); o.location = loc
        o.rotation_euler = (Vector((0, 0, .7)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    area((-3.4, -2.8, 5.0), 3.2, 330)
    area((4.4, -1.2, 2.6), 1.2, 110, 4)
    area((.8, 4.6, 4.2), 3.4, 210, 1.2)
    cam = bpy.data.cameras.new('c'); cam.lens = 85; o = _link('cam', cam); sc.camera = o
    bpy.ops.mesh.primitive_plane_add(size=40); pl = bpy.context.object; pl.name = 'floor'; pl.is_shadow_catcher = True
    return sc


def aim(center, radius, az=0., el=18.):
    cam = bpy.context.scene.camera
    d = radius / math.sin(cam.data.angle / 2) * 1.04
    a, e = math.radians(az), math.radians(el)
    v = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(center) + v * d
    cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def make_object(name, V, N, T3, C, mat, ao=None, attrs=None, origin=None):
    me = bpy.data.meshes.new(name)
    V = np.asarray(V, np.float32)
    if origin is not None:
        V = V - np.asarray(origin, np.float32)
    nt = len(T3)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(nt * 3); me.loops.foreach_set('vertex_index', np.asarray(T3, np.int32).ravel())
    me.polygons.add(nt); me.polygons.foreach_set('loop_start', np.arange(0, nt * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(nt, bool))
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), np.ones((len(V), 1), np.float32)], 1).astype(np.float32).ravel())
    me.color_attributes.active_color = ca
    for k, v in ({'_ao': ao} | (attrs or {})).items():
        if v is not None:
            v = np.asarray(v, np.float32)
            if v.ndim == 1:
                me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', v)
            else:
                me.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', v.ravel())
    me.validate()
    me.normals_split_custom_set_from_vertices(np.asarray(N, np.float32).tolist())
    if mat is not None:
        me.materials.append(mat)
    ob = _link(name, me)
    if origin is not None:
        ob.location = [float(x) for x in origin]
    return ob


def bake_ao(V, T3, samples=24, dist=.9):
    """Cycles ambient occlusion per vertex"""
    sc = bpy.context.scene
    me = bpy.data.meshes.new('ao'); nt = len(T3)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(nt * 3); me.loops.foreach_set('vertex_index', np.asarray(T3, np.int32).ravel())
    me.polygons.add(nt); me.polygons.foreach_set('loop_start', np.arange(0, nt * 3, 3, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(nt, bool))
    ca = me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ca
    ob = _link('ao', me)
    fl = bpy.data.objects.get('floor')
    if fl:
        fl.hide_render = True
    m = bpy.data.materials.get('_ao') or bpy.data.materials.new('_ao')
    me.materials.append(m)
    sc.world.light_settings.distance = dist
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    old = sc.cycles.samples; sc.cycles.samples = samples; dn = sc.cycles.use_denoising; sc.cycles.use_denoising = False
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    sc.cycles.samples = old; sc.cycles.use_denoising = dn
    out = np.empty(len(V) * 4, np.float32); me.color_attributes['ao'].data.foreach_get('color', out)
    ao = out.reshape(-1, 4)[:, 0].copy()
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
    if fl:
        fl.hide_render = False
    # one smoothing pass to hide sampling grain
    A = np.zeros(len(V)); m = np.zeros(len(V))
    for i in range(3):
        for j in (1, 2):
            np.add.at(A, T3[:, i], ao[T3[:, (i + j) % 3]]); np.add.at(m, T3[:, i], 1)
    return (.4 * ao + .6 * A / np.maximum(m, 1)).astype(np.float32)


def clear_model():
    for o in list(bpy.data.objects):
        if o.name.startswith('x_'):
            bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)


def build_objects(M, ao=True):
    """merge parts per (group, material), bake, create objects"""
    if ao:
        for sh in (False, True):
            ps = [p for p in M.parts if p['grp'].startswith('shell') == sh]
            if not ps:
                continue
            A = cat([(p['V'], p['N'], p['T']) for p in ps])
            a = bake_ao(A[0], A[2], 20)
            o = 0
            for p in ps:
                q = a[o:o + len(p['V'])]; o += len(p['V'])
                if 'aomask' in p:
                    q = np.where(p['aomask'], q, .82)
                p['ao'] = q
    groups = {}
    for p in M.parts:
        groups.setdefault((p['grp'], p['mat']), []).append(p)
    obs = []
    for (g, mt), ps in groups.items():
        V, N, T3 = cat([(p['V'], p['N'], p['T']) for p in ps])
        C = np.concatenate([p['C'] for p in ps])
        aoo = np.concatenate([p.get('ao', np.ones(len(p['V']))) for p in ps])
        keys = set(k for p in ps for k in p['attrs'])
        at = {k: np.concatenate([p['attrs'].get(k, np.zeros(len(p['V']))) for p in ps]) for k in keys}
        pv = M.pivots.get(g)
        ob = make_object('x_' + g + '.' + mt, V, N, T3, C, material(mt), aoo, at, pv['at'] if pv else None)
        if pv:
            for k, v in pv.items():
                ob['p' if k == 'at' else k] = v
        obs.append(ob)
    return obs


def export(obs, path):
    for o in bpy.data.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
                              export_texcoords=False, export_attributes=True, export_extras=True, export_materials='EXPORT',
                              export_vertex_color='MATERIAL', export_animations=False, export_apply=False, export_cameras=False, export_lights=False)


def shadow_variant(m):
    """copy of a clear material that lets light through to whatever sits inside it"""
    v = bpy.data.materials.get(m.name + '~r')
    if v:
        return v
    v = m.copy(); v.name = m.name + '~r'; nt = v.node_tree
    b = nt.nodes['Principled BSDF']; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    ca = next(n for n in nt.nodes if n.type == 'VERTEX_COLOR' or n.bl_idname == 'ShaderNodeVertexColor')
    nt.links.new(ca.outputs[0], tr.inputs[0])
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    return v


def render(path, center, radius, az=0., el=18., res=440, samples=40):
    swap = []
    for d in bpy.data.meshes:
        for i, m in enumerate(d.materials):
            if m and m.get('k') in MATS and MATS[m['k']].get('tr', 0) > .5:
                swap.append((d, i, m)); d.materials[i] = shadow_variant(m)
    try:
        _render(path, center, radius, az, el, res, samples)
    finally:
        for d, i, m in swap:
            d.materials[i] = m


def _render(path, center, radius, az=0., el=18., res=440, samples=40):
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = res; sc.cycles.samples = samples
    aim(center, radius, az, el); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
