# ---- shared builders ------------------------------------------------------
def mochi_animal(M, col, rx=1., ry=.86, rz=.74, extra=(), belly=None, n=90, flat=-.52, mat=None, k=.09):
    """loaf shaped body with a flat bottom"""
    b = E(rx, ry, rz).c(col)
    if belly:
        b = U(b, E(rx * .62, ry * .5, rz * .62, 0, -ry * .54, -.14).c(belly), k=.1)
    f = U(b, *extra, k=k)
    M.body(I(f, B(3, 3, 1.5, .02, 0, 0, 1.5 + flat), .16), mat or M.mat, n)


def ears(col, inner, x=.52, z=.6, r=.26, h=.32, tilt=20, y=-.05, tip=.07, thick=.62):
    e = U(CAP((0, 0, 0), (0, 0, h), r, tip).sq(1, thick, 1).c(col), CAP((0, -.13, .02), (0, -.09, h * .72), r * .58, .035).sq(1, .6, 1).c(inner), k=.02, sharp=.4)
    return [e.rot(0, s * tilt, 0).at(s * x, y, z) for s in (-1, 1)]


def rears(col, inner, x=.55, z=.56, r=.2, y=-.1):
    e = U(E(r, r * .6, r).c(col), E(r * .62, r * .3, r * .62, 0, -r * .42, 0).c(inner), k=.02, sharp=.4)
    return [e.rot(0, s * 14, 0).at(s * x, y, z) for s in (-1, 1)]


def tail(col, pts, r, r2=None):
    c = curve3(pts, 6)
    return PATH(list(c), list(np.linspace(r, r2 or r * .8, len(c)))).c(col)


def paws(col, x=.3, z=-.4, r=.15, y=-.74):
    return [E(r, r * .9, r * .75, s * x, y, z).c(col) for s in (-1, 1)]


def nose(M, z, r=.045, col='#f58f97', st=.7):
    M.dot(M.front(0, z), r, .6, 'gloss', col, st)


def whisk(M, z=.02, x=.5, col='#d9cfc6'):
    for s in (-1, 1):
        for k in (-1, 0, 1):
            h = M.front(s * x, z + k * .07)
            if h:
                M.part(tube([h[0], h[0] + np.array([s * .16, -.07, k * .025]), h[0] + np.array([s * .32, -.05, k * .06])], .008, 6), 'plastic', col)


def cream(col, R, z, n, y=.085, r=.11, top=.09):
    o = []
    for k in range(n):
        a = k * TAU / n; x, w = math.cos(a) * R, math.sin(a) * R
        o += [T(r, y).at(x, w, z).c(col), T(r * .55, y * .75).at(x, w, z + y * 1.1).c(col), S(top * .6, x, w, z + y * 1.9).c(col)]
    return o


def leafs(M, pts, mat='silicone', col='#4f9b3a', grp='soft'):
    for (at, rx, ry, rz, L, W, bend) in pts:
        m = tf(blade(L, W, .03, bend, ridge=.5), rotm(rx, ry, rz), at)
        c = lin(col); M.part(m, mat, lambda V, c=c: c * (.86 + .3 * noise(V, 5)[:, None] * .5 + .1), grp)


def sprinkles(M, n, where, cols, r=.014, L=.05, part=0, dist=.09, mat='gloss'):
    M.scatter(tf(tube([(-L, 0, 0), (0, 0, 0), (L, 0, 0)], r, 8), None, (0, 0, r * .6)), n, where, mat, cols, dist=dist, part=part)


def crumb(f=9, a=.012, s=0):
    return lambda P: noise(P, f, s) * a


def toastcol(P, lo='#f6dca6', hi='#b8742c', z0=-.3, z1=.5, f=3):
    return mixc(lo, hi, sstep(z0, z1, P[:, 2] + .12 * noise(P, f)))


# ---- 1-30 麻糬動物 ---------------------------------------------------------
@sq('雪白貓麻糬')
def _(M):
    mochi_animal(M, '#fbf7f2', extra=ears('#fbf7f2', '#ffb9bd') + paws('#fbf7f2') + [tail('#fbf7f2', [(.7, .4, -.3), (1.05, .3, -.2), (1.12, 0, -.05), (1.02, -.2, .12)], .13)])
    M.face(.3, .1, .085); nose(M, .045); whisk(M)


@sq('三花貓麻糬')
def _(M):
    def c(P):
        a, b = noise(P, 1.5, 4), noise(P, 1.4, 9)
        o = mixc('#fdf8f0', '#e8943f', sstep(.12, .2, a + .5 * P[:, 0])); return o * (1 - sstep(.2, .28, b - .5 * P[:, 0])[:, None]) + lin('#3b2f2b') * sstep(.2, .28, b - .5 * P[:, 0])[:, None]
    mochi_animal(M, c, extra=[ears('#e8943f', '#ffb9bd')[1], ears('#3b2f2b', '#e79a9f')[0]] + paws('#fdf8f0') + [tail('#e8943f', [(-.7, .4, -.3), (-1.05, .3, -.1), (-1.0, .1, .22), (-1.12, .05, .5)], .12)])
    M.face(.3, .1, .09, 'happy'); nose(M, .045); whisk(M)


@sq('捲睡橘貓', az=20, el=32)
def _(M):
    st = lambda P: mixc('#f3a14e', '#d9772a', sstep(.35, .7, np.sin(np.arctan2(P[:, 1], P[:, 0]) * 15 + noise(P, 3) * 1.2)) * sstep(-.1, .15, P[:, 2]))
    ring = T(.62, .4).sq(1, 1, .92).c(st)
    head = U(E(.42, .4, .34).c('#f3a14e'), E(.24, .2, .16, 0, -.28, -.1).c('#fff3e2'), *[e.sc(.62) for e in ears('#f3a14e', '#ffb9bd', .42, .42)], k=.07).at(-.28, -.62, .12)
    tl = PATH([(math.cos(a) * .9, math.sin(a) * .9, -.18) for a in np.linspace(-.3, -1.5, 9)], list(np.linspace(.13, .11, 9))).c(lambda P: mixc('#f3a14e', '#fff3e2', sstep(-.75, -.86, P[:, 1])))
    M.body(I(U(ring, head, tl, S(.3, 0, 0, -.1).c('#f3a14e'), k=.06), B(3, 3, 1.5, .02, 0, 0, 1.15), .1), M.mat, 100)
    for s in (-1, 1):
        M.line([(-.28 + s * .17 + .09 * math.cos(a), .16 - .06 * math.sin(a)) for a in np.linspace(0, PI, 11)], .017)
    M.dot(M.front(-.28, .07), .032, .6, 'gloss', '#e8747c', .7); M.mouth(.03, .065, 'w', .011, -.28)
    for s in (-1, 1):
        h = M.front(-.28 + s * .27, .05); M.paint(h[0], .09, '#ff8877', .6)


@sq('黑糖貓麻糬', 'silicone', 'Q 彈')
def _(M):
    mochi_animal(M, '#2d2624', rx=.92, rz=.84, extra=ears('#2d2624', '#8d5a5c', z=.68) + paws('#2d2624', z=-.38) + [tail('#2d2624', [(.7, .35, -.3), (1.0, .3, 0), (.95, .2, .4), (1.12, .15, .62)], .11)])
    M.eyes(.32, .14, .13, 'dot', '#e9c545', 1.); 
    for s in (-1, 1):
        h = M.front(s * .32, .14); M.dot((h[0] + h[1] * .05, h[1]), .045, .6, col='#0c0a0a', st=2.2)
    nose(M, .0, .045, '#c8787e'); M.mouth(-.05, .1, col='#8a6a62'); whisk(M, -.02, .5, '#b9aea6')


@sq('柴犬大福')
def _(M):
    c = '#e2a05a'
    mochi_animal(M, c, extra=[E(.44, .3, .3, 0, -.66, -.14).c('#fdf3e3'), *[E(.09, .07, .07, s * .26, -.76, .3).c('#fdf3e3') for s in (-1, 1)], *ears(c, '#fbe2c4', .5, .6, .24, .26, 16), *paws('#fdf3e3', .34), T(.17, .11).rot(90, 0, 90).at(.55, .72, .42).c('#fdf3e3')])
    M.face(.32, .13, .085, 'happy', None, blush='#ff8a5e'); nose(M, .05, .075, '#241a18', .75); M.mouth(-.03, .11, 'w')


@sq('垂耳兔糯米糰', rise=2.8)
def _(M):
    c = '#eadfd2'
    er = [CAP((s * .42, -.05, .62), (s * 1.02, -.22, -.12), .15, .25).sq(1, .8, 1).c(c) for s in (-1, 1)]
    mochi_animal(M, c, rx=.9, extra=er + paws('#f7efe6') + [S(.2, 0, .85, -.2).c('#ffffff'), E(.3, .2, .2, 0, -.72, -.12).c('#f7efe6')], k=.05)
    M.face(.27, .14, .08, 'dot', 'w', blush='#ff9d9d'); nose(M, .03, .045, '#e98990')


@sq('雪兔大福')
def _(M):
    c = '#ffffff'
    er = [U(CAP((0, 0, 0), (0, .12, .62), .17, .13).sq(1, .6, 1).c(c), CAP((0, -.09, .08), (0, .04, .52), .085, .06).sq(1, .5, 1).c('#ffc0c6'), k=.02, sharp=.4).rot(0, s * 12, 0).at(s * .3, 0, .56) for s in (-1, 1)]
    mochi_animal(M, c, rx=.88, rz=.72, extra=er + paws(c, .26))
    M.eyes(.3, .1, .075, 'dot', '#c3283a'); M.mouth(-.06, .1); nose(M, .02); M.cheeks(.48, -.06, .16)


@sq('蜂蜜小熊')
def _(M):
    c = '#a8703c'
    mochi_animal(M, c, rx=.95, rz=.8, extra=rears(c, '#e0ad78', .56, .62, .22) + [E(.3, .24, .22, 0, -.72, -.08).c('#e9c79a')] + paws(c, .34))
    M.face(.33, .16, .075, 'dot', None, blush='#ff7f5f'); nose(M, .03, .085, '#2b1a13', .72); M.mouth(-.07, .09)
    honey = U(E(.4, .34, .1, 0, -.04, .78), *[CAP((x, y, .74), (x * 1.3, y * 1.35, .74 - l), .09, .07) for x, y, l in [(.2, -.24, .24), (-.22, -.22, .14), (.02, -.3, .18), (.32, .05, .16), (-.3, .08, .2)]], k=.1).c('#f0a51c')
    M.body(honey, 'gel', 46, main=False)


@sq('貓熊糯米糰')
def _(M):
    mochi_animal(M, '#fdfcf8', extra=rears('#26221f', '#4a4440', .55, .6, .21) + [E(.17, .1, .13).rot(0, s * 28, 0).at(s * .32, -.74, .12).c('#26221f') for s in (-1, 1)] + paws('#26221f', .42, -.36, .19, -.66))
    for s in (-1, 1):
        h = M.front(s * .3, .14); M.dot(h, .06, .5, col='#0d0b0b'); M.dot((h[0] + np.array([-.02, -.035, .025]), h[1]), .02, .5, col='#ffffff')
    nose(M, .02, .06, '#1d1917'); M.mouth(-.05, .09); M.cheeks(.5, -.08, .14)


@sq('粉紅豬麻糬')
def _(M):
    c = '#ffb7bf'
    er = [E(.2, .09, .2).rot(-30, s * 34, 0).at(s * .5, -.18, .62).c(lambda P: mixc('#ffb7bf', '#f58b9a', sstep(.0, -.08, P[:, 1]))) for s in (-1, 1)]
    sn = X(E(.26, .16, .19, 0, -.84, .0).c('#ff9dab'), *[E(.05, .1, .075, s * .1, -1.0, .0).c('#c05a6c') for s in (-1, 1)], k=.02)
    mochi_animal(M, c, extra=er + paws(c, .4))
    M.body(sn, M.mat, 50, main=False)
    pts = [(math.cos(a) * .1 + .06 * math.sin(a), .8 + a * .035, -.1 + math.sin(a) * .1) for a in np.linspace(0, 10, 50)]
    M.part(tube(pts, .035, 10), M.mat, '#ff9dab')
    M.eyes(.36, .16, .07); M.cheeks(.55, -.06, .17, '#ff6f86')


@sq('小雞麻糬')
def _(M):
    c = '#ffdb55'
    w = [E(.12, .32, .24).rot(0, s * -12, s * 8).at(s * .9, .0, -.02).c('#fbc935') for s in (-1, 1)]
    tuft = [CAP((0, 0, .68), (x, .02, .92), .06, .02).c('#fbc935') for x in (-.12, .0, .12)]
    mochi_animal(M, c, rx=.88, ry=.86, rz=.82, extra=w + tuft)
    bk = E(.13, .15, .07, 0, -.86, .08).c('#f58a1f'); M.body(U(bk, E(.1, .11, .05, 0, -.84, .0).c('#e5761a'), k=.01), 'silicone', 40, main=False)
    M.eyes(.32, .18, .07); M.cheeks(.48, .02, .15, '#ff9040')
    for s in (-1, 1):
        for a in (-.3, 0, .3):
            M.part(tube([(s * .3, -.42, -.5), (s * .3 + a * .5, -.78, -.5)], .045, 8), 'silicone', '#f58a1f')


@sq('泡澡小鴨', 'silicone', 'Q 彈', .9, az=28)
def _(M):
    c = '#ffd02e'
    b = U(E(.82, .98, .55, 0, .1, -.2).c(c), S(.55, 0, -.42, .55).c(c), CAP((0, .8, .02), (0, 1.16, .32), .26, .08).c(c), *[E(.14, .5, .28).rot(18, s * 14, 0).at(s * .78, .22, -.08).c('#ffc112') for s in (-1, 1)], k=.14)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, .88), .1), M.mat, 92)
    M.body(U(E(.24, .22, .07, 0, -.95, .5), E(.2, .17, .05, 0, -.92, .42), k=.03).c('#f47a20'), 'gloss', 40, main=False)
    M.eyes(.24, .68, .075); M.cheeks(.38, .5, .13, '#ff9a3c')


@sq('國王企鵝')
def _(M):
    bk = '#33404f'
    b = U(E(.72, .66, .92).c(bk), E(.56, .4, .72, 0, -.34, -.12).c('#fdfdfb'), *[E(.3, .24, .28, s * .2, -.42, .36).c('#fdfdfb') for s in (-1, 1)], *[E(.09, .24, .5).rot(0, s * -26, 0).at(s * .78, .0, -.08).c(bk) for s in (-1, 1)], *[E(.24, .32, .1, s * .28, -.42, -.84).c('#f59a2a') for s in (-1, 1)], E(.2, .2, .12, 0, .55, -.72).c(bk), k=.06)
    M.body(b, M.mat, 92)
    M.body(E(.1, .16, .065, 0, -.78, .28).c('#f59a2a'), 'silicone', 30, main=False)
    M.eyes(.22, .42, .055); M.cheeks(.36, .28, .12)
    for s in (-1, 1):
        h = M.front(s * .5, .1); M.paint(h[0] if h else None, .12, '#ffc64a', .9)


@sq('斑海豹', az=24)
def _(M):
    c = lambda P: mixc('#eef1f4', '#b8c3cd', sstep(.16, .2, .3 - cells(P * [1, 1, 1.2], 3.2, 3)[0]) * sstep(-.1, .2, P[:, 2] + .3 * P[:, 1]))
    b = U(CAP((0, -.5, .02), (0, .7, -.18), .58, .26).c(c), *[E(.34, .1, .2).rot(0, 0, s * 34).rot(20, 0, 0).at(s * .16, 1.12, -.16).c('#d5dde4') for s in (-1, 1)], *[E(.34, .17, .07).rot(0, s * 20, s * -24).at(s * .62, -.28, -.42).c('#d5dde4') for s in (-1, 1)], *[S(.17, s * .13, -.99, -.02).c('#ffffff') for s in (-1, 1)], k=.08)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, 1.0), .1), M.mat, 100)
    M.eyes(.25, .2, .08); nose(M, .1, .055, '#2a2526'); whisk(M, .0, .2, '#9aa4ad'); M.cheeks(.38, .04, .11)


