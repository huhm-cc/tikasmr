"""100 crispy shell squishies: soft core inside a shell that is pre-split into shards"""
from core import *
from core import _poly, _n
from squish import finish

ITEMS = []


def shell(M, node, mat, col, th=.05, n=70, rough=.01, core='#ffd9e0', cmat='mochi', edge=None, res=84, seed=0, inner=None, crack=None):
    """soft core + shard shell around the same field"""
    V, N, C, T3 = mesh_field(node, int(res * .62))
    M.B = node
    coreC = np.broadcast_to(lin(core), V.shape) if not callable(core) else core(V)
    M.part((V - N * th * .25, N, T3), cmat, coreC, 'soft')
    V, N, C, T3 = mesh_field(node, int(res * .8))
    rng = np.random.default_rng(seed + 11)
    order = rng.permutation(len(V)); area = np.linalg.norm(np.cross(V[T3[:, 1]] - V[T3[:, 0]], V[T3[:, 2]] - V[T3[:, 0]]), axis=1).sum() / 2
    dmin = .72 * math.sqrt(area / n); S0 = []
    for i in order:
        if not S0 or np.min(((V[S0] - V[i]) ** 2).sum(1)) > dmin * dmin:
            S0.append(i)
        if len(S0) >= n: break
    sd = V[S0]; k = len(sd)
    W = V + np.stack([noise(V, 5, seed + j) for j in range(3)], 1) * dmin * .16 + np.stack([noise(V, 13, seed + 9 + j) for j in range(3)], 1) * dmin * .07
    lab = np.argmin(((W[:, None] - sd[None]) ** 2).sum(2), 1) if len(V) * k < 6e6 else np.concatenate([np.argmin(((w[:, None] - sd[None]) ** 2).sum(2), 1) for w in np.array_split(W, 12)])
    a, b, c = lab[T3].T; fl = np.where(b == c, b, a)
    # smooth the crack lines
    P = V.copy(); E = np.concatenate([T3[:, [0, 1]], T3[:, [1, 2]], T3[:, [2, 0]]]); EL = np.concatenate([fl] * 3)
    key = np.sort(E, 1); kk = key[:, 0] * len(V) + key[:, 1]; o = np.argsort(kk); ks = kk[o]; same = ks[1:] == ks[:-1]
    e1, e2 = o[:-1][same], o[1:][same]; bd = EL[e1] != EL[e2]; be = key[e1[bd]]
    for _ in range(3):
        A = np.zeros_like(P); m = np.zeros(len(P))
        for i, j in ((0, 1), (1, 0)):
            np.add.at(A, be[:, i], P[be[:, j]]); np.add.at(m, be[:, i], 1)
        q = m >= 2; P[q] = .45 * P[q] + .55 * (A[q] / m[q][:, None])
    g = noise(V, 9, seed + 3) * rough + noise(V, 24, seed + 4) * rough * .4
    PO = P + N * (th + g)[:, None]
    NO = vnormals(PO, T3); NO = np.where(((NO * N).sum(1) > 0)[:, None], NO, N)
    PI_ = P + N * th * .08
    outC = np.array(col(V) if callable(col) else np.broadcast_to(lin(col), V.shape), np.float32)
    ec = lin(edge) if edge else None
    Vs, Ns, Cs, Ts, Id, Ao = [], [], [], [], [], []; off = 0
    isb = np.zeros(len(V), bool); isb[be.ravel()] = True
    for h in range(k):
        f = T3[fl == h]
        if len(f) == 0: continue
        u, inv = np.unique(f, return_inverse=True); f2 = inv.reshape(-1, 3); m = len(u)
        # outer, inner
        po = PO[u].copy(); po[isb[u]] -= N[u][isb[u]] * th * .10
        Vs += [po, PI_[u]]; Ns += [NO[u], -N[u]]; oc = outC[u]; Cs += [oc, np.broadcast_to(lin(inner) if inner else (ec if ec is not None else oc.mean(0) * .85 + .1), (m, 3))]
        Ts += [f2 + off, f2[:, ::-1] + off + m]; Ao += [np.ones(m, bool), np.zeros(m, bool)]; Id.append(np.full(2 * m, h)); off += 2 * m
        ed = np.concatenate([f2[:, [0, 1]], f2[:, [1, 2]], f2[:, [2, 0]]]); s = np.sort(ed, 1); q = s[:, 0] * m + s[:, 1]; un, ix, ct = np.unique(q, return_index=True, return_counts=True); ed = ed[ix[ct == 1]]
        ub, iv = np.unique(ed, return_inverse=True); iv = iv.reshape(-1, 2); z = len(ub)
        A, a2 = po[ub], PI_[u][ub]; en = np.cross(po[ed[:, 1]] - po[ed[:, 0]], N[u][ed[:, 0]]); nn = np.zeros((z, 3))
        for q in (0, 1): np.add.at(nn, iv[:, q], en)
        nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
        wc = (ec if ec is not None else np.clip(oc.mean(0) * .8 + .2, 0, 1))
        Vs += [A, a2]; Ns += [nn, nn]; Cs += [np.broadcast_to(wc, (z, 3))] * 2
        i0, i1 = iv[:, 0] + off, iv[:, 1] + off; Ts += [np.stack([i0, i0 + z, i1 + z], 1), np.stack([i0, i1 + z, i1], 1)]; Id.append(np.full(2 * z, h)); Ao.append(np.zeros(2 * z, bool)); off += 2 * z
    p = M.part((np.concatenate(Vs), np.concatenate(Ns), np.concatenate(Ts)), mat, np.concatenate(Cs).astype(np.float32), 'shell', {'_chunk': (np.concatenate(Id) + .5) / 256})
    p['aomask'] = np.concatenate(Ao); M.seeds = sd; M.nch = k; M.th = th
    M.meta['chunks'] = int(k)
    return p


