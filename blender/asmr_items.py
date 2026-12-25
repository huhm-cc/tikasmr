# ---- 1-10 直播器材 ---------------------------------------------------------
def stand(M, z=0, col='#26272b'):
    L(M, [(0, z), (.6, z), (.64, z + .02), (.64, z + .06), (.58, z + .1), (.1, z + .13), (.06, z + .16), (0, z + .16)], 'matte', col)


@am('大膜片電容麥克風', 'mic', '輕觸麥克風', pitch=.9, el=8)
def _(M):
    L(M, [(0, .3), (.3, .3), (.36, .34), (.37, .4), (.37, 1.12), (.35, 1.16), (0, 1.16)], 'brushed', '#c9ced4', 80); L(M, [(.372, .62), (.378, .63), (.378, .66), (.372, .67)], 'gold', '#d9b56a', 80)
    M.part(tf(ball(1), None, (0, 0, 1.52), (.22, .22, .24)), 'gold', '#e8c87a', 'body'); mesh_ball(M, .36, (0, 0, 1.5), (1, 1, 1.12), 22, '#d5dadf', .009)
    L(M, [(.35, 1.14), (.385, 1.16), (.385, 1.21), (.35, 1.23)], 'metal', '#d9dee3'); L(M, [(.05, 1.9), (.12, 1.885), (.1, 1.92), (0, 1.925)], 'metal', '#d9dee3')
    put(M, cat([tube([(.46 * math.cos(a), .46 * math.sin(a), z) for a in np.linspace(0, TAU, 60, endpoint=False)], .022, 10, True) for z in (.46, .98)]), 'matte', '#1f2024')
    put(M, cat([tube([(.46 * math.cos(a), .46 * math.sin(a), .46), (.38 * math.cos(a + .39), .38 * math.sin(a + .39), .72), (.46 * math.cos(a + .78), .46 * math.sin(a + .78), .98)], .012, 6) for a in np.arange(8) * TAU / 8]), 'rubber', '#3a3b40')
    L(M, [(0, 0), (.09, 0), (.09, .3), (0, .3)], 'metal', '#8d9299'); stand(M, -.12)


def ear(M, at, side=1, col='#f0c3a8', grp='soft', s=1.):
    rim = curve3([(-.05, 0, -.62), (.16, 0, -.6), (.3, 0, -.3), (.42, 0, .1), (.4, 0, .46), (.2, 0, .68), (-.06, 0, .66), (-.24, 0, .46), (-.2, 0, .2), (-.06, 0, .1)], 6)
    f = U(PATH(list(rim), list(np.interp(np.linspace(0, 1, len(rim)), [0, .15, .6, 1], [.13, .1, .1, .06]))), PATH(curve3([(.02, .02, .44), (.2, .02, .34), (.2, .02, -.02), (.1, .02, -.24), (-.08, .02, -.3)], 5), .075), E(.32, .1, .52, .08, .13, .06), CAP((-.2, .02, -.12), (-.18, -.02, .02), .08, .07), k=.07)
    f = X(f, CAP((-.08, -.1, -.08), (-.12, .3, -.08), .09, .05), k=.06)
    if side < 0: f = F(lambda P, w, g=f: g(P * np.array([-1, 1, 1], np.float32), w))
    return f.sc(s).at(*at).c(col)


@am('矽膠雙耳收音麥', 'ear', '輕碰左耳或右耳', 'squish', .8, el=6)
def _(M):
    for s in (-1, 1):
        f = ear(M, (0, 0, 0), s, '#e9b99c').rot(0, 0, s * 62).at(s * .84, -.02, .95); field(M, f, 'silicone', 84, 'soft', s < 0)
    put(M, rbox(1.3, .5, .74, .16, 6), 'matte', '#2b2c31', (0, 0, .95)); put(M, rbox(.62, .02, .34, .01), 'gloss', '#0f1114', (0, -.252, 1.0)); put(M, text_mesh('L     R', .11, .004), 'emit', '#8fe3b0', (0, -.265, 1.08), rotm(90, 0, 0))
    put(M, cat([tf(rbox(.05, .012, .02 + .0 * k, .004, 2), None, (-.2 + .06 * k, -.264, .93)) for k in range(7)]), 'emit', '#8fe3b0'); L(M, [(0, .1), (.05, .1), (.05, .62), (0, .62)], 'metal', '#8d9299'); stand(M, 0)
    B0 = M.B; M.B = U(*[ear(M, (0, 0, 0), s).rot(0, 0, s * 62).at(s * .84, -.02, .95) for s in (-1, 1)], k=0); M.meta['stereo'] = 1


@am('毛絨防風罩麥克風', 'fluff', '撫摸絨毛', 'brush', .8, el=8)
def _(M):
    n = 2600; c = np.array([0, 0, 1.25]); R = np.array([.36, .36, .5])
    def d(k):
        z = 1 - 2 * (k + .5) / n; a = k * 2.39996; q = math.sqrt(1 - z * z); return np.array([q * math.cos(a), q * math.sin(a), z])
    M.part(tf(ball(1), None, c, R * 1.0), 'felt', '#7f838b', 'body'); hairs(M, n, lambda k: c + d(k) * R, lambda k: c + d(k) * R * (1.62 + .12 * math.sin(k)) + np.array([0, 0, -.06]) + M.rng.normal(0, .03, 3), .0085, '#8f939c', '#e3e5e9', 5, curl=.12)
    L(M, [(0, .16), (.13, .16), (.15, .2), (.15, .7), (.2, .8), (.2, .86), (0, .86)], 'matte', '#1d1e22'); L(M, [(.152, .5), (.158, .51), (.158, .54), (.152, .55)], 'gold', '#d9b56a'); stand(M, 0)


@am('復古銀網麥克風', 'mic', '輕敲外殼', pitch=1.1, el=8, az=-14)
def _(M):
    f = U(B(.44, .3, .56, .28), k=.01).dsp(lambda P: -.045 * sstep(.35, .7, np.cos(P[:, 0] * 34)) * sstep(.52, .44, np.abs(P[:, 2])) - .03 * sstep(.05, .03, np.abs(P[:, 2])))
    field(M, f.at(0, 0, 1.3).c('#dfe3e7'), 'metal', 118); put(M, rbox(.94, .1, .07, .03), 'metal', '#c3c8cd', (0, -.27, 1.3)); put(M, rbox(.2, .05, .16, .03), 'gold', '#d9b56a', (0, -.33, 1.3))
    L(M, [(0, .1), (.06, .1), (.06, .5), (.13, .56), (.15, .7), (0, .72)], 'metal', '#cfd4d9'); stand(M, 0, '#2c2d31')


@am('彩色海綿球麥克風', 'foam', '捏捏海綿', 'squish', .9, el=8)
def _(M):
    field(M, S(.42).dsp(lambda P: -.02 * sstep(.3, .1, cells(P, 13, 2)[0])).at(0, 0, 1.32).c(vz('#ff8f6b', '#ffc24a', .95, 1.7)), 'sponge', 92, 'soft', True)
    L(M, [(0, .0), (.1, .0), (.12, .03), (.17, .8), (.19, .86), (.19, .96), (0, .98)], 'matte', '#222327'); L(M, [(.19, .87), (.215, .88), (.215, .95), (.19, .96)], 'metal', '#d9dee3'); put(M, rbox(.05, .03, .14, .012), 'gloss', '#ff5a4a', (0, -.15, .6))
    M.parts = M.parts


@am('監聽耳機', 'leather', '按壓耳罩', 'squish', .8, el=12, az=26)
def _(M):
    for s in (-1, 1):
        R = rotm(0, 90, 0); put(M, lathe([(0, -.1), (.34, -.1), (.4, -.05), (.4, .02), (.36, .08), (0, .1)], 60), 'matte', '#1f2023', (s * .66, 0, .5), R, (1.15, .92, s)); put(M, lathe([(0, .1), (.2, .1), (.22, .115), (.2, .13), (0, .13)], 48), 'metal', '#c9ced4', (s * .66, 0, .5), R, (1.15, .92, s))
        pd = T(.27, .115).sq(1.2, .95, 1).rot(0, 90, 0).at(s * .52, 0, .5).dsp(lambda P: .004 * noise(P, 20)).c('#2f2f34'); field(M, pd, 'leather', 64, 'soft', s < 0); put(M, tf(rbox(.05, .13, .5, .02), None), 'metal', '#c9ced4', (s * .74, 0, .9), rotm(0, s * -6, 0))
    pts = [(.76 * math.cos(a), 0, .98 + .72 * math.sin(a)) for a in np.linspace(.12, PI - .12, 40)]; put(M, tube(pts, .035, 12), 'metal', '#c9ced4'); field(M, PATH([(.68 * math.cos(a), 0, 1.0 + .66 * math.sin(a)) for a in np.linspace(.5, PI - .5, 24)], .09).sq(1, 1.3, 1).c('#35353b'), 'leather', 70, 'soft')
    M.B = U(*[T(.27, .115).sq(1.2, .95, 1).rot(0, 90, 0).at(s * .52, 0, .5) for s in (-1, 1)], k=0)


@am('矽膠仿真耳', 'ear', '輕捏耳垂', 'squish', 1., el=6, az=-18)
def _(M):
    field(M, ear(M, (0, 0, .9), 1, '#f2c9b0', s=1.1), 'silicone', 110, 'soft', True); put(M, rbox(1.0, .16, 1.75, .08, 6), 'matte', '#e9e7e3', (.05, .32, .9)); put(M, rbox(1.2, .7, .1, .05, 5), 'wood', wd('#d9b17c', '#b98a52'), (.05, .24, -.02))


@am('防噴網', 'mesh', '刮過網面', pitch=1.2, el=8, az=20)
def _(M):
    put(M, tube([(.6 * math.cos(a), 0, 1.35 + .6 * math.sin(a)) for a in np.linspace(0, TAU, 80, endpoint=False)], .035, 12, True), 'matte', '#1f2024'); ms = []
    for x in np.linspace(-.56, .56, 40):
        h = math.sqrt(max(.355 - x * x, 0)); ms += [tube([(x, .008, 1.35 - h), (x, -.008, 1.35), (x, .008, 1.35 + h)], .0045, 4), tube([(-h, -.008, 1.35 + x), (0, .008, 1.35 + x), (h, -.008, 1.35 + x)], .0045, 4)]
    put(M, cat(ms), 'fabric', '#3a3b40'); put(M, tube(curve3([(0, 0, .75), (.02, .1, .5), (-.1, .24, .3), (.0, .1, .1)], 10), .04, 12), 'metal', '#8d9299'); put(M, cat([tube([(.047 * math.cos(t), .047 * math.sin(t), .0)for t in np.linspace(0, TAU, 14, endpoint=False)], .008, 5, True)]), 'metal', '#8d9299', (0, 0, .75)); stand(M, 0)


@am('直播混音推桿', 'click', '推推桿、按燈鍵', 'press', 1., el=36, az=-18)
def _(M):
    put(M, rbox(1.9, 1.25, .2, .06, 6), 'matte', '#2a2b30'); put(M, rbox(1.78, 1.13, .02, .01), 'brushed', '#4a4c53', (0, 0, .1)); k = 0
    for i in range(6):
        x = -.72 + i * .22; put(M, rbox(.03, .6, .012, .005), 'gloss', '#0d0e10', (x, -.18, .112)); y = -.36 + .36 * abs(math.sin(i * 1.9)); g = btn(M, k, rbox(.13, .2, .1, .03, 4), 'matte', '#e6e7ea', (x, y, .18), (0, 1, 0), .16); put(M, rbox(.12, .015, .005, .002, 1), 'gloss', '#ff6a4a', (x, y, .232), grp=g); k += 1
        g = btn(M, k, cat([lathe([(0, .1), (.05, .1), (.06, .09), (.07, 0), (0, 0)], 28), tf(rbox(.012, .05, .01, .003, 1), None, (0, .03, .1))]), 'rubber', ['#ff8f6b', '#ffc24a', '#8fd3b0', '#7fb8e8', '#b79af0', '#ff9fc0'][i], (x, .36, .11), travel=.03); k += 1
    for j in range(4): btn(M, k, rbox(.2, .16, .07, .025, 4), 'emit', ['#ff7a6a', '#ffd06a', '#7fe0a8', '#8fb8ff'][j], (.74, -.4 + j * .24, .13), travel=.035); k += 1


# ---- 11-22 刷具 ------------------------------------------------------------
def handle(M, r, h, mat, col, ferr='#e8c87a', fr=None, z=0):
    L(M, [(0, z), (r * .5, z), (r * .85, z + h * .06), (r, z + h * .3), (r * .7, z + h * .72), (r * .75, z + h * .8), (0, z + h * .8)], mat, col, 56, 4); fr = fr or r * 1.1
    L(M, [(r * .74, z + h * .78), (r * .78, z + h * .8), (fr, z + h), (fr * 1.02, z + h * 1.03), (fr, z + h * 1.06), (fr * .9, z + h * 1.06), (0, z + h * 1.03)], 'gold', ferr, 64)


@am('蓬鬆蜜粉刷', 'brush', '刷過鏡頭', 'brush', .8, el=8)
def _(M):
    handle(M, .16, 1.0, 'lacquer', '#2b2326', fr=.22); n = 2400
    hairs(M, n, lambda k: (disc(k, n, .2)[0], disc(k, n, .2)[1], 1.02), lambda k: (lambda x, y, q: (x * 2.5, y * 2.5, 1.98 - .42 * q ** 2.4 + M.rng.normal(0, .012)))(*disc(k, n, .2)), .007, '#6b4a3f', '#f6e3d3', 6, curl=.03)


@am('扇形腮紅刷', 'brush', '輕輕掃過', 'brush', 1.1, el=8)
def _(M):
    handle(M, .1, 1.15, 'lacquer', '#f2b8c0', '#e9edf1', .12); n = 1500
    def tp(k):
        a = (k / n - .5) * 2.3; r = .78 + M.rng.uniform(-.04, .03); return (math.sin(a) * r, M.rng.normal(0, .028), 1.16 + math.cos(a) * r)
    hairs(M, n, lambda k: ((k / n - .5) * .2, M.rng.normal(0, .02), 1.16), tp, .006, '#ffffff', '#ffb0bd', 6, curl=.02)


@am('眼影刷具組', 'brush', '刷毛輕掃', 'brush', 1.3, el=10)
def _(M):
    for i, (x, w, h, c) in enumerate(((-.54, .1, .46, '#8c6a5a'), (-.18, .07, .34, '#3a3034'), (.18, .12, .3, '#c98f7a'), (.54, .045, .4, '#5a4a52'))):
        q = Model(i); handle(q, .075, 1.15, 'lacquer', ['#e9c4b8', '#d9a79a', '#c98f86', '#b87a76'][i], '#f1cf8a', w * .85)
        for p in q.parts: p['V'] = p['V'] + np.array([x, 0, 0], np.float32); M.parts.append(p)
        n = 520; hairs(M, n, lambda k: (x + disc(k, n, w * .8)[0], disc(k, n, w * .8)[1] * .7, 1.16), lambda k: (x + disc(k, n, w * 1.5)[0], disc(k, n, w * 1.1)[1] * .7, 1.2 + h * (1 - .4 * disc(k, n)[2] ** 2)), .006, c, '#f3e2d6', 5)


@am('美妝蛋', 'foam', '捏壓拍打', 'squish', 1., el=12)
def _(M):
    f = RV(spline2([(0, -.72), (.5, -.62), (.62, -.2), (.4, .3), (.12, .78), (0, .84), (-.12, .78), (-.4, .3), (-.62, -.2), (-.5, -.62)], 6), .03).dsp(lambda P: -.006 * sstep(.3, .1, cells(P, 17, 4)[0])); field(M, f.c('#ff9db0'), 'sponge', 88, 'soft', True); M.meta['rise'] = 1.4
    L(M, [(.34, -.76), (.42, -.78), (.44, -.7), (.36, -.5), (.34, -.52)], 'gold', '#f1cf8a')