@sq('荷葉青蛙', 'silicone', 'Q 彈', 1.)
def _(M):
    c = '#8fcf5a'
    b = [S(.26, s * .42, -.18, .6).c(c) for s in (-1, 1)] + paws(c, .46, -.42, .17, -.62)
    mochi_animal(M, c, rx=.98, ry=.84, rz=.68, extra=b, belly='#eef7cf')
    for s in (-1, 1):
        M.dot(M.front(s * .42, .62), .15, .5, 'gloss', '#fffdf2'); h = M.front(s * .42, .62); M.dot((h[0] + h[1] * .07, h[1]), .085, .5)
    M.line([(x, .1 + .16 * (abs(x) / .5) ** 2.2) for x in np.linspace(-.5, .5, 25)], .02); M.cheeks(.62, .1, .15, '#ff9a7a')
    leaf = I(CY(1.32, .035, .03, z=-.56), F(lambda P, w: (.16 - np.abs(np.arctan2(P[:, 0], P[:, 1])) * np.hypot(P[:, 0], P[:, 1]), None)).at(0, .1, 0), .03)
    M.body(leaf.dsp(lambda P: -.012 * sstep(.9, 1, np.cos(np.arctan2(P[:, 0], P[:, 1]) * 11))).c('#3e9a4b'), 'silicone', 90, main=False)


@sq('塞飽飽倉鼠')
def _(M):
    c = '#f0b56b'
    ck = [S(.36, s * .5, -.36, -.08).c('#fff7ea') for s in (-1, 1)]
    mochi_animal(M, c, rx=.84, ry=.8, rz=.84, extra=rears(c, '#f7b6ae', .46, .7, .16) + ck + [E(.3, .3, .5, 0, -.56, -.16).c('#fff7ea')] + [E(.09, .12, .09, s * .15, -.92, -.18).c('#f8bdb0') for s in (-1, 1)])
    M.eyes(.3, .3, .07); nose(M, .2, .04, '#e4807f'); M.mouth(.13, .08); M.cheeks(.52, .02, .16)
    V, N, C, T3 = mesh_field(E(.1, .06, .17).dsp(lambda P: .01 * np.cos(P[:, 0] * 80)).c(lambda P: mixc('#2c2521', '#e8dcc8', sstep(.2, .8, np.cos(P[:, 0] * 80)))).at(0, -1.04, -.2), 40)
    M.part((V, N, T3), 'wood', C)


@sq('仰漂水獺', az=30, el=34)
def _(M):
    c = '#8a6248'
    b = U(CAP((0, -.55, 0), (0, .7, -.05), .4, .3).c(c), S(.4, 0, -.82, .06).c(c), E(.27, .5, .2, 0, .05, .26).c('#d9bb9a'), E(.25, .24, .24, 0, -.92, .24).c('#ecd9bf'), *[S(.09, s * .33, -.9, .22).c(c) for s in (-1, 1)], *[CAP((s * .36, -.3, .2), (s * .12, -.22, .46), .11, .09).c(c) for s in (-1, 1)], *[CAP((s * .18, .8, .08), (s * .24, 1.02, .3), .12, .1).c(c) for s in (-1, 1)], CAP((0, .9, -.1), (0, 1.4, -.02), .16, .05).c(c), k=.07)
    M.body(b, M.mat, 100)
    for s in (-1, 1):
        M.dot(M.top(s * .17, -.84), .045)
    M.dot(M.top(0, -.98), .065, .6, 'gloss', '#2a1d1a', .7)
    V, N, C, T3 = mesh_field(PUFF(heart2(.2), .1).rot(90, 0, 0).at(0, -.2, .55).c('#e98a9a'), 40); M.part((V, N, T3), 'mochi', C)


@sq('綿綿羊', 'foam', '棉花感', 1.8)
def _(M):
    rng = np.random.default_rng(3); w = '#fffaf0'
    p = [E(.72, .7, .62, 0, .1, 0).c(w)]
    for i in range(46):
        z = 1 - 2 * (i + .5) / 46; a = i * 2.39996; r = math.sqrt(1 - z * z)
        q = np.array([r * math.cos(a) * .76, r * math.sin(a) * .74 + .1, z * .66])
        if q[1] > -.5 or q[2] > .4:
            p.append(S(.2 + rng.uniform(-.02, .03), *q).c(w))
    fc = '#f3cba6'
    M.body(U(*p, k=.05), M.mat, 100)
    M.body(U(E(.42, .32, .38, 0, -.6, -.04).c(fc), *[E(.22, .09, .1).rot(0, s * 20, s * -14).at(s * .55, -.55, .08).c(fc) for s in (-1, 1)], k=.05), 'mochi', 56)
    M.eyes(.18, .03, .055, 'sleep'); nose(M, -.08, .035, '#c97f74'); M.mouth(-.12, .06); M.cheeks(.26, -.1, .08)
    for i in (1,):
        q = M.parts[i]
    for s in (-1, 1):
        for y in (-.35, .45):
            M.part(tube([(s * .32, y, -.55), (s * .33, y, -.82)], .11, 16), 'mochi', '#8d6b57')


@sq('牧場乳牛')
def _(M):
    c = lambda P: mixc('#fffdf8', '#2a2725', sstep(.12, .16, noise(P, 1.7, 12)))
    hn = [CAP((s * .3, 0, .64), (s * .42, -.02, .88), .08, .035).c('#e8cf9f') for s in (-1, 1)]
    er = [E(.24, .1, .12).rot(0, s * -14, 0).at(s * .82, -.1, .4).c('#2a2725' if s < 0 else '#fffdf8') for s in (-1, 1)]
    mz = X(E(.42, .24, .24, 0, -.72, -.14).c('#ffc2c4'), *[E(.045, .1, .06, s * .16, -.95, -.09).c('#c96a78') for s in (-1, 1)], k=.02)
    mochi_animal(M, c, extra=hn + er + [mz])
    M.eyes(.34, .2, .075); M.mouth(-.2, .12, 'u'); M.cheeks(.6, .04, .13)
    bell = lathe([(0, -.13), (.05, -.13), (.13, -.12), (.11, -.02), (.07, .08), (0, .1)], 32, 5)
    M.part(tf(bell, None, (0, -.92, -.42)), 'gold', '#e9b43a')


@sq('抱樹無尾熊')
def _(M):
    c = '#a9b0b8'
    er = [U(E(.3, .16, .28).c(c), *[S(.1, .2 * math.cos(a), -.03, .2 * math.sin(a)).c('#e6e9ec') for a in np.linspace(0, TAU, 9)], E(.17, .1, .16, 0, -.1, 0).c('#f1c6c8'), k=.05).at(s * .66, 0, .56) for s in (-1, 1)]
    mochi_animal(M, c, rx=.84, ry=.8, rz=.82, extra=er + paws(c, .4), belly='#e9ebee')
    M.eyes(.3, .2, .06); M.dot(M.front(0, .1), .13, .6, 'gloss', '#3a3a40', 1.35); M.mouth(-.12, .08); M.cheeks(.46, .02, .14)


@sq('紅狐狸', az=-18)
def _(M):
    c = '#e8702c'
    er = [U(CAP((0, 0, 0), (0, 0, .38), .24, .05).sq(1, .6, 1).c(lambda P: mixc('#e8702c', '#2d2320', sstep(.2, .3, P[:, 2]))), CAP((0, -.12, .02), (0, -.08, .24), .13, .03).sq(1, .6, 1).c('#fff1e0'), k=.02, sharp=.4).rot(0, s * 16, 0).at(s * .5, -.05, .56) for s in (-1, 1)]
    tl = U(*[S(r, x, y, z).c('#e8702c' if i < 5 else '#fff6ea') for i, (x, y, z, r) in enumerate([(.7, .4, -.25, .2), (.95, .25, -.18, .26), (1.1, .0, -.1, .29), (1.12, -.25, .02, .27), (1.06, -.44, .14, .22), (.98, -.56, .28, .15), (.92, -.6, .4, .08)])], k=.14)
    mochi_animal(M, c, extra=er + [tl] + [E(.36, .26, .26, s * .28, -.62, -.14).c('#fff6ea') for s in (-1, 1)] + [CAP((0, -.76, .0), (0, -1.0, -.03), .15, .07).c('#fff6ea')] + paws('#2d2320', .3))
    M.eyes(.34, .16, .08, 'sleep'); nose(M, .0, .055, '#1f1816')
    M.cheeks(.52, -.04, .13)


@sq('虎斑小老虎')
def _(M):
    c = '#f4a63a'
    mochi_animal(M, c, extra=rears(c, '#fff0dc', .56, .6, .19) + [E(.17, .16, .14, s * .13, -.8, -.08).c('#fffaf0') for s in (-1, 1)] + paws('#fffaf0', .36) + [tail(c, [(.7, .4, -.3), (1.05, .35, -.1), (1.05, .25, .3), (1.2, .2, .5)], .1)])
    M.face(.34, .16, .075, 'dot', None, blush='#ff7a4a'); nose(M, .03, .065, '#d9606a'); M.mouth(-.05, .1)
    for x, z0, z1, d in [(0, .4, .66, 0), (.12, .42, .6, .05), (-.12, .42, .6, -.05)]:
        M.line([(x + d * t, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 10)], .034, 'silicone', '#3a2620')
    for s in (-1, 1):
        for z in (.02, -.12, -.26):
            M.line([(s * (.62 + .22 * t), z - .03 * t) for t in np.linspace(0, 1, 8)], .03, 'silicone', '#3a2620')


@sq('毛毛獅子', 'mochi', '慢回彈', 2.4)
def _(M):
    c = '#f2b84e'
    mane = [CAP((math.cos(a) * .7, .08, math.sin(a) * .62 + .08), (math.cos(a) * 1.0, .04, math.sin(a) * .92 + .08), .24, .1).c('#b5602a') for a in np.arange(14) * TAU / 14]
    b = U(E(.98, .4, .86, 0, .22, .08).c('#b5602a'), *mane, k=.05)
    M.body(U(b, E(.7, .62, .62, 0, -.12, .04).c(c), *rears(c, '#fbe3b4', .5, .52, .15, -.22), *[E(.16, .14, .13, s * .12, -.7, -.12).c('#fff3da') for s in (-1, 1)], k=.04), M.mat, 100)
    M.eyes(.28, .12, .065); nose(M, -.02, .06, '#4a2a1c'); M.mouth(-.1, .1); M.cheeks(.42, -.08, .12)


@sq('泡湯水豚', az=26)
def _(M):
    c = '#b07d4e'
    b = U(E(.7, .9, .56, 0, .2, -.12).c(c), B(.42, .52, .36, .26, 0, -.62, .3).c(c), E(.36, .2, .26, 0, -1.06, .22).c('#8d5e38'), *[E(.1, .07, .12, s * .33, -.34, .7).c('#8d5e38') for s in (-1, 1)], *[CAP((s * .36, y, -.4), (s * .36, y - .04, -.62), .15, .14).c('#8d5e38') for s in (-1, 1) for y in (-.42, .72)], k=.12)
    M.body(b, M.mat, 96)
    for s in (-1, 1):
        for side in (0,):
            h = M.hit((s * 3, -.72, .42), (-s, 0, 0)); M.part(tube([h[0] + h[1] * .008 + np.array([0, t * .11, -.03 * (1 - (t * 2) ** 2)]) for t in np.linspace(-.5, .5, 9)], .018, 8), 'ink', '#241812')
        M.dot(M.front(s * .13, .3), .035, .4, col='#2a1a12', st=1.4)
    M.mouth(.16, .1, 'w')
    yz = E(.23, .23, .19, 0, -.55, .82).dsp(lambda P: .006 * noise(P, 34)).c('#f6a21b'); V, N, C, T3 = mesh_field(yz, 40); M.part((V, N, T3), 'skin', C)
    leafs(M, [((0, -.55, 1.0), -50, 0, 30, .2, .07, .04)])


@sq('奶茶刺蝟', 'mochi', '慢回彈', 2.4, az=30)
def _(M):
    c = '#f5dcb8'
    b = U(E(.8, .92, .66, 0, .15, 0).c('#7a5a45'), E(.52, .5, .44, 0, -.6, -.14).c(c), CAP((0, -.85, -.12), (0, -1.18, -.08), .2, .07).c(c), *[E(.13, .07, .13, s * .4, -.5, .26).c('#e9bd93') for s in (-1, 1)], k=.08)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, 1.02), .1), M.mat, 88)
    cone = lathe([(0, 0), (.055, 0), (.05, .06), (.012, .2), (0, .215)], 8)
    M.scatter(cone, 330, lambda V, N: (V[:, 1] > -.42 + .5 * np.maximum(0, .3 - V[:, 2])) & (V[:, 2] > -.38), 'silicone', ['#8d6a52', '#6d4f3d', '#a27f64'], (.85, 1.15), .088, tilt=.12, sink=.02)
    M.eyes(.2, .02, .055); M.dot(M.front(0, -.07), .06, .8, col='#2a1c18'); M.cheeks(.33, -.14, .1)


@sq('貓頭鷹布偶', 'felt', '絨布感', 2.)
def _(M):
    c = '#8c7462'
    er = [CAP((s * .4, -.05, .62), (s * .58, -.05, .95), .16, .03).c(c) for s in (-1, 1)]
    ds = [E(.3, .14, .3, s * .27, -.62, .28).c('#f7ead3') for s in (-1, 1)]
    sc = lambda P: mixc('#f3dfc0', '#c69c6d', sstep(.55, .75, np.sin(P[:, 0] * 17 + PI * np.floor(P[:, 2] * 6.5)) * .5 + .5) * sstep(.2, .6, (P[:, 2] * 6.5) % 1))
    M.body(I(U(E(.76, .68, .86).c(c), E(.5, .36, .56, 0, -.4, -.24).c(sc), *er, *ds, *[E(.12, .4, .52).rot(8, s * -8, 0).at(s * .72, .04, -.08).c('#6f5a4b') for s in (-1, 1)], k=.05), B(3, 3, 1.6, .02, 0, 0, .84), .08), M.mat, 96)
    for s in (-1, 1):
        h = M.front(s * .27, .28); M.dot(h, .16, .35, 'gloss', '#f5b52e'); M.dot((h[0] + h[1] * .045, h[1]), .1, .4); M.dot((h[0] + h[1] * .085 + np.array([-.035, 0, .04]), h[1]), .03, .4, col='#ffffff')
    M.body(CAP((0, -.76, .2), (0, -.84, .06), .08, .025).c('#ef9b2d'), 'silicone', 30, main=False)
    for s in (-1, 1):
        for d in (-.1, 0, .1):
            M.part(tube([(s * .24 + d, -.5, -.74), (s * .24 + d * 1.2, -.66, -.75)], .045, 8), 'silicone', '#ef9b2d')


@sq('慢慢樹懶')
def _(M):
    c = '#a98f73'
    b = [E(.52, .24, .42, 0, -.62, .1).c('#f2e2c6')] + [E(.19, .1, .1).rot(0, s * 24, 0).at(s * .3, -.8, .13).c('#6b5140') for s in (-1, 1)] + [CAP((s * .66, -.2, .0), (s * .3, -.84, -.34), .19, .15).c(c) for s in (-1, 1)]
    mochi_animal(M, lambda P: mixc('#a98f73', '#8f775d', sstep(-.2, .5, noise(P * [4, 1.5, 1], 3))), rx=.86, ry=.78, rz=.84, extra=b)
    M.eyes(.27, .15, .05, 'line'); M.dot(M.front(0, .02), .075, .6, col='#2c211c', st=.75); M.line([(x, -.1 + .5 * x * x) for x in np.linspace(-.2, .2, 15)], .017); M.cheeks(.42, -.06, .1)
    for s in (-1, 1):
        for d in (-.08, 0, .08):
            M.part(tube([(s * .28 + d, -.95, -.34), (s * .28 + d, -1.06, -.4), (s * .28 + d, -1.06, -.5)], [.035, .03, .012], 8), 'gloss', '#efe3cc')