def deco(M, m, mat, col, lift=0.):
    """decoration that belongs to the nearest shard; one id per connected piece passed in"""
    ms = m if isinstance(m, list) else [m]
    for q in ms:
        c = q[0].mean(0); i = int(np.argmin(((M.seeds - c) ** 2).sum(1)))
        p = M.part(q, mat, col, 'shell', {'_chunk': np.full(len(q[0]), (i + .5) / 256)}); p['deco'] = True


def sprinkle(M, mesh, n, mat, cols, where=None, dist=.1, size=(.8, 1.2), sink=0.):
    q = next(i for i, p in enumerate(M.parts) if p['grp'] == 'shell'); p = M.parts[q]; V, N = p['V'], p['N']
    ok = p['aomask'] & ((where(V, N)) if where else True); ok = np.nonzero(ok)[0]; M.rng.shuffle(ok); pick = []
    for i in ok:
        if len(pick) >= n: break
        if not pick or np.min(((V[pick] - V[i]) ** 2).sum(1)) > dist * dist: pick.append(i)
    ms, cs, ids = [], [], []
    for i in pick:
        m = tf(mesh, frame(N[i]) @ rotm(0, 0, M.rng.uniform(0, 360)), V[i] - N[i] * sink, M.rng.uniform(*size)); ms.append(m); cs.append(np.broadcast_to(lin(cols[M.rng.integers(len(cols))]), m[0].shape)); ids.append(np.full(len(m[0]), p['attrs']['_chunk'][i]))
    if ms:
        M.part(cat(ms), mat, np.concatenate(cs), 'shell', {'_chunk': np.concatenate(ids)})


def cr(name, sh='sugar', el=16, az=0):
    def d(fn): ITEMS.append((name, sh, el, az, fn)); return fn
    return d


def crack_preview(M, spot, r=.55, gone=.26):
    """opened shell for the thumbnail: returns modified copies of the shell parts"""
    out = []
    cen = {}
    base = next(p for p in M.parts if p['grp'] == 'shell'); ids = base['attrs']['_chunk']; mk = base['aomask']
    for v in np.unique(ids):
        s = (ids == v) & mk; cen[float(v)] = (base['V'][s].mean(0), base['N'][s].mean(0))
    rng = np.random.default_rng(5); tr = {}; fallen = 0
    for v, (c, n) in cen.items():
        n = n / (np.linalg.norm(n) + 1e-9); d = np.linalg.norm(c - spot)
        if d < gone:
            fallen += 1
            a = rng.uniform(-1.0, 1.0); at = np.array([.7 * math.sin(a) + spot[0] * .5, M.front_y - .1 - .16 * rng.random(), .05]); tr[v] = (frame((rng.uniform(-.25, .25), rng.uniform(-.25, .25), 1)) @ frame(n).T, c, at)
        elif d < r:
            k = 1 - (d - gone) / (r - gone); ax = rotm(*(rng.uniform(-13, 13, 3) * k)); tr[v] = (ax, c, c + n * .05 * k + (c - spot) / (d + 1e-6) * .035 * k)
    for p in M.parts:
        if p['grp'] != 'shell': out.append(p); continue
        q = dict(p); V, N = p['V'].copy(), p['N'].copy(); I2 = p['attrs']['_chunk']
        for v, (R, c, t) in tr.items():
            s = np.abs(I2 - v) < 1e-6
            if s.any(): V[s] = (V[s] - c) @ R.T + t; N[s] = N[s] @ R.T
        q['V'], q['N'] = V.astype(np.float32), N.astype(np.float32); out.append(q)
    return out


def build(i, it, key, out, res, spp, noexp):
    name, sh, el, az, fn = it
    M = Model(i + 500); M.i = i
    fn(M); M.settle(2.)
    obs = build_objects(M)
    A = np.concatenate([p['V'] for p in M.parts]); lo, hi = A.min(0), A.max(0); c = (lo + hi) / 2; r = float(np.sqrt(((A - c) ** 2).sum(1)).max())
    if not noexp:
        export(obs, f'{out}/raw/{key}.glb')
    # thumbnail with a freshly opened spot
    base = next(p for p in M.parts if p['grp'] == 'shell'); mk = base['aomask']; V, N = base['V'], base['N']
    a, e = math.radians(az + 22), math.radians(el + 14); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    sc = np.where(mk, (N @ d) + .35 * ((V - c) @ d) - .9 * np.abs((V - c) @ np.array([math.cos(math.radians(az)), math.sin(math.radians(az)), 0]) - .32) - .5 * np.abs(V[:, 2] - c[2] - .1), -9); spot = V[np.argmax(sc)]
    M.front_y = float(lo[1]); keep = M.parts; M.parts = crack_preview(M, spot, .62, M.meta.get('gone', .3))
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)
    build_objects(M, ao=False); M.parts = keep
    render(f'{out}/png/{key}.png', c + np.array([0, -.1, -.07]), r * 1.04, az, el, res, spp)
    return dict(id=key, name=name, verts=int(len(A)), mat=sh, box=[[round(float(x), 3) for x in lo], [round(float(x), 3) for x in hi]], **M.meta)


exec(open(os.path.join(os.path.dirname(__file__), 'crispy_items.py'), encoding='utf-8').read())