@am('豬鬃氣墊梳', 'comb', '指尖刮過梳齒', 'brush', .9, el=34, az=-20)
def _(M):
    o = spline2([(0, .9), (.42, .7), (.5, .2), (.34, -.2), (.13, -.4), (.12, -1.1), (0, -1.2), (-.12, -1.1), (-.13, -.4), (-.34, -.2), (-.5, .2), (-.42, .7)], 6); put(M, prism([(x, y) for x, y in o], .14, .06, 5), 'lacquer', wd('#8a5a34', '#5e3a20', 1))
    field(M, E(.4, .56, .12, 0, .34, .08).c('#3a2c2a'), 'rubber', 44); pts = [(x, y) for y in np.linspace(-.1, .8, 13) for x in np.linspace(-.33, .33, 9) if (x / .36) ** 2 + ((y - .34) / .5) ** 2 < 1]; t = len(pts) * 9
    hairs(M, t, lambda k: (pts[k // 9][0] + M.rng.normal(0, .012), pts[k // 9][1] + M.rng.normal(0, .012), .14), lambda k: (pts[k // 9][0] * 1.12 + M.rng.normal(0, .03), pts[k // 9][1] + .02 + M.rng.normal(0, .03), .5), .0065, '#3a2a22', '#8a6a52', 4)


@am('檀木寬齒梳', 'comb', '刮過梳齒', 'comb', 1., el=48, az=-8)
def _(M):
    top = B(.95, .16, .06, .05, 0, .36, 0); th = [B(.028, .4, .045, .025, x, -.1, 0).dsp(lambda P: -.012 * sstep(-.2, -.5, P[:, 1])) for x in np.linspace(-.82, .82, 19)]; f = U(top, E(.95, .22, .055, 0, .42, 0), *[B(.1, .42, .055, .05, s * .88, -.05, 0) for s in (-1, 1)], *th, k=.03)
    field(M, f.c(wd('#b5793f', '#7f4a22')), 'wood', 130, 'body', True); put(M, tube([(math.cos(a) * .05 + .7, .42 + math.sin(a) * .05, .06) for a in np.linspace(0, TAU, 24, endpoint=False)], .012, 8, True), 'gold', '#e8c87a')


@am('嬰兒軟毛牙刷', 'brush', '刷刷刷', 'brush', 1.5, el=26, az=28)
def _(M):
    f = U(CAP((-1.1, 0, 0), (-.1, 0, .02), .1, .09), CAP((-.1, 0, .02), (.35, 0, .05), .06, .055), B(.3, .1, .05, .05, .62, 0, .05), k=.08); field(M, f.c(lambda P: mixc('#ffffff', '#8fd0c4', sstep(-.3, -.32, P[:, 0]) * sstep(-.95, -.93, P[:, 0]))), 'gloss', 110)
    pts = [(.38 + i * .065, -.06 + j * .04) for i in range(8) for j in range(4)]; t = len(pts) * 26; hairs(M, t, lambda k: (pts[k // 26][0] + M.rng.normal(0, .008), pts[k // 26][1] + M.rng.normal(0, .007), .09), lambda k: (pts[k // 26][0] + M.rng.normal(0, .016), pts[k // 26][1] + M.rng.normal(0, .014), .36 + .02 * math.sin(pts[k // 26][0] * 30)), .0045, '#ffffff', '#bfe8ff', 4)


@am('寬版油漆刷', 'brush', '厚毛刷過', 'brush', .7, el=8, az=-14)
def _(M):
    field(M, U(E(.16, .07, .3, 0, 0, .3), CAP((0, 0, .5), (0, 0, .8), .09, .1), B(.42, .09, .12, .06, 0, 0, .98), k=.14).c(wd('#e0b57c', '#c08f52', 2)), 'wood', 84); put(M, rbox(.92, .24, .22, .02), 'metal', '#dfe3e7', (0, 0, 1.14)); put(M, cat([tf(ball(.018, nu=10, nv=6), None, (x, -.122, 1.14)) for x in (-.36, -.12, .12, .36)]), 'metal', '#b9bec4')
    n = 2300; r = M.rng.uniform(-1, 1, (n, 2)); hairs(M, n, lambda k: (r[k, 0] * .43, r[k, 1] * .1, 1.22), lambda k: (r[k, 0] * .47 + M.rng.normal(0, .01), r[k, 1] * .07, 1.98 - .02 * abs(r[k, 0]) + M.rng.normal(0, .012)), .0065, '#d9c09a', '#f7ecd6', 5)


@am('狼毫毛筆', 'brush', '筆尖畫過', 'brush', 1.2, el=8, az=0)
def _(M):
    L(M, [(0, .66), (.07, .66), (.07, 1.92), (.05, 1.96), (0, 1.97)], 'wood', wd('#6b3f22', '#4a2914', 2)); L(M, [(0, .6), (.1, .6), (.115, .63), (.075, .74), (0, .74)], 'lacquer', '#1f1a1a'); L(M, [(.071, 1.8), (.08, 1.81), (.08, 1.86), (.071, 1.87)], 'gold', '#e0b45a')
    put(M, tube([(.03 * math.cos(a), 0, 2.0 + .06 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .01, 6, True), 'fabric', '#c0392b'); n = 1100
    hairs(M, n, lambda k: (disc(k, n, .085)[0], disc(k, n, .085)[1], .64), lambda k: (disc(k, n, .012)[0], disc(k, n, .012)[1], .02 + .3 * disc(k, n)[2] ** 2), .0055, '#c98a4a', '#2a2422', 6, curl=.05)
    put(M, lathe([(0, -.04), (.42, -.04), (.46, 0), (.46, .04), (.4, .04), (.36, 0), (0, .0)], 64), 'stone', '#2e2f33')


@am('白天鵝羽毛', 'feather', '羽毛滑過', 'brush', 1.2, el=30, az=-30)
def _(M):
    sh = curve3([(0, -1.2, .04), (.04, -.6, .1), (0, .2, .16), (-.12, 1.0, .1)], 14); put(M, tube(sh, np.linspace(.028, .006, len(sh)), 8), 'gloss', '#f6efe2'); n = 1300
    ix = lambda k: int(np.interp(k // 2 / (n / 2), [0, 1], [11, len(sh) - 1]))
    def tp(k):
        t = k // 2 / (n / 2); s = 1 if k % 2 else -1; w = .34 * math.sin(PI * min(t * 1.02 + .05, 1) ** .7) ** .8 + .03; p = sh[ix(k)]; return (p[0] + s * w, p[1] + .26 + .05 * math.sin(t * 40) * 0 + M.rng.normal(0, .012), p[2] + .05 * math.cos(t * 3) - w * .12)
    def rt(k):
        t = k // 2 / (n / 2) * (len(sh) - 12) + 11; i = min(int(t), len(sh) - 2); return sh[i] + (sh[i + 1] - sh[i]) * (t - i)
    hairs(M, n, rt, tp, .0085, '#ffffff', '#f1f4fa', 6, curl=.02); m = 260; hairs(M, m, lambda k: sh[7 + k % 6], lambda k: sh[7 + k % 6] + M.rng.normal(0, .12, 3) + np.array([0, .04, .02]), .003, '#ffffff', '#ffffff', 5, curl=.2)


@am('彩虹羽毛撢', 'feather', '撣過鏡頭', 'brush', .9, el=8)
def _(M):
    L(M, [(0, 0), (.05, 0), (.065, .04), (.05, .5), (.055, .9), (0, .9)], 'wood', wd('#e0b57c', '#c08f52', 2), 40, 3); n = 3000; cs = ['#ff8fa3', '#ffb86b', '#ffe37a', '#8fe0b0', '#8fc8ff', '#c3a6ff']
    for j, c in enumerate(cs):
        m = n // 6; z = .8 + j * .19
        hairs(M, m, lambda k: (0, 0, z), lambda k: (lambda a, r: (math.cos(a) * r, math.sin(a) * r, z + .1 + M.rng.uniform(-.13, .2) + (.1 if j == 5 else 0) * (1 - r * 2)))(M.rng.uniform(0, TAU), (.5 - .035 * abs(j - 2.2) ** 1.4) * M.rng.uniform(.3, 1) ** .4), .008, c, '#ffffff' if j % 2 else c, 6, curl=.13)


@am('馬毛鞋刷', 'brush', '來回刷亮', 'brush', .75, el=30, az=24)
def _(M):
    field(M, X(B(.96, .32, .16, .12, 0, 0, .5), *[E(.6, .1, .06, 0, s * .36, .52) for s in (-1, 1)], k=.05).c(wd('#a8683a', '#74421f')), 'lacquer', 96); pts = [(x, y) for x in np.linspace(-.84, .84, 21) for y in np.linspace(-.24, .24, 7)]; t = len(pts) * 14
    hairs(M, t, lambda k: (pts[k // 14][0] + M.rng.normal(0, .014), pts[k // 14][1] + M.rng.normal(0, .012), .36), lambda k: (pts[k // 14][0] * 1.05 + M.rng.normal(0, .03), pts[k // 14][1] * 1.1 + M.rng.normal(0, .025), .0), .0075, '#2b1d16', '#6a4a36', 4)


# ---- 23-26 掏耳 ------------------------------------------------------------
@am('竹製耳扒', 'tick', '輕刮', pitch=1.6, el=30, az=24)
def _(M):
    for j, (y, c) in enumerate(((-.2, '#e3bd80'), (.12, '#c99a5c'))):
        p = curve3([(-1.1, y, .06), (0, y, .06), (.85, y, .07), (1.05, y, .1), (1.14, y, .19)], 10); put(M, tube(p, np.interp(np.linspace(0, 1, len(p)), [0, .1, .6, .85, .95, 1], [.045, .05, .032, .02, .034, .03]), 14), 'wood', wd(c, '#a87a40')); put(M, cat([tube([(-.8 + k * .05, y + .05 * math.cos(a), .06 + .05 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .009, 6, True) for k in range(3)]), 'gloss', ['#d8343f', '#3f7f6a'][j])
    n = 700; hairs(M, n, lambda k: (-1.1, -.2, .06), lambda k: (lambda d: (-1.16 + d[0] * .2, -.2 + d[1] * .2, .14 + d[2] * .2))((lambda v: v / np.linalg.norm(v))(M.rng.normal(size=3))), .006, '#ffffff', '#ffffff', 5, curl=.12)
    put(M, rbox(2.5, .95, .05, .025), 'fabric', '#dfe6e2', (0, -.03, -.03))


@am('棉花棒罐', 'tick', '撥弄棉花棒', pitch=1.8, el=24)
def _(M):
    L(M, [(0, 0), (.44, 0), (.48, .03), (.48, 1.0), (.45, 1.0), (.45, .06), (0, .05)], 'glass', '#eef8f6', 72); ms, ct = [], []
    for k in range(46):
        x, y, q = disc(k, 46, .4); tx, ty = x * 1.05 + M.rng.normal(0, .02), y * 1.05 + M.rng.normal(0, .02); a, b = np.array([x * .9, y * .9, .1]), np.array([tx, ty, 1.26 + M.rng.uniform(-.05, .05)]); ms.append(tube([a, b], .013, 7)); d = (b - a) / np.linalg.norm(b - a)
        for p, s in ((b, 1), (a, -1)): ct.append(tf(ball(1, .036, .036, .085, 12, 9), frame(d), p))
    put(M, cat(ms), 'plastic', '#f4e6d2'); put(M, cat(ct), 'felt', '#ffffff')


@am('絨球梵天', 'fluff', '輕轉絨球', 'brush', 1.4, el=8)
def _(M):
    c = np.array([0, 0, 1.5]); n = 2600; M.part(tf(ball(.18), None, c), 'felt', '#ffffff', 'body')
    hairs(M, n, lambda k: c, lambda k: c + (lambda v: v / np.linalg.norm(v))(M.rng.normal(size=3)) * M.rng.uniform(.42, .56), .0065, '#fff3ea', '#ffffff', 6, curl=.14)
    p = curve3([(0, 0, 1.3), (0, 0, .5), (0, 0, .0), (.03, 0, -.12), (.1, 0, -.17)], 8); put(M, tube(p, np.interp(np.linspace(0, 1, len(p)), [0, .3, .8, .95, 1], [.03, .036, .022, .036, .03]), 12), 'wood', wd('#e3bd80', '#c08f52', 2)); put(M, lathe([(.0, .95), (.045, .95), (.05, .98), (.045, 1.1), (0, 1.1)], 24), 'gloss', '#d8343f')
    put(M, lathe([(0, -.34), (.4, -.34), (.44, -.3), (.42, -.24), (.12, -.18), (.09, -.1), (.05, -.1), (.05, -.3), (0, -.3)], 56), 'ceramic', '#f3efe8')


@am('髮廊鑷子', 'metal', '開合鑷子', 'snip', 1.7, el=64, az=-14)
def _(M):
    for s in (-1, 1):
        o = [(-1.05, s * .015), (-.7, s * .12), (.1, s * .27), (.8, s * .2), (1.14, s * .1)]; c = curve3([(x, y, .05) for x, y in o], 10); w = np.interp(np.linspace(0, 1, len(c)), [0, .2, .6, .92, 1], [.07, .08, .07, .03, .014]); g = f'hinge{"A" if s < 0 else "B"}'
        G = np.stack([np.stack([c + np.array([0, dy, 0]) + np.array([0, 0, 1.]) * (w * dz)[:, None]], 0)[0] for dy, dz in ((-.026, -1), (.026, -1), (.026, 1), (-.026, 1))], 1); V, N, T3 = grid_mesh(G, False, True); V, N, _, T3 = flatten(V, None, T3); M.pivots[g] = dict(at=[-1.05, 0., .05], axis=[0., 0., 1.], ang=float(-s * .045)); M.part((V, N, T3), 'metal', '#e8d2a0' if s > 0 else '#efdcb0', g)
    put(M, rbox(2.7, 1.0, .06, .03), 'leather', '#59666a', (0, 0, -.07))


# ---- 27-42 敲擊與療癒樂器 ----------------------------------------------------
def mallet(M, a, b, r=.12, head='#c9a26e', mat='felt', grp='body'):
    a, b = np.array(a, float), np.array(b, float); put(M, tube([a, b], .028, 10), 'wood', wd('#d9b17c', '#b98a52'), grp=grp); put(M, tf(ball(1, r, r, r * 1.05, 24, 16), frame(b - a), b), mat, head, grp=grp)


@am('雕花木魚', 'wood', '輕敲木魚', pitch=.7, el=16, az=-24)
def _(M):
    f = X(U(E(.8, .72, .62, 0, 0, .62), k=.1), B(1.2, .9, .035, .03, .5, -.2, .5), S(.12, .0, -.7, .52), k=.03).dsp(lambda P: .02 * sstep(.5, .9, np.sin(ang(P) * 14 + P[:, 2] * 16)) * sstep(.75, .95, P[:, 2])); f = U(f, PATH(curve3([(-.6, 0, .8), (-.86, 0, 1.05), (-.6, 0, 1.32), (-.24, 0, 1.2)], 6), .12), k=.1)
    field(M, f.c(lambda P: mixc('#8f3a1c', '#c4622c', np.clip(.5 + .6 * noise(P * [1, 1, 3], 3), 0, 1))), 'lacquer', 108, 'body', True); mallet(M, (.5, -1.0, .08), (1.25, -.62, .14), .1, '#8f3a1c', 'lacquer'); field(M, FLATB(E(.86, .78, .2, 0, 0, .04)).c('#c9202c'), 'fabric', 70)


FLATB = lambda f, z=-.04: I(f, B(4, 4, 2, .02, 0, 0, 2 + z), .04)


@am('西藏頌缽', 'bowl', '敲缽、沿邊畫圈', 'bowl', .6, el=26, az=10)
def _(M):
    h = lambda V: mixc('#8a6526', '#e8bf6a', np.clip(.6 + .5 * noise(V, 5) - 1.1 * sstep(.4, .1, cells(V, 6, 3)[0]) * .3, 0, 1)); V, N, T3 = lathe([(0, .12), (.36, .13), (.66, .3), (.84, .62), (.88, .92), (.86, .95), (.82, .95), (.8, .9), (.76, .62), (.6, .36), (.34, .22), (0, .2)], 120, 6); d = .016 * (.5 - cells(V, 6, 3)[0]); V = V + N * d[:, None]; M.part((V.astype(np.float32), vnormals(V, T3), T3), 'gold', h, 'body')
    field(M, FLATB(E(.8, .8, .24, 0, 0, .06).dsp(lambda P: .03 * np.cos(ang(P) * 12))).c('#7a1f3a'), 'fabric', 84); mallet(M, (.35, -1.05, .1), (1.1, -.5, .16), .1, '#e9dcc4', 'leather'); M.meta['ring'] = 7


@am('玻璃風鈴', 'chime', '撥動風鈴', 'shake', 1.3, el=6)
def _(M):
    L(M, [(.06, 1.92), (.3, 1.86), (.52, 1.6), (.56, 1.28), (.5, 1.1), (.48, 1.1), (.53, 1.28), (.49, 1.58), (.28, 1.82), (.06, 1.88)], 'glass', vz('#8fd0ff', '#ffffff', 1.1, 1.7), 88, 4); V = []
    for a in np.arange(5) * TAU / 5:
        V.append(tf(cat([tf(ball(1, .05, .05, .012, 10, 6), None, (.055 * math.cos(b), .055 * math.sin(b), 0)) for b in np.arange(5) * TAU / 5]), frame((math.cos(a), math.sin(a), .1)), (.555 * math.cos(a), .555 * math.sin(a), 1.38)))
    put(M, cat(V), 'gloss', '#ff7f9f'); put(M, tube([(0, 0, 2.2), (0, 0, .62)], .008, 6), 'fabric', '#d8343f'); put(M, tube([(.05 * math.cos(a), 0, 2.24 + .05 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .01, 6, True), 'fabric', '#d8343f'); put(M, tube([(0, 0, 1.36), (0, 0, 1.02)], .035, 12), 'glass', '#ffffff')
    put(M, rbox(.36, .012, .72, .005, 1), 'paper', lambda V: mixc('#fffaf0', '#a8d8f0', sstep(.5, .1, V[:, 2] + .06 * np.sin(V[:, 0] * 16))), (0, 0, .28), rotm(0, 0, 24))


@am('彩虹鐵琴', 'xylo', '一條一條敲', 'press', 1., el=40, az=-14)
def _(M):
    cs = ['#e8505b', '#f58f3c', '#f7cf4a', '#8fcf5a', '#3fb8a0', '#4a9fe0', '#6a6fd8', '#b06ad0']
    for s in (-1, 1): put(M, tf(rbox(2.0, .1, .16, .04), None), 'wood', wd(), (0, s * .36, 0), rotm(0, 0, -s * 8))
    for k in (-1, 1): put(M, rbox(.1, .9 if k < 0 else .52, .14, .04), 'wood', wd('#c99a63', '#9c6a3a', 1), (k * .95, 0, -.01))
    for i, c in enumerate(cs):
        w = 1.18 - i * .075; x = -.79 + i * .226; g = btn(M, i, rbox(.19, w, .055, .022, 4), 'metal', c, (x, 0, .13), travel=.025); put(M, cat([lathe([(0, .02), (.03, .018), (.035, 0), (0, 0)], 16)]), 'metal', '#f3f3f3', (x, w * .4, .157), grp=g); put(M, cat([lathe([(0, .02), (.03, .018), (.035, 0), (0, 0)], 16)]), 'metal', '#f3f3f3', (x, -w * .4, .157), grp=g)
    mallet(M, (.3, -1.0, .02), (-.5, -.86, .02), .075, '#e8505b', 'rubber'); M.meta['scale'] = [0, 2, 4, 5, 7, 9, 11, 12]


@am('卡林巴拇指琴', 'kalimba', '撥動琴鍵', 'press', 1., el=52)
def _(M):
    f = X(U(B(.72, .86, .16, .14), E(.7, .5, .15, 0, -.5, 0), k=.1), CY(.24, .3, .02, 0, -.32, .3).c('#1d120c'), k=.02); field(M, f.c(wd('#c98a4a', '#8f5a28', 1)), 'lacquer', 104)
    for k, y in enumerate((.42, .24)): put(M, tube([(-.6, y, .2), (.6, y, .2)], .022 + .01 * k, 10), 'metal', '#dfe3e7')
    put(M, rbox(1.24, .07, .09, .03), 'wood', wd('#7a4a24', '#5a3416'), (0, .33, .17)); n = 17; od = sorted(range(n), key=lambda i: abs(i - 8) + (.1 if i > 8 else 0))
    for i in range(n):
        x = -.56 + i * .07; ln = .92 - .04 * abs(i - 8); y1 = .56; c = curve3([(0, 0, 0), (0, -ln * .5, .02), (0, -ln * .85, .05), (0, -ln, .03)], 5); G = np.stack([c + np.array([dx, 0, dz]) for dx, dz in ((-.026, -.006), (.026, -.006), (.026, .006), (-.026, .006))], 1); V, N, T3 = grid_mesh(G, False, True); V, N, _, T3 = flatten(V, None, T3); btn(M, i, (V, N, T3), 'metal', '#e9edf1' if i % 3 else '#f1cf8a', (x, y1, .23), travel=.03)
    M.meta['scale'] = [int([0, 2, 4, 7, 9][abs(i - 8) * 2 % 5 if i <= 8 else (abs(i - 8) * 2 - 1) % 5] + 12 * ((abs(i - 8) * 2 - (i > 8)) // 5)) for i in range(n)]


@am('仙人掌雨聲筒', 'rain', '傾斜聽雨', 'shake', 1., el=20, az=0)
def _(M):
    V, N, T3 = lathe([(0, -1.1), (.2, -1.1), (.22, -1.07), (.21, -.6), (.22, 0), (.2, .6), (.215, 1.07), (.2, 1.1), (0, 1.1)], 56, 5); put(M, (V, N, T3), 'wood', wd('#c08a4e', '#8a5a2c', 2), (0, 0, .3), rotm(0, 72, 0))
    ms = [];  k = lathe([(0, .012), (.012, .01), (.014, 0), (0, 0)], 8)
    for i in range(150):
        z = -1.0 + i * 2.0 / 150; a = i * .55; p = np.array([.215 * math.cos(a), .215 * math.sin(a), z]); ms.append(tf(k, frame((math.cos(a), math.sin(a), 0)), p))
    put(M, cat(ms), 'wood', '#5a3416', (0, 0, .3), rotm(0, 72, 0)); put(M, cat([tube([(.222 * math.cos(a), .222 * math.sin(a), z) for a in np.linspace(0, TAU, 40, endpoint=False)], .018, 8, True) for z in (-.96, -.9, -.84, .84, .9, .96)]), 'fabric', lambda V: mixc('#d8543f', '#e8c04a', .5 + .5 * np.sin(V[:, 2] * 120)), (0, 0, .3), rotm(0, 72, 0))


@am('原木沙鈴', 'shaker', '搖一搖', 'shake', 1.2, el=14, az=0)
def _(M):
    for s, c in ((-1, ('#ff9f6b', '#fff0dc')), (1, ('#7fc8b8', '#f2fbf6'))):
        R = rotm(0, s * 24, 0); at = (s * .42, 0, .1); put(M, lathe([(0, 0), (.06, 0), (.075, .04), (.055, .4), (.07, .82), (0, .84)], 40, 4), 'wood', wd('#dcb27a', '#b98a52', 2), at, R); put(M, ball(1, .3, .3, .38, 44, 30), 'lacquer', (lambda V, c=c, at=at, R=R: mixc(c[0], c[1], sstep(.02, .0, np.abs(((V - np.array(at)) @ R)[:, 2] - 1.16) - .09))), tuple(np.array(at) + R @ np.array([0, 0, 1.14])), R)


@am('西班牙響板', 'wood', '開合響板', 'snip', 1.5, el=26, az=18)
def _(M):
    o = spline2([(0, .62), (.5, .5), (.68, 0), (.44, -.52), (0, -.68), (-.44, -.52), (-.68, 0), (-.5, .5)], 6)
    for g, s in (('hingeA', -1), ('hingeB', 1)):
        f = X(I(EX(o, .2, .14).rot(-90, 0, 0), B(2, 2, 1, .01, 0, 0, s * 1.0), .03), E(.42, .42, .1), *[CY(.045, 1, .01, x, .52, 0) for x in (-.16, .16)], k=.03).rot(s * 9, 0, 0).at(0, 0, .22 + s * .03); M.pivots[g] = dict(at=[0., .55, .22], axis=[1., 0., 0.], ang=float(s * -.15)); field(M, f.c(wd('#5a2c1a', '#331710', 1)), 'lacquer', 84, g)
    put(M, tube(curve3([(-.16, .52, .5), (-.1, .7, .56), (.1, .72, .5), (.16, .52, .5), (.3, .9, .3), (.6, 1.0, .1)], 8), .028, 10), 'fabric', '#d8343f')


@am('三角鐵', 'triangle', '輕敲', pitch=1., el=8, az=-10)
def _(M):
    p = [(-.16, .0, .1), (-.66, 0, .1), (-.76, 0, .14), (-.78, 0, .22), (-.72, 0, .32), (-.08, 0, 1.4), (0, 0, 1.47), (.08, 0, 1.4), (.72, 0, .32), (.78, 0, .22), (.76, 0, .14), (.66, 0, .1), (-.02, 0, .1)]; put(M, tube(curve3(p, 5), .05, 16), 'metal', '#e3e7eb'); put(M, tube([(.02 * math.cos(a), .06 * math.sin(a), 1.52 + .1 * math.cos(a)) for a in np.linspace(0, TAU, 24, endpoint=False)], .012, 8, True), 'fabric', '#d8343f'); put(M, tube([(.3, -.3, .5), (1.0, -.4, .95)], .026, 10), 'metal', '#cfd4d9'); put(M, tube([(.82, -.375, .834), (1.02, -.403, .963)], .05, 14), 'rubber', '#2a2b30')
    put(M, tube([(0, 0, 1.64), (0, 0, 1.8)], .012, 8), 'fabric', '#d8343f'); put(M, tube([(-.3, 0, 1.82), (.3, 0, 1.82)], .04, 12), 'wood', wd())


@am('鋼舌空靈鼓', 'tongue', '拍拍舌片', 'press', .8, el=46)
def _(M):
    c = '#2f7f86'; L(M, [(0, -.12), (.6, -.1), (.92, .06), (1.0, .2), (1.0, .26), (.94, .36), (.9, .38)], 'metal', c, 110, 4); a0 = np.arange(8) * TAU / 8
    top = lambda r: .56 - .2 * r ** 2 - .02
    r = np.linspace(0, .97, 30); L(M, [(q, top(q) - .035) for q in r[::-1]][::-1], 'matte', '#0e1719', 110)
    def patch(f, n=26, m=18):  # raised shell patch
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); x, y = f(u, v); z = top(np.hypot(x, y)); T_ = np.stack([x, y, z], -1); Bt = T_ - np.array([0, 0, .03]); return T_, Bt
    def slab(f, n=26, m=18):
        T_, Bt = patch(f, n, m); a = grid_mesh(T_); a = a if a[1][len(a[1]) // 2][2] > 0 else (a[0], -a[1], a[2][:, ::-1]); ring = lambda G: np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:], G[0, ::-1][1:-1]]); s = grid_mesh(np.stack([ring(T_), ring(Bt)], 0), False, True); return cat([a, s])
    def tongue(a):
        def f(u, v):
            w = .2 * (1 - .0 * u) * np.sqrt(np.clip(1 - np.clip((.30 - u) / .30, 0, 1) ** 2, .0, 1)); q = .36 + .5 * u; s = (v * 2 - 1) * (w + .004); return q * math.cos(a) - s * math.sin(a), q * math.sin(a) + s * math.cos(a)
        return f
    for i, a in enumerate(a0): btn(M, i, tf(slab(tongue(a)), None, (0, 0, .0)), 'metal', '#3f98a0', (0, 0, 0), travel=.02); put(M, text_mesh('12345678'[i], .1, .002), 'gold', '#f1cf8a', (math.cos(a) * .7, math.sin(a) * .7, top(.7) + .004), rotm(0, 14, 0) if 0 else None, grp=f'btn{i:02d}')
    def gap(i):
        a = a0[i] + TAU / 16; return lambda u, v: ((lambda q, h: (q * np.cos(a + h), q * np.sin(a + h)))(.52 + .46 * u, (v * 2 - 1) * np.clip((TAU / 16) - .235 / (.52 + .46 * u), .004, 1)))
    for i in range(8): put(M, slab(gap(i), 20, 8), 'metal', c)
    put(M, slab(lambda u, v: ((.905 + .07 * u) * np.cos(v * TAU), (.905 + .07 * u) * np.sin(v * TAU)), 5, 120), 'metal', c); put(M, slab(lambda u, v: (.27 * u * np.cos(v * TAU), .27 * u * np.sin(v * TAU)), 12, 60), 'metal', c); btn(M, 8, cat([tube([(.2 * math.cos(a), .2 * math.sin(a), top(.2) + .003) for a in np.linspace(0, TAU, 50, endpoint=False)], .008, 6, True)]), 'gold', '#f1cf8a', (0, 0, 0), travel=.01)
    M.meta['scale'] = [0, 2, 4, 7, 9, 12, 14, 16, -5]


@am('手敲銅鑼', 'gong', '輕敲中心', pitch=.5, el=8, az=10)
def _(M):
    V, N, T3 = lathe([(0, .1), (.16, .09), (.2, .03), (.62, .0), (.74, -.05), (.76, -.16), (.72, -.16), (.7, -.06), (.6, -.03), (0, .06)], 110, 4); V = V + N * (.012 * (.5 - cells(V, 7, 2)[0]))[:, None]; put(M, (V, vnormals(V, T3), T3), 'gold', lambda V: mixc('#8a5a20', '#e8b85a', np.clip(.6 + .4 * np.sin(np.hypot(V[:, 0], V[:, 2] - 1.0) * 50) * .5 + .3 * noise(V, 6), 0, 1)), (0, 0, 1.0), rotm(90, 0, 0))
    for s in (-1, 1): put(M, tube([(s * 1.0, 0, 0), (s * 1.0, 0, 2.0)], .05, 14), 'lacquer', '#7a1f1c'); put(M, rbox(.12, .8, .1, .04), 'lacquer', '#7a1f1c', (s * 1.0, 0, 0)); put(M, ball(.075), 'gold', '#e8b85a', (s * 1.0, 0, 2.03))
    put(M, tube([(-1.12, 0, 1.9), (1.12, 0, 1.9)], .045, 14), 'lacquer', '#7a1f1c'); put(M, cat([tube([(s * .4, .06, 1.66), (s * .42, 0, 1.9)], .012, 6) for s in (-1, 1)]), 'fabric', '#d9343f'); mallet(M, (.9, -.5, .06), (.1, -.66, .12), .12, '#f3ead8', 'felt')


@am('醫用音叉', 'fork', '敲響音叉', pitch=1., el=10, az=22)
def _(M):
    u = [(-.2, 0, 2.0), (-.2, 0, 1.1), (-.19, 0, .92), (-.12, 0, .8), (0, 0, .76), (.12, 0, .8), (.19, 0, .92), (.2, 0, 1.1), (.2, 0, 2.0)]; put(M, tube(curve3(u, 8), .062, 4 * 5, prof=lambda a: 1 / max(abs(math.cos(a)), abs(math.sin(a))) * .86), 'brushed', '#d5dade'); put(M, tube([(0, 0, .78), (0, 0, .12)], .05, 14), 'brushed', '#d5dade'); put(M, ball(.085), 'metal', '#e3e7eb', (0, 0, .1))
    for s in (-1, 1): put(M, tf(cyl(.13, .12, .02, 40), rotm(0, 90, 0), (0, 0, 0)), 'matte', '#2c2d31', (s * .2 - .06, 0, 1.82))
    put(M, text_mesh('432', .07, .002), 'matte', '#5a5f66', (0, -.05, .5), rotm(90, 90, 0)); put(M, rbox(.8, .6, .14, .05), 'wood', wd(), (0, 0, -.04)); M.meta['ring'] = 6


@am('木框鈴鼓', 'tamb', '拍打搖晃', 'shake', 1.2, el=34, az=16)
def _(M):
    f = X(CY(.92, .16, .03), CY(.86, .3, .02), *[B(.17, .2, .07, .03, 0, -.9, 0).rot(0, 0, a) for a in np.arange(8) * 45 + 22], k=.01); field(M, f.c(wd('#d9a866', '#b07f42', 2)), 'wood', 130); put(M, lathe([(0, .165), (.88, .165), (.935, .15), (.94, .08), (.93, .08), (.9, .14), (0, .15)], 100), 'paper', lambda V: mixc('#fff6e4', '#e8d3ae', np.clip(.4 + .5 * noise(V, 2), 0, 1))); ms = []
    for a in np.arange(8) * 45 + 22:
        for z in (-.03, .03): ms.append(tf(lathe([(0, .02), (.04, .02), (.06, .004), (.12, 0), (.12, -.006), (.05, 0), (0, .012)], 28), rotm(0, 0, a), (math.sin(math.radians(a)) * .89, -math.cos(math.radians(a)) * .89, z)))
    put(M, cat(ms), 'gold', '#e8c060'); put(M, cat([tube([(math.cos(a) * .94, math.sin(a) * .94, .1), (math.cos(a) * .955, math.sin(a) * .955, .1)], .016, 8) for a in np.linspace(0, TAU, 32, endpoint=False)]), 'gold', '#d9b56a')


@am('手搖木質音樂盒', 'musicbox', '轉動把手', 'spin', 1., el=28, az=-24)
def _(M):
    put(M, rbox(1.5, 1.1, .62, .07, 5), 'wood', wd('#d9a866', '#b07f42'), (0, 0, .31)); put(M, rbox(1.34, .94, .02, .01), 'wood', wd('#8a5a2c', '#6a401c'), (0, 0, .62)); put(M, tf(cyl(.17, .86, .02, 60), rotm(0, 90, 0)), 'gold', '#e8c060', (-.43, .1, .74)); ms = []; b = ball(.012, nu=6, nv=5)
    for i in range(230): a, x = M.rng.uniform(0, TAU), -.38 + .044 * M.rng.integers(0, 18); ms.append(tf(b, None, (x, .1 + .172 * math.cos(a), .74 + .172 * math.sin(a))))
    put(M, cat(ms), 'metal', '#fff4d0'); put(M, cat([tf(rbox(.034, .34 - i * .006, .014, .003, 1), rotm(9, 0, 0), (-.38 + i * .044, -.2, .72)) for i in range(18)]), 'metal', '#dfe3e7'); put(M, rbox(.86, .12, .09, .02), 'metal', '#c3c8cd', (0, -.36, .68))
    M.pivots['spin'] = dict(at=[.78, .1, .4], axis=[1., 0., 0.]); put(M, cat([tube([(.7, .1, .4), (.92, .1, .4)], .03, 12), tube([(.92, .1, .4), (.92, -.22, .4)], .028, 12), tube([(.92, -.22, .4), (1.04, -.22, .4)], .022, 12)]), 'metal', '#dfe3e7', grp='spin'); put(M, tf(ball(1, .1, .06, .06, 20, 14), None), 'lacquer', '#c9202c', (1.1, -.22, .4), grp='spin'); M.meta['tune'] = 1


@am('櫃檯叫人鈴', 'bell', '按一下', 'press', 1., el=18)
def _(M):
    L(M, [(0, 0), (.78, 0), (.84, .03), (.84, .1), (.78, .14), (0, .14)], 'lacquer', '#2a2024', 90); L(M, [(.76, .2), (.78, .22), (.72, .46), (.5, .72), (.2, .84), (.07, .86), (.07, .83), (.2, .8), (.48, .68), (.7, .44)], 'gold', '#f0c868', 110, 3); g = btn(M, 0, lathe([(0, 0), (.05, 0), (.05, .14), (.13, .17), (.14, .22), (.1, .26), (0, .27)], 40, 3), 'metal', '#eef1f4', (0, 0, .86), travel=.09); M.meta['ring'] = 3


# ---- 43-58 按鍵與減壓 --------------------------------------------------------
def keycap(w=.17, d=.17, h=.105, col=None):
    t = .74; a = np.array([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]); bm = bmesh.new(); b = [bm.verts.new((*p, 0)) for p in a]; k = [bm.verts.new((p[0] - np.sign(p[0]) * .022, p[1] - np.sign(p[1]) * .022 + .006, h)) for p in a]; bm.faces.new(b[::-1]); bm.faces.new(k)
    for i in range(4): bm.faces.new([b[i], b[(i + 1) % 4], k[(i + 1) % 4], k[i]])
    return bevelled(bm, .02, 4)


@am('奶油六十鍵鍵盤', 'thock', '打字', 'press', .85, el=42, az=-12)
def _(M):
    rows = [([1] * 13 + [2], '`1234567890-=⌫'), ([1.5] + [1] * 12 + [1.5], '⇥QWERTYUIOP[]\\'), ([1.75] + [1] * 11 + [2.25], "⇪ASDFGHJKL;'⏎"), ([2.25] + [1] * 10 + [2.75], '⇧ZXCVBNM,./⇧'), ([1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25], ' ' * 8)]; u = .188; k = 0; W = 15 * u
    put(M, rbox(W + .16, 5 * u + .16, .2, .07, 6), 'matte', '#efe6d8', (0, 0, -.04)); put(M, rbox(W + .02, 5 * u + .02, .02, .008), 'matte', '#cfc2ae', (0, 0, .062))
    for r, (ws, ch) in enumerate(rows):
        x = -W / 2; y = 2 * u - r * u
        for i, w in enumerate(ws):
            acc = (r, i) in ((0, 0), (2, len(ws) - 1)); c = '#ff9f7a' if acc else ('#d9c9b2' if w != 1 and w < 6 else '#fffaf0'); g = btn(M, k, keycap(w * u - .016, u - .016), 'plastic', c, (x + w * u / 2, y, .1), travel=.045); q = ch[i]
            if q.isascii() and q != ' ': M.part(tf(text_mesh(q, .07, .001), None, (x + w * u / 2, y + .008, .2065)), 'matte', '#7a6a58', g)
            x += w * u; k += 1


@am('三軸試軸座', 'click', '比較三種軸', 'press', 1.2, el=26, az=-20)
def _(M):
    put(M, rbox(1.9, .8, .16, .06), 'jelly', '#dfe9ef', (0, 0, -.02))
    for i, c in enumerate(('#e0524a', '#4a8fe0', '#a8744a')):
        x = -.6 + i * .6; put(M, rbox(.42, .42, .2, .03), 'matte', '#25262a', (x, 0, .16)); put(M, rbox(.36, .36, .12, .03), 'glass', '#eef4f8', (x, 0, .3)); put(M, cat([tube([(x + .06 * math.cos(t * 30), .06 * math.sin(t * 30), .2 + .16 * t) for t in np.linspace(0, 1, 60)], .008, 5)]), 'metal', '#f1cf8a'); g = btn(M, i, cat([tf(rbox(.12, .036, .16, .008, 2), None), tf(rbox(.036, .12, .16, .008, 2), None)]), 'plastic', c, (x, 0, .42), travel=.08)
        put(M, keycap(.44, .44, .2), 'jelly', c, (x, 0, .5), grp=g)


@am('復古計算機', 'click', '按數字', 'press', 1.4, el=44, az=14)
def _(M):
    put(M, rbox(1.2, 1.86, .2, .1, 6), 'plastic', '#f0e6d2'); put(M, rbox(1.0, .36, .04, .02), 'gloss', '#26302a', (0, .66, .1)); put(M, rbox(.92, .28, .02, .01), 'matte', '#a9bf9a', (0, .66, .118)); put(M, text_mesh('500', .22, .002), 'matte', '#28322a', (.24, .65, .13)); lab = 'C÷×-789+456=1230.%'; k = 0
    for r in range(5):
        for c in range(4):
            i = r * 4 + c; ch = ['C', '<', '%', '/', '7', '8', '9', 'x', '4', '5', '6', '-', '1', '2', '3', '+', '0', '.', '+-', '='][i]; col = '#ff8a5a' if ch == '=' else ('#8f8676' if c == 3 or r == 0 else '#fffaf0'); g = btn(M, k, rbox(.21, .19, .09, .035, 5), 'rubber', col, (-.36 + c * .24, .3 - r * .245, .13), travel=.045); M.part(tf(text_mesh(ch, .1, .001), None, (-.36 + c * .24, .3 - r * .245, .1765)), 'matte', '#4a4238' if col == '#fffaf0' else '#ffffff', g); k += 1


@am('轉盤電話', 'dial', '轉動撥盤', 'spin', .8, el=30, az=0)
def _(M):
    f = U(B(.86, .6, .1, .09, 0, 0, .1), B(.6, .42, .34, .2, 0, .06, .3), k=.24); field(M, f.c('#c8323a'), 'gloss', 96); hs = U(CAP((-.55, 0, 0), (.55, 0, 0), .09), *[E(.2, .19, .15, s * .72, 0, -.1) for s in (-1, 1)], k=.12).at(0, .22, .86); field(M, hs.c('#a8242c'), 'gloss', 84); put(M, cat([tf(rbox(.1, .16, .16, .03), None, (s * .42, .2, .72)) for s in (-1, 1)]), 'metal', '#dfe3e7')
    R = rotm(38, 0, 0); at = np.array([0, -.4, .4]); put(M, cyl(.42, .05, .015, 80), 'ceramic', '#fff6e6', at, R); M.pivots['spin'] = dict(at=[float(x) for x in at], axis=[float(x) for x in R @ np.array([0, 0, 1.])]); hs2 = [CY(.062, .2, .01, .28 * math.cos(a), .28 * math.sin(a), 0) for a in np.linspace(-.5, 4.9, 10)]
    V, N, C, T3 = mesh_field(X(CY(.38, .025, .015), *hs2, CY(.12, .2, .01), k=.012).c('#e9edf1'), 96, 1.0); put(M, (V, N, T3), 'metal', '#e9edf1', at + R @ np.array([0, 0, .08]), R, grp='spin'); put(M, cyl(.115, .04, .01, 40), 'ceramic', '#ffffff', at + R @ np.array([0, 0, .06]), R)
    for i, a in enumerate(np.linspace(-.5, 4.9, 10)): put(M, text_mesh(str((i + 1) % 10), .07, .001), 'matte', '#3a2a28', at + R @ np.array([.28 * math.cos(a), .28 * math.sin(a), .053]), R)


@am('半透明遊戲手把', 'click', '按鍵與搖桿', 'press', 1.1, el=44)
def _(M):
    f = U(B(.7, .38, .15, .13, 0, .1, 0), *[E(.34, .46, .18).rot(0, 0, s * 20).at(s * .66, -.16, 0) for s in (-1, 1)], k=.14); field(M, f.c('#a98ae0'), 'gel', 104); k = 0
    for (x, y), c in zip(((.56, .34), (.7, .2), (.56, .06), (.42, .2)), ('#7fd0a0', '#ff7a7a', '#7ab0ff', '#ffd06a')): btn(M, k, lathe([(0, .09), (.045, .085), (.06, .06), (.06, 0), (0, 0)], 32, 0), 'gloss', c, (x, y, .15), travel=.035); k += 1
    btn(M, k, cat([rbox(.3, .1, .07, .025), rbox(.1, .3, .07, .025)]), 'matte', '#2a2a30', (-.56, .2, .17), travel=.03); k += 1
    for x in (-.26, .26): put(M, lathe([(.15, .12), (.17, .15), (.15, .17), (.13, .15)], 40), 'matte', '#3a3444', (x, -.12, 0)); btn(M, k, lathe([(0, .16), (.09, .16), (.13, .185), (.14, .165), (.12, .13), (.05, .1), (.05, 0), (0, 0)], 40, 0), 'rubber', '#2a2a30', (x, -.12, .12), travel=.03); k += 1
    for x in (-.1, .1): btn(M, k, rbox(.1, .05, .04, .02), 'rubber', '#3a3a42', (x, .24, .155), travel=.02); k += 1
    for s in (-1, 1): btn(M, k, rbox(.36, .1, .12, .04), 'matte', '#2a2a30', (s * .58, .5, .02), (0, -1, 0), .03, rotm(0, 0, -s * 10)); k += 1


@am('靜音滑鼠', 'click', '點擊與滾輪', 'press', 1.5, el=34, az=24)
def _(M):
    base = FLATB(E(.5, .8, .42, 0, 0, .0), -.02); cut = B(.012, .5, .5, .005, 0, -.5, .3); y0 = -.12
    sh = X(base.c('#f3f2ee'), B(1, .012, 1, .005, 0, y0, .4), k=.01); body = I(sh, F(lambda P, w: (-(P[:, 1] - y0), None)), .01); field(M, body.c('#f3f2ee'), 'matte', 84)
    for i, s in enumerate((-1, 1)):
        h = I(I(base, F(lambda P, w: (P[:, 1] - y0 + .02, None)), .012), F(lambda P, w, s=s: (.05 - s * P[:, 0], None)), .012); V, N, C, T3 = mesh_field(h, 60); g = f'btn{i:02d}'; M.pivots[g] = dict(at=[s * .25, -.12, .3], axis=[0., 0., -1.], travel=.03); M.part((V, N, T3), 'matte', '#ffffff', g)
    btn(M, 2, tf(lathe([(0, -.03), (.13, -.03), (.15, 0), (.13, .03), (0, .03)], 40), rotm(0, 90, 0)), 'rubber', '#3a3b40', (0, -.42, .28), travel=.03); put(M, tube(curve3([(0, -.8, .06), (0, -1.0, .05), (.2, -1.2, .03), (.6, -1.25, .03)], 8), .025, 8), 'fabric', '#d9d6ce')


@am('舊電視遙控器', 'click', '按到底', 'press', 1., el=48, az=-22)
def _(M):
    put(M, rbox(.62, 1.96, .16, .07, 6), 'matte', '#2a2b2f'); k = 0; btn(M, k, lathe([(0, .05), (.05, .045), (.06, 0), (0, 0)], 28), 'rubber', '#e0453f', (-.18, .82, .08), travel=.03); k += 1
    for r in range(4):
        for c in range(3): ch = '123456789 0 '[r * 3 + c]; g = btn(M, k, rbox(.13, .1, .06, .03, 4), 'rubber', '#8a8d94', (-.18 + c * .18, .56 - r * .16, .09), travel=.03); (M.part(tf(text_mesh(ch, .06, .001), None, (-.18 + c * .18, .56 - r * .16, .1212)), 'matte', '#ffffff', g) if ch != ' ' else None); k += 1
    put(M, lathe([(.12, .08), (.13, .095), (.2, .095), (.21, .08)], 50), 'gloss', '#4a4c53', (0, -.3, 0)); btn(M, k, lathe([(0, .05), (.07, .045), (.085, 0), (0, 0)], 32), 'rubber', '#d5d7db', (0, -.3, .075), travel=.03); k += 1
    for i, c in enumerate(('#e0453f', '#4fae5a', '#f0c040', '#4a86e0')): btn(M, k, rbox(.1, .06, .05, .02), 'rubber', c, (-.195 + i * .13, -.62, .09), travel=.025); k += 1


@am('大顆氣泡紙', 'bubble', '啵啵啵', 'pop', 1., el=46, az=-10)
def _(M):
    put(M, rbox(2.0, 1.5, .03, .012), 'jelly', '#dff1fa'); k = 0; d = lathe([(0, .15), (.05, .146), (.09, .125), (.11, .08), (.115, 0), (.1, 0)], 26, 2)
    for r in range(6):
        for c in range(8 if r % 2 == 0 else 7): x = -.84 + c * .24 + (.12 if r % 2 else 0); y = -.58 + r * .232; btn(M, k, d, 'glass', '#e6f5fc', (x, y, .012), travel=.1); k += 1


@am('彩虹按壓板', 'pop', '一顆一顆按', 'pop', .8, el=50, az=0)
def _(M):
    cs = ['#ff7f8a', '#ffb067', '#ffe27a', '#8fdc9a', '#7fc4f5', '#b79af0']; put(M, rbox(1.92, 1.92, .1, .05, 5), 'silicone', lambda V: np.array([lin(c) for c in cs])[np.clip(((.96 - V[:, 1]) / .32).astype(int), 0, 5)]); k = 0; d = lathe([(0, .12), (.06, .113), (.1, .085), (.118, .04), (.12, 0), (0, 0)], 30, 2)
    for r in range(6):
        for c in range(6): btn(M, k, d, 'silicone', mixc(cs[r], '#ffffff', .12), (-.8 + c * .32, .8 - r * .32, .048), travel=.13); put(M, tube([(-.8 + c * .32 + .126 * math.cos(a), .8 - r * .32 + .126 * math.sin(a), .05) for a in np.linspace(0, TAU, 26, endpoint=False)], .007, 5, True), 'silicone', mixc(cs[r], '#000000', .12)); k += 1


@am('三葉指尖陀螺', 'spinner', '用力一撥', 'spin', 1., el=46)
def _(M):
    M.pivots['spin'] = dict(at=[0., 0., .1], axis=[0., 0., 1.]); f = X(U(CY(.34, .09, .05), *[CY(.36, .09, .05, .68 * math.cos(a), .68 * math.sin(a), 0) for a in np.arange(3) * TAU / 3 + HPI], k=.2), CY(.2, 1, .01), *[CY(.21, 1, .01, .68 * math.cos(a), .68 * math.sin(a), 0) for a in np.arange(3) * TAU / 3 + HPI], k=.015).at(0, 0, .1); field(M, f.c(lambda P: mixc('#5a7fe0', '#a06ae0', .5 + .5 * np.sin(ang(P)))), 'metal', 110, 'spin')
    br = cat([lathe([(.13, -.07), (.2, -.07), (.2, .07), (.13, .07), (.13, .055), (.18, .05), (.18, -.05), (.13, -.055)], 44)] + [tf(ball(.03, nu=10, nv=8), None, (.158 * math.cos(a), .158 * math.sin(a), 0)) for a in np.arange(12) * TAU / 12])
    for a in np.arange(3) * TAU / 3 + HPI: put(M, br, 'metal', '#e9edf1', (.68 * math.cos(a), .68 * math.sin(a), .1), grp='spin')
    put(M, lathe([(0, .0), (.18, .0), (.2, .02), (.2, .06), (.17, .09), (0, .07)], 48), 'metal', '#f1cf8a', (0, 0, .2)); put(M, cyl(.17, .1, .02), 'metal', '#c3c8cd', (0, 0, -.06))


@am('六面減壓骰子', 'click', '按、撥、轉', 'press', 1.3, el=28, az=-30)
def _(M):
    put(M, rbox(1.4, 1.4, 1.4, .22, 8), 'matte', '#8fc7b8', (0, 0, .7)); k = 0
    for i, (x, y) in enumerate(((0, 0), (-.34, .34), (.34, .34), (-.34, -.34), (.34, -.34))): btn(M, k, lathe([(0, .1), (.1, .095), (.13, .07), (.135, 0), (0, 0)], 36, 0), 'rubber', '#3a4a4a' if i else '#ff8a5a', (x, y, 1.39), travel=.07); k += 1
    btn(M, k, tf(lathe([(0, .16), (.1, .16), (.16, .19), (.17, .16), (.14, .1), (.06, .06), (.06, 0), (0, 0)], 44), rotm(90, 0, 0)), 'rubber', '#3a4a4a', (0, -.69, .7), (0, 1, 0), .05); k += 1; put(M, tf(lathe([(.24, 0), (.27, .02), (.24, .04), (.21, .02)], 48), rotm(90, 0, 0)), 'metal', '#dfe3e7', (0, -.7, .7))
    for j in range(3): btn(M, k, tf(lathe([(0, -.07), (.15, -.07), (.17, -.04), (.17, .04), (.15, .07), (0, .07)], 40, 0), rotm(0, 0, 0)), 'metal', '#f1cf8a', (.68, 0 - .0, .36 + j * .34), (-1, 0, 0), .04); k += 1


@am('底片相機快門', 'shutter', '按快門', 'press', 1., el=18, az=-22)
def _(M):
    put(M, rbox(1.7, .52, .9, .1, 6), 'metal', '#cfd4d9', (0, 0, .5)); put(M, rbox(1.72, .54, .5, .06, 4), 'leather', '#2c2523', (0, 0, .46)); L(M, [(0, 0), (.4, 0), (.42, .03), (.42, .16), (.38, .18), (.38, .34), (.34, .38), (.3, .38), (.26, .3), (0, .28)], 'matte', '#1d1e21', 80, at=(0, -.25, .48), R=rotm(90, 0, 0)); put(M, tf(ball(1, .26, .26, .08, 40, 20), rotm(90, 0, 0)), 'glass', '#b8c8f0', (0, -.53, .48)); L(M, [(.385, .2), (.4, .21), (.4, .3), (.385, .31)], 'metal', '#dfe3e7', 80, at=(0, -.25, .48), R=rotm(90, 0, 0))
    put(M, rbox(.5, .4, .22, .05), 'metal', '#cfd4d9', (0, 0, 1.02)); put(M, rbox(.2, .02, .1, .01), 'glass', '#8fa8c8', (0, -.205, 1.03)); btn(M, 0, lathe([(0, .1), (.06, .095), (.08, .07), (.08, 0), (0, 0)], 32), 'metal', '#eef1f4', (.52, 0, .95), travel=.05); btn(M, 1, cat([lathe([(0, .12), (.15, .12), (.16, .1), (.16, 0), (0, 0)], 14)]), 'metal', '#b9bec4', (-.56, 0, .95), travel=.03); btn(M, 2, cat([lathe([(0, .08), (.11, .08), (.12, .06), (.12, 0), (0, 0)], 20), tf(rbox(.24, .06, .04, .015), None, (.13, 0, .07))]), 'metal', '#dfe3e7', (.76, .06, .95), travel=.02)


@am('自動原子筆', 'click', '喀喀喀', 'press', 1.7, el=26, az=30)
def _(M):
    R = rotm(0, 78, 0); at = np.array([-.95, 0, .16]); L(M, [(0, -.12), (.018, -.12), (.022, -.04), (.05, 0), (.1, .22), (.12, .3), (.12, .9), (0, .9)], 'metal', '#cfd4d9', 56, at=at, R=R); L(M, [(.12, .3), (.13, .32), (.13, .82), (.12, .84)] , 'rubber', '#e98a6a', 56, at=at, R=R); L(M, [(0, .9), (.125, .9), (.125, 1.72), (.1, 1.78), (0, 1.78)], 'lacquer', '#2f4a6a', 56, at=at, R=R); put(M, rbox(.05, .03, .62, .012), 'gold', '#e8c87a', at + R @ np.array([-.15, 0, 1.42]), R); ax = R @ np.array([0, 0, -1.])
    btn(M, 0, cyl(.055, .2, .02, 32), 'gold', '#e8c87a', at + R @ np.array([0, 0, 1.76]), ax, .1, R); put(M, rbox(2.2, 1.0, .04, .015), 'paper', '#fffaf0', (0, 0, -.06)); put(M, tube([(x, -.28 + .06 * math.sin(x * 22) * math.sin(x * 5), -.036) for x in np.linspace(-.9, -.1, 90)], .008, 5), 'matte', '#2f4a6a')


@am('壁燈開關', 'switch', '啪搭', 'press', 1., el=14, az=-20)
def _(M):
    put(M, rbox(1.4, .1, 1.9, .06, 6), 'plastic', '#f7f4ee', (0, 0, .95)); put(M, rbox(.92, .06, 1.42, .03), 'plastic', '#e9e4da', (0, -.05, .95))
    for i in range(2): btn(M, i, tf(rbox(.86, .12, .66, .04, 5), rotm(5 if i else -5, 0, 0)), 'gloss', '#ffffff', (0, -.09, .6 + i * .69), (0, 1, 0), .04); put(M, rbox(.14, .02, .03, .008), 'emit', '#ffb45a', (0, -.16, .6 + i * .69 + .2), grp=f'btn{i:02d}')
    put(M, cat([tf(tf(lathe([(0, .02), (.035, .015), (.045, 0), (0, 0)], 20), rotm(90, 0, 0)), None, (0, -.05, z)) for z in (.12, 1.78)]), 'metal', '#c3c8cd')


@am('街機大按鈕', 'arcade', '拍下去', 'press', .8, el=36, az=-14)
def _(M):
    put(M, rbox(1.9, 1.3, .3, .08, 6), 'lacquer', '#22242c'); put(M, rbox(1.7, 1.1, .01, .004, 1), 'gloss', '#f2543d', (0, 0, .152)); k = 0
    for x, y, c, r in ((-.1, .24, '#ffd23f', .19), (.32, .3, '#3fb8ff', .19), (.7, .22, '#5ad07a', .19), (-.06, -.24, '#ff7ab0', .19), (.36, -.18, '#ffffff', .19), (.72, -.26, '#a07af0', .19)): put(M, lathe([(r * .84, .15), (r, .15), (r * 1.02, .18), (r * .9, .22), (r * .84, .21)], 48), 'gloss', '#17181c', (x, y, 0)); btn(M, k, lathe([(0, .1), (r * .5, .098), (r * .74, .08), (r * .8, .05), (r * .8, 0), (0, 0)], 44, 0), 'gloss', c, (x, y, .19), travel=.07); k += 1
    put(M, lathe([(0, .15), (.2, .15), (.21, .17), (.1, .2), (0, .21)], 48), 'matte', '#17181c', (-.62, 0, 0)); g = btn(M, k, cat([tube([(0, 0, 0), (0, 0, .5)], .04, 14)]), 'metal', '#dfe3e7', (-.62, 0, .15), travel=.03); put(M, ball(.16), 'gloss', '#e02a3a', (-.62, 0, .74), grp=g)


# ---- 59-72 玻璃、陶瓷、居家 ----------------------------------------------------
@am('方形香水瓶', 'glass', '指甲輕敲', pitch=1.2, el=12, az=-22)
def _(M):
    put(M, rbox(1.0, .5, 1.1, .07, 5), 'glass', '#fff3ee', (0, 0, .55)); put(M, rbox(.84, .34, .72, .05, 4), 'liquid', '#ffc9a8', (0, 0, .46)); put(M, lathe([(0, 0), (.13, 0), (.14, .02), (.14, .1), (.12, .12), (0, .12)], 48), 'gold', '#e8c87a', (0, 0, 1.1)); put(M, rbox(.44, .44, .44, .05, 5), 'glass', '#ffffff', (0, 0, 1.44)); put(M, rbox(.2, .2, .3, .02), 'gold', '#e8c87a', (0, 0, 1.38)); put(M, rbox(.44, .012, .24, .004, 1), 'paper', '#fffaf4', (0, -.252, .56)); put(M, text_mesh('NUIT 05', .075, .001), 'matte', '#5a4438', (0, -.26, .56), rotm(90, 0, 0)); put(M, tube([(0, 0, .16), (.02, 0, .7), (0, 0, 1.1)], .014, 8), 'plastic', '#ffffff')


@am('冰塊氣泡水杯', 'ice', '搖晃冰塊', 'shake', 1.2, el=14)
def _(M):
    L(M, [(0, 0), (.46, 0), (.5, .03), (.58, 1.5), (.56, 1.52), (.54, 1.5), (.47, .12), (0, .1)], 'glass', '#f2fbff', 90); L(M, [(0, .12), (.46, .13), (.525, 1.16), (0, 1.17)], 'liquid', '#e4f6ff', 72); rng = M.rng
    for i, (x, y, z) in enumerate(((-.18, -.1, 1.02), (.2, .06, .98), (-.05, .2, .72), (.12, -.2, .66), (-.2, .02, .42))): put(M, rbox(.34, .32, .3, .07, 5), 'ice', '#f1fbff', (x, y, z), rotm(*rng.uniform(0, 90, 3)))
    ms = [tf(ball(rng.uniform(.008, .022), nu=8, nv=6), None, (lambda a, r: (r * math.cos(a), r * math.sin(a), rng.uniform(.16, 1.14)))(rng.uniform(0, TAU), .44 * math.sqrt(rng.random()))) for _ in range(170)]; put(M, cat(ms), 'cglass', '#ffffff'); put(M, tube([(.05, .0, .16), (.34, 0, 2.0)], .035, 14), 'metal', '#dfe3e7'); lm = tf(lathe([(0, -.03), (.24, -.03), (.26, 0), (.24, .03), (0, .03)], 48), rotm(90, 0, 24), (-.5, -.02, 1.56)); put(M, lm, 'gel', lambda V: mixc('#fff6b0', '#ffd52e', sstep(.2, .24, _n(V - np.array([-.5, -.02, 1.56])))))


@am('玻璃彈珠罐', 'marble', '撥動彈珠', 'shake', 1.4, el=16)
def _(M):
    L(M, [(0, 0), (.6, 0), (.68, .06), (.7, .2), (.7, 1.0), (.62, 1.16), (.5, 1.22), (.5, 1.3), (.47, 1.3), (.47, 1.2), (.6, 1.12), (.66, .98), (.66, .22), (.62, .1), (0, .06)], 'cglass', '#f4fbfb', 90, 2); cs = ['#ff7a7a', '#ffb84a', '#6fc8f0', '#8fdc8a', '#c79af0', '#ffffff', '#4a7fe0', '#ff9fc0']; rng = M.rng; P = []
    for _ in range(9000):
        p = np.array([rng.uniform(-.55, .55), rng.uniform(-.55, .55), rng.uniform(.18, .98)])
        if np.hypot(p[0], p[1]) < .54 and (not P or np.min(np.linalg.norm(np.array(P) - p, axis=1)) > .19): P.append(p)
    P = sorted(P, key=lambda p: p[2])
    for i, p in enumerate(P):
        c = cs[i % 8]; R = rotm(*rng.uniform(0, 360, 3)); put(M, ball(.098, nu=20, nv=14), 'glass', mixc(c, '#ffffff', .7), p); G = [];
        for q in range(3): a = q * TAU / 3; put(M, tube([(math.cos(a + t * 2) * .04, math.sin(a + t * 2) * .04, t * .07) for t in np.linspace(-1, 1, 8)], .017 * np.sqrt(np.sin(np.linspace(.15, .85, 8) * PI)), 6), 'gloss', c, p, R)
    put(M, lathe([(0, 1.2), (.46, 1.2), (.47, 1.3), (.54, 1.32), (.56, 1.38), (.5, 1.46), (0, 1.48)], 64), 'wood', wd())


@am('白瓷茶壺', 'ceramic', '指尖輕敲', pitch=1., el=16, az=0)
def _(M):
    f = U(E(.66, .66, .54, 0, 0, .56), PATH(curve3([(.5, 0, .4), (.82, 0, .52), (.96, 0, .84), (1.12, 0, .96)], 6), list(np.linspace(.15, .07, 19))), PATH(curve3([(-.52, 0, .84), (-.92, 0, .92), (-1.0, 0, .5), (-.56, 0, .3)], 6), .055), CY(.36, .05, .03, 0, 0, .05), k=.07)
    blu = lambda P: sstep(.02, .0, np.abs(np.hypot(((ang(P) * 3 / PI) % 1 - .5) * 1.0, (P[:, 2] - .56) * 1.5) - .2 - .07 * np.cos(6 * np.arctan2((P[:, 2] - .56) * 1.5, (ang(P) * 3 / PI) % 1 - .5))) - .02) * sstep(.74, .7, np.hypot(P[:, 0], P[:, 1]))
    field(M, f.c(lambda P: mixc('#fdfcf8', '#2f5fa8', np.maximum(blu(P), sstep(.012, .0, np.abs(P[:, 2] - .92) - .012) * sstep(.62, .58, np.hypot(P[:, 0], P[:, 1]))))), 'ceramic', 116); L(M, [(0, 1.02), (.34, 1.0), (.36, 1.02), (.33, 1.08), (.12, 1.15), (.05, 1.18), (.09, 1.25), (.05, 1.31), (0, 1.32)], 'ceramic', '#fdfcf8', 64, 2)


@am('手捏陶杯', 'ceramic', '敲敲杯緣', pitch=.8, el=24, az=26)
def _(M):
    f = X(CY(.6, .62, .1, 0, 0, .62).dsp(lambda P: .012 * np.sin(P[:, 2] * 30 + ang(P)) + .02 * noise(P, 1.6)), CY(.52, .6, .08, 0, 0, .74), k=.04); f = U(f, PATH(curve3([(.56, 0, .98), (.98, 0, .96), (.98, 0, .4), (.56, 0, .32)], 7), .075), k=.06); dr = lambda P: .72 + .1 * np.sin(ang(P) * 5) + .06 * np.sin(ang(P) * 11 + 1); field(M, f.c(lambda P: mixc('#b98a62', '#3f7f86', sstep(-.01, .02, P[:, 2] - dr(P)))), 'ceramic', 110); L(M, [(0, .98), (.51, .98)], 'liquid', '#5a321a', 60); put(M, tube(curve3([(-.2, -.1, .99), (0, .15, .99), (.2, -.05, .99), (.05, -.2, .99), (-.05, 0, .99)], 8), .03, 8), 'gel', '#f3dfc2')


@am('老火柴盒', 'match', '劃一根火柴', 'scrape', 1.2, el=34, az=-26)
def _(M):
    put(M, rbox(1.5, .9, .34, .02, 2), 'paper', lambda V: np.where((np.abs(V[:, 1]) > .445)[:, None], mixc('#4a2a22', '#6a3a2c', np.clip(.5 + noise(V, 26), 0, 1)), lin('#e8b83a')), (0, 0, .17)); put(M, lathe([(0, 0), (.3, 0), (.3, .004), (0, .004)], 60), 'paper', '#c9302c', (0, 0, .34)); put(M, prism(star2(8, .22, .13), .008, 0), 'paper', '#fff2d0', (0, 0, .347)); put(M, rbox(.5, .82, .26, .015, 2), 'paper', '#d9c39a', (.94, 0, .17)); ms, hd = [], []
    for i in range(12): y = -.34 + i * .062; ms.append(tf(rbox(.62, .035, .035, .004, 1), None, (.92, y, .3 + .01 * (i % 2)))); hd.append(tf(ball(1, .06, .034, .034, 12, 8), None, (1.24, y, .3 + .01 * (i % 2))))
    for (x, y, a) in ((-.2, -.75, 14), (.3, -.95, -22)): R = rotm(0, 0, a); ms.append(tf(rbox(.9, .038, .038, .004, 1), R, (x, y, .02))); hd.append(tf(ball(1, .07, .038, .038, 12, 8), R, np.array([x, y, .02]) + R @ np.array([.46, 0, 0])))
    put(M, cat(ms), 'wood', wd('#f0d8a8', '#dcb87c')); put(M, cat(hd), 'matte', '#b8292c')


@am('木芯香氛蠟燭', 'fire', '聽木芯燃燒', pitch=1., el=22)
def _(M):
    L(M, [(0, 0), (.6, 0), (.66, .04), (.68, .1), (.68, 1.0), (.66, 1.02), (.63, 1.0), (.63, .1), (0, .06)], 'cglass', '#ffe9d2', 90); L(M, [(0, .08), (.62, .1), (.625, .66), (.5, .655), (0, .63)], 'wax', '#fff3e0', 72); L(M, [(0, .64), (.36, .642), (.46, .65)], 'liquid', '#ffe8c0', 60); put(M, rbox(.34, .03, .22, .01), 'wood', '#3a2418', (0, 0, .72)); f = U(E(.17, .05, .16, 0, 0, .92), E(.07, .04, .2, -.05, 0, 1.0), CAP((.05, 0, .95), (.03, 0, 1.24), .06, .008), k=.06); field(M, f.c(lambda P: mixc('#ff8a1f', '#fff0a8', sstep(1.2, .85, P[:, 2]))), 'emit', 56); put(M, rbox(.62, .012, .44, .004, 1), 'paper', '#fffaf2', (0, -.678, .46)); put(M, text_mesh('REST', .13, .001), 'matte', '#6a5444', (0, -.688, .46), rotm(90, 0, 0)); M.meta['amb'] = 'fire'


@am('三分鐘沙漏', 'sandfall', '翻轉沙漏', 'flip', 1., el=10)
def _(M):
    for z in (0, 1.9): L(M, [(0, z), (.56, z), (.6, z + .03), (.6, z + .1), (.56, z + .13), (0, z + .13)], 'wood', wd(), 72)
    for a in np.arange(3) * TAU / 3 + .5: L(M, [(0, .13), (.045, .13), (.06, .3), (.035, .6), (.06, 1.0), (.035, 1.4), (.06, 1.72), (.045, 1.9), (0, 1.9)], 'lacquer', '#7a4a2a', 28, 4, at=(.49 * math.cos(a), .49 * math.sin(a), 0))
    g = [(.05, .15), (.34, .17), (.39, .4), (.3, .72), (.07, .97), (.035, 1.015), (.07, 1.06), (.3, 1.31), (.39, 1.63), (.34, 1.86), (.05, 1.88)]; L(M, g, 'glass', '#f4fbff', 90, 5); L(M, [(0, .17), (.33, .18), (.37, .36), (.3, .42), (.12, .56), (0, .62)], 'sand', '#f0a8a0', 60, 4); L(M, [(0, 1.02), (.03, 1.04), (.08, 1.09), (.28, 1.33), (.31, 1.4), (.16, 1.38), (0, 1.3)], 'sand', '#f0a8a0', 60, 3); put(M, tube([(0, 0, .6), (0, 0, 1.04)], .008, 6), 'sand', '#f0a8a0')


@am('精油滴管瓶', 'glass', '滴一滴', 'press', 1.5, el=12, az=-14)
def _(M):
    L(M, [(0, 0), (.44, 0), (.5, .04), (.52, .1), (.52, .86), (.46, 1.02), (.24, 1.12), (.22, 1.24), (.18, 1.24), (.2, 1.1), (.44, .98), (.48, .84), (.48, .12), (0, .06)], 'cglass', '#c9782a', 90, 2); L(M, [(0, .1), (.47, .12), (.47, .7), (0, .7)], 'liquid', '#ffcf7a', 60); L(M, [(.2, 1.14), (.29, 1.14), (.3, 1.16), (.3, 1.34), (.26, 1.36), (0, 1.36)], 'gold', '#e8c87a', 40); btn(M, 0, lathe([(0, .46), (.08, .44), (.14, .34), (.15, .16), (.12, .04), (.14, 0), (0, 0)], 48, 4), 'rubber', '#2a2424', (0, 0, 1.36), travel=.1); L(M, [(0, .2), (.02, .2), (.045, .36), (.045, 1.3), (0, 1.3)], 'glass', '#ffffff', 28); put(M, rbox(.56, .01, .5, .004, 1), 'paper', '#f7f0e2', (0, -.522, .46)); put(M, text_mesh('LAVENDER', .075, .001), 'matte', '#5a4a3a', (0, -.531, .5), rotm(90, 0, 0)); leafs(M, [((0, -.532, .3), 0, 20, 0, .12, .03, 0), ((0, -.532, .3), 0, -20, 0, .12, .03, 0)], col='#7f6aa8', grp='body')


@am('細霧噴瓶', 'spray', '噴一下', 'press', 1., el=12, az=30)
def _(M):
    L(M, [(0, 0), (.4, 0), (.45, .04), (.46, .1), (.46, .86), (.38, 1.02), (.2, 1.08), (.2, 1.16), (0, 1.16)], 'jelly', '#bfe3f2', 80, 2); L(M, [(0, .04), (.42, .06), (.43, .64), (0, .64)], 'liquid', '#e9f8ff', 60); L(M, [(.19, 1.08), (.25, 1.08), (.25, 1.24), (0, 1.24)], 'plastic', '#ffffff', 48); field(M, U(B(.17, .3, .13, .07, 0, -.06, 1.42), CAP((0, -.3, 1.46), (0, -.5, 1.46), .07, .05), CAP((0, .05, 1.3), (0, .05, 1.2), .1, .11), k=.05).c('#ffffff'), 'plastic', 64); btn(M, 0, tf(rbox(.13, .06, .44, .025, 4), rotm(18, 0, 0)), 'plastic', '#6fbfe0', (0, -.32, 1.18), (0, 1, 0), .1); put(M, tf(cyl(.035, .03, .008, 20), rotm(90, 0, 0)), 'plastic', '#6fbfe0', (0, -.53, 1.46)); put(M, tube([(.0, .02, .1), (.02, .03, 1.1)], .02, 8), 'plastic', '#ffffff')


@am('皺皺鋁箔球', 'foil', '揉捏鋁箔', 'squish', 1.2, el=16)
def _(M):
    f = S(.9).dsp(lambda P: (lambda a, b: .16 * (a[1] - a[0]) ** .7 * .5 + .08 * (b[1] - b[0]) - .1)(cells(P, 2.6, 3), cells(P, 6, 8)) + .02 * noise(P, 12)); field(M, f.c('#e6eaee'), 'foil', 104, 'soft', True); M.meta['rise'] = 60


@am('軟木塞許願瓶', 'cork', '拔起瓶塞', 'press', 1.1, el=12)
def _(M):
    L(M, [(0, 0), (.5, 0), (.58, .06), (.6, .2), (.6, .9), (.5, 1.1), (.3, 1.2), (.28, 1.4), (.32, 1.42), (.32, 1.47), (.25, 1.47), (.24, 1.2), (.46, 1.06), (.56, .88), (.56, .2), (.5, .1), (0, .06)], 'glass', '#eefafa', 90, 2); btn(M, 0, tf(lathe([(0, 0), (.22, 0), (.24, .03), (.27, .34), (.25, .37), (0, .37)], 48), None), 'sponge', lambda V: mixc('#d9a866', '#a8743c', np.clip(.4 + .8 * noise(V, 9), 0, 1)), (0, 0, 1.28), (0, 0, 1), .16); L(M, [(0, .08), (.52, .1), (.55, .26), (.3, .34), (0, .3)], 'sand', '#f2dcb0', 60, 3); rng = M.rng
    for i in range(26): a, r = rng.uniform(0, TAU), .42 * math.sqrt(rng.random()); put(M, prism(star2(5, .06, .028), .02, .004, 1), 'gloss', ['#ffd76a', '#ff9fb0', '#9fd8f5', '#c9b0f5'][i % 4], (r * math.cos(a), r * math.sin(a), rng.uniform(.36, .62)), rotm(*rng.uniform(0, 360, 3)))
    put(M, tf(rbox(.24, .1, .1, .04), None), 'paper', '#fff3d6', (.05, -.1, .44), rotm(0, 20, 30)); put(M, cat([tube([(.3 * math.cos(a), .3 * math.sin(a), 1.28 + .02 * k) for a in np.linspace(0, TAU, 40, endpoint=False)], .014, 6, True) for k in range(3)]), 'fabric', '#c9a26e')


def strand(M, n, R, r, mat, col, y=1., grp='body', loops=1, rib=0.):
    ms = []; b = ball(r, nu=22, nv=16)
    for i in range(n): a = i * TAU * loops / n; q = R * (1 + .06 * math.sin(3 * a)) - (a / TAU) * r * 2.3 * (loops > 1); ms.append(tf(b, rotm(0, 0, math.degrees(a)), (q * math.cos(a), q * math.sin(a) * y, r + .02 * math.sin(5 * a) * 0)))
    return ms


@am('淡水珍珠項鍊', 'bead', '撥動珍珠', 'shake', 1.5, el=44)
def _(M):
    ms = [tf(m, None) for m in strand(M, 52, .86, .055, 'ceramic', '#fff', .82)]; put(M, cat([(m[0] + np.array([0, 0, 0]), m[1], m[2]) for m in ms]), 'ceramic', lambda V: mixc('#fff6ee', '#f4e0ea', .5 + .5 * noise(V, 6))); ms2 = strand(M, 40, .62, .05, 'c', '', .8); put(M, cat(ms2), 'ceramic', lambda V: mixc('#fffaf2', '#e6eef6', .5 + .5 * noise(V, 6, 3))); put(M, cat([ball(1, .11, .06, .06, 20, 14)]), 'gold', '#f1cf8a', (0, .71, .06)); put(M, rbox(2.3, 2.0, .06, .03), 'fabric', '#3a3f52', (0, 0, -.05))


@am('沉香木佛珠', 'woodbead', '一顆一顆撥', 'shake', 1., el=44, az=8)
def _(M):
    ms = strand(M, 22, .72, .1, '', ''); g = [];
    for i, m in enumerate(ms): put(M, m, 'lacquer' if i % 11 else 'gel', wd('#7a4a2a', '#4a2a16', 0, 1.6) if i % 11 else '#e8a03a')
    put(M, ball(.075), 'gold', '#e0b45a', (0, -.94, .09)); n = 340; hairs(M, n, lambda k: (0, -1.0, .08), lambda k: (M.rng.normal(0, .07), -1.5 + M.rng.normal(0, .02), .03 + M.rng.uniform(0, .06)), .006, '#b8292c', '#d8504a', 5, curl=.03); put(M, tube([(0, -.8, .1), (0, -1.02, .09)], .02, 8), 'fabric', '#b8292c'); put(M, lathe([(0, -.08), (1.0, -.08), (1.1, -.04), (1.12, .0), (1.06, .0), (1.0, -.04), (0, -.04)], 90), 'ceramic', '#e9e2d4')


# ---- 73-80 紙與布 -----------------------------------------------------------
@am('翻開的精裝書', 'paper', '翻頁', 'scrape', 1., el=38, az=-12)
def _(M):
    for s in (-1, 1):
        put(M, tf(rbox(1.02, 1.42, .04, .015), rotm(0, s * -4, 0)), 'fabric', '#7a2f3a', (s * .52, 0, .02)); G = []
        for k, z in enumerate((.0, .2)):
            u = np.linspace(0, 1, 26); x = s * (.02 + .94 * u); h = .06 + z * (np.sqrt(np.clip(1 - (1 - np.minimum(u * 5, 1)) ** 2, 0, 1))) * (1 - .1 * u) - .05 * u * (z > 0); G.append(np.stack([x, h], 1))
        a, b = G; V = []; y = np.array([-.66, .66]); ring = np.concatenate([b, a[::-1]]); P = np.stack([np.stack([ring[:, 0], np.full(len(ring), q), ring[:, 1]], 1) for q in np.linspace(-.66, .66, 20)]); V, N, T3 = grid_mesh(P, False, True); N = N if N[13][2] > 0 else -N; T3 = T3 if s < 0 else T3[:, ::-1]; M.part((V, N, T3), 'paper', '#fff8ea', 'body')
        for yy, sg in ((-.66, -1), (.66, 1)):
            q = np.stack([np.stack([a[:, 0], np.full(26, yy), a[:, 1]], 1), np.stack([b[:, 0], np.full(26, yy), b[:, 1]], 1)]); m = grid_mesh(q); M.part((m[0], np.broadcast_to(np.array([0, sg, 0.]), m[0].shape), m[2] if (m[1][3][1] * sg) > 0 else m[2][:, ::-1]), 'paper', lambda V: mixc('#fff3dc', '#e3cfa8', .5 + .5 * np.sin(V[:, 2] * 260)), 'body')
        ls = []
        for i in range(15):
            yy = .52 - i * .074; L_ = .78 if i % 5 != 4 else .5; uu = np.linspace(.12, .12 + L_, 14); hz = .06 + .2 * np.sqrt(np.clip(1 - (1 - np.minimum(uu * 5, 1)) ** 2, 0, 1)) * (1 - .1 * uu) - .05 * uu + .003; ls.append(tube([(s * (.02 + .94 * q), yy, z) for q, z in zip(uu, hz)], .007, 4))
        put(M, cat(ls), 'matte', '#8a7a68')
    put(M, tube(curve3([(.0, .72, .2), (.02, .3, .27), (.0, -.4, .27), (.03, -.74, .16), (.08, -.95, .02)], 8), .02, 6), 'fabric', '#e8b85a')


@am('皺紋紙團', 'crinkle', '揉紙團', 'squish', 1., el=18)
def _(M):
    f = S(.88).dsp(lambda P: (lambda a, b: .2 * (a[1] - a[0]) ** .8 * .55 + .09 * (b[1] - b[0]) - .1)(cells(P, 1.9, 12), cells(P, 4.6, 5)) + .012 * noise(P, 10)); field(M, f.c(lambda P: mixc('#f7efe0', '#fffdf6', .5 + .5 * noise(P, 3))), 'paper', 108, 'soft', True); M.meta['rise'] = 40


@am('牛皮紙袋', 'crinkle', '捏皺紙袋', 'squish', .8, el=16, az=24)
def _(M):
    f = B(.56, .34, .8, .05, 0, 0, .8).dsp(lambda P: (lambda a: .05 * (a[1] - a[0]) - .03)(cells(P, 3.1, 7)) - .05 * np.exp(-(P[:, 1] / .05) ** 2) * sstep(.45, .55, np.abs(P[:, 0])) + .02 * sstep(.6, 1, np.cos(P[:, 0] * 40)) * sstep(1.45, 1.6, P[:, 2])); f = X(f, B(.5, .28, .3, .04, 0, 0, 1.62), k=.03); field(M, f.c(lambda P: mixc('#c79a66', '#dcb585', np.clip(.5 + .7 * noise(P, 5), 0, 1))), 'paper', 108, 'soft', True); M.meta['rise'] = 25
    for y in (-.33, .33): put(M, tube(curve3([(-.2, y, 1.5), (-.2, y, 1.8), (0, y, 1.92), (.2, y, 1.8), (.2, y, 1.5)], 7), .022, 8), 'fabric', '#b0824e', grp='soft')
    put(M, prism(heart2(.16), .01, .002, 1), 'paper', '#ffffff', (0, -.372, .82), rotm(90, 0, 0), grp='soft')


@am('鉛筆與筆記本', 'pencil', '沙沙寫字', 'scrape', 1., el=38, az=18)
def _(M):
    put(M, rbox(1.3, 1.8, .1, .03), 'paper', '#fffaf0'); put(M, rbox(1.34, 1.84, .03, .012), 'leather', '#4a6a5a', (0, 0, -.06)); put(M, cat([tf(rbox(1.1, .006, .002, .0005, 1), None, (.04, .62 - i * .12, .051)) for i in range(12)]), 'matte', '#c9d4e0'); put(M, cat([tube([(-.6 + .05 * math.cos(a), .8 - i * .1, .05 + .07 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .01, 6, True) for i in range(17)]), 'metal', '#c3c8cd')
    R = rotm(0, 82, 38); at = np.array([-.42, -.62, .14]); pr = lambda r: prism(ngon2(6, r), 1.24, .012, 2); put(M, pr(.062), 'lacquer', '#f2b632', at + R @ np.array([0, 0, .84]), R); put(M, lathe([(0, 0), (.012, .015), (.018, .05), (0, .05)], 16), 'matte', '#2a2a2e', at, R); put(M, lathe([(.018, .05), (.06, .22), (0, .23)], 24), 'wood', '#ecc896', at, R); put(M, lathe([(0, 1.44), (.066, 1.44), (.066, 1.56), (0, 1.56)], 24), 'metal', '#dfe3e7', at, R); put(M, lathe([(0, 1.56), (.06, 1.56), (.06, 1.68), (.05, 1.71), (0, 1.71)], 24), 'rubber', '#ff9fa8', at, R)
    put(M, tube([(-.44 + .5 * t, .5 + .035 * math.sin(t * 40) * (1 + math.sin(t * 9)) / 2 - .0, .053) for t in np.linspace(0, 1.4, 120)], .006, 4), 'matte', '#4a4a50'); put(M, tube([(-.44 + .5 * t, .38 + .03 * math.sin(t * 46) * (1 + math.sin(t * 7)) / 2, .053) for t in np.linspace(0, 1.1, 120)], .006, 4), 'matte', '#4a4a50')


@am('透明膠帶台', 'tape', '撕膠帶', 'spin', 1., el=22, az=-26)
def _(M):
    f = X(U(B(.95, .36, .3, .12, 0, 0, .3), B(.3, .34, .2, .06, .72, 0, .56), k=.1), CY(.62, .24, .04).rot(90, 0, 0).at(-.18, 0, .74), k=.04); field(M, f.c('#e98a6a'), 'gloss', 100); M.pivots['spin'] = dict(at=[-.18, 0., .76], axis=[0., 1., 0.]); put(M, tf(lathe([(.3, -.17), (.52, -.17), (.52, .17), (.3, .17), (.3, -.17)], 72), rotm(90, 0, 0)), 'jelly', lambda V: mixc('#fff4c8', '#f0d890', .5 + .5 * np.sin(np.hypot(V[:, 0] + .18, V[:, 2] - .76) * 160)), (-.18, 0, .76), grp='spin'); put(M, tf(lathe([(.24, -.18), (.3, -.18), (.3, .18), (.24, .18), (.24, -.18)], 60), rotm(90, 0, 0)), 'plastic', '#ffffff', (-.18, 0, .76), grp='spin'); put(M, tf(cyl(.05, .5, .02, 24), rotm(90, 0, 0), (0, .25, 0)), 'metal', '#c3c8cd', (-.18, 0, .76))
    put(M, cat([tf(lathe([(0, 0), (.02, 0), (0, .05)], 5), None, (.99, -.3 + i * .035, .74)) for i in range(18)] + [tf(rbox(.03, .66, .1, .01), None, (.99, 0, .7))]), 'metal', '#dfe3e7'); put(M, rbox(.9, .32, .006, .002, 1), 'cglass', '#fff8dc', (.5, 0, .9), rotm(0, 22, 0) if 0 else rotm(0, 17, 0))


@am('羊毛線球', 'fluff2', '輕輕按壓', 'squish', .8, el=16)
def _(M):
    rng = M.rng; M.part(ball(.74), 'felt', '#c98f9a', 'soft'); ms = []
    for i in range(64):
        R = rotm(*rng.uniform(0, 360, 3)); off = rng.uniform(-.34, .34); r = math.sqrt(.83 ** 2 - off ** 2); ms.append(tube([R @ np.array([r * math.cos(a), r * math.sin(a), off + .03 * math.sin(2 * a)]) * (1 + .02 * math.sin(3 * a + i)) for a in np.linspace(0, TAU, 44, endpoint=False)], .05, 7, True))
    m = cat(ms); M.part(m, 'fabric', lambda V: mixc('#e8a3ae', '#ffd3d8', np.clip(.5 + .6 * np.sin(_n(V) * 60) + .3 * noise(V, 5), 0, 1)), 'soft'); M.B = S(.88); put(M, tube(curve3([(.3, -.7, -.6), (.8, -.95, -.85), (1.3, -.7, -.86), (1.5, -1.0, -.86)], 9), .045, 8), 'fabric', '#ffc3ca'); M.meta['rise'] = 1.2
    for s in (-1, 1): put(M, tube([(s * .5, .3, 1.15), (-s * .3, -.1, -.5)], .03, 10), 'wood', wd('#e3bd80', '#c08f52')); put(M, ball(.075), 'wood', '#b87a40', (s * .5, .3, 1.15))


@am('皮革拉鍊包', 'zip', '拉開拉鍊', 'scrape', 1., el=32, az=-14)
def _(M):
    f = B(.98, .66, .16, .14).dsp(lambda P: .03 * noise(P, 2, 4) - .02 * sstep(.05, .0, np.abs(P[:, 1] - .36))); field(M, f.c(lambda P: mixc('#a8683a', '#c4844e', np.clip(.5 + .6 * noise(P, 3), 0, 1))), 'leather', 92, 'body', True); ms = []; t = rbox(.022, .06, .03, .006, 1)
    for i in range(72): x = -.86 + i * .024; z = M.hit((x, .36, 3), (0, 0, -1))[0][2]; ms.append(tf(t, None, (x, .36 + (.018 if i % 2 else -.018), z + .012)))
    put(M, cat(ms), 'gold', '#e8c060'); put(M, rbox(.12, .1, .05, .02), 'gold', '#e8c060', (.4, .36, .21)); put(M, cat([tube([(.46 + .05 * math.cos(a), .36 + .03 * math.sin(a), .22) for a in np.linspace(0, TAU, 18, endpoint=False)], .012, 6, True), tf(rbox(.3, .1, .025, .012), None, (.64, .34, .2))]), 'gold', '#d9b050'); st = []
    for i in range(60):
        for y in (.27, -.56): x = -.86 + i * .03; h = M.hit((x, y, 3), (0, 0, -1)); st.append(tf(ball(1, .01, .004, .004, 6, 4), None, h[0]))
    put(M, cat(st), 'fabric', '#f0d8b0')


@am('天鵝絨抱枕', 'velvet', '深深按下', 'squish', .7, el=20, az=-16)
def _(M):
    f = PUFF(spline2([(-.9, -.9), (0, -.8), (.9, -.9), (.8, 0), (.9, .9), (0, .8), (-.9, .9), (-.8, 0)], 6), .46, .72).dsp(lambda P: -.09 * np.exp(-(np.hypot(P[:, 0], P[:, 2]) / .1) ** 2) - .012 * np.abs(np.sin(np.arctan2(P[:, 2], P[:, 0]) * 6)) * sstep(.5, .1, np.hypot(P[:, 0], P[:, 2]))).rot(-24, 0, 0); field(M, f.c('#3f6a5c'), 'fuzz', 92, 'soft', True); M.meta['rise'] = 2.4
    put(M, ball(1, .08, .08, .04, 24, 14), 'fuzz', '#2f5448', M.hit((0, -4, 0), (0, 1, 0))[0], frame((0, -1, .4)), grp='soft')
    for sx in (-1, 1):
        for sz in (-1, 1): c = rotm(-24, 0, 0) @ np.array([sx * .93, 0, sz * .93]); hairs(M, 120, lambda k: c, lambda k: c + np.array([sx * .1, 0, -.22]) + M.rng.normal(0, .035, 3), .007, '#e8c87a', '#f6e2ae', 5, curl=.04); put(M, ball(.045), 'gold', '#e8c87a', c, grp='soft')


# ---- 81-93 食物與療癒材質 -----------------------------------------------------
@am('流蜜蜂巢蜜', 'honey', '按壓流蜜', 'squish', .7, el=34, az=-24)
def _(M):
    def hd(P):
        x, y = P[:, 0] * 5.2, P[:, 1] * 5.2; best = np.full(len(x), 9.); b2 = best.copy(); r0 = np.round(y / .866)
        for j in (-1, 0, 1):
            r = r0 + j; o = .5 * (r % 2); c0 = np.round(x - o)
            for i in (-1, 0, 1): d = np.hypot(x - (c0 + i + o), y - r * .866); b2 = np.where(d < best, best, np.minimum(b2, d)); best = np.minimum(best, d)
        return b2 - best
    f = B(.86, .66, .26, .06).dsp(lambda P: -.09 * sstep(.1, .22, hd(P)) * sstep(.18, .24, P[:, 2])); field(M, f.c(lambda P: mixc('#f7cf6a', '#d98a14', sstep(.1, .24, hd(P)) * sstep(.1, .22, P[:, 2]))), 'wax', 122, 'soft', True)
    hy = U(E(.5, .4, .08, .1, -.1, .24), *[CAP((x, y, .24), (x * 1.18, y * 1.1, .2), .1, .09) for x, y in ((.7, -.3), (.3, -.58), (-.2, -.5))], *[CAP((x, -.7, .2), (x, -.74, -.2 - l), .075, .09) for x, l in ((.35, .0), (-.22, .04))], E(.4, .22, .05, .1, -.92, -.25), k=.14); field(M, hy.c('#f0a01a'), 'jelly', 88, 'soft'); L(M, [(0, -.32), (1.1, -.32), (1.2, -.27), (1.22, -.22), (1.16, -.22), (1.08, -.27), (0, -.27)], 'wood', wd('#8a5a34', '#5e3a20'), 100); M.meta['rise'] = 1.6


@am('冰塊小山', 'icecrack', '壓碎冰塊', 'crack', 1.2, el=20, az=14)
def _(M):
    rng = np.random.default_rng(4); f = U(*[B(.34, .34, .34, .07).rot(*rng.uniform(0, 90, 3)).at(x, y, z) for x, y, z in ((-.5, -.3, .3), (.42, -.42, .3), (.52, .4, .32), (-.4, .46, .3), (0, 0, .34), (-.1, -.12, .86), (.3, .24, .8), (.06, .1, 1.3))], k=.02); shatter(M, f, 'ice', '#e9f8ff', th=.05, n=74, rough=.008, core='#bfe6f8', cmat='jelly', edge='#ffffff', res=88)


@am('銀河史萊姆', 'slime', '戳進史萊姆', 'squish', .8, el=28)
def _(M):
    f = U(E(.94, .9, .4, 0, 0, .3), E(.6, .5, .3, -.2, .1, .52), E(.42, .4, .24, .32, -.12, .58), k=.3); f = I(f, B(3, 3, 1.5, .02, 0, 0, 1.5), .1); field(M, f.c(lambda P: mixc(mixc('#5a3fb8', '#e06ab8', np.clip(.5 + .9 * fbm(P, 1.6, 3, 2), 0, 1)), '#3fa8e0', np.clip(1.2 * fbm(P, 1.9, 2, 9), 0, 1))), 'gel', 86, 'soft', True); M.scatter(prism(ngon2(5, .02), .004, 0), 260, lambda V, N: V[:, 2] > .1, 'metal', ['#ffffff', '#ffd9f0', '#bfe8ff'], dist=.05, tilt=.3); M.meta['rise'] = 2.8


@am('動力沙城堡', 'sand', '切開、壓扁', 'squish', .8, el=20, az=-18)
def _(M):
    cr = lambda x, y, r, h: X(CY(r, h, .02, x, y, h), *[B(.05, 1, .07, .01, 0, 0, 0).rot(0, 0, a).at(x, y, 2 * h) for a in (0, 60, 120)], k=.01); f = U(B(.7, .7, .24, .03, 0, 0, .24), *[cr(x, y, .24, .42) for x in (-.62, .62) for y in (-.62, .62)], cr(0, .1, .34, .62), k=.02); f = X(f, U(CY(.15, .3, .01).rot(90, 0, 0).at(0, -.7, .18), B(.15, .3, .1, .01, 0, -.7, .08), k=0), *[B(.72, .04, .035, .01, 0, 0, .0).at(0, 0, .0) for _ in ()], *[B(.7, .03, .02, .008, x, -.7, .4) for x in ()], k=.012)
    f = f.dsp(lambda P: .006 * noise(P, 26)); field(M, f.c(lambda P: mixc('#e8c48a', '#d9ae6c', np.clip(.5 + .6 * noise(P, 12), 0, 1))), 'sand', 116, 'soft', True); put(M, tube([(0, .1, 1.24), (0, .1, 1.66)], .014, 8), 'wood', '#c9a26e', grp='soft'); put(M, prism([(0, 0), (.3, .1), (0, .2)], .012, .003, 1), 'paper', '#e8505b', (0, .1, 1.44), rotm(90, 0, 0), grp='soft'); M.meta['rise'] = 30


@am('手工皂切塊', 'soap', '刮下皂屑', 'crack', 1.3, el=28, az=-24)
def _(M):
    cs = lambda P: mixc(mixc('#f7c9d4', '#ffffff', sstep(-.2, .2, np.sin(P[:, 0] * 5 + 3 * fbm(P, 1.4, 2, 3)))), '#a8c8e8', sstep(.3, .5, np.sin(P[:, 0] * 3.2 + 1 + 4 * fbm(P, 1.2, 2, 8)))); shatter(M, B(.95, .6, .38, .09).dsp(lambda P: -.02 * sstep(.03, .0, np.abs(_poly(P[:, 0], P[:, 1], heart2(.3)))) * sstep(.3, .36, P[:, 2])), 'wax', cs, th=.05, n=110, rough=.004, core='#ffe6ec', cmat='wax', edge='#ffffff', res=92)


@am('綠色插花海綿', 'foamcrush', '戳破花泥', 'crack', 1., el=26, az=26)
def _(M): shatter(M, B(.9, .56, .5, .03).dsp(lambda P: -.012 * sstep(.3, .1, cells(P, 15, 3)[0])), 'foam', lambda P: mixc('#4f8f4a', '#79b564', np.clip(.5 + .6 * noise(P, 9), 0, 1)), th=.07, n=130, rough=.01, core='#3f7a3e', cmat='foam', edge='#8fc87a', res=96)


@am('黑巧克力磚', 'snap', '掰成小塊', 'crack', 1.1, el=36, az=-20)
def _(M):
    g = lambda P: np.minimum(np.abs((P[:, 0] / .44 + .5) % 1 - .5) * -1 + .5, np.abs((P[:, 1] / .4) % 1 - .5) * -1 + .5); sq_ = lambda P: np.minimum(.22 - np.abs((P[:, 0] + 1.1) % .44 - .22), .2 - np.abs((P[:, 1] + 1.0) % .4 - .2)) ; shatter(M, B(1.1, .8, .12, .03).dsp(lambda P: .07 * sstep(.015, .06, .22 - np.abs((P[:, 0] + 1.1) % .44 - .22)) * sstep(.015, .06, .2 - np.abs((P[:, 1] + 1.2) % .4 - .2)) * sstep(.08, .12, P[:, 2])), 'choco', '#3f2013', th=.05, n=40, rough=.003, core='#6a3a22', cmat='choco', edge='#7a4a30', res=104); put(M, rbox(2.5, 1.0, .03, .01), 'foil', '#e6eaee', (0, .5, -.15), rotm(0, 0, 3))


@am('水晶寶寶碗', 'orbeez', '手指埋進去', 'squish', 1.1, el=36)
def _(M):
    L(M, [(0, 0), (.5, 0), (.56, .04), (.84, .4), (.94, .62), (.92, .65), (.88, .62), (.78, .42), (.5, .1), (0, .08)], 'glass', '#f2fbff', 90, 2); cs = ['#ff9fc0', '#9fd8ff', '#b8f0c8', '#ffe28a', '#cdb4ff']; P = []; rng = M.rng
    for _ in range(12000):
        z = rng.uniform(.18, .86); a, r = rng.uniform(0, TAU), math.sqrt(rng.random()); Rm = np.interp(z, [.1, .4, .62, .72, .9], [.42, .7, .8, .72, .2]); p = np.array([r * Rm * math.cos(a), r * Rm * math.sin(a), z])
        if not P or np.min(np.linalg.norm(np.array(P) - p, axis=1)) > .15: P.append(p)
    b = ball(.092, nu=16, nv=12)
    for j, c in enumerate(cs): M.part(cat([tf(b, None, p) for p in P[j::5]]), 'jelly', c, 'soft')
    M.meta['rise'] = .5; M.B = E(.8, .8, .5, 0, 0, .4)


@am('輕黏土彩球', 'clay', '揉捏黏土', 'squish', .9, el=22)
def _(M):
    ps = [(-.52, -.2, .36, '#ff9a8a'), (.48, -.3, .4, '#ffd06a'), (.1, .48, .42, '#7fc8b0'), (0, 0, .86, '#9ab0f0')]; f = U(*[S(.42, x, y, z).dsp(lambda P, i=i: .03 * noise(P, 2.6, i) - .03 * np.exp(-(_n(P - np.array([x, y - .3, z + .2], np.float32)) / .14) ** 2)).c(c) for i, (x, y, z, c) in enumerate(ps)], k=.02); field(M, f, 'matte', 104, 'soft', True); M.meta['rise'] = 45


@am('雙色菜瓜布海綿', 'sponge', '擠壓海綿', 'squish', .9, el=26, az=-26)
def _(M):
    f = B(.92, .58, .34, .08).c(lambda P: mixc('#ffd84a', '#3f9a5a', sstep(.14, .16, P[:, 2]))).dsp(lambda P: -.05 * sstep(.34, .1, cells(P, 8, 3)[0]) * sstep(.16, .12, P[:, 2]) + .014 * noise(P, 22) * sstep(.12, .18, P[:, 2])); field(M, f, 'sponge', 116, 'soft', True); M.meta['rise'] = .9; rng = M.rng; ms = [];
    for i in range(34): a = rng.uniform(0, TAU); ms.append(tf(ball(rng.uniform(.03, .11), nu=16, nv=12), None, (1.0 * math.cos(a) * 1.05, .7 * math.sin(a) * 1.05, -.32 + rng.uniform(0, .05))))
    put(M, cat(ms), 'glass', '#f3fbff')


@am('跳跳糖氣泡水', 'fizz', '聽氣泡聲', pitch=1.4, el=22)
def _(M):
    L(M, [(0, .0), (.5, 0), (.54, .03), (.3, .1), (.06, .16), (.05, .6), (.1, .66), (.5, .9), (.74, 1.3), (.72, 1.62), (.7, 1.62), (.71, 1.3), (.46, .95), (.08, .74), (0, .72)], 'glass', '#f6fbff', 96, 2); L(M, [(0, .75), (.1, .78), (.44, .96), (.67, 1.3), (.675, 1.44), (0, 1.44)], 'liquid', '#ffd3e4', 70); rng = M.rng; ms = []
    for _ in range(260): z = rng.uniform(.82, 1.44); R = np.interp(z, [.8, .96, 1.3, 1.44], [.1, .42, .64, .64]); a, r = rng.uniform(0, TAU), R * math.sqrt(rng.random()); ms.append(tf(ball(rng.uniform(.008, .024), nu=8, nv=6), None, (r * math.cos(a), r * math.sin(a), z)))
    put(M, cat(ms), 'cglass', '#ffffff'); cs = ['#ff5f8f', '#7fd0ff', '#ffe06a', '#8fe0a0']
    for c in cs: put(M, cat([tf(rbox(.05, .045, .04, .01, 1), rotm(*rng.uniform(0, 90, 3)), (lambda a, r: (r * math.cos(a), r * math.sin(a), 1.46))(rng.uniform(0, TAU), .6 * math.sqrt(rng.random()))) for _ in range(16)]), 'sugar', c)


# ---- 94-100 ----------------------------------------------------------------
@am('髮型師剪刀', 'snip', '喀嚓喀嚓', 'snip', 1.3, el=44, az=-20)
def _(M):
    for g, s, c in (('hingeA', -1, '#dfe4e8'), ('hingeB', 1, '#e9edf1')):
        z = s * .025; a = s * 9; bl = I(EX([(-.06, .0), (.07, .0), (.05, .8), (-.01, 1.15), (-.06, .8)], .02, .008).rot(-90, 0, 0), B(3, 3, 3, .01), .01); hd = U(CAP((.0, .05, 0), (.13, -.5, 0), .055, .045), T(.18, .04).sq(1, 1.25, 1).at(.22, -.78, 0), CAP((.36, -.95, 0), (.46, -1.12, 0), .03, .022) if s > 0 else S(.03, .22, -.78, 9), k=.05); f = U(bl, hd, k=.04); f = F(lambda P, w, f=f, s=s: f(P * np.array([s, 1, 1], np.float32), w)) if 1 else f
        M.pivots[g] = dict(at=[0., 0., .1], axis=[0., 0., 1.], ang=float(-s * .3)); field(M, f.rot(0, 0, s * 13).at(0, 0, .1 + z).c(c), 'metal', 110, g); 
    put(M, lathe([(0, .05), (.05, .045), (.06, .02), (.06, -.06), (0, -.06)], 32), 'gold', '#f1cf8a', (0, 0, .14)); put(M, rbox(1.7, 2.7, .06, .03), 'leather', '#8a5a44', (0, 0, -.03))


@am('理髮電推剪', 'clipper', '開啟推剪', 'hum', .9, el=30, az=24)
def _(M):
    f = U(CAP((0, -.9, 0), (0, .5, .03), .24, .27).sq(1, 1, .72), B(.27, .16, .12, .06, 0, .72, .05), k=.12); field(M, f.c(lambda P: mixc('#26272b', '#c9a25a', sstep(.5, .54, P[:, 1]))), 'matte', 92); put(M, cat([tf(rbox(.03, .2, .03, .005, 1), rotm(10, 0, 0), (-.24 + i * .032, .94, .08)) for i in range(16)] + [tf(rbox(.54, .1, .035, .01), None, (0, .86, .08))]), 'metal', '#e3e7eb'); btn(M, 0, rbox(.14, .26, .06, .03), 'rubber', '#e0453f', (0, -.1, .19), travel=.03); put(M, tube(curve3([(0, -1.1, 0), (0, -1.35, -.05), (.3, -1.5, -.12), (.7, -1.4, -.12)], 8), .03, 8), 'rubber', '#1d1e22'); put(M, cat([tf(rbox(.3, .02, .02, .008, 1), None, (0, -.6 + i * .06, .165)) for i in range(5)]), 'matte', '#3a3b40')


@am('頭皮按摩爪', 'claw', '張開爪子', 'brush', 1.1, el=10)
def _(M):
    L(M, [(0, 1.3), (.07, 1.3), (.09, 1.36), (.075, 1.9), (.06, 1.98), (0, 2.0)], 'lacquer', '#d88a9a', 40, 3); L(M, [(0, 1.18), (.075, 1.2), (.085, 1.26), (.075, 1.32), (0, 1.32)], 'metal', '#e9edf1'); n = 12
    for i in range(n):
        a = i * TAU / n; R = .62 if i % 2 else .42; c = curve3([(0.03 * math.cos(a), .03 * math.sin(a), 1.22), (R * .7 * math.cos(a), R * .7 * math.sin(a), 1.02), (R * 1.1 * math.cos(a), R * 1.1 * math.sin(a), .55), (R * .9 * math.cos(a), R * .9 * math.sin(a), .12 if i % 2 else .02)], 8); t = np.linspace(0, 1, len(c)); m = tube(c, .013, 8); nn = len(m[0]) // 8; b = np.concatenate([np.zeros(4), t, np.ones(4)])[:nn]; M.part(m, 'metal', '#e8b8a0', 'bris', {'_bend': np.repeat(b, 8) ** 1.5}); q = ball(.035, nu=14, nv=10); q = tf(q, None, c[-1]); M.part(q, 'rubber', '#ffffff', 'bris', {'_bend': np.ones(len(q[0]))})


@am('玉石按摩滾輪', 'jade', '滾動玉石', 'spin', 1.2, el=30, az=-24)
def _(M):
    R = rotm(0, 0, 0); mj = lambda V: mixc('#8fc4a0', '#d5ecd8', np.clip(.5 + .8 * fbm(V, 3, 3, 5), 0, 1)); L(M, [(0, -.5), (.07, -.5), (.09, -.4), (.075, 0), (.09, .4), (.07, .5), (0, .5)], 'gel', mj, 48, 4, at=(0, 0, .3), R=rotm(90, 0, 0)); 
    for s, w, r in ((1, .3, .17), (-1, .17, .1)):
        y = -s * .86; g = 'spin' if s > 0 else 'spinB'; M.pivots[g] = dict(at=[0., float(y), .3], axis=[1., 0., 0.]); put(M, tf(lathe([(0, -w), (r * .7, -w), (r, -w * .8), (r * 1.05, 0), (r, w * .8), (r * .7, w), (0, w)], 60, 3), rotm(0, 90, 0)), 'gel', mj, (0, y, .3), grp=g); f = w + .06; put(M, tube(curve3([(0, -s * .48, .3), (0, -s * .56, .3), (f * .8, -s * .6, .3), (f, -s * .72, .3), (f, y, .3)], 7), .02, 10), 'gold', '#e8c87a'); put(M, tube(curve3([(0, -s * .56, .3), (-f * .8, -s * .6, .3), (-f, -s * .72, .3), (-f, y, .3)], 7), .02, 10), 'gold', '#e8c87a'); put(M, tube([(-f, y, .3), (f, y, .3)], .016, 8), 'gold', '#e8c87a')


@am('磁力巴克球', 'magnet', '喀喀吸附', 'press', 1.6, el=26, az=20)
def _(M):
    k = 0; b = ball(.17, nu=26, nv=18); cs = ['#e9edf1', '#f1cf8a', '#e8b8a0']; pts = [(x, y, z) for z in range(4) for y in range(4) for x in range(4)]
    for (x, y, z) in pts: d = np.array([x - 1.5, y - 1.5, z - 1.5]); btn(M, k, b, 'metal', cs[(x + y + z) % 3], (d[0] * .335, d[1] * .335, .17 + z * .335), tuple(-d / np.linalg.norm(d)), .05); k += 1


@am('枯山水沙盤', 'rake', '耙出紋路', 'scrape', .9, el=42, az=-16)
def _(M):
    st_ = [(-.42, .18, .26, .2), (.5, -.2, .18, .13), (.36, .36, .11, .08)]; n = 230; x, y = np.meshgrid(np.linspace(-.98, .98, n), np.linspace(-.68, .68, 160), indexing='ij'); d = np.min([np.hypot(x - a, (y - b) * r / r2) - r for a, b, r, r2 in st_], 0); near = sstep(.34, .28, d); h = .012 * (np.cos(d * 95) * near + np.cos(y * 95) * (1 - near)) * sstep(-.02, .02, d); G = np.stack([x, y, .1 + h], -1); m = grid_mesh(G); m = m if m[1][99][2] > 0 else (m[0], -m[1], m[2][:, ::-1]); M.part(m, 'sand', '#f1e9da', 'body')
    for a, b, r, r2 in st_: field(M, E(r * .98, r2 * .98, r * .7, a, b, .12).dsp(ns(5, .02)).c(lambda P: mixc('#5f666a', '#8d9598', np.clip(.5 + .7 * noise(P, 7), 0, 1))), 'stone', 48)
    for s in (-1, 1): put(M, rbox(2.16, .08, .24, .025), 'wood', wd('#6a4228', '#4a2a16'), (0, s * .74, .08)); put(M, rbox(.08, 1.5, .24, .025), 'wood', wd('#6a4228', '#4a2a16', 1), (s * 1.04, 0, .08))
    put(M, rbox(2.1, 1.5, .04, .01), 'wood', '#4a2a16', (0, 0, -.02)); R = rotm(0, 0, 24); at = np.array([.02, -.42, .2]); put(M, tube([(0, 0, .0), (.95, 0, .22)], .02, 8), 'wood', wd('#d9b17c', '#b98a52'), at, R); put(M, rbox(.05, .34, .04, .012), 'wood', '#d9b17c', at, R); put(M, cat([tf(tube([(0, 0, 0), (-.02, 0, -.11)], .011, 6), None, (0, -.14 + i * .056, 0)) for i in range(6)]), 'wood', '#d9b17c', at, R); leafs(M, [((-.36, .2, .3), 60, 0, 30, .16, .07, .03)], col='#c9502c', grp='body')


@am('木刻青蛙刮胡', 'guiro', '棒子刮過蛙背', 'scrape', 1., el=20, az=-32)
def _(M):
    rg = lambda P: .035 * (((P[:, 1] + .1) * 7.5) % 1) * sstep(.3, .5, P[:, 2]) * sstep(-.3, -.18, P[:, 1]) * sstep(.82, .7, P[:, 1]) * sstep(.42, .3, np.abs(P[:, 0])); f = U(E(.56, .86, .46, 0, .12, .34), E(.44, .4, .34, 0, -.6, .42), *[S(.14, s * .24, -.66, .74) for s in (-1, 1)], *[CAP((s * .5, .5, .2), (s * .72, .16, .06), .16, .1) for s in (-1, 1)], *[CAP((s * .38, -.4, .2), (s * .56, -.76, .04), .11, .08) for s in (-1, 1)], k=.08); f = X(f, B(.4, .4, .03, .025, 0, -.95, .34).c('#4a2a16'), *[CY(.13, .2, .02, 0, .1, 0)], k=.03).dsp(rg); field(M, FLATB(f, .0).c(wd('#a8743c', '#6f4520', 1)), 'wood', 116, 'body', True)
    for s in (-1, 1): put(M, ball(.05), 'ink', '#1a120c', (s * .27, -.77, .79))
    mallet(M, (.2, -.1, 1.02), (-.75, .75, .98), .06, '#7a4a24', 'wood')


@am('十三檔算盤', 'abacus', '撥算珠', 'press', 1.3, el=40, az=-12)
def _(M):
    for y in (-.62, .62): put(M, rbox(2.1, .1, .22, .03), 'lacquer', '#4a2418', (0, y, .11))
    for x in (-1.0, 1.0): put(M, rbox(.1, 1.34, .22, .03), 'lacquer', '#4a2418', (x, 0, .11))
    put(M, rbox(1.96, .06, .16, .02), 'lacquer', '#4a2418', (0, .26, .11)); k = 0; b = lathe([(0, -.055), (.05, -.055), (.115, -.008), (.115, .008), (.05, .055), (0, .055)], 26)
    b = tf(b, rotm(90, 0, 0)); b = flatten(b[0], None, b[2]) if 0 else b
    for i in range(11):
        x = -.82 + i * .164; s = .66; put(M, tube([(x, -.6, .11), (x, .6, .11)], .012, 8), 'wood', '#d9b17c'); btn(M, k, b, 'wood', wd('#b5713a', '#7f4a22', 1), (x, .5 if i % 3 else .37, .11), (0, -1 if i % 3 else 1, 0), .11); k += 1
        for j in range(4): up = j < (i * 7 % 5); btn(M, k, b, 'wood', wd('#b5713a', '#7f4a22', 1), (x, (.14 - j * .115) if up else (-.16 - j * .115 + .0), .11), (0, 1 if not up else -1, 0), .09); k += 1


@am('撲克牌洗牌', 'cards', '唰一聲洗牌', 'scrape', 1., el=36, az=14)
def _(M):
    c = lambda i: ('#fffdf8', '#f4eee2')[i % 2]; cd = prism([(sx * .42 + dx, sy * .6 + dy) for sx, sy, dx, dy in ((-1, -1, .06, 0), (1, -1, -.06, 0), (1, -1, 0, .06), (1, 1, 0, -.06), (1, 1, -.06, 0), (-1, 1, .06, 0), (-1, 1, 0, -.06), (-1, -1, 0, .06))], .012, .002, 1); cd2 = [cd]
    for i in range(26): put(M, cd, 'paper', c(i), (-.72 + M.rng.normal(0, .008), .1 + M.rng.normal(0, .008), .01 + i * .014), rotm(0, 0, M.rng.normal(0, .8)))
    put(M, cat([tf(prism(ngon2(4, .05), .002, 0), None, (-.72 - .28 + i * .112, .1 - .46 + j * .115, .378)) for i in range(6) for j in range(9)]), 'paper', '#c9303c')
    for i in range(9):
        a = 34 - i * 9; R = rotm(0, 0, a); p = np.array([.55, -.75, .02 + i * .016]); q = p + R @ np.array([0, .8, 0]); put(M, cd, 'paper', '#fffdf8', q, R); red = i % 2; put(M, text_mesh('A23456789'[i], .13, .001), 'matte', '#c9202c' if red else '#1d1d20', q + R @ np.array([-.31, .46, .008]), R); put(M, tf(prism(heart2(.05), .003, 0, 1), None) if red else prism(ngon2(4, .06), .003, 0, 1), 'matte', '#c9202c' if red else '#1d1d20', q + R @ np.array([-.31, .33, .008]), R)
        if i == 8: put(M, prism(heart2(.17), .003, 0, 1), 'matte', '#c9202c', q + R @ np.array([.02, 0, .008]), R)


@am('雙色翻轉亮片', 'sequin', '手指劃過翻色', 'brush', 1.3, el=48, az=0)
def _(M):
    field(M, B(.98, .74, .1, .09), 'fabric', 50); d = lathe([(0, .004), (.06, .003), (.064, 0), (.06, -.003), (0, -.004)], 16); Vs = []
    for r in range(24):
        for c in range(30):
            x, y = -.92 + c * .063 + (.031 if r % 2 else 0), -.66 + r * .057
            if abs(x) > .94: continue
            hd = _poly(np.array([x]), np.array([y]), heart2(.46))[0]; m = tf(d, rotm(16 if hd > 0 else -16, 0, 0), (x, y, .112)); M.part(m, 'metal', '#e8a8c8' if hd > 0 else '#8fd0e8', 'bris', {'_bend': np.full(len(m[0]), .35)})


@am('薄荷糖鐵盒', 'tin', '搖一搖、掀蓋', 'shake', 1.3, el=34, az=-22)
def _(M):
    o = [(sx * (.82 - .16) + .16 * math.cos(a), sy * (.52 - .16) + .16 * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, HPI), (-1, -1, PI), (1, -1, 3 * HPI)) for a in np.linspace(a0, a0 + HPI, 8)]; ou, iN = prism(o, .3, .02, 3), prism([(x * .96, y * .94) for x, y in o], .3, .01, 2); put(M, boolean(tf(ou, None, (0, 0, .15)), tf(iN, None, (0, 0, .19))), 'metal', '#dfe5e8'); R = rotm(108, 0, 0); at = (0, .56, .32); put(M, prism(o, .06, .02, 3), 'metal', '#7fc4b4', np.array(at) + R @ np.array([0, .54, 0]), R); put(M, text_mesh('MINT', .3, .008, .004), 'metal', '#ffffff', np.array(at) + R @ np.array([0, .54, -.036]), R @ rotm(180, 0, 180) if 0 else R @ np.diag([-1., 1., -1.]))
    P = []; rng = M.rng; b = lathe([(0, .03), (.05, .03), (.075, .015), (.075, -.015), (.05, -.03), (0, -.03)], 22)
    for i in range(70): put(M, b, 'chalk', '#ffffff' if i % 5 else '#bfeade', (rng.uniform(-.68, .68), rng.uniform(-.38, .38), .1 + .12 * rng.random()), rotm(*rng.uniform(-40, 40, 3)))


@am('牛頓擺', 'cradle', '拉起一顆放手', 'press', 1.4, el=14, az=-22)
def _(M):
    put(M, rbox(1.7, 1.0, .12, .04), 'lacquer', '#2a2220', (0, 0, 0))
    for y in (-.38, .38): put(M, tube(curve3([(-.74, y, .05), (-.74, y, 1.0), (-.72, y, 1.36), (-.62, y, 1.42), (0, y, 1.42), (.62, y, 1.42), (.72, y, 1.36), (.74, y, 1.0), (.74, y, .05)], 7), .026, 12), 'metal', '#dfe3e7')
    for i in range(5): x = -.46 + i * .23; g = btn(M, i, ball(.114, nu=36, nv=24), 'metal', '#e9edf1', (x, 0, .42), (-1 if i < 3 else 1, 0, 0), .16 if i in (0, 4) else .02); put(M, cat([tube([(x, 0, .52), (x, s * .38, 1.42)], .005, 5) for s in (-1, 1)] + [tf(lathe([(0, 0), (.03, 0), (.03, .03), (0, .03)], 16), None, (x, 0, .52))]), 'metal', '#c3c8cd')