@sq('藍色小象', az=18)
def _(M):
    c = '#9db8d6'
    er = [U(E(.42, .1, .46).c(c), E(.3, .08, .34, 0, -.06, 0).c('#f6c3cc'), k=.02, sharp=.4).rot(0, 0, s * 22).at(s * .86, .02, .18) for s in (-1, 1)]
    tr = PATH(list(curve3([(0, -.7, .0), (0, -1.02, -.16), (.02, -1.16, -.4), (.05, -1.34, -.34), (.06, -1.36, -.14)], 6)), list(np.linspace(.21, .1, 25))).dsp(lambda P: .012 * np.cos(P[:, 2] * 46)).c(c)
    mochi_animal(M, c, rx=.8, ry=.84, rz=.76, extra=er + [tr] + paws(c, .4, -.4, .2, -.5))
    M.eyes(.32, .2, .07); M.cheeks(.48, .04, .14)
    for s in (-1, 1):
        for d in (-.09, 0, .09):
            M.dot(M.front(s * .4 + d, -.46), .04, .35, 'gloss', '#f3f0e6')


@sq('打哈欠河馬')
def _(M):
    c = '#a99bbd'
    mz = X(E(.66, .46, .4, 0, -.6, -.1).c('#c3b4d3'), E(.44, .4, .17, 0, -.95, -.18).c('#e8707f'), *[E(.05, .12, .05, s * .24, -.96, .2).c('#6f6185') for s in (-1, 1)], k=.04)
    M.body(I(U(E(.86, .74, .74, 0, .1, .1).c(c), mz, *[E(.12, .08, .14, s * .5, -.05, .76).c(c) for s in (-1, 1)], *paws(c, .5, -.5, .2, -.5), k=.08), B(3, 3, 1.5, .02, 0, 0, .92), .08), M.mat, 96)
    for s in (-1, 1):
        M.part(tf(rbox(.13, .1, .16, .04), None, (s * .24, -.86, -.27)), 'gloss', '#fffbe9')
        M.part(tube([(s * .3 + .1 * math.cos(a), -.63 - .05, .44 - .07 * math.sin(a)) for a in np.linspace(0, PI, 11)], .02, 8), 'ink', '#241c2c')
    M.part(tf(ball(1), None, (0, -.86, -.27), (.24, .24, .08)), 'gloss', '#f58d97')


# ---- 31-40 海洋 -----------------------------------------------------------
@sq('章魚小丸', 'silicone', 'Q 彈', 1.1, el=22)
def _(M):
    c = '#f0626a'
    lg = []
    for i in range(8):
        a = (i + .5) * TAU / 8
        p = curve3([(math.cos(a) * r, math.sin(a) * r, z) for r, z in [(.35, -.2), (.68, -.48), (.95, -.5), (1.14, -.34), (1.1, -.18)]], 5)
        lg.append(PATH(list(p), list(np.linspace(.2, .07, len(p)))).c(c))
    M.body(U(E(.68, .66, .66, 0, 0, .22).c(c), *lg, k=.09), M.mat, 104)
    M.eyes(.25, .2, .08); M.dot(M.front(0, .06), .08, .8, 'silicone', '#d9404c'); M.cheeks(.42, .06, .13, '#ff3f58')
    sp = lathe([(0, .012), (.02, .012), (.045, .02), (.05, 0), (0, -.01)], 14, 3)
    M.scatter(sp, 110, lambda V, N: (N[:, 2] < -.15) & (np.hypot(V[:, 0], V[:, 1]) > .62), 'silicone', '#ffc9c4', dist=.085)


@sq('小藍鯨', az=34)
def _(M):
    c = lambda P: mixc('#f4fafd', '#4d8fc9', sstep(-.16, -.1, P[:, 2] + .03 * np.sin(P[:, 1] * 5)))
    b = U(E(.72, .95, .62, 0, -.15, 0).c(c), CAP((0, .5, .02), (0, 1.02, .34), .32, .12).c('#4d8fc9'), *[E(.34, .18, .07).rot(20, s * 12, s * 34).at(s * .28, 1.16, .46).c('#4d8fc9') for s in (-1, 1)], *[E(.34, .2, .07).rot(0, s * 30, s * -26).at(s * .74, -.05, -.24).c('#3f7db4') for s in (-1, 1)], k=.1)
    M.body(b.dsp(lambda P: -.012 * sstep(.6, 1, np.cos(P[:, 0] * 34)) * sstep(-.16, -.26, P[:, 2]) * sstep(.3, -.1, P[:, 1])), M.mat, 100)
    for s in (-1, 1):
        h = M.hit((s * 3, -.6, .02), (-s, 0, 0)); M.dot(h, .065, .5); M.paint(M.hit((s * 3, -.68, -.12), (-s, 0, 0))[0], .11, '#ff8f9f', .6)
    M.line([(x, -.14 + .9 * x * x) for x in np.linspace(-.28, .28, 15)], .018)
    for x, z in [(-.12, .98), (.0, 1.08), (.12, .98)]:
        M.part(tube(curve3([(0, -.2, .58), (x * .3, -.2, .82), (x, -.2, z), (x * 2, -.2, z - .08)], 5), .032, 10), 'jelly', '#bfe6ff')


@sq('月光水母', 'jelly', '果凍', .6, el=10)
def _(M):
    bell = X(E(.82, .82, .66, 0, 0, .3), E(.7, .7, .48, 0, 0, .06), k=.06)
    bell = I(bell, B(2, 2, 1.5, .02, 0, 0, 1.4), .08).dsp(lambda P: .03 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 12) * sstep(.3, -.05, P[:, 2])).c(lambda P: mixc('#ffd2ea', '#b9a4f4', sstep(-.05, .8, P[:, 2])))
    M.body(bell, M.mat, 92)
    M.body(U(*[S(.13, .17 * math.cos(a), .17 * math.sin(a), .5) for a in np.arange(4) * TAU / 4 + .4], k=.05).c('#fff4fb'), 'gel', 44, main=False)
    for i in range(12):
        a = i * TAU / 12; r = .62
        M.part(tube([(math.cos(a + .25 * math.sin(t * 5 + i)) * (r - .12 * t), math.sin(a + .25 * math.sin(t * 5 + i)) * (r - .12 * t), .02 - 1.0 * t) for t in np.linspace(0, 1, 26)], np.linspace(.034, .01, 26), 8), 'gel', '#d9b8f5')
    for i in range(4):
        a = i * TAU / 4 + .3
        M.part(tube([(math.cos(a) * .16 + .07 * math.sin(t * 9 + i), math.sin(a) * .16 + .07 * math.cos(t * 9 + i), .2 - .95 * t) for t in np.linspace(0, 1, 40)], .075 * (1 - .7 * np.linspace(0, 1, 40)) * (1 + .25 * np.sin(np.linspace(0, 60, 40))), 10), 'gel', '#ffc4e0')
    M.eyes(.24, .3, .05, 'sleep'); M.mouth(.22, .05, 'u')


@sq('圓滾滾河豚', 'silicone', 'Q 彈', 1.)
def _(M):
    b = U(S(.8).c(lambda P: mixc('#fffaf0', '#e7b64c', sstep(-.12, .02, P[:, 2] + .05 * noise(P, 4)))), *[E(.2, .1, .17).rot(0, s * 20, s * 26).at(s * .88, 0, .04).c('#f3cf78') for s in (-1, 1)], E(.06, .24, .2, 0, .88, .1).c('#f3cf78'), k=.06)
    M.body(b, M.mat, 88)
    sp = lathe([(0, -.02), (.05, 0), (.03, .05), (.008, .14), (0, .15)], 10)
    M.scatter(sp, 120, lambda V, N: (V[:, 1] > -.62) & (np.abs(V[:, 0]) < .74) & (V[:, 1] < .7), 'silicone', ['#fff2d0', '#f0d08a'], dist=.17)
    M.eyes(.36, .16, .1); M.dot(M.front(0, -.02), .1, .8, 'silicone', '#f28d86', .8); M.dot(M.front(0, -.02), .04, 1.7, col='#a8434a', st=.8); M.cheeks(.52, -.06, .14)


@sq('微笑魟魚', 'silicone', 'Q 彈', 1.2, az=0, el=40)
def _(M):
    o = spline2([(0, .82), (.42, .62), (1.12, .1), (.7, -.42), (.18, -.72), (-.18, -.72), (-.7, -.42), (-1.12, .1), (-.42, .62)], 6)
    b = PUFF(o, .26, .5).rot(-90, 0, 0)
    b = b.warp(lambda P: P - np.stack([0 * P[:, 0], 0 * P[:, 0], .3 * np.abs(P[:, 0]) ** 1.8], 1)).c(lambda P: mixc('#5f86b0', '#cfe3f2', sstep(.13, .1, cells(P * [1, 1, 0], 4.4, 5)[0]) * sstep(.02, .06, P[:, 2])))
    b = U(b, CAP((0, .66, 0), (0, 1.15, .02), .08, .03).c('#5f86b0'), CAP((0, 1.1, .02), (.1, 1.62, .06), .032, .012).c('#5f86b0'), *[S(.09, s * .3, -.52, .22).c('#5f86b0') for s in (-1, 1)], k=.06)
    M.body(b, M.mat, 110)
    for s in (-1, 1):
        M.dot(M.hit((s * .3, -3, .26), (0, 1, 0)), .06, .5)
    M.line([(x, -.6 + .7 * x * x) for x in np.linspace(-.2, .2, 13)], .016, side='top')
    for s in (-1, 1):
        h = M.top(s * .44, -.42); M.paint(h[0], .1, '#ff93a4', .6)


@sq('抱枕海龜', az=30, el=28)
def _(M):
    sh = E(.76, .86, .52, 0, .08, .08).dsp(lambda P: -.035 * sstep(.09, .0, cells(P * [1, 1, .8], 2.5, 8)[1] - cells(P * [1, 1, .8], 2.5, 8)[0]))
    sh = sh.c(lambda P: mixc('#3f7f4f', '#79b061', sstep(.02, .14, cells(P * [1, 1, .8], 2.5, 8)[1] - cells(P * [1, 1, .8], 2.5, 8)[0])))
    c = '#a9cf86'
    b = U(sh, T(.8, .11).sq(1, 1.12, 1).at(0, .08, -.1).c('#c9b27a'), E(.7, .8, .2, 0, .08, -.16).c('#efe3b4'), E(.32, .34, .3, 0, -1.0, .12).c(c), *[E(.4, .2, .09).rot(0, s * 14, s * -28).at(s * .86, -.48, -.18).c(c) for s in (-1, 1)], *[E(.24, .15, .08).rot(0, s * 10, s * 36).at(s * .66, .8, -.18).c(c) for s in (-1, 1)], CAP((0, .9, -.14), (0, 1.12, -.16), .08, .03).c(c), k=.04)
    M.body(b, M.mat, 104)
    M.eyes(.15, .2, .05); M.mouth(.1, .07, 'u'); M.cheeks(.22, .07, .08)


@sq('招財螃蟹', 'silicone', 'Q 彈', 1.)
def _(M):
    c = '#ee5a3a'
    cl = X(E(.26, .16, .22).c(c), EX([(-.1, .02), (.02, .0), (.12, .3), (-.16, .3)], .3, .02).at(0, 0, .02).c('#b83a25'), k=.02)
    b = U(E(.72, .54, .46).c(lambda P: mixc('#ffd9b0', '#ee5a3a', sstep(-.24, -.08, P[:, 2]))), *[cl.rot(0, s * -18, 0).at(s * .94, -.36, .42) for s in (-1, 1)], *[PATH([(s * .6, -.18, .06), (s * .88, -.28, .04), (s * .94, -.35, .24)], [.1, .1, .09]).c(c) for s in (-1, 1)], *[PATH([(s * .5, y, -.14), (s * .88, y * 1.5, -.12), (s * 1.02, y * 1.7, -.4)], [.1, .08, .03]).c(c) for s in (-1, 1) for y in (-.06, .16, .36)], *[CAP((s * .2, -.3, .34), (s * .22, -.36, .6), .06, .05).c(c) for s in (-1, 1)], k=.05)
    M.body(b, M.mat, 108)
    for s in (-1, 1):
        p = np.array([s * .22, -.37, .68]); M.part(tf(ball(1), None, p, .11), 'gloss', '#ffffff'); M.part(tf(ball(1), None, p + [0, -.07, .0], (.06, .05, .07)), 'ink', '#181212')
    M.line([(x, -.02 + .9 * x * x) for x in np.linspace(-.17, .17, 13)], .018); M.cheeks(.36, .02, .1, '#ffb09a', .8)
    M.scatter(ball(1, .03, .03, .015, 10, 6), 26, lambda V, N: (V[:, 2] > .2) & (np.abs(V[:, 0]) < .6) & (V[:, 1] > -.2), 'silicone', '#ff9a78', dist=.14)


@sq('砂糖海星', 'powder', '砂糖粉感', 2.)
def _(M):
    o = spline2(star2(5, 1.05, .52), 5)
    b = PUFF(o, .36, .42).c(lambda P: mixc('#ff9e6b', '#ffd1a3', sstep(.2, .9, np.hypot(P[:, 0], P[:, 2]))))
    M.body(b, M.mat, 100)
    q = ball(1, .035, .035, .02, 10, 6)
    M.scatter(q, 95, lambda V, N: (V[:, 1] < -.06) & (np.hypot(V[:, 0], V[:, 2]) > .4), 'gloss', ['#fff1dd', '#ffe2c0'], (.6, 1.3), .1)
    M.eyes(.17, .1, .06, 'happy'); M.mouth(.02, .09, 'u'); M.cheeks(.3, -.02, .09, '#ff6a5a')


@sq('六角恐龍', az=14)
def _(M):
    c = '#ffc4d0'
    gl = []
    for s in (-1, 1):
        for a, L in ((58, .5), (22, .56), (-14, .46)):
            d = np.array([s * math.cos(math.radians(a)), .16, math.sin(math.radians(a))]); p0 = np.array([s * .62, -.32, .22]); pts = [p0 + d * L * t + np.array([0, .1 * t * t, .06 * t * t]) for t in np.linspace(0, 1, 5)]
            gl.append(PATH(pts, [.085, .08, .07, .055, .03]).c('#f27d9a'))
            for t in (.4, .65, .85):
                q = p0 + d * L * t
                gl += [CAP(q, q + np.array([-d[2] * s * k * .16 * s, .06, abs(d[0]) * k * .16]), .035, .02).c('#f79ab1') for k in (-1, 1)]
    b = U(E(.72, .54, .5, 0, -.36, .14).c(c), CAP((0, 0, -.1), (0, .8, -.22), .38, .2).c(c), E(.07, .5, .26, 0, 1.0, -.1).c('#ffdbe2'), *[CAP((s * .3, y, -.3), (s * .5, y - .12, -.46), .1, .08).c(c) for s in (-1, 1) for y in (-.2, .5)], *gl, k=.05)
    M.body(b, M.mat, 112)
    M.eyes(.4, .18, .055); M.line([(x, .02 + .28 * x * x) for x in np.linspace(-.3, .3, 21)], .016); M.cheeks(.5, .02, .12, '#ff7f9b')


@sq('珊瑚小丑魚', 'silicone', 'Q 彈', 1., az=52)
def _(M):
    def c(P):
        y = P[:, 1]; w = np.zeros(len(P)); k = np.zeros(len(P))
        for y0, h in ((-.36, .1), (.22, .11), (.72, .06)):
            d = np.abs(y - y0 - .06 * np.cos(P[:, 2] * 5)); w = np.maximum(w, sstep(h + .012, h - .012, d)); k = np.maximum(k, sstep(h + .06, h + .04, d))
        o = mixc('#ff7a1f', '#1f1a1a', k); return o * (1 - w[:, None]) + lin('#ffffff') * w[:, None]
    fin = lambda *a: E(*a).dsp(lambda P: .008 * np.cos(P[:, 2] * 60 + P[:, 1] * 30))
    b = U(E(.4, .86, .54).c(c), fin(.06, .42, .26, 0, .1, .54).c('#ff7a1f'), fin(.05, .24, .2, 0, .32, -.5).c('#ff7a1f'), E(.07, .28, .36, 0, .98, 0).c(lambda P: mixc('#ff7a1f', '#1f1a1a', sstep(.2, .25, P[:, 1]))), *[E(.05, .2, .17).rot(0, s * -30, s * 40).at(s * .44, -.02, -.1).c('#ff9440') for s in (-1, 1)], k=.05)
    M.body(b, M.mat, 104)
    for s in (-1, 1):
        h = M.hit((s * 3, -.56, .14), (-s, 0, 0)); M.dot(h, .1, .4, 'gloss', '#ffffff'); M.dot((h[0] + h[1] * .04, h[1]), .06, .4)
    M.mouth(-.06, .09, 'u')


# ---- 41-73 點心 -----------------------------------------------------------
@sq('小籠包', 'mochi', '慢回彈', 2.6, el=24)
def _(M):
    def h(P):
        a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1])
        return .05 * np.cos(18 * (a + .9 * np.clip(.8 - r, 0, 1))) * sstep(-.1, .35, P[:, 2]) * sstep(.02, .2, r)
    b = U(E(.95, .95, .62, 0, 0, -.05), CAP((0, 0, .4), (0, 0, .66), .3, .12), k=.25)
    b = b.dsp(h)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, 1.08), .16).c(lambda P: mixc('#f7ead4', '#fffaf0', sstep(-.3, .5, P[:, 2]))), M.mat, 110)
    M.face(.28, .02, .07, 'sleep', 'u')


@sq('韭菜水餃', 'mochi', '慢回彈', 2.4, az=16, el=26)
def _(M):
    b = E(.98, .46, .42, 0, 0, -.06)
    seam = PATH([(x, .06 * math.sin(x * 9), .36 - .32 * x * x) for x in np.linspace(-1.02, 1.02, 34)], .075).dsp(lambda P: .03 * np.cos(P[:, 0] * 26))
    d = U(b, seam, k=.2).dsp(lambda P: .028 * np.cos(P[:, 0] * 26 + 1.2 * np.sign(P[:, 1])) * sstep(-.05, .3, P[:, 2]))
    M.body(I(d.bend(-.28), B(3, 3, 1.5, .02, 0, 0, 1.14), .12).c(lambda P: mixc('#e6e6bd', '#fdf5e4', np.clip(.55 + .7 * noise(P, 2.2, 3), 0, 1))), M.mat, 104)
    M.eyes(.2, .0, .05, 'sleep'); M.mouth(-.07, .06); M.cheeks(.33, -.07, .1)


@sq('三角飯糰', 'mochi', '米粒感', 2.)
def _(M):
    o = spline2([(0, .95), (.3, .7), (.86, -.34), (.78, -.66), (0, -.7), (-.78, -.66), (-.86, -.34), (-.3, .7)], 6)
    M.body(EX(o, .34, .2).c('#fffdf6'), M.mat, 84)
    rice = ball(1, .034, .034, .075, 10, 8)
    q = tf(rice, rotm(90, 0, 0)); M.scatter(q, 900, lambda V, N: np.ones(len(V), bool), 'silicone', ['#ffffff', '#fbf7ec', '#fffdf4'], (.9, 1.1), .062, tilt=.3)
    nori = EX([(-.36, -.76), (.36, -.76), (.36, -.12), (-.36, -.12)], .42, .03).dsp(lambda P: .007 * noise(P, 16)).c(lambda P: mixc('#16251d', '#2b4233', .5 + .5 * noise(P, 10)))
    M.body(nori, 'paper', 60, main=False)
    B0 = M.B; M.B = EX(o, .39, .2); M.eyes(.2, .16, .055); M.mouth(.09, .07); M.B = B0


@sq('包子臉肉包', 'mochi', '慢回彈', 2.8, el=22)
def _(M):
    def h(P):
        a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1])
        return .06 * np.abs(np.cos(8 * a + 6 * (r - .3))) * sstep(.62, .2, r) * sstep(.1, .4, P[:, 2])
    b = X(E(1., 1., .68).dsp(h), E(.1, .1, .22, 0, 0, .74), k=.12)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, 1.04), .2).c('#fffaf2'), 'powder', 96)
    M.face(.32, -.02, .08, 'happy', 'w')


@sq('厚片吐司', 'bread', '麵包體', 1.6, az=16)
def _(M):
    o = spline2([(-.72, -.74), (0, -.76), (.72, -.74), (.76, 0), (.86, .4), (.66, .78), (0, .82), (-.66, .78), (-.86, .4), (-.76, 0)], 5)
    f = _poly
    b = EX(o, .3, .1).dsp(crumb(20, .008)).c(lambda P: mixc('#fff1cf', '#c07a35', np.maximum(sstep(-.075, -.03, f(P[:, 0], P[:, 2], o)), 0)))
    b = b.dsp(lambda P: -.03 * sstep(.25, .1, cells(P, 9, 4)[0]) * sstep(-.1, -.16, f(P[:, 0], P[:, 2], o)))
    M.body(b, M.mat, 104)
    bt = B(.24, .06, .2, .05).rot(0, 12, 0).at(.08, -.34, .44); m = PUFF(spline2([(-.4, .5), (.1, .62), (.45, .5), (.42, .3), (.3, .12), (.14, .24), (0, .2), (-.12, -.0), (-.3, .22)], 6), .07, .12).at(0, -.3, 0)
    M.body(U(bt.c('#ffe27a'), m.c('#ffd84d'), k=.03), 'gloss', 60, main=False)
    M.eyes(.24, -.16, .06); M.mouth(-.24, .08); M.cheeks(.38, -.28, .1, '#ff9c6b')


@sq('奶油可頌', 'bread', '酥軟', 1.6, az=0, el=34)
def _(M):
    ps = []
    for i, t in enumerate(np.linspace(-1, 1, 9)):
        a = t * 1.5; r = .3 * (1 - .62 * abs(t) ** 1.7) + .06
        e = E(r * .74, r * 1.1, r).rot(0, 0, math.degrees(a)).at(math.sin(a) * .74, .74 - math.cos(a) * .74 - .2, 0)
        ps.append(e)
    b = U(*ps, k=.05)
    def c(P):
        ang = np.arctan2(P[:, 0], .54 - P[:, 1]); l = .5 + .5 * np.sin(ang * 26 + P[:, 2] * 7)
        return mixc('#f3c573', '#a8591b', np.clip(sstep(-.1, .34, P[:, 2]) * .75 + .28 * l - .1, 0, 1))
    b = b.dsp(lambda P: .008 * np.sin(np.arctan2(P[:, 0], .54 - P[:, 1]) * 52 + P[:, 2] * 14)).c(c)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, 1.24), .08), 'glaze', 110)


@sq('菠蘿麵包', 'bread', '酥軟', 1.7, el=26)
def _(M):
    base = E(.94, .94, .5, 0, 0, -.1).c(lambda P: toastcol(P, '#f2cd8a', '#cf8a3d', -.4, .2))
    def h(P):
        x, y = P[:, 0] + P[:, 1], P[:, 0] - P[:, 1]
        g = np.minimum(np.abs(np.sin(x * 5.2)), np.abs(np.sin(y * 5.2)))
        return -.05 * sstep(.28, .0, g) + .012 * noise(P, 14)
    top = I(E(1., 1., .62, 0, 0, -.04).dsp(h), B(3, 3, 1.5, .02, 0, 0, 1.5), .05).c(lambda P: mixc('#d9922e', '#ffdf86', sstep(.0, .3, np.minimum(np.abs(np.sin((P[:, 0] + P[:, 1]) * 5.2)), np.abs(np.sin((P[:, 0] - P[:, 1]) * 5.2))))))
    M.body(I(U(base, top, k=.03), B(3, 3, 1.5, .02, 0, 0, 1.1), .1), M.mat, 108)
    M.scatter(rbox(.03, .03, .03, .006, 1), 150, lambda V, N: V[:, 2] > .1, 'sugar', '#ffffff', dist=.09)


@sq('草莓甜甜圈', 'bread', '蛋糕體', 1.6, el=42)
def _(M):
    b = T(.62, .36).sq(1, 1, .86).dsp(crumb(12, .008)).c(lambda P: toastcol(P, '#f4cf8c', '#c98540', .3, -.3))
    M.body(b, M.mat, 84)
    g = I(T(.62, .385).sq(1, 1, .86), F(lambda P, w: (-(P[:, 2] - .04 - .07 * np.sin(5 * np.arctan2(P[:, 1], P[:, 0])) - .035 * np.sin(11 * np.arctan2(P[:, 1], P[:, 0]))), None)), .04)
    q = M.body(g.c('#ff8fae'), 'glaze', 90, main=False)
    sprinkles(M, 95, lambda V, N: (N[:, 2] > .45), ['#ffffff', '#ffe066', '#7fd6ff', '#c79bff', '#ff5e7e'], part=1)


@sq('蜂蜜鬆餅塔', 'sponge', '蛋糕體', 1.5, el=22)
def _(M):
    rng = np.random.default_rng(5); ps = []
    for i in range(4):
        o = rng.uniform(-.05, .05, 2)
        ps.append(CY(.86 - i * .015, .135, .13, o[0], o[1], -.45 + i * .27).dsp(crumb(6, .015, i)).c(lambda P, z=-.45 + i * .27: mixc('#ffe1a0', '#c67c33', sstep(.05, .11, np.abs(P[:, 2] - z)))))
    M.body(U(*ps, k=.015), M.mat, 104)
    hy = U(CY(.52, .05, .05, 0, 0, .52), *[CAP((math.cos(a) * .5, math.sin(a) * .5, .52), (math.cos(a) * .82, math.sin(a) * .82, .5), .1, .08) for a in (3.9, 4.9, 5.7, 1.2)], *[CAP((math.cos(a) * .85, math.sin(a) * .85, .5), (math.cos(a) * .9, math.sin(a) * .9, .5 - l), .08, .1) for a, l in ((3.9, .5), (4.9, .72), (5.7, .36), (1.2, .5))], k=.09).c('#d98312')
    M.body(hy, 'gel', 84, main=False)
    M.part(tf(rbox(.3, .3, .15, .05), rotm(4, 5, 24), (0, 0, .64)), 'gloss', '#ffe885')


@sq('焦糖布丁', 'gel', '布丁', .5, el=22)
def _(M):
    b = RV([(0, -.6), (.92, -.6), (.94, -.5), (.68, .5), (.62, .56), (0, .56)], .04).dsp(lambda P: .016 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 16) * sstep(-.55, -.3, P[:, 2]) * sstep(.5, .3, P[:, 2]))
    M.body(b.c(lambda P: mixc('#ffd668', '#8a3c0c', sstep(.4, .5, P[:, 2] + .06 * np.sin(5 * np.arctan2(P[:, 1], P[:, 0])) + .03 * np.sin(9 * np.arctan2(P[:, 1], P[:, 0])))), ), M.mat, 92)
    M.body(U(*[T(.13 - .035 * i, .085 - .014 * i).at(0, 0, .67 + i * .1) for i in range(3)], CAP((0, 0, .7), (0, 0, 1.0), .1, .03), k=.03).c('#fffdf5'), 'mochi', 50, main=False)
    M.part(tf(ball(.14), None, (0, 0, 1.08)), 'gloss', '#d8202e'); M.part(tube(curve3([(0, 0, 1.2), (.03, 0, 1.36), (.12, 0, 1.5)], 6), .014, 8), 'plastic', '#5b7a2a')
    M.face(.28, -.06, .07, 'dot', 'u', blush='#ff8a50')


@sq('覆盆子馬卡龍', 'foam', '蛋白霜', 1.8, az=14, el=20)
def _(M):
    c = '#f2799a'
    sh = lambda s: U(I(E(.92, .92, .4), B(3, 3, 1.5, .02, 0, 0, 1.5), .05).c(c), T(.84, .085).at(0, 0, .0).dsp(lambda P: .03 * noise(P, 11, 3) + .02 * noise(P, 22)).c('#f58fab'), k=.03).rot(0 if s > 0 else 180, 0, 0).at(0, 0, s * .16)
    M.body(U(sh(1), sh(-1), CY(.8, .13, .1).c('#fff2ea'), k=.01), M.mat, 104)
    M.scatter(ball(1, .012, .012, .006, 6, 4), 60, lambda V, N: V[:, 2] > .3, 'matte', '#c8486e', dist=.1)
    M.eyes(.24, .32, .05, 'sleep'); M.mouth(.24, .05)


@sq('紅豆銅鑼燒', 'sponge', '蛋糕體', 1.7, az=10, el=20)
def _(M):
    ck = lambda s: I(E(.98, .98, .46), B(3, 3, 1.5, .02, 0, 0, 1.52), .1).rot(0 if s > 0 else 180, 0, 0).at(0, 0, s * .1).c(lambda P: mixc('#f7d391', '#9c5a26', sstep(.18, .3, np.abs(P[:, 2]) + .02 * noise(P, 4))))
    M.body(U(ck(1), ck(-1), CY(.82, .12, .1).dsp(lambda P: .05 * (.5 - cells(P, 6.5, 2)[0])).c(lambda P: mixc('#5a1f22', '#8a3a36', cells(P, 6.5, 2)[2])), k=.02), M.mat, 104)
    for a in (0,):
        M.part(tf(cat([tube([(.1 * math.cos(t) + dx, .1 * math.sin(t) + dy, 0) for t in np.linspace(0, TAU, 24, endpoint=False)], .012, 8, True) for dx, dy in ((0, 0), (.16, .1), (-.16, .1))]), None, (0, 0, .535)), 'matte', '#5e2f14')


@sq('奶油鯛魚燒', 'bread', '酥軟', 1.6, az=0, el=14)
def _(M):
    o = spline2([(-1.05, .02), (-.8, .4), (-.3, .56), (.25, .42), (.55, .14), (.92, .5), (1.08, .42), (.94, .0), (1.08, -.42), (.92, -.5), (.55, -.16), (.2, -.44), (-.35, -.54), (-.82, -.36)], 5)
    def h(P):
        x, z = P[:, 0], P[:, 2]
        row = np.floor((x + .5) * 6); u = ((x + .5) * 6) % 1; v = ((z * 5 + .5 * (row % 2)) % 1) - .5
        sc = sstep(.42, .5, np.hypot(u - .1, v * .95)) * sstep(-.42, -.34, x) * sstep(.52, .44, x) * sstep(.42, .34, np.abs(z))
        fin = .5 + .5 * np.cos(np.arctan2(z, x - .4) * 26); return -.035 * sc - .035 * fin * sstep(.6, .68, x) - .05 * sstep(.03, .0, np.abs(np.hypot(x + .95, z) - .5)) 
    b = PUFF(o, .32, .3).dsp(h).c(lambda P: mixc('#f0bd6a', '#a75c1e', np.clip(sstep(.02, .3, np.abs(P[:, 1])) * .7 + .3 * noise(P, 3) - 9 * np.minimum(h(P) + .012, 0) * 1.2, 0, 1)))
    M.body(b, M.mat, 118)
    M.dot(M.front(-.74, .12), .065, .4); M.line([(-1.0 + .16 * t, -.1 - .05 * math.sin(t * 3)) for t in np.linspace(0, 1, 9)], .014)


@sq('紅豆車輪餅', 'bread', '酥軟', 1.6, az=8, el=26)
def _(M):
    def h(P):
        a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); t = sstep(.3, .36, P[:, 2])
        fl = sstep(.05, .0, np.abs(r - .42 - .1 * np.cos(5 * a))) + sstep(.06, .02, r)
        return t * (.045 * np.clip(fl, 0, 1) + .04 * sstep(.04, .0, np.abs(r - .72)))
    b = U(CY(.88, .4, .1).dsp(h), T(.9, .05).at(0, 0, 0), k=.05).c(lambda P: mixc('#f5cf8c', '#a55d22', np.clip(sstep(.28, .42, np.abs(P[:, 2])) * .85 + .16 * noise(P, 3), 0, 1)))
    M.body(b, M.mat, 104)
    for s in (0,):
        M.face(.26, .1, .06, 'happy', 'w', blush='#ff7f4f')


@sq('章魚燒三兄弟', 'gel', '軟嫩', 1.2, az=0, el=24)
def _(M):
    pos = [(-.56, -.18), (.56, -.18), (0, .62)]
    col = lambda P: mixc('#f2be72', '#b0642a', np.clip(.5 + .8 * noise(P, 2.6, 4), 0, 1))
    M.body(U(*[S(.52, x, y, 0).dsp(crumb(4, .03, i)).c(col) for i, (x, y) in enumerate(pos)], k=.03), 'bread', 92)
    sc = U(*[U(E(.4, .4, .16, x, y, .4), *[CAP((x + .3 * math.cos(a), y + .3 * math.sin(a), .38), (x + .46 * math.cos(a), y + .46 * math.sin(a), .38 - l), .09, .07) for a, l in ((4.2, .26), (5.2, .4), (.4, .2), (2.2, .3))], k=.08) for x, y in pos], k=.02).c('#5a2510')
    M.body(sc, 'glaze', 90, main=False)
    B0 = M.B; M.B = U(B0, sc, k=.01)
    for x, y in pos:
        for k in range(1):
            pts = [(x + .34 * math.sin(t * 11) * (1 - .2 * abs(t)), y - .3 + .6 * (t + .5) * .95) for t in np.linspace(-.5, .5, 40)]
            M.line(pts, .026, 'gloss', '#fff6d6', 'top', False)
    fl = blade(.12, .035, .004, .03, nu=6, nv=6)
    for x, y in pos:
        for i in range(12):
            a, r = M.rng.uniform(0, TAU), M.rng.uniform(0, .3); h = M.top(x + r * math.cos(a), y + r * math.sin(a))
            M.part(tf(fl, rotm(M.rng.uniform(-70, 70), M.rng.uniform(-40, 40), M.rng.uniform(0, 360)), h[0] + [0, 0, .02]), 'paper', ['#e9b98a', '#d99a6a', '#5f8f3c'][i % 3])
    M.B = B0
    M.eyes(.0, 0, .001, None)
    for x in (-.56, .56):
        for s in (-1, 1):
            M.dot(M.front(x + s * .13, -.04), .04)
        M.mouth(-.1, .05, 'w', .009, x)


@sq('鮭魚握壽司', 'silicone', 'Q 彈', 1.2, az=26, el=26)
def _(M):
    M.body(B(.92, .44, .3, .28, 0, 0, -.3).c('#fffdf6'), 'mochi', 70)
    M.scatter(tf(ball(1, .034, .034, .07, 10, 8), rotm(90, 0, 0)), 620, lambda V, N: V[:, 2] < .05, 'silicone', ['#ffffff', '#fbf7ec'], (.9, 1.1), .062, tilt=.3)
    s = B(1.1, .52, .13, .12).bend(-.26).at(0, 0, .16)
    s = s.c(lambda P: mixc('#ff8a4a', '#ffe0c4', sstep(.72, .92, np.sin((P[:, 0] + .35 * np.abs(P[:, 1])) * 15 + .7 * noise(P, 2))))).dsp(lambda P: -.012 * sstep(.72, .92, np.sin((P[:, 0] + .35 * np.abs(P[:, 1])) * 15 + .7 * noise(P, 2))))
    M.body(s, 'gloss', 100)
    M.eyes(.2, -.3, .05); M.mouth(-.38, .06)


@sq('三色花見糰子', 'mochi', '慢回彈', 2.4, az=20, el=20)
def _(M):
    cs = ['#ffb3c1', '#fffaf0', '#a9cf7e']
    M.body(U(*[E(.4, .4, .37, (i - 1) * .7, 0, 0).c(c) for i, c in enumerate(cs)], k=.05), M.mat, 104)
    M.part(tube([(-1.12, 0, 0), (0, 0, 0), (1.75, 0, 0)], .032, 10), 'wood', '#d9b27c')
    for i in range(3):
        x = (i - 1) * .7
        for s in (-1, 1):
            if i == 1:
                M.dot(M.front(x + s * .11, .05), .032)
            else:
                M.line([(x + s * .12 + .05 * math.cos(a), .05 + (.04 if i else -.04) * math.sin(a)) for a in np.linspace(0, PI, 9)], .011)
            h = M.front(x + s * .2, -.04); M.paint(h[0], .06, '#ff7f8f', .55)
        M.mouth(-.03, .045, 'w', .008, x)


@sq('烤棉花糖', 'foam', '棉花感', 2., az=10, el=20)
def _(M):
    def c(P):
        t = np.clip(sstep(.1, .62, P[:, 2]) + .35 * noise(P, 3) * sstep(-.2, .4, P[:, 2]), 0, 1)
        return mixc(mixc('#fffaf3', '#f0b566', np.clip(t * 1.6, 0, 1)), '#7c3f17', np.clip(t * 1.7 - .8, 0, 1))
    M.body(CY(.68, .62, .24).dsp(lambda P: .02 * noise(P, 2.6)).c(c), M.mat, 88)
    M.face(.24, -.06, .07, 'sleep', 'u')


@sq('雙色霜淇淋', 'mochi', '奶霜感', 1.8, el=14)
def _(M):
    ps = []
    for t in np.linspace(0, 1, 90):
        a = t * TAU * 3.6; r = .46 * (1 - t) ** .8; ps.append((r * math.cos(a), r * math.sin(a), .1 + t * 1.0))
    R = [.25 * (1 - t) ** .6 + .035 for t in np.linspace(0, 1, 90)]
    q = np.array(ps)
    sw = PATH(ps[::2], R[::2]).c(lambda P: mixc('#fff6e4', '#7a4a2e', sstep(-.02, .02, np.sin(np.arctan2(P[:, 1], P[:, 0]) - (P[:, 2] - .1) * TAU * 3.6 / 1.0 * 1.0) * .3)))
    M.body(U(sw, CY(.5, .14, .12, 0, 0, .06).c('#fff6e4'), k=.03), M.mat, 100)
    def h(P):
        a = np.arctan2(P[:, 1], P[:, 0]); u = a * 16 / TAU
        return -.022 * np.maximum(sstep(.16, .04, np.abs((u + P[:, 2] * 7) % 1 - .5)), sstep(.16, .04, np.abs((u - P[:, 2] * 7) % 1 - .5)))
    cone = RV([(0, -1.42), (.05, -1.42), (.52, -.06), (.46, -.02), (0, -.1)], .02).dsp(h).c(lambda P: mixc('#e0a04e', '#b8752c', np.clip(-h(P) * 40, 0, 1)))
    M.body(U(cone, T(.52, .055).at(0, 0, -.06).c('#d9953f'), k=.03), 'bread', 100, main=False)


@sq('芒果冰棒', 'gel', 'Q 彈', .8, el=10)
def _(M):
    b = X(EX(spline2([(-.5, -.8), (0, -.84), (.5, -.8), (.52, 0), (.5, .55), (.3, .84), (0, .9), (-.3, .84), (-.5, .55), (-.52, 0)], 5), .27, .14), *[CAP((s * .2, -.32, -.52), (s * .2, -.32, .52), .07) for s in (-1, 1)], k=.06)
    b = X(b, S(.24, .5, -.02, .86), S(.17, .26, .05, 1.0), k=.03)
    M.body(b.c(lambda P: mixc('#ffb021', '#ffe08a', sstep(-.7, .8, P[:, 2]))), M.mat, 96)
    M.part(tf(prism(spline2([(-.1, -.4), (0, -.46), (.1, -.4), (.1, .4), (-.1, .4)], 4), .07, .02), rotm(90, 0, 0), (0, 0, -1.12)), 'wood', '#e6c18e')
    M.eyes(.2, .0, .05); M.mouth(-.08, .07, 'u'); M.cheeks(.32, -.1, .08, '#ff7a3a')


@sq('起司漢堡', 'bread', '麵包體', 1.6, el=16)
def _(M):
    top = I(E(.94, .94, .6, 0, 0, .18), B(3, 3, 1.5, .02, 0, 0, 1.7), .08).c(lambda P: toastcol(P, '#f0b45c', '#b8661f', .2, .7))
    bot = CY(.92, .16, .12, 0, 0, -.62).c(lambda P: toastcol(P, '#f7dba4', '#c9803a', -.5, -.75))
    M.body(top, M.mat, 80); M.body(bot, M.mat, 60, main=False)
    M.body(CY(.95, .13, .1, 0, 0, -.32).dsp(lambda P: .035 * noise(P, 7) + .02 * noise(P, 15)).c(lambda P: mixc('#5c2f1a', '#83482a', .5 + .5 * noise(P, 9))), 'crumb', 84, main=False)
    ch = B(.84, .84, .035, .03).rot(0, 0, 45).warp(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .42 * np.maximum(np.hypot(P[:, 0], P[:, 1]) - .9, 0) ** 1.1 * 1.5], 1)).at(0, 0, -.14)
    M.body(ch.c('#ffb92e'), 'gloss', 90, main=False)
    th = np.linspace(0, TAU, 150, endpoint=False); rr = np.linspace(.55, 1.06, 9)
    G = np.stack([np.stack([r * np.cos(th), r * np.sin(th), .02 + (r - .55) * .2 * np.sin(th * 17) + .05 * (r - .55) * np.sin(th * 41)], 1) for r in rr])
    G2 = np.concatenate([G, G[::-1] + [0, 0, .025]]); M.part(grid_mesh(G2, True, True), 'silicone', lambda V: mixc('#a8d860', '#4f9e35', sstep(.6, 1.0, np.hypot(V[:, 0], V[:, 1]))))
    M.body(CY(.84, .055, .05, 0, 0, .09).c('#e23b2a'), 'gloss', 60, main=False)
    M.scatter(ball(1, .026, .026, .045, 8, 8), 110, lambda V, N: (V[:, 2] > .42), 'matte', ['#fff0c8', '#f7e0ae'], dist=.09, sink=-.0)
    M.eyes(.26, .42, .055); M.mouth(.34, .07)


@sq('大亨堡', 'bread', '麵包體', 1.6, az=24, el=30)
def _(M):
    bun = X(B(1.05, .48, .36, .34).c(lambda P: toastcol(P, '#f8dda6', '#bb7029', .1, -.35)), B(1.3, .16, .4, .14, 0, 0, .3).c('#fbe9c2'), k=.08)
    M.body(bun, M.mat, 96)
    M.body(CAP((-1.12, 0, .16), (1.12, 0, .16), .21).dsp(lambda P: -.02 * sstep(.8, 1, np.cos(P[:, 0] * 16 + P[:, 1] * 6))).c(lambda P: mixc('#c4472a', '#7c2413', sstep(.8, 1, np.cos(P[:, 0] * 16 + P[:, 1] * 6)))), 'glaze', 90, main=False)
    B0 = M.B; M.B = CAP((-1.12, 0, .16), (1.12, 0, .16), .21)
    M.line([(x, .1 * math.sin(x * 13)) for x in np.linspace(-.95, .95, 90)], .045, 'gloss', '#ffc21f', 'top'); M.B = B0


@sq('杯裝薯條', 'bread', '酥軟', 1.4, az=12, el=14)
def _(M):
    rng = np.random.default_rng(8)
    ms, cs = [], []
    for i in range(34):
        x, y = rng.uniform(-.38, .38), rng.uniform(-.1, .1); L = rng.uniform(1.0, 1.5)
        m = tf(rbox(.13, .13, L, .025, 3), rotm(rng.uniform(-4, 4), x * 20 + rng.uniform(-5, 5), rng.uniform(0, 90)), (x, y, .36 + rng.uniform(-.1, .12) - abs(x) * .3))
        ms.append(m); t = np.clip(.3 + .5 * noise(m[0], 5, i) + .35 * sstep(L * .3, L * .5, np.abs(m[0][:, 2] - .3)), 0, 1); cs.append(mixc('#ffd873', '#d9952f', t))
    M.part(cat(ms), 'bread', np.concatenate(cs))
    cup = X(RV([(0, -.95), (.46, -.95), (.68, .3), (0, .3)], .03).sq(1, .52, 1), RV([(0, -.85), (.4, -.85), (.66, .6), (0, .6)], .01).sq(1, .48, 1), CY(.5, 1, .02).rot(90, 0, 0).at(0, -.8, .55), k=.03)
    M.body(cup.c(lambda P: mixc('#e5392f', '#fff6e8', sstep(.0, .02, np.sin(np.arctan2(P[:, 1] * 2, P[:, 0]) * 9)))), 'matte', 104)
    M.B = cup; M.eyes(.18, -.32, .05); M.mouth(-.42, .07, 'u')


@sq('瑪格麗特披薩', 'bread', '酥軟', 1.6, az=0, el=48)
def _(M):
    o = spline2([(-.82, .72), (0, .92), (.82, .72), (.44, -.12), (.06, -.95), (-.06, -.95), (-.44, -.12)], 5)
    b = EX(o, .1, .07).rot(-90, 0, 0); r = PATH([(-.8, .74, .03), (-.42, .87, .05), (0, .92, .05), (.42, .87, .05), (.8, .74, .03)], .17)
    M.body(U(b.c('#f0c778'), r.dsp(crumb(5, .03)).c(lambda P: mixc('#f0c27a', '#a9601f', np.clip(.5 + .9 * noise(P, 4), 0, 1))), k=.05), M.mat, 100)
    ch = U(EX(spline2([(-.68, .6), (0, .74), (.68, .6), (.36, -.14), (.05, -.8), (-.05, -.8), (-.36, -.14)], 5), .05, .05).rot(-90, 0, 0).at(0, 0, .12), *[CAP((x, y, .1), (x * 1.18, y - .1, -.04 - l), .07, .055) for x, y, l in ((.42, .0, .05), (-.34, -.2, .1), (.2, -.5, .12), (-.52, .22, .02))], k=.09).dsp(lambda P: .02 * noise(P, 5)).c(lambda P: mixc('#ffd45a', '#f19a2c', np.clip(.35 + .9 * noise(P, 4, 7), 0, 1)))
    M.body(ch, 'gloss', 90)
    for x, y in ((-.34, .42), (.3, .34), (.02, -.02), (-.06, -.46)):
        z = M.top(x, y)[0][2]; M.part(tf(lathe([(0, 0), (.15, 0), (.165, .02), (.15, .045), (.12, .038), (0, .034)], 28, 3), None, (x, y, z - .008)), 'gloss', '#c9301f')
    leafs(M, [((0, .36, .2), 80, 0, 40, .26, .09, .03), ((.12, -.24, .2), 82, 0, -120, .22, .08, .03), ((-.2, .14, .2), 82, 0, 160, .2, .07, .03)])


@sq('太陽荷包蛋', 'gel', '軟嫩', .8, el=40)
def _(M):
    w = U(E(.92, .8, .16), *[E(.34, .3, .12, .75 * math.cos(a), .66 * math.sin(a), -.02) for a in (0, .9, 1.9, 2.9, 3.7, 4.6, 5.5)], k=.2).dsp(lambda P: .012 * noise(P, 6)).c(lambda P: mixc('#fffefa', '#d99a45', sstep(.98, 1.14, np.hypot(P[:, 0], P[:, 1] * 1.12) + .06 * noise(P, 5))))
    M.body(I(w, B(3, 3, 1.5, .02, 0, 0, 1.42), .05), 'gloss', 92)
    M.body(I(E(.42, .42, .36, .04, .02, .08), B(2, 2, 1, .02, 0, 0, 1.05), .05).c(lambda P: mixc('#ff9d12', '#ffc42e', sstep(.1, .45, P[:, 2]))), M.mat, 60)
    M.eyes(.12, .26, .035); M.mouth(.2, .05, 'u')


@sq('洞洞起司', 'silicone', 'Q 彈', 1.1, az=-26, el=24)
def _(M):
    o = [(-.95, -.5), (.95, -.5), (.95, .42), (-.95, -.2)]
    b = EX(o, .56, .06)
    hs = [S(r, x, y, z).c('#eda91f') for x, y, z, r in ((-.2, -.56, -.2, .17), (.5, -.58, .02, .22), (.2, -.56, -.36, .1), (.78, -.54, -.34, .12), (-.6, -.55, -.36, .09), (.3, -.05, .24, .2), (-.35, .2, .0, .17), (.72, .3, .38, .13), (.0, -.3, .1, .08), (.97, .1, -.1, .2), (.97, -.3, .1, .1))]
    M.body(X(b.c('#ffcf45'), *hs, k=.03), M.mat, 104)
    M.eyes(.0, 0, .001, None)
    for s in (-1, 1):
        M.dot(M.front(.12 + s * .16, -.14 + 0), .04)
    M.mouth(-.2, .05, 'w', x=.12)


@sq('嫩豆腐', 'jelly', '豆腐', .45, az=24, el=26)
def _(M):
    M.mat = 'gel'
    b = B(.82, .82, .5, .1).dsp(lambda P: .012 * noise(P, 3) + -.01 * sstep(.86, 1, np.cos(P[:, 0] * 26)) * sstep(.42, .5, P[:, 2]))
    M.body(b.c('#fffaf0'), M.mat, 88)
    gin = [B(.05, .05, .05, .012).rot(i * 40, i * 25, i * 70).at(.12 * math.cos(i * 2.1), .12 * math.sin(i * 2.1), .54 + .03 * (i % 3)).c('#f3d27e') for i in range(8)]
    M.body(U(*gin, k=.02), 'silicone', 40, main=False)
    rg = tf(lathe([(.045, 0), (.06, 0), (.064, .02), (.06, .04), (.045, .04), (.041, .02), (.045, 0)], 16), None, (0, 0, 0))
    M.scatter(rg, 22, lambda V, N: (V[:, 2] > .49) & (np.hypot(V[:, 0], V[:, 1]) > .18) & (np.hypot(V[:, 0], V[:, 1]) < .55), 'silicone', ['#6fae3d', '#9bcb5f', '#4f8f2f'], dist=.12)
    soy = U(*[E(.2 * k, .15 * k, .03, x, y, .5) for x, y, k in ((.35, -.3, 1.2), (.52, -.5, .9), (.2, -.46, .8))], *[CAP((.5, -.74, .46), (.5, -.85, -.1), .06, .05), CAP((.24, -.74, .46), (.24, -.85, .12), .05, .045)], k=.07).c('#3d1a0c')
    M.body(soy, 'glaze', 70, main=False); M.eyes(.22, -.06, .06, 'sleep'); M.mouth(-.14, .07)


@sq('葡式蛋塔', 'gel', '布丁', .7, el=32)
def _(M):
    def h(P):
        a = np.arctan2(P[:, 1], P[:, 0]); return .03 * np.abs(np.sin(a * 13 + P[:, 2] * 9)) + .012 * np.sin(P[:, 2] * 70 + a * 3)
    sh = X(RV([(0, -.42), (.62, -.42), (.98, .32), (0, .32)], .03).dsp(h), RV([(0, -.2), (.6, -.2), (.86, .6), (0, .6)], .02), k=.03).c(lambda P: mixc('#f2c474', '#a65d1e', np.clip(sstep(-.1, .34, P[:, 2]) * .8 + .3 * noise(P, 5), 0, 1)))
    M.body(sh, 'bread', 104, main=False)
    M.body(E(.8, .8, .2, 0, 0, .16).c(lambda P: mixc('#ffc733', '#5a230a', sstep(.22, .5, noise(P, 3.2, 6) + .1))), M.mat, 80)
    

@sq('芝麻湯圓', 'mochi', '慢回彈', 2.6, el=30)
def _(M):
    M.body(U(S(.46, -.48, -.12, 0).c('#fffdf8'), S(.46, .48, -.12, 0).c('#ffc3cd'), X(S(.46, 0, .62, 0).c('#fffdf8'), S(.3, .14, .4, .36).c('#1c1716'), k=.03), k=.02), M.mat, 100)
    bs = [E(.3, .24, .1, .16, .34, .22), CAP((.16, .2, .18), (.2, -.0, -.1), .1, .07), E(.34, .2, .06, .22, -.08, -.42), CAP((.2, .0, -.1), (.2, -.06, -.4), .07, .1)]
    M.body(U(*bs, k=.1).c('#1c1716'), 'glaze', 70, main=False)
    for x in (-.48, .48):
        for s in (-1, 1):
            M.line([(x + s * .14 + .055 * math.cos(a), .05 - .045 * math.sin(a)) for a in np.linspace(0, PI, 9)], .013); h = M.front(x + s * .24, -.05); M.paint(h[0], .07, '#ff7f8f', .5)
        M.mouth(-.03, .05, 'w', .009, x)


@sq('抹茶瑞士捲', 'sponge', '蛋糕體', 1.5, az=-24, el=20)
def _(M):
    def c(P):
        r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 2], P[:, 0]); s = ((r / .27 - a / TAU) % 1); e = sstep(.0, .06, s) * sstep(.42, .36, s)
        o = mixc('#93ad4c', '#fffaf0', e); k = sstep(.72, .76, r)[:, None]; return o * (1 - k) + lin('#6f8a35') * k
    def h(P):
        r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 2], P[:, 0]); s = ((r / .27 - a / TAU) % 1); return (.03 * sstep(.0, .1, s) * sstep(.42, .32, s) * sstep(.75, .7, r) + .008 * noise(P, 16)) 
    M.body(CY(.8, .58, .08).rot(90, 0, 0).dsp(h).c(c), M.mat, 112)
    M.scatter(ball(1, .012, .012, .008, 6, 4), 120, lambda V, N: V[:, 2] > .45, 'powder', '#5f7a2a', dist=.06)
    V, N, C, T3 = mesh_field(RV(spline2([(0, -.18), (.09, -.12), (.17, .05), (.12, .15), (0, .16)], 5), .02).rot(180, 0, 0).at(0, 0, .98).c('#e2233a'), 44); M.part((V, N, T3), 'gloss', C)


@sq('彩虹杯子蛋糕', 'mochi', '奶霜感', 1.8, el=18)
def _(M):
    cs = ['#ffb3c7', '#ffe08a', '#b6e3c0', '#b7d2ff']
    ps = []
    for i in range(4):
        r = .66 - i * .16
        ps.append(T(r * .62, .2 - i * .028).dsp(lambda P, i=i: .035 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 9 + i)).at(0, 0, .12 + i * .25).c(cs[i]))
        ps.append(S(r * .6, 0, 0, .1 + i * .24).c(cs[i]))
    M.body(U(*ps, CAP((0, 0, .9), (0, 0, 1.2), .16, .03).c(cs[3]), k=.05), M.mat, 100)
    cup = RV([(0, -.72), (.5, -.72), (.72, .04), (0, .04)], .02).dsp(lambda P: .035 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 30)).c(lambda P: mixc('#f7a9b8', '#fff3ee', .5 + .5 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 30)))
    M.body(cup, 'paper', 110, main=False)
    M.scatter(ball(.026, nu=10, nv=8), 70, lambda V, N: V[:, 2] > .1, 'gold', ['#f3c969', '#fbe3a5'], dist=.13)


@sq('珍珠奶茶', 'jelly', '果凍', .6, el=12)
def _(M):
    b = RV([(0, -.98), (.5, -.98), (.56, -.92), (.72, .62), (0, .62)], .02).c(lambda P: mixc('#b9814f', '#efd2a8', sstep(-.6, .5, P[:, 2] + .12 * noise(P, 2.5))))
    M.body(b, 'gel', 86)
    rng = np.random.default_rng(1); ms = []
    for i in range(46):
        a, z = rng.uniform(0, TAU), -.9 + .62 * rng.random() ** 1.4; r = .53 + (z + .98) * .1 + .0
        ms.append(tf(ball(.105, nu=16, nv=10), None, (math.cos(a) * r, math.sin(a) * r, z)))
    M.part(cat(ms), 'gloss', '#2a120b')
    M.part(lathe([(.0, .64), (.74, .64), (.78, .66), (.78, .72), (.74, .74), (.7, .76), (.62, .96), (.4, 1.06), (.12, 1.1), (.12, 1.14)], 64), 'jelly', '#eaf4ff')
    M.part(tube([(.0, .02, -.2), (.03, .02, .9), (.07, .02, 1.7)], .1, 20), 'plastic', lambda V: mixc('#ff7f96', '#ffffff', sstep(-.1, .1, np.sin(V[:, 2] * 24 + np.arctan2(V[:, 1], V[:, 0] - .03)))))
    M.eyes(.2, .1, .055); M.mouth(.01, .07, 'u'); M.cheeks(.33, .0, .09, '#ff8a6a')


@sq('滷肉刈包', 'mochi', '慢回彈', 2.2, az=34, el=22)
def _(M):
    o = spline2([(-.1, -.52), (.7, -.5), (1.0, -.3), (.7, -.1), (-.2, -.02), (-.62, .1), (-.2, .22), (.7, .28), (1.02, .44), (.7, .62), (-.2, .6), (-.8, .4), (-.98, .06), (-.8, -.36)], 6)
    M.body(EX(o, .72, .16).c('#fffaf0'), 'powder', 104)
    M.body(B(.62, .56, .12, .1, .2, 0, .1).rot(0, -4, 0).dsp(lambda P: .02 * noise(P, 4)).c(lambda P: mixc('#6f2f14', '#f0c79a', sstep(.35, .5, np.sin(P[:, 2] * 34 + 1)))), 'glaze', 74, main=False)
    rng = np.random.default_rng(2); ms = [tf(tube(curve3([(0, 0, 0), (.08, .03, .05), (.17, -.02, .02)], 4), .022, 6), rotm(*rng.uniform(0, 360, 3)), (rng.uniform(.3, .88), rng.uniform(-.62, .62), rng.uniform(.16, .27))) for _ in range(46)]
    M.part(cat(ms), 'gloss', '#7c8f34')
    M.scatter(ball(1, .03, .024, .02, 6, 5), 24, None, 'crumb', '#d9a25a', part=1, dist=.1)


# ---- 74-92 蔬果 -----------------------------------------------------------
def stem(M, p, L=.26, r=.035, lean=.06, col='#7a5a35', grp='soft'):
    p = np.array(p, float); M.part(tube(curve3([p, p + [lean * .4, 0, L * .5], p + [lean, 0, L]], 6), np.linspace(r, r * 1.25, 13), 10), 'wood', col, grp)


@sq('水蜜桃', 'fuzz', '絨毛感', 2.4, az=10)
def _(M):
    b = U(S(.84), CAP((0, 0, -.5), (0, -.06, -.92), .4, .05), k=.2)
    b = X(b, CAP((0, 0, 1.1), (0, 0, .72), .22, .05), k=.18).dsp(lambda P: -.09 * np.exp(-(P[:, 0] / .075) ** 2) * sstep(.2, -.4, P[:, 1]) * sstep(-1., -.4, P[:, 2])).rot(180 if 0 else 0, 0, 0)
    M.body(b.c(lambda P: mixc('#ffd9a8', '#ff7d86', np.clip(sstep(-.9, .7, P[:, 0] * .8 - P[:, 2] * .4 - P[:, 1] * .3) + .15 * noise(P, 3), 0, 1))), M.mat, 88)
    stem(M, (0, 0, .62), .24); leafs(M, [((.02, 0, .8), -58, 0, -70, .6, .19, .12), ((0, .02, .8), -64, 0, 100, .46, .15, .1)])
    M.eyes(.28, .06, .065, 'sleep'); M.cheeks(.44, -.1, .14, '#ff5f74'); M.mouth(-.08, .07, 'u')


@sq('酪梨切半', 'mochi', '奶霜感', 1.8, az=10, el=14)
def _(M):
    o = spline2([(0, 1.0), (.3, .82), (.42, .4), (.68, -.1), (.66, -.6), (.32, -.94), (0, -1.0), (-.32, -.94), (-.66, -.6), (-.68, -.1), (-.42, .4), (-.3, .82)], 5)
    d2 = lambda P: _poly(P[:, 0], P[:, 2], o)
    b = I(PUFF(o, .6, .5), B(3, 1.5, 3, .02, 0, 1.44, 0), .05).c(lambda P: np.where((P[:, 1] > .0)[:, None], lin('#3a4a24'), mixc('#f6eb9e', '#8fb648', sstep(-.2, -.04, d2(P)))))
    b = b.dsp(lambda P: .014 * noise(P, 16) * sstep(.05, .12, P[:, 1]))
    M.body(X(b, S(.36, 0, -.06, -.34).c('#e6d77c'), k=.03), M.mat, 100)
    M.body(S(.33, 0, .0, -.34).c(lambda P: mixc('#7a4520', '#9c5f30', .5 + .5 * noise(P * [6, 6, 1], 1))), 'gloss', 44, main=True)
    M.eyes(.0, 0, .001, None)
    for s in (-1, 1):
        M.line([(s * .12 + .05 * math.cos(a), -.32 - .04 * math.sin(a)) for a in np.linspace(0, PI, 9)], .013, col='#f8e6c4')
    M.mouth(-.42, .045, 'w', .01, col='#f8e6c4')


@sq('剝皮香蕉', 'mochi', '慢回彈', 2., az=0, el=12)
def _(M):
    fl = PATH([(0, 0, z) for z in np.linspace(-.9, .72, 14)], list(np.array([.3] * 10 + [.29, .25, .19, .1]))).dsp(lambda P: .014 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 5)).c(lambda P: mixc('#fff3c4', '#fdf9e2', sstep(-.5, .6, P[:, 2])))
    M.body(fl, M.mat, 80)
    for i in range(4):
        a = i * 90 + 45
        n = 24; u = np.linspace(0, 1, n); pts = []
        for t in u:
            if t < .5: pts.append((.31, -.92 + t * 2 * .86))
            else:
                q = (t - .5) * 2; pts.append((.31 + .62 * math.sin(q * 1.9) * .75, -.06 + .32 * math.sin(q * 2.4) - .62 * q * q))
        pts = np.array(pts); w = np.concatenate([np.full(12, .27), np.linspace(.27, .035, 12)]) * np.concatenate([np.linspace(.5, 1, 6), np.ones(18)])
        v = np.linspace(-1, 1, 11); tn = np.gradient(pts, axis=0); nn = np.stack([tn[:, 1], -tn[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]
        out = []
        for side, off in ((1, .035), (-1, 0)):
            G = np.stack([np.stack([pts[k, 0] + nn[k, 0] * off - .09 * v ** 2 * w[k] / .27, w[k] * v, np.full(11, pts[k, 1] + nn[k, 1] * off)], 1) for k in range(n)]); out.append(G if side > 0 else G[:, ::-1])
        G = np.concatenate(out, 1); m = grid_mesh(G, False, True); m = tf(m, rotm(0, 0, a))
        c = np.where((np.tile(np.r_[np.ones(11), np.zeros(11)], n) > .5)[:, None], lin('#ffd02e'), lin('#fff0b4')); m2 = m if (m[1][11 * 2 * 3 + 5] @ rotm(0, 0, a) @ np.array([1, 0, 0])) > 0 else (m[0], -m[1], m[2][:, ::-1])
        M.part(m2, 'silicone', c)
    M.part(tube([(0, 0, -.9), (0, .02, -1.08), (.03, .05, -1.3)], [.2, .1, .08], 14), 'silicone', '#d9b23a')
    M.eyes(.12, .3, .045); M.mouth(.23, .05); M.cheeks(.19, .22, .05)


@sq('西瓜切片', 'silicone', 'Q 彈', 1.1, az=12, el=16)
def _(M):
    o = [(math.cos(a) * 1.05, math.sin(a) * 1.05) for a in np.linspace(PI, TAU, 40)]
    r = lambda P: np.hypot(P[:, 0], P[:, 2])
    def c(P):
        q = r(P); o = mixc('#ff4d55', '#ff7f7a', sstep(.6, .82, q)); a = sstep(.84, .86, q)[:, None]; o = o * (1 - a) + lin('#f5f8dc') * a; a = sstep(.93, .95, q)[:, None]
        g = mixc('#3f8f3c', '#1f5a2a', sstep(.0, .3, np.sin(np.arctan2(P[:, 2], P[:, 0]) * 22 + 2 * noise(P, 4)))); return o * (1 - a) + g * a
    M.body(EX(o, .24, .07).c(c), M.mat, 104)
    for y in (-1, 1):
        for i in range(17):
            a = math.radians(192 + (i % 9) * 19.5); q = .34 + .28 * ((i * 7) % 3) / 2 + (.04 if i % 2 else 0)
            M.part(tf(ball(1, .035, .02, .06, 12, 8), rotm(0, 90 - math.degrees(a) , 0), (math.cos(a) * q, y * .235, math.sin(a) * q)), 'gloss', '#231715')
    M.eyes(.2, -.18, .055); M.mouth(-.28, .08, 'u'); M.cheeks(.34, -.3, .08, '#ff2f45')


@sq('小鳳梨', 'silicone', 'Q 彈', 1.1, el=12)
def _(M):
    def uv(P):
        a = np.arctan2(P[:, 1], P[:, 0]) * 11 / TAU; z = P[:, 2] * 4.6; return (a + z * .5) % 1 - .5, (a - z * .5) % 1 - .5
    def h(P):
        u, v = uv(P); return .055 * (np.clip(1 - 2 * np.maximum(np.abs(u), np.abs(v)), 0, 1) ** .6)
    b = E(.62, .62, .8, 0, 0, -.25).dsp(h).c(lambda P: mixc('#a8641a', '#ffc22e', np.clip(h(P) * 26, 0, 1)))
    M.body(b, M.mat, 108)
    sp = lathe([(0, 0), (.03, 0), (.012, .05), (0, .06)], 8)
    for k in range(3):
        for i in range(9 - k * 2):
            a = i * 360 / (9 - k * 2) + k * 25
            leafs(M, [((.1 * math.cos(math.radians(a - 90)) * (1 - k * .3), .1 * math.sin(math.radians(a - 90)) * (1 - k * .3), .48 + k * .06), 34 - k * 14, 0, a, .62 + k * .12, .1, .26 - k * .1)], col='#4d9a44')
    M.B = E(.68, .68, .84, 0, 0, -.25); M.eyes(.2, -.14, .06); M.mouth(-.26, .08)


@sq('麝香葡萄', 'jelly', '果凍', .5, el=14)
def _(M):
    M.mat = 'gel'; rng = np.random.default_rng(4); ps = []
    for l, (n, r) in enumerate([(7, .56), (8, .6), (7, .5), (5, .36), (3, .2), (1, 0)]):
        for i in range(n):
            a = i * TAU / n + l * .5; ps.append(E(.215, .215, .24, math.cos(a) * r, math.sin(a) * r, .62 - l * .32).c(mixc('#c3dc5e', '#93bb35', rng.random())))
    M.body(U(*ps, S(.4, 0, 0, .3).c('#93bb35'), k=.02), M.mat, 112)
    stem(M, (0, 0, .66), .34, .04, .1, '#8a9a3f'); leafs(M, [((0, 0, .9), -66, 0, 120, .6, .32, .1)], col='#5b9b3a')
    pts = [(.05 + .1 * t + .1 * math.cos(t * 12) * (1 - .4 * t), -.05 - .1 * math.sin(t * 12) * (1 - .4 * t), .95 - .1 * t) for t in np.linspace(0, 1, 40)]; M.part(tube(pts, .014, 8), 'silicone', '#7fae45')


@sq('柳橙對切', 'gel', 'Q 彈', .9, az=8, el=20)
def _(M):
    ax = 10
    def seg(P):
        a = np.arctan2(P[:, 2], P[:, 0]); r = np.hypot(P[:, 0], P[:, 2]); u = (a * ax / TAU) % 1 - .5; return r, np.abs(u) * TAU / ax * r, u
    def h(P):
        r, w, u = seg(P); e = np.minimum(np.pi / ax * r - w, .8 - r); return (.05 * sstep(.02, .09, e) + .012 * noise(P * [30, 1, 30], 1) * sstep(.05, .1, e)) * sstep(-.3, -.36, P[:, 1] + .0) * sstep(.06, .12, r)
    def c(P):
        r, w, u = seg(P); e = np.minimum(np.pi / ax * r - w, .8 - r); f = mixc('#fff0cf', '#ff9a1f', sstep(.018, .04, e) * sstep(.06, .1, r)); k = sstep(-.33, -.28, P[:, 1])[:, None]; return f * (1 - k) + lin('#ff8a12') * k
    b = I(S(.9, 0, -.3, 0), B(2, 1.5, 2, .02, 0, 1.17, 0), .03).dsp(lambda P: .008 * noise(P, 26) * sstep(-.2, -.1, P[:, 1]))
    M.body(b.dsp(h).c(c), M.mat, 116)
    

@sq('紅蘋果', 'gloss', 'Q 彈', 1.2, az=10)
def _(M):
    b = X(E(.86, .86, .8), CAP((0, 0, 1.1), (0, 0, .62), .3, .06), E(.18, .18, .14, 0, 0, -.82), k=.22).dsp(lambda P: .028 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 5) * sstep(.1, -.8, P[:, 2]))
    M.body(b.c(lambda P: mixc('#e02432', '#f6b04a', np.clip(sstep(.35, .75, P[:, 2] + .2 * noise(P * [6, 6, .8], 1)) * .8, 0, 1))), M.mat, 88)
    M.scatter(ball(1, .01, .01, .004, 6, 4), 110, lambda V, N: V[:, 2] < .7, 'matte', '#ffc27a', dist=.1)
    stem(M, (0, 0, .5), .4, .032, .1); leafs(M, [((.04, 0, .74), -40, 30, -80, .5, .16, .12)]); M.face(.28, .02, .07, 'dot', 'u', blush='#ff8f6a')


@sq('火龍果', 'silicone', 'Q 彈', 1.1, el=12)
def _(M):
    M.body(E(.64, .64, .84).dsp(crumb(3, .03)).c(lambda P: mixc('#e8317c', '#ff6fa8', .5 + .5 * noise(P, 2.5))), M.mat, 84)
    for l in range(6):
        n = [5, 7, 8, 8, 7, 5][l]; z = -.62 + l * .25
        for i in range(n):
            a = i * TAU / n + l * .45; h = M.hit((math.cos(a) * 3, math.sin(a) * 3, z), (-math.cos(a), -math.sin(a), 0)); L = .34 + .08 * l
            m = blade(L, .13, .035, -.12 - .05 * l, base=.6); M.part(tf(m, rotm(-12 - 6 * (5 - l) * .3, 0, math.degrees(a) + 90), h[0] - h[1] * .03), M.mat, lambda V, z=h[0][2], L=L: mixc('#ee3f86', '#a5cf52', sstep(.35, .95, (V[:, 2] - z) / L)))
    M.eyes(.2, .06, .055); M.mouth(-.05, .07)


@sq('巨大草莓', 'gloss', 'Q 彈', 1.3, el=12)
def _(M):
    o = spline2([(0, -.98), (.3, -.74), (.72, .1), (.66, .56), (.3, .74), (0, .72)], 6)
    o = [p for p in o if p[0] >= -.001]
    pits = lambda P: None
    b = RV(spline2([(0, -.98), (.26, -.8), (.7, .06), (.7, .5), (.34, .74), (0, .72), (-.34, .74), (-.7, .5), (-.7, .06), (-.26, -.8)], 5), .02)
    M.body(b.c(lambda P: mixc('#e5203a', '#ffd9c0', sstep(.52, .86, P[:, 2]))), M.mat, 88)
    sd = tf(ball(1, .022, .014, .036, 10, 8), rotm(90, 0, 0))
    q = lathe([(0, .012), (.03, .012), (.055, .004), (.06, -.02)], 14)
    M.scatter(ball(1, .024, .036, .014, 10, 6), 130, lambda V, N: V[:, 2] < .6, 'gloss', ['#ffd873', '#ffe59a'], dist=.135, spin=False)
    for i in range(9):
        leafs(M, [((0, 0, .73), 74 + 8 * (i % 2), 0, i * 40, .62, .13, -.22)], col='#4fa03c')
    stem(M, (0, 0, .7), .34, .04, .08, '#6da845'); M.eyes(.24, .08, .065); M.mouth(-.06, .08, 'u'); M.cheeks(.4, -.06, .11, '#ff6f7f')


@sq('雙生櫻桃', 'gloss', 'Q 彈', 1., el=12)
def _(M):
    f = lambda x, z: X(E(.5, .48, .47, x, 0, z), CAP((x, 0, z + .7), (x, 0, z + .38), .16, .04), k=.14)
    M.body(U(f(-.52, -.4).c('#c3152c'), f(.5, -.52).c('#d81f36'), k=.01), M.mat, 100)
    M.part(tube(curve3([(-.5, 0, -.1), (-.42, .02, .4), (-.1, .03, .84), (.12, 0, 1.06)], 8), .026, 10), 'silicone', '#6f9a3c'); M.part(tube(curve3([(.5, 0, -.22), (.48, .02, .4), (.3, .03, .8), (.12, 0, 1.06)], 8), .026, 10), 'silicone', '#6f9a3c')
    M.part(tf(ball(.06), None, (.12, 0, 1.06)), 'wood', '#7a5a35'); leafs(M, [((.14, 0, 1.05), 0, 70, 10, .74, .2, .14)])
    for x, z in ((-.52, -.4), (.5, -.52)):
        for s in (-1, 1):
            M.dot(M.front(x + s * .13, z + .02), .038); h = M.front(x + s * .24, z - .08); M.paint(h[0], .06, '#ff7a80', .6)
        M.mouth(z - .06, .05, 'w', .009, x)


@sq('蓮霧', 'gloss', 'Q 彈', 1.1, el=8)
def _(M):
    b = RV([(0, -.74), (.3, -.78), (.62, -.7), (.74, -.5), (.62, -.05), (.36, .42), (.2, .72), (0, .8)], .05).dsp(lambda P: .05 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 4) * sstep(.4, -.6, P[:, 2]))
    b = X(b, E(.34, .34, .26, 0, 0, -.9).c('#f6c6b2'), k=.1)
    M.body(b.c(lambda P: mixc('#c21f3e', '#ffb7ac', np.clip(sstep(-.3, .8, P[:, 2]) + .18 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 16) * sstep(-.6, .4, P[:, 2]), 0, 1))), M.mat, 88)
    stem(M, (0, 0, .78), .26, .035, .04, '#8d9a4a'); M.eyes(.22, -.22, .06, 'happy'); M.mouth(-.34, .07); M.cheeks(.38, -.34, .1)


@sq('白蘿蔔', 'mochi', '慢回彈', 2.4, el=8)
def _(M):
    b = U(E(.46, .46, .56, 0, 0, .15), CAP((0, 0, -.1), (.02, 0, -.92), .36, .05), CAP((.02, 0, -.9), (.08, 0, -1.2), .045, .012), k=.12).dsp(lambda P: -.012 * sstep(.9, 1, np.cos(P[:, 2] * 30 + 2 * noise(P, 2))))
    M.body(b.c(lambda P: mixc('#fffdf8', '#b9d77a', sstep(.38, .72, P[:, 2]))), M.mat, 96)
    for i in range(7):
        a = i * 51; leafs(M, [((0, 0, .66), 26 * (.5 + .5 * (i % 3)), 0, a, .82, .17, .14)], col='#58a544')
        M.part(tf(tube([(0, 0, 0), (0, 0, .2)], .045, 8), rotm(26 * (.5 + .5 * (i % 3)), 0, a), (0, 0, .62)), 'silicone', '#cfe6a0')
    M.face(.17, .06, .05, 'sleep', 'w'); 
    for s in (-1, 1):
        M.part(tube(curve3([(s * .42, 0, -.02), (s * .6, -.06, -.12), (s * .66, -.12, -.0)], 5), .05, 10), M.mat, '#fffdf8')


@sq('胖胖紅蘿蔔', 'silicone', 'Q 彈', 1.1, el=8)
def _(M):
    b = U(CAP((0, 0, .28), (0, 0, -1.0), .44, .06), E(.4, .4, .2, 0, 0, .55), k=.12).dsp(lambda P: -.03 * sstep(.82, 1, np.cos(P[:, 2] * 15 + 1.6 * noise(P * [1.4, 1.4, .2], 1.5, 3))) * sstep(-.1, .4, noise(P, 1.8, 7) + .25))
    M.body(b.c(lambda P: mixc('#ff8126', '#e2620f', sstep(.6, 1, np.cos(P[:, 2] * 15 + 1.6 * noise(P * [1.4, 1.4, .2], 1.5, 3))))), M.mat, 100)
    for i in range(16):
        a = i * 137.5; t = 8 + 26 * (i / 16)
        M.part(tf(tube(curve3([(0, 0, 0), (0, .03, .3), (0, -.03 - .004 * i, .66 - .012 * i)], 6), np.linspace(.035, .02, 13), 8), rotm(t, 0, a), (0, 0, .66)), 'silicone', '#6db33f')
        for k in (.36, .5, .62):
            leafs(M, [(tuple(rotm(t, 0, a) @ np.array([0, 0, k]) + [0, 0, .66]), t + (40 if k == .36 else -34), 0, a + 30 * (k - .4) * 10, .2, .06, .03)], col='#5aa838')
    M.eyes(.17, .1, .055); M.mouth(-.01, .07, 'u'); M.cheeks(.28, .0, .08, '#ff4f2a')


@sq('甜玉米', 'gloss', '顆粒感', 1., el=8)
def _(M):
    core = CAP((0, 0, -.62), (0, 0, .82), .36, .16); M.body(core.c('#f2b51d'), 'silicone', 70)
    ms, cs = [], []; k = ball(1, .066, .05, .056, 12, 9)
    for j in range(25):
        z = -.74 + j * .069; r = float(np.interp(z, [-.8, -.6, .5, .82, .96], [.3, .37, .27, .19, .07])); n = max(6, int(TAU * r / .132))
        for i in range(n):
            a = (i + .5 * (j % 2) * 0) * TAU / n; ms.append(tf(k, frame((0, 0, 1)) @ np.eye(3) if 0 else rotm(0, 0, math.degrees(a) + 90), (math.cos(a) * r, math.sin(a) * r, z), (1, 1.3, .62 / .56 * .62 if 0 else .68)))
            cs.append(np.broadcast_to(mixc('#ffd338', '#ffb91c', M.rng.random()), (len(k[0]), 3)))
    M.part(cat(ms), M.mat, np.concatenate(cs))
    for i in range(7):
        a = i * 360 / 7; leafs(M, [((.12 * math.sin(math.radians(a)), -.12 * math.cos(math.radians(a)), -1.0), 15 + 8 * (i % 2), 0, a, 1.25 - .2 * (i % 3), .34, -.2 + .06 * (i % 2))], col='#8fbf55')
    M.part(tube([(0, 0, -1.2), (0, 0, -.9)], .14, 16), 'silicone', '#a9cc77')


@sq('日本圓茄', 'gloss', 'Q 彈', 1.1, el=10)
def _(M):
    M.body(U(E(.7, .7, .74, 0, 0, -.2), CAP((0, 0, .2), (.1, 0, .66), .42, .24), k=.25).c(lambda P: mixc('#3b1d52', '#6a3a86', sstep(-.6, .5, P[:, 2]))), M.mat, 88)
    cap = I(U(E(.72, .72, .76, 0, 0, -.2), CAP((0, 0, .2), (.1, 0, .66), .45, .29), k=.25), F(lambda P, w: (.52 + .22 * np.cos(np.arctan2(P[:, 1], P[:, 0] - .08) * 5) - P[:, 2], None)), .05).c('#4d7a3a')
    M.body(U(cap, CAP((.1, 0, .8), (.2, 0, 1.2), .1, .08).c('#5d8a45'), k=.06), 'silicone', 84, main=False); M.face(.26, -.14, .065, 'sleep', 'u', blush='#c86aa0')


@sq('紅傘蘑菇', 'mochi', '慢回彈', 2.4, el=10)
def _(M):
    cap = I(E(.98, .98, .82, 0, 0, .1), B(3, 3, 1.5, .02, 0, 0, 1.55), .12).c(lambda P: mixc('#ffe9d2', '#d9292c', sstep(.1, .14, P[:, 2])))
    cap = cap.dsp(lambda P: -.03 * (.5 + .5 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 48)) * sstep(.1, .07, P[:, 2]) * sstep(.95, .8, np.hypot(P[:, 0], P[:, 1])))
    st = U(CAP((0, 0, .2), (0, 0, -.56), .36, .46), T(.42, .06).at(0, 0, -.02).dsp(crumb(6, .03)), k=.06).c('#fff5e4')
    M.body(I(U(cap, st, k=.04), B(3, 3, 1.5, .02, 0, 0, .74), .08), M.mat, 104)
    for a, e, r in ((250, 50, .17), (300, 34, .13), (205, 30, .12), (275, 22, .09), (330, 60, .13), (20, 40, .16), (90, 45, .18), (150, 40, .14), (180, 70, .12), (345, 22, .08), (228, 18, .07)):
        d = -np.array([math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))]); h = M.hit(np.array([0, 0, .1]) - d * 4, d); M.dot(h, r, .32, 'powder', '#fffaf0')
    M.eyes(.17, -.28, .055); M.mouth(-.4, .07); M.cheeks(.28, -.4, .08)


@sq('栗子南瓜', 'silicone', 'Q 彈', 1.2, el=18)
def _(M):
    b = X(E(.98, .98, .66).dsp(lambda P: .1 * (np.abs(np.cos(np.arctan2(P[:, 1], P[:, 0]) * 5)) ** .6 - .5) * sstep(.1, .5, np.hypot(P[:, 0], P[:, 1]))), CAP((0, 0, 1), (0, 0, .58), .24, .08), k=.2)
    M.body(b.c(lambda P: mixc('#c4550f', '#ff9a2e', np.clip(np.abs(np.cos(np.arctan2(P[:, 1], P[:, 0]) * 5)) ** .6 + .15 * noise(P, 6), 0, 1))), M.mat, 100)
    s = PATH(list(curve3([(0, 0, .4), (.02, 0, .7), (.16, 0, .92), (.3, 0, .96)], 6)), list(np.linspace(.15, .1, 19))).dsp(lambda P: .02 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 6)).c('#6f8a3a'); M.body(s, 'wood', 40, main=False)
    M.B = E(.99, .99, .67); M.eyes(.3, .06, .075, 'happy'); M.mouth(-.05, .1, 'u'); M.cheeks(.5, -.06, .12, '#ff5a2a')
    M.part(tube([(.1 + .13 * math.cos(t * 13) + .3 * t, -.1 - .13 * math.sin(t * 13) - .2 * t, .62 - .02 * t) for t in np.linspace(0, 1, 50)], .018, 8), 'silicone', '#7fa644')


@sq('青花菜樹', 'foam', '顆粒感', 1.6, el=12)
def _(M):
    st = U(CAP((0, 0, -.9), (0, 0, -.1), .3, .24), *[CAP((0, 0, -.45), (.5 * math.cos(a), .5 * math.sin(a), .06), .15, .14) for a in np.arange(5) * TAU / 5 + .4], k=.1).c('#b5d58a')
    M.body(st, 'silicone', 80)
    hd = U(*[S(.4, .52 * math.cos(a), .52 * math.sin(a), .22) for a in np.arange(5) * TAU / 5 + .4], S(.5, 0, 0, .5), k=.05)
    hd = hd.dsp(lambda P: .13 * (.62 - cells(P, 5.2, 3)[0]) + .03 * (.5 - cells(P, 15, 6)[0])).c(lambda P: mixc('#2f6f2c', '#6db04a', np.clip(1.25 - 1.7 * cells(P, 5.2, 3)[0], 0, 1)))
    M.body(hd, M.mat, 116, main=False); M.eyes(.13, -.52, .05); M.mouth(-.63, .06); M.cheeks(.21, -.62, .06)


# ---- 93-100 夢境 ----------------------------------------------------------
@sq('打瞌睡的雲', 'foam', '棉花感', 2.6, el=12)
def _(M):
    b = U(*[E(r, r * .86, r * .94, x, y, z) for x, y, z, r in ((-.72, 0, -.18, .4), (-.32, -.02, .14, .5), (.26, .02, .2, .56), (.76, 0, -.12, .42), (0, -.08, -.2, .5), (-.4, -.1, -.24, .4), (.44, -.1, -.24, .42))], k=.09)
    M.body(I(b, B(3, 3, 1.5, .02, 0, 0, 1.0), .16).c(lambda P: mixc('#cfe0f5', '#ffffff', sstep(-.5, .2, P[:, 2]))), M.mat, 92); M.face(.26, -.0, .08, 'sleep', 'u')


@sq('奶黃月亮', 'mochi', '慢回彈', 2.8, el=8)
def _(M):
    b = X(E(.95, .34, .95), E(.78, .8, .78, .5, 0, .14), k=.12).dsp(lambda P: -.045 * sstep(.24, .12, cells(P * [1, .3, 1], 3.1, 5)[0]) * sstep(.0, -.3, P[:, 0]))
    M.body(b.c(lambda P: mixc('#ffd96b', '#fff0b0', sstep(-.6, .7, P[:, 2]))), M.mat, 100)
    M.line([(-.42 + .1 * math.cos(a), .14 - .07 * math.sin(a)) for a in np.linspace(0, PI, 11)], .02); h = M.front(-.4, -.02); M.paint(h[0], .1, '#ff9a5a', .7)
    M.line([(-.32 + .06 * math.cos(a), -.08 - .04 * math.sin(a)) for a in np.linspace(0, PI, 9)], .015)
    cap = U(CAP((0, 0, 0), (.2, 0, .44), .32, .1), CAP((.2, 0, .44), (.5, 0, .4), .1, .06), k=.08).rot(0, -34, 0).at(-.3, 0, .84)
    M.body(cap.c(lambda P: mixc('#5f7fc4', '#e9f0ff', sstep(.0, .05, np.sin(P[:, 2] * 26)))), 'fabric', 70, main=False); M.part(tf(ball(.1), None, (.24, 0, 1.36)), 'felt', '#ffffff')


@sq('果凍星星', 'jelly', '果凍', .45, el=10)
def _(M):
    M.body(PUFF(spline2(star2(5, 1.05, .56), 4), .42, .36).c(lambda P: mixc('#ffb01f', '#fff08a', sstep(-.8, .9, P[:, 2]))), 'gel', 96)
    ms = [tf(prism(star2(5, .05, .022), .012, .002, 1), rotm(*M.rng.uniform(0, 360, 3)), (M.rng.uniform(-.45, .45), M.rng.uniform(-.1, .1), M.rng.uniform(-.35, .4))) for _ in range(26)]
    M.part(cat(ms), 'gold', '#ffe9a0'); M.eyes(.2, .1, .065); M.mouth(-.0, .08, 'u'); M.cheeks(.34, -.02, .09, '#ff7a3a')


@sq('絨毛愛心', 'fuzz', '絨毛感', 2.6, el=8)
def _(M):
    M.body(PUFF(heart2(1.), .5, .5).c(lambda P: mixc('#e8455f', '#ff8a9c', sstep(-.8, .9, P[:, 2]))), M.mat, 92); M.face(.28, .22, .07, 'sleep', 'w', blush='#ff3a5a')


@sq('圓圓仙人掌', 'silicone', 'Q 彈', 1.1, el=14)
def _(M):
    b = E(.62, .62, .62, 0, 0, .12).dsp(lambda P: .06 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 14) * sstep(.05, .3, np.hypot(P[:, 0], P[:, 1]))); arm = U(CAP((.5, 0, .1), (.8, 0, .14), .13), CAP((.8, 0, .14), (.84, 0, .42), .14, .12), k=.06)
    M.body(U(b, arm, k=.05).c(lambda P: mixc('#3f8a4c', '#86c86a', .5 + .5 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 14))), M.mat, 104)
    sp = cat([tf(lathe([(0, 0), (.007, 0), (0, .09)], 6), rotm(t, 0, a)) for t, a in ((0, 0), (38, 0), (38, 72), (38, 144), (38, 216), (38, 288))])
    M.scatter(sp, 90, lambda V, N: (np.cos(np.arctan2(V[:, 1], V[:, 0]) * 14) > .93) & (V[:, 2] > -.1) & ((V[:, 1] > -.36) | (V[:, 2] > .36)), 'plastic', '#fff6dc', dist=.13)
    pot = X(RV([(0, -.98), (.5, -.98), (.62, -.36), (.7, -.36), (.7, -.18), (0, -.18)], .03), CY(.58, .2, .03, 0, 0, -.1), k=.02).c('#d9825a'); M.body(pot, 'bisque', 84, main=False); M.part(lathe([(0, -.24), (.3, -.23), (.6, -.26)], 40), 'sand', '#6b4a35')
    for i in range(6):
        M.part(tf(blade(.26, .09, .02, .1), rotm(52, 0, i * 60), (0, 0, .72)), 'silicone', lambda V: mixc('#ff5f8f', '#ffc1d2', sstep(.72, .95, V[:, 2])))
    M.part(tf(ball(.05), None, (0, 0, .78)), 'silicone', '#ffd75a'); M.B = E(.68, .68, .68, 0, 0, .12); M.eyes(.2, .14, .055); M.mouth(.03, .07)


@sq('害羞幽靈', 'mochi', '慢回彈', 2.6, el=10)
def _(M):
    b = U(E(.66, .62, .66, 0, 0, .24), CY(.66, .5, .1, 0, 0, -.28), k=.1).dsp(lambda P: .09 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 7) * sstep(-.1, -.8, P[:, 2]))
    b = X(b, *[E(.17, .2, .16, .62 * math.cos(a), .62 * math.sin(a), -.8) for a in (np.arange(7) + .5) * TAU / 7], k=.1); b = U(b, *[CAP((s * .56, -.2, .04), (s * .24, -.72, .06), .14, .12) for s in (-1, 1)], k=.08)
    M.body(b.c(lambda P: mixc('#dfe6ff', '#ffffff', sstep(-.7, .2, P[:, 2]))), M.mat, 100); M.eyes(.2, .4, .065); M.mouth(.27, .07, 'o'); M.cheeks(.34, .28, .1)


@sq('肉球貓掌', 'silicone', 'Q 彈', 1., el=10)
def _(M):
    c = '#fff1e0'
    b = U(E(.72, .4, .6, 0, 0, -.12), CY(.5, .5, .2, 0, .1, -.7), *[E(.27, .32, .33, x, -.04, z) for x, z in ((-.58, .32), (-.21, .56), (.21, .56), (.58, .32))], k=.08).c(lambda P: mixc('#ee9a4a', '#fff1e0', sstep(-.95, -.7, P[:, 2] + .03 * np.sin(P[:, 0] * 14))))
    M.body(b, 'fuzz', 96)
    M.body(U(E(.36, .16, .22, 0, -.36, -.22), *[E(.18, .15, .16, s * .2, -.36, -.34) for s in (-1, 1)], k=.08).c('#ff93a2'), M.mat, 54, main=False)
    M.body(U(*[E(.13, .12, .16, x, -.3, z) for x, z in ((-.58, .34), (-.21, .58), (.21, .58), (.58, .34))], k=.001).c('#ff93a2'), M.mat, 80, main=False)


@sq('土星奶凍', 'mochi', '慢回彈', 2.6, az=0, el=16)
def _(M):
    M.body(S(.68).c(lambda P: (lambda z: mixc(mixc('#ffe3b8', '#f0a878', .5 + .5 * np.sin(z * 11)), '#c9825f', .5 * sstep(.5, 1, np.sin(z * 25 + 1))))(P[:, 2] * 1. + .3 * P[:, 0] + .05 * noise(P, 2.5))), M.mat, 80)
    r = T(1.0, .16).sq(1, 1, .28); r = U(r.c(lambda P: mixc('#f7d9a0', '#c99bd0', .5 + .5 * np.sin(np.hypot(P[:, 0], P[:, 1]) * 60))), T(1.22, .06).sq(1, 1, .5).c('#e9c7ee'), k=.02).rot(-10, 17, 0); M.body(r, 'silicone', 104, main=False)
    M.eyes(.2, .22, .06, 'sleep'); M.mouth(.12, .06, 'u'); M.cheeks(.34, .13, .09)


@sq('草莓鮮奶油蛋糕', 'sponge', '蛋糕體', 1.6, el=24)
def _(M):
    cake = CY(.92, .5, .08).dsp(crumb(9, .012)).c(lambda P: np.where((np.abs(P[:, 2]) < .09)[:, None], lin('#fff6ec'), lin('#f2cf8e')))
    cr = U(CY(.99, .12, .1, z=.55), *[CAP((math.cos(a) * .93, math.sin(a) * .93, .5), (math.cos(a) * .97, math.sin(a) * .97, .5 - l), .11, .085) for a, l in [(k * TAU / 14, .16 + .2 * abs(math.sin(k * 2.7))) for k in range(14)]], k=.09).c('#fffaf3')
    M.body(U(cake, cr, *cream('#fffaf3', .7, .7, 8), k=.04), 'mochi', 104)
    st = RV(spline2([(0, -.4), (.16, -.3), (.34, .1), (.26, .28), (0, .33), (-.26, .28), (-.34, .1), (-.16, -.3)], 6), .03).c(lambda P: mixc('#fff0dc', '#e8202f', sstep(.34, .1, P[:, 2])))
    V, N, C, T3 = mesh_field(st.rot(180, 0, 0).at(0, 0, 1.02), 50); M.part((V, N, T3), 'gloss', C); q = len(M.parts) - 1
    M.scatter(ball(1, .02, .026, .012, 8, 6), 60, lambda V, N: V[:, 2] > .85, 'gloss', '#ffd76a', part=q, dist=.1, spin=False)
