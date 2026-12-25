from squish import leafs as _leafs, stem as _stem
ns = lambda f, a, s=0: (lambda P: noise(P, f, s) * a)
vz = lambda a, b, z0, z1: (lambda P: mixc(a, b, sstep(z0, z1, P[:, 2])))
sp = lambda a, b, f=3, k=.5, s=0: (lambda P: mixc(a, b, np.clip(k + .8 * noise(P, f, s), 0, 1)))
ang = lambda P: np.arctan2(P[:, 1], P[:, 0])
FLAT = lambda f, z, k=.1: I(f, B(4, 4, 2, .02, 0, 0, 2 + z), k)


def stick(M, a, b, r=.035, col='#e0bd8a'):
    M.part(tube([a, b], r, 10), 'wood', col, 'soft')


# ---- 糖殼與水果 ------------------------------------------------------------
@cr('草莓糖葫蘆', 'sugar', 10)
def _(M):
    b = RV(spline2([(0, -.42), (.2, -.32), (.42, .1), (.34, .32), (0, .38), (-.34, .32), (-.42, .1), (-.2, -.32)], 5), .02)
    f = U(*[b.at(0, 0, z) for z in (-.74, .0, .74)], k=.03)
    shell(M, f, 'sugar', '#ff5a64', .045, 60, .006, core=lambda V: mixc('#e2203a', '#ff8a86', .3 + .4 * noise(V, 5)), cmat='gloss', edge='#ffd0cc')
    stick(M, (0, 0, -1.7), (0, 0, 1.25)); sprinkle(M, ball(1, .018, .026, .01, 8, 5), 60, 'gloss', ['#ffe08a'], dist=.13)


@cr('小番茄糖葫蘆', 'sugar', 12, -10)
def _(M):
    shell(M, U(*[E(.36, .36, .33).at(0, 0, z) for z in (-.96, -.32, .32, .96)], k=.02), 'sugar', '#ff6a3d', .045, 64, .005, core='#d92a1c', cmat='gloss', edge='#ffd9b8'); stick(M, (0, 0, -1.8), (0, 0, 1.42))


@cr('葡萄糖串', 'sugar', 12, 8)
def _(M):
    shell(M, U(*[S(.35, .22 * (-1) ** i, 0, -.9 + i * .44) for i in range(5)], k=.02), 'sugar', lambda P: mixc('#9a6ad0', '#c3e07a', (np.round((P[:, 2] + .9) / .44) % 2)), .045, 66, .005, core=lambda V: mixc('#5a2f8a', '#8fb63a', (np.round((V[:, 2] + .9) / .44) % 2)), cmat='gel', edge='#f3e8ff'); stick(M, (0, 0, -1.7), (0, 0, 1.3))


@cr('焦糖蘋果', 'glaze', 12)
def _(M):
    f = X(E(.86, .86, .8), CAP((0, 0, 1.1), (0, 0, .6), .3, .06), k=.2)
    shell(M, f, 'glaze', vz('#8a3a0c', '#d9822b', -.6, .7), .06, 60, .008, core='#f7e6b8', edge='#e9a04a'); stick(M, (0, 0, .3), (.06, 0, 1.5), .06, '#e6c18e')
    sprinkle(M, rbox(.07, .05, .045, .012, 1), 120, 'crumb', ['#d9a86a', '#c08a4a', '#efd0a0'], lambda V, N: V[:, 2] < -.15, .09)


@cr('巧克力脆皮雪糕', 'choco', 10, 16)
def _(M):
    o = spline2([(-.5, -.8), (0, -.84), (.5, -.8), (.52, 0), (.5, .5), (.3, .82), (0, .9), (-.3, .82), (-.5, .5), (-.52, 0)], 5)
    shell(M, EX(o, .28, .18), 'choco', '#4a2414', .06, 54, .008, core='#fff4dc', cmat='mochi', edge='#6e3b22'); stick(M, (0, 0, -.8), (0, 0, -1.5), .085, '#e6c18e')
    sprinkle(M, rbox(.05, .035, .03, .01, 1), 90, 'crumb', ['#d9a86a', '#efd0a0'], None, .11)


@cr('草莓脆皮香蕉', 'choco', 14, 20)
def _(M):
    c = curve3([(-.95, 0, .42), (-.55, 0, -.1), (0, 0, -.3), (.55, 0, -.1), (.95, 0, .42)], 7); f = PATH(list(c), list(.3 * np.sqrt(np.sin(np.linspace(.12, .88, len(c)) * PI))))
    shell(M, f, 'choco', '#ff9fb4', .05, 58, .007, core='#fff3c4', edge='#ffd3dc'); stick(M, (1.0, 0, .5), (1.35, 0, .95), .05)
    pts = [(x, 0) for x in np.linspace(-.8, .8, 60)]; B0 = M.B; M.B = f.grow(.055)
    for i, x in enumerate(np.linspace(-.8, .8, 17)):
        h = [M.hit((x + .05 * t, 3 * -1 * 1 + 0, z), (0, 1, 0)) for t in (0,) for z in ()]
    M.B = B0; sprinkle(M, tf(tube([(-.045, 0, 0), (.045, 0, 0)], .014, 8), None, (0, 0, .01)), 90, 'gloss', ['#ffffff', '#ffe066', '#7fd6ff', '#c79bff'], None, .1)


@cr('榛果金莎球', 'choco', 14)
def _(M):
    shell(M, S(.85).dsp(lambda P: .07 * (.6 - cells(P, 4.6, 2)[0])), 'choco', sp('#5a2d16', '#7a4322', 6), .07, 64, .012, core='#c8955c', edge='#8a5430')
    sprinkle(M, rbox(.09, .07, .06, .02, 1), 130, 'crumb', ['#d9a86a', '#c08a4a', '#8a5a34'], None, .1)


@cr('雙色巧克力蛋', 'choco', 8, 14)
def _(M):
    f = E(.68, .68, .92).warp(lambda P: P * np.stack([1 + .16 * P[:, 2], 1 + .16 * P[:, 2], 1 + 0 * P[:, 2]], 1))
    shell(M, f, 'choco', lambda P: mixc('#fff1da', '#5a2c17', sstep(-.02, .02, P[:, 2] + .12 * np.sin(5 * ang(P)))), .065, 58, .006, core='#ffc94a', cmat='gel', edge='#8a5230')


@cr('橘子糖葫蘆', 'sugar', 12, 0)
def _(M):
    sg = E(.62, .3, .34).bend(.5).dsp(ns(20, .006)); f = U(*[sg.rot(0, 0, 0).at(0, 0, z) for z in (-.68, .02, .72)], k=.02)
    shell(M, f, 'sugar', '#ffab3d', .045, 58, .005, core='#ff8a1c', cmat='gel', edge='#ffe6bd'); stick(M, (0, 0, -1.6), (0, 0, 1.25))


@cr('藍莓糖球', 'sugar', 14)
def _(M):
    f = X(S(.86), RV(star2(5, .34, .2), .02).at(0, 0, .95), k=.08); f = X(S(.86), CAP((0, 0, .9), (0, 0, 1.1), .2, .26), k=.08)
    shell(M, f, 'sugar', '#7d8fe0', .055, 60, .006, core='#2f3f86', cmat='gloss', edge='#e0e6ff')


# ---- 烘焙 -----------------------------------------------------------------
@cr('脆皮泡芙', 'crumb', 18)
def _(M):
    f = FLAT(U(E(.9, .9, .62), *[S(.32, .56 * math.cos(a), .56 * math.sin(a), .16) for a in np.arange(7) * TAU / 7], k=.18), -.42)
    shell(M, f, 'crumb', sp('#e0a04a', '#b36a24', 3), .07, 74, .03, core='#fff3cf', cmat='mochi', edge='#f3cf8a'); sprinkle(M, ball(.02, nu=6, nv=4), 160, 'powder', ['#ffffff'], lambda V, N: N[:, 2] > .3, .06)


@cr('焦糖烤布蕾', 'sugar', 32)
def _(M):
    shell(M, CY(.8, .16, .08, 0, 0, .1), 'sugar', sp('#c9701a', '#5a2408', 2.6, .4), .05, 70, .012, core='#ffe08a', cmat='gel', edge='#f0a040')
    M.part(lathe([(0, -.4), (.72, -.4), (.8, -.36), (.98, .12), (1.02, .16), (1.0, .2), (.94, .18), (.84, .02), (.7, -.2), (0, -.2)], 90), 'ceramic', lambda V: mixc('#fffaf4', '#e8ddd0', .5 + .5 * np.cos(np.arctan2(V[:, 1], V[:, 0]) * 40)), 'soft')


@cr('波爾多可麗露', 'glaze', 14)
def _(M):
    f = RV([(0, -.72), (.66, -.72), (.72, -.62), (.52, .66), (.36, .66), (.26, .5), (0, .46)], .05).dsp(lambda P: .06 * np.abs(np.cos(ang(P) * 6)) ** .7)
    shell(M, f, 'glaze', vz('#4a1f0a', '#8a4a1c', -.6, .7), .055, 62, .01, core='#ffd98a', cmat='sponge', edge='#b87432', res=92)


@cr('法國長棍', 'crumb', 26, 24)
def _(M):
    f = FLAT(CAP((-1.1, 0, 0), (1.1, 0, 0), .34).dsp(lambda P: -.07 * np.exp(-(((P[:, 0] + .5 * P[:, 1]) * 1.9 % 1 - .5) / .13) ** 2) * sstep(.1, .3, P[:, 2])), -.24)
    shell(M, f, 'crumb', lambda P: mixc('#c67a2c', '#f7dfae', np.exp(-(((P[:, 0] + .5 * P[:, 1]) * 1.9 % 1 - .5) / .14) ** 2) * sstep(.1, .3, P[:, 2])), .05, 80, .015, core='#fff2d6', cmat='sponge', edge='#f3d8a0')


@cr('麻花捲', 'glaze', 24, 20)
def _(M):
    t = np.linspace(-1, 1, 40); st = [PATH([(x, .17 * math.cos(x * 7 + p) * (1 - .3 * abs(x) ** 4), .17 * math.sin(x * 7 + p)) for x in t], list(.2 * (1 - .45 * np.abs(t) ** 4))) for p in (0, PI)]
    shell(M, U(*st, k=.03), 'glaze', sp('#c77a2a', '#8f4c12', 3), .05, 84, .012, core='#ffe9b8', cmat='sponge', edge='#edc27a', res=96); sprinkle(M, ball(1, .02, .02, .034, 8, 6), 110, 'matte', ['#fff0c8', '#f2dcae'], lambda V, N: N[:, 2] > 0, .09)


@cr('千層蝴蝶酥', 'sugar', 20, 0)
def _(M):
    c = [(.42 * math.cos(a) * (1 - a / 14) + .46, 0, .42 * math.sin(a) * (1 - a / 14) + .18) for a in np.linspace(-2.2, 7, 44)]; h = PATH(c + [], .17)
    h = PATH([(0, 0, -.72), (.1, 0, -.4)] + [(.44 - .40 * math.cos(a) * (1 - a / 13), 0, .1 + .44 * math.sin(a) * (1 - a / 13)) for a in np.linspace(-.6, 7.2, 40)], .13).mx()
    f = I(h.sq(1, 1.5, 1), B(2, .22, 2, .06), .05).dsp(lambda P: .012 * np.sin(np.abs(P[:, 1]) * 90))
    shell(M, f, 'glaze', sp('#e0a040', '#b0641c', 3), .045, 76, .01, core='#ffeab8', cmat='sponge', edge='#f7d490', res=96)


@cr('貝殼瑪德蓮', 'crumb', 26, 0)
def _(M):
    f = E(.68, .34, .92).warp(lambda P: P * np.stack([1 - .3 * P[:, 2], 1 + 0 * P[:, 2], 1 + 0 * P[:, 2]], 1)).dsp(lambda P: .05 * np.cos(np.arctan2(P[:, 0], P[:, 2] + 1.15) * 24) * sstep(.05, -.1, P[:, 1])).rot(-62, 0, 0)
    f = E(.68, .34, .92).warp(lambda P: P * np.stack([1 + .3 * P[:, 2], 1 + 0 * P[:, 2], 1 + 0 * P[:, 2]], 1)).dsp(lambda P: .045 * np.cos(np.arctan2(P[:, 0], P[:, 2] - 1.35) * 22) * sstep(.05, -.12, P[:, 1])).rot(-16, 0, 0)
    shell(M, f, 'crumb', vz('#b8712a', '#f0c06a', -.9, .5), .05, 62, .01, core='#ffeeba', cmat='sponge', edge='#f7dc9e', res=96)


@cr('蛋白霜之吻', 'chalk', 12)
def _(M):
    f = FLAT(RV([(0, -.6), (.8, -.6), (.86, -.42), (.6, .0), (.34, .4), (.1, .78), (0, .98)], .05).dsp(lambda P: .075 * np.cos(ang(P) * 8 + P[:, 2] * 4.5)), -.56)
    shell(M, f, 'chalk', lambda P: mixc('#fff7f2', '#ffb3c6', sstep(.2, 1, np.cos(ang(P) * 8 + P[:, 2] * 4.5))), .055, 70, .006, core='#ffd2dc', edge='#ffffff', res=94)


@cr('廣式月餅', 'glaze', 34)
def _(M):
    def h(P):
        a, r = ang(P), np.hypot(P[:, 0], P[:, 1]); t = sstep(.24, .3, P[:, 2])
        return .05 * np.cos(a * 16) * sstep(.7, .84, r) * (1 - t) + t * .06 * np.clip(sstep(.045, .01, np.abs(r - .6)) + sstep(.05, .01, np.abs(r - .3 - .1 * np.cos(6 * a))) + sstep(.07, .03, r) + sstep(.3, .1, np.abs(np.sin(a * 6))) * sstep(.45, .47, r) * sstep(.55, .53, r), 0, 1)
    shell(M, CY(.88, .36, .08).dsp(h), 'glaze', lambda P: mixc('#a85a18', '#e8a84a', np.clip(h(P) * 16, 0, 1)), .055, 66, .004, core='#7a2f24', edge='#e0a45c', res=104)


@cr('土鳳梨酥', 'crumb', 24, 28)
def _(M):
    shell(M, B(.95, .66, .42, .09).dsp(lambda P: -.014 * sstep(.85, 1, np.cos(P[:, 0] * 14)) * sstep(.38, .42, P[:, 2])), 'crumb', sp('#e9b85c', '#c98a34', 2), .085, 58, .018, core='#e89a1c', cmat='gel', edge='#ffe0a0')


@cr('芝麻蛋黃酥', 'glaze', 18)
def _(M):
    shell(M, FLAT(E(.9, .9, .74), -.56), 'glaze', vz('#e8b45a', '#c4701a', -.3, .7), .06, 66, .008, core='#7a2f2a', edge='#ffe2a8'); sprinkle(M, ball(1, .02, .02, .034, 8, 6), 46, 'matte', ['#1d1814'], lambda V, N: (np.hypot(V[:, 0], V[:, 1]) < .32) & (V[:, 2] > .4), .055)


@cr('威化甜筒', 'crumb', 10, 0)
def _(M):
    a = lambda P: ang(P) * 14 / TAU
    h = lambda P: -.03 * np.maximum(sstep(.16, .04, np.abs((a(P) + P[:, 2] * 5) % 1 - .5)), sstep(.16, .04, np.abs((a(P) - P[:, 2] * 5) % 1 - .5)))
    shell(M, RV([(0, -1.0), (.06, -1.0), (.66, .62), (.6, .7), (0, .7)], .03).dsp(h), 'crumb', lambda P: mixc('#e6a850', '#a8641e', np.clip(-h(P) * 30, 0, 1)), .05, 76, .006, core='#ffb7c6', edge='#f5cf8c', res=100)
    V, N, C, T3 = mesh_field(U(*[E(.56 - .13 * i, .56 - .13 * i, .2, .03 * i, 0, .82 + .22 * i) for i in range(4)], k=.05).c('#ffb7c6'), 60); M.part((V, N, T3), 'mochi', C, 'soft')


# ---- 炸物 -----------------------------------------------------------------
fry = lambda f, a=.05, s=0: f.dsp(lambda P: a * noise(P, 7, s) + a * .7 * noise(P, 16, s + 3) + a * .3 * noise(P, 34, s + 5))


@cr('酥炸雞腿', 'crumb', 18, 24)
def _(M):
    shell(M, fry(U(E(.56, .5, .5, -.3, 0, .05), CAP((0, 0, 0), (.75, 0, -.12), .36, .16), k=.15)), 'crumb', sp('#d98a2e', '#a3561a', 4), .075, 80, .03, core='#fff0dc', edge='#f2c987', res=92)
    M.part(cat([tube([(.75, 0, -.12), (1.25, 0, -.2)], .09, 16), tf(ball(.12), None, (1.28, .07, -.2)), tf(ball(.12), None, (1.28, -.07, -.2))]), 'ceramic', '#fff6e6', 'soft')


@cr('金黃可樂餅', 'crumb', 24, 14)
def _(M):
    shell(M, fry(E(.95, .64, .42), .03, 4), 'crumb', sp('#e8a83c', '#c47a20', 5), .07, 70, .03, core='#ffe9b0', cmat='sponge', edge='#ffd88a'); sprinkle(M, rbox(.07, .025, .02, .006, 1), 220, 'crumb', ['#f2bd58', '#d9952f'], None, .07)


@cr('炸蝦天婦羅', 'crumb', 20, 22)
def _(M):
    c = curve3([(-.95, 0, .1), (-.4, 0, -.1), (.2, 0, -.05), (.75, 0, .22)], 8); f = fry(PATH(list(c), list(np.linspace(.2, .33, len(c)))), .07, 6)
    shell(M, f, 'crumb', sp('#ffe2a0', '#e8b04a', 4), .06, 84, .03, core=lambda V: mixc('#ffb08a', '#fff0e4', sstep(-.3, .6, np.sin(V[:, 0] * 14))), edge='#fff0c8', res=96)
    for s in (-1, 1): _leafs(M, [((-1.05, 0, .12), 0, -78 + s * 6, s * 22, .5, .15, .03)], 'gloss', '#f0582e')


@cr('黃金雞塊', 'crumb', 30, 10)
def _(M):
    shell(M, fry(U(E(.7, .5, .3, -.2, 0, 0), E(.45, .5, .28, .45, .08, 0), S(.3, .1, -.3, 0), k=.15), .03, 9), 'crumb', sp('#dc9a38', '#b8701e', 5), .06, 66, .025, core='#fff6e4', cmat='sponge', edge='#f5d08a')


@cr('起司熱狗棒', 'crumb', 12, 10)
def _(M):
    shell(M, fry(CAP((0, 0, -.6), (0, 0, .7), .42), .035, 12), 'crumb', sp('#d98e2c', '#a85e18', 4), .08, 78, .025, core='#ffd34a', cmat='gel', edge='#f7cf80'); stick(M, (0, 0, -1.0), (0, 0, -1.7), .05); sprinkle(M, rbox(.12, .12, .1, .02, 1), 60, 'crumb', ['#f2c05c', '#e0a03c'], None, .2)


@cr('洋蔥圈', 'crumb', 42, 0)
def _(M):
    shell(M, fry(T(.68, .24).sq(1, 1, 1.1), .035, 15), 'crumb', sp('#e6a63c', '#bf7a22', 5), .06, 76, .025, core='#fdf6e8', cmat='gel', edge='#ffdf9c', res=96)


@cr('炸湯圓', 'crumb', 22, 0)
def _(M):
    shell(M, U(*[S(.45, *p) for p in ((-.46, -.2, 0), (.46, -.2, 0), (0, .55, 0), (0, .02, .66))], k=.015), 'crumb', sp('#edc06a', '#cf8f34', 3), .055, 84, .012, core='#fffaf4', edge='#fff0c4', res=96)


# ---- 堅果種子 --------------------------------------------------------------
@cr('大核桃', 'wood', 14)
def _(M):
    f = E(.82, .78, .88).dsp(lambda P: .06 * fbm(P * [2.4, 2.4, 1.2], 1.6, 3, 5) + .07 * np.exp(-(P[:, 1] / .06) ** 2))
    shell(M, f, 'wood', lambda P: mixc('#8a5a30', '#c79a62', np.clip(.5 + 1.2 * fbm(P * [2.4, 2.4, 1.2], 1.6, 3, 5), 0, 1)), .085, 52, .012, core='#e0b57c', edge='#d9b27c')


@cr('落花生', 'crumb', 16, 14)
def _(M):
    f = U(E(.5, .46, .52, 0, 0, -.44), E(.44, .42, .46, .04, 0, .46), k=.22).dsp(lambda P: .028 * np.cos(ang(P) * 9) + .03 * np.cos(P[:, 2] * 24))
    shell(M, f, 'bisque', lambda P: mixc('#c7935a', '#f0d2a0', .5 + .5 * np.cos(ang(P) * 9) * np.cos(P[:, 2] * 24)), .055, 62, .01, core='#a84a32', edge='#f7e2bd', res=94)


@cr('夏威夷豆', 'wood', 14)
def _(M):
    shell(M, S(.88).dsp(ns(5, .008)), 'lacquer', sp('#7a4422', '#a8693a', 3), .1, 40, .004, core='#fff4dc', cmat='silicone', edge='#e8cf9f')


@cr('開心果', 'eggshell', 12, 24)
def _(M):
    f = E(.6, .56, .9).warp(lambda P: P * np.stack([1 + .22 * P[:, 2], 1 + .22 * P[:, 2], 1 + 0 * P[:, 2]], 1)); f = X(f, B(.09, .8, .7, .06, 0, -.35, .75), k=.06)
    shell(M, f, 'eggshell', vz('#e6cfa4', '#fff0d2', -.8, .6), .06, 50, .006, core='#9fbf4a', edge='#fff6e2')


@cr('杏仁果', 'wood', 14, 18)
def _(M):
    f = E(.62, .4, .95).warp(lambda P: P * np.stack([1 + .34 * P[:, 2], 1 + .2 * P[:, 2], 1 + 0 * P[:, 2]], 1)).dsp(lambda P: .02 * np.cos(np.arctan2(P[:, 0], P[:, 2] + 1.6) * 60))
    shell(M, f, 'wood', sp('#a8622e', '#7a4018', 5), .05, 54, .012, core='#fff1d8', edge='#e8c79a')


@cr('糖炒栗子', 'lacquer', 16)
def _(M):
    f = FLAT(U(E(.9, .74, .72), CAP((0, 0, .5), (0, 0, .96), .3, .04), k=.2), -.6)
    shell(M, f, 'lacquer', lambda P: mixc('#d9b080', '#5a2814', sstep(-.42, -.3, P[:, 2] + .04 * noise(P, 5))), .055, 48, .004, core='#ffd873', cmat='sponge', edge='#b8794a')


@cr('森林橡果', 'lacquer', 12)
def _(M):
    f = U(E(.6, .6, .8, 0, 0, -.1), CAP((0, 0, -.8), (0, 0, -1.02), .1, .03), k=.12)
    shell(M, f, 'lacquer', lambda P: mixc('#8a4e1c', '#c98a3c', .5 + .5 * np.cos(ang(P) * 18)), .05, 50, .004, core='#ffe6b0', edge='#eac48a')
    c = I(E(.72, .72, .62, 0, 0, .3), B(3, 3, 1, .02, 0, 0, 1.22), .05); V, N, C, T3 = mesh_field(U(c, CAP((0, 0, .85), (.05, 0, 1.2), .07, .06), k=.08).dsp(lambda P: .05 * (.5 - cells(P, 7, 3)[0])).c(sp('#6a4422', '#8f6236', 6)), 74); M.part((V, N, T3), 'wood', C, 'soft')


@cr('帶殼荔枝', 'skin', 16)
def _(M):
    shell(M, E(.84, .84, .88).dsp(lambda P: .085 * (.55 - cells(P, 6, 8)[0])), 'bisque', lambda P: mixc('#8f1f2c', '#e8584f', np.clip(1.2 - 1.7 * cells(P, 6, 8)[0], 0, 1)), .055, 60, .008, core='#fffafa', cmat='gel', edge='#ffd2c4', res=96); _stem(M, (0, 0, .82), .3, .035, .05)


@cr('龍眼', 'eggshell', 16)
def _(M):
    shell(M, S(.86), 'eggshell', sp('#c79a58', '#a87a3c', 7), .05, 54, .006, core='#efe9e0', cmat='gel', edge='#f3dcae'); _stem(M, (0, 0, .82), .34, .04, .08)


@cr('椰子殼', 'wood', 16)
def _(M):
    f = X(S(.88).dsp(lambda P: .03 * fbm(P * [1, 1, .16], 9, 2, 3)), *[S(.1, x, y, .86) for x, y in ((0, -.2), (.16, .08), (-.16, .08))], k=.03)
    shell(M, f, 'wood', lambda P: mixc('#5a3a22', '#9c7448', np.clip(.5 + fbm(P * [1, 1, .16], 9, 2, 3), 0, 1)), .1, 46, .014, core='#ffffff', cmat='silicone', edge='#c79f70')


@cr('山竹', 'skin', 18)
def _(M):
    shell(M, E(.88, .88, .78).dsp(ns(4, .012)), 'leather', sp('#4a1f3a', '#6e2f4e', 4), .11, 44, .006, core='#fffaf5', cmat='gel', edge='#d96a8a')
    for i in range(4): _leafs(M, [((0, 0, .76), 78, 0, i * 90 + 20, .55, .22, -.18)], col='#7d9a4a')
    _stem(M, (0, 0, .78), .26, .06, .03, '#7a6a3a')


# ---- 蛋 -------------------------------------------------------------------
egg = E(.7, .7, .92).warp(lambda P: P * np.stack([1 + .17 * P[:, 2], 1 + .17 * P[:, 2], 1 + 0 * P[:, 2]], 1))


@cr('恐龍蛋', 'eggshell', 10)
def _(M):
    shell(M, egg.dsp(lambda P: .02 * (.5 - cells(P, 3.2, 2)[0])), 'eggshell', lambda P: mixc('#e8dcb8', '#7f9a5a', sstep(.3, .22, cells(P, 2.6, 4)[0])), .075, 50, .012, core='#7fcf6a', cmat='silicone', edge='#fff8e0')


@cr('火龍蛋', 'glaze', 10)
def _(M):
    def sc(P):
        z = P[:, 2] * 5.5; r = np.floor(z); a = ang(P) * 11 / TAU + .5 * (r % 2); return z - r, np.abs(a % 1 - .5) * 2
    f = egg.dsp(lambda P: (lambda t, u: .07 * (1 - t) * sstep(1.0, .6, u * .8 + t * .6))(*sc(P)))
    shell(M, f, 'glaze', lambda P: (lambda t, u: mixc('#ff8a2a', '#8a1420', sstep(.0, .5, t + .4 * u)))(*sc(P)), .06, 58, .004, core='#ffb01f', cmat='gel', edge='#ff9d4a', res=100)


@cr('條紋彩蛋', 'eggshell', 10)
def _(M):
    cs = [lin(x) for x in ('#ff9fb2', '#fff6ea', '#8fd3e8', '#ffe07a', '#b8e0a0')]
    shell(M, egg, 'eggshell', lambda P: np.array(cs)[(np.floor((P[:, 2] + 1 + .06 * np.sin(ang(P) * 9)) * 4.2).astype(int)) % 5], .055, 58, .003, core='#fff0b8', edge='#ffffff', res=96)


@cr('波點彩蛋', 'eggshell', 10)
def _(M):
    shell(M, egg, 'eggshell', lambda P: mixc('#ffffff', '#8a78d6', sstep(.24, .27, cells(P, 3., 6, .4)[0])), .055, 58, .003, core='#ffc4dc', edge='#ffffff', res=96)


@cr('復古金蛋', 'gold', 10)
def _(M):
    shell(M, egg.dsp(lambda P: .02 * sstep(.8, 1, np.sin(ang(P) * 6 + P[:, 2] * 5)) + .02 * sstep(.8, 1, np.sin(ang(P) * 6 - P[:, 2] * 5))), 'gold', '#f0c250', .055, 56, .003, core='#fff4e0', edge='#ffe6a0', res=96)


@cr('知更鳥蛋巢', 'eggshell', 24)
def _(M):
    e = egg.sc(.5).rot(76, 0, 0); f = U(e.rot(0, 0, 20).at(-.34, -.12, .1), e.rot(0, 0, -30).at(.34, -.1, .1), e.rot(0, 0, 95).at(.0, .38, .12), k=.01)
    shell(M, f, 'eggshell', lambda P: mixc('#7fcfd6', '#4a6a5a', sstep(.17, .1, cells(P, 9, 2)[0])), .04, 66, .003, core='#fff0c0', edge='#eafcff', res=92)
    ms = []; 
    for i in range(150):
        a0 = M.rng.uniform(0, TAU); L = M.rng.uniform(.7, 1.5); R = M.rng.uniform(.78, 1.08); z = M.rng.uniform(-.36, .02) ; tl = M.rng.uniform(-.12, .12)
        ms.append(tube([(math.cos(a) * R * (1 + .05 * math.sin(3 * a + i)), math.sin(a) * R * (1 + .05 * math.cos(2 * a + i)), z + (R - .8) * .5 + tl * math.sin(a - a0)) for a in np.linspace(a0, a0 + L, 10)], M.rng.uniform(.012, .026), 6))
    M.part(cat(ms), 'wood', sp('#8a6540', '#c79c64', 6), 'soft'); M.part(lathe([(0, -.4), (.6, -.4), (.9, -.2), (.7, -.18), (0, -.26)], 40), 'wood', '#6e4e30', 'soft')


@cr('冰裂茶葉蛋', 'eggshell', 10, 0)
def _(M):
    f = egg; w = lambda P: (lambda c: c[1] - c[0])(cells(P, 3.6, 12))
    shell(M, f.dsp(lambda P: -.02 * sstep(.05, .0, w(P))), 'eggshell', lambda P: mixc('#3f1f10', '#c08a58', sstep(.0, .1, w(P))), .05, 78, .004, core=lambda V: mixc('#5a2c14', '#e8c49a', sstep(.0, .12, w(V))), cmat='gel', edge='#f0d0a8', res=96)


@cr('鴕鳥蛋', 'eggshell', 12, 0)
def _(M):
    shell(M, E(.86, .86, .96).dsp(lambda P: -.02 * sstep(.2, .08, cells(P, 9, 3)[0])), 'eggshell', '#f3e6cc', .1, 42, .003, core='#ffcf3a', cmat='gel', edge='#fffaf0')


# ---- 海洋 ------------------------------------------------------------------
def spiral(P, turns=2.6, grow=.21):
    r = np.hypot(P[:, 0], P[:, 2]) + 1e-6; a = np.arctan2(P[:, 2], P[:, 0]); return r, a


@cr('鸚鵡螺', 'ceramic', 10, 0)
def _(M):
    pts, rs = [], []
    for t in np.linspace(0, 1, 74):
        a = -t * TAU * 1.9 + .4; r = .86 * math.exp(-1.55 * t); pts.append((r * math.cos(a) * .72 + .0, 0, r * math.sin(a) * .72)); rs.append(.47 * math.exp(-1.45 * t))
    st = lambda P: sstep(.1, .7, np.sin(np.arctan2(P[:, 2], P[:, 0]) * 9 + 3 * np.hypot(P[:, 0], P[:, 2]))) * sstep(-.5, .3, P[:, 2] + .1 * noise(P, 4) + .5 * (np.arctan2(P[:, 2], P[:, 0]) > 0))
    shell(M, PATH(pts, rs), 'ceramic', lambda P: mixc('#fff3e2', '#c4562c', st(P)), .045, 62, .003, core='#ffd2c8', cmat='gel', edge='#ffffff', res=94)


@cr('珊瑚扇貝', 'ceramic', 14, 0)
def _(M):
    o = spline2([(-.2, -.86), (0, -.9), (.2, -.86), (.3, -.7), (.98, .1), (.82, .66), (.4, .9), (0, .96), (-.4, .9), (-.82, .66), (-.98, .1), (-.3, -.7)], 5); fa = lambda P: np.arctan2(P[:, 0], P[:, 2] + .95)
    f = PUFF(o, .36, .6).dsp(lambda P: .05 * np.cos(fa(P) * 15) * sstep(-.8, -.2, P[:, 2]))
    shell(M, f, 'ceramic', lambda P: mixc('#ff8a7a', '#fff0e2', np.clip(.5 + .5 * np.sin(np.hypot(P[:, 0], P[:, 2] + .95) * 16) * .7 + .25 * np.cos(fa(P) * 15), 0, 1)), .05, 60, .003, core='#ffe9dc', edge='#ffffff', res=98)


@cr('虎斑寶螺', 'glaze', 18, 14)
def _(M):
    f = X(FLAT(E(.94, .66, .62), -.3, .2), B(.8, .05, .3, .04, 0, 0, -.4), k=.08)
    shell(M, f, 'glaze', lambda P: mixc('#5a2f1c', '#ffe6c0', sstep(.18, .28, cells(P, 4.4, 5, .8)[0])), .055, 58, .003, core='#fff0f0', edge='#ffffff')


@cr('綠海膽殼', 'bisque', 24)
def _(M):
    f = X(E(.92, .92, .6), S(.13, 0, 0, .66), k=.06)
    d = lambda P: (np.abs(np.sin(ang(P) * 10)), np.abs(np.sin(P[:, 2] * 17)))
    shell(M, f, 'bisque', lambda P: mixc('#e9d9ee', '#7d9a86', .5 + .5 * np.cos(ang(P) * 10)), .045, 64, .002, core='#ff9a3a', cmat='gel', edge='#ffffff', res=88)
    sprinkle(M, ball(1, .034, .034, .026, 10, 6), 420, 'bisque', ['#f4eef0', '#dfe8dc'], lambda V, N: np.cos(ang(V) * 10) > .1, .072)


@cr('沙錢', 'chalk', 40)
def _(M):
    pet = lambda P: (lambda a, r: np.abs(r - .02 - .5 * np.abs(np.cos(a * 2.5 + PI / 4)) ** .8))(ang(P), np.hypot(P[:, 0], P[:, 1]))
    shell(M, E(.98, .98, .28).dsp(lambda P: -.018 * sstep(.04, .015, pet(P)) * sstep(0, .1, P[:, 2])), 'chalk', lambda P: mixc('#f6efe2', '#b8a68c', sstep(.045, .01, pet(P)) * sstep(0, .1, P[:, 2])), .055, 56, .004, core='#d8c8e8', edge='#ffffff', res=112)


@cr('大海螺', 'ceramic', 12, 10)
def _(M):
    t = np.linspace(0, 1, 86); a = t * TAU * 3.6; r = .5 * (1 - t) ** 1.05; c = [(r[i] * math.cos(a[i]) * .9, r[i] * math.sin(a[i]) * .9, -.5 + 1.45 * t[i] ** .8) for i in range(86)]
    f = U(PATH(c, list(.42 * (1 - t) ** .95 + .02)), CAP((.1, -.1, -.5), (.15, -.1, -1.05), .3, .08), k=.1)
    shell(M, f.dsp(lambda P: .016 * np.cos(P[:, 2] * 46)), 'ceramic', lambda P: mixc('#ffe8cf', '#d98a5a', np.clip(.5 + .5 * np.sin(P[:, 2] * 11 + ang(P)) + .2 * noise(P, 5), 0, 1)), .045, 72, .002, core='#ffb8b0', cmat='gel', edge='#ffffff', res=104)


@cr('腦珊瑚', 'bisque', 20)
def _(M):
    m = lambda P: np.sin(9 * fbm(P, 1.7, 2, 4) * 2.2)
    shell(M, FLAT(S(.92), -.5), 'bisque', lambda P: mixc('#d9775a', '#ffd9bc', sstep(-.3, .5, m(P))), .06, 62, .003, core='#9fe0d0', cmat='silicone', edge='#fff2e6', res=60) if 0 else shell(M, FLAT(S(.9).dsp(lambda P: .05 * sstep(-.4, .5, m(P))), -.5), 'bisque', lambda P: mixc('#d9775a', '#ffd9bc', sstep(-.3, .5, m(P))), .055, 62, .003, core='#9fe0d0', cmat='silicone', edge='#fff2e6', res=100)


# ---- 石膏與粉筆 ------------------------------------------------------------
PLA = '#f6f2ec'


@cr('石膏愛心', 'plaster', 8)
def _(M): shell(M, PUFF(heart2(1.), .42, .45), 'plaster', '#fbeef0', .065, 58, .008, core='#ff5f7f', edge='#ffffff')


@cr('石膏方塊', 'plaster', 24, 32)
def _(M): shell(M, B(.76, .76, .76, .07), 'plaster', PLA, .08, 56, .005, core='#ffb84a', edge='#ffffff')


@cr('石膏八面體', 'plaster', 12, 16)
def _(M):
    q = F(lambda P, w: ((np.abs(P).sum(1) - 1.02) * .577 - .05, None)); shell(M, q, 'plaster', '#dfe9f3', .065, 52, .004, core='#5fa0e8', edge='#ffffff', res=96)


@cr('石膏十二面體', 'plaster', 16, 10)
def _(M):
    g = (1 + 5 ** .5) / 2; v = np.array([(0, 1, g), (0, -1, g), (1, g, 0), (-1, g, 0), (g, 0, 1), (g, 0, -1)], np.float32); v /= np.linalg.norm(v[0])
    shell(M, F(lambda P, w: (np.abs(P @ v.T).max(1) - .82, None)).rot(8, 12, 0), 'plaster', '#efe3f7', .065, 58, .004, core='#a56de0', edge='#ffffff', res=96)


@cr('石膏圓環結', 'plaster', 22)
def _(M):
    t = np.linspace(0, TAU, 110); pt = [((.62 + .27 * math.cos(3 * a)) * math.cos(2 * a), (.62 + .27 * math.cos(3 * a)) * math.sin(2 * a), .3 * math.sin(3 * a)) for a in t]
    shell(M, PATH(pt, .165), 'plaster', '#f8f0e0', .04, 100, .004, core='#ff8a5a', edge='#ffffff', res=108)


@cr('石膏玫瑰', 'plaster', 30)
def _(M):
    ps = []
    for i in range(26):
        a = i * 2.4; r = .06 + .78 * (i / 26) ** .8; tl = 8 + 58 * (i / 26); s = .2 + .34 * (i / 26) ** .7
        ps.append(E(s, .055, s * .86).rot(-tl, 0, math.degrees(a) + 90).at(math.cos(a) * r * .8, math.sin(a) * r * .8, .34 - .52 * (i / 26) ** 1.5))
    shell(M, U(*ps, E(.5, .5, .4, 0, 0, -.2), k=.035), 'plaster', vz('#f7c3cb', '#fff3f2', -.5, .4), .035, 92, .003, core='#e8496a', edge='#ffffff', res=112)


@cr('石膏金字塔', 'sand', 16, 28)
def _(M):
    n = np.array([(.8, 0, .6), (-.8, 0, .6), (0, .8, .6), (0, -.8, .6)], np.float32) ; f = F(lambda P, w: (np.maximum((P @ n.T).max(1) - .52, -P[:, 2] - .62), None)).dsp(lambda P: -.02 * sstep(.85, 1, np.cos(P[:, 2] * 34)))
    shell(M, f, 'stone', sp('#e3c589', '#cfa964', 4), .075, 64, .008, core='#3a9ad0', edge='#fff0cc', res=100)


@cr('石膏圓柱', 'plaster', 16)
def _(M): shell(M, U(CY(.52, .74, .03).dsp(lambda P: -.045 * np.abs(np.cos(ang(P) * 9)) ** .5 * sstep(.66, .6, np.abs(P[:, 2]))), *[CY(.72, .1, .03, 0, 0, z) for z in (-.84, .84)], *[T(.58, .07).at(0, 0, z) for z in (-.7, .7)], k=.02), 'plaster', '#f4f1ea', .06, 70, .004, core='#8fd0c0', edge='#ffffff', res=104)


@cr('石膏星星', 'plaster', 8)
def _(M): shell(M, PUFF(spline2(star2(5, 1.08, .52), 3), .36, .32), 'plaster', '#fff6d8', .06, 60, .006, core='#ffc21f', edge='#ffffff')


@cr('石膏骰子', 'plaster', 24, 30)
def _(M):
    d = {'x': [(0, 0)], 'y': [(-.3, -.3), (.3, .3), (-.3, .3), (.3, -.3), (0, 0)], 'z': [(-.3, .3), (0, 0), (.3, -.3)]}
    hs = [S(.17, u, -.88, v).c('#2a2a30') for u, v in d['y']] + [S(.17, .88, u, v).c('#2a2a30') for u, v in d['z']] + [S(.24, 0, 0, .9).c('#d8343f')]
    shell(M, X(B(.76, .76, .76, .16).c('#fbfaf6'), *hs, k=.03), 'plaster', lambda P: np.where((np.abs(P).max(1) < .75)[:, None], np.where((P[:, 2] > .6)[:, None], lin('#d8343f'), lin('#2a2a30')), lin('#fbfaf6')), .06, 58, .003, core='#ff7a7a', edge='#ffffff', res=96)


@cr('石膏貓咪', 'plaster', 14)
def _(M):
    f = FLAT(U(E(.6, .56, .7, 0, .1, -.3), S(.52, 0, -.1, .46), *[CAP((s * .28, -.08, .8), (s * .36, -.06, 1.1), .17, .04) for s in (-1, 1)], *[E(.15, .2, .11, s * .2, -.5, -.86) for s in (-1, 1)], PATH([(.5, .3, -.8), (.8, -.1, -.86), (.55, -.55, -.88)], .11), k=.08), -.95)
    shell(M, f, 'plaster', '#f7f3ec', .05, 76, .005, core='#ffb36a', edge='#ffffff', res=98)
    M.B = f.grow(.05)
    for s in (-1, 1): deco(M, tube([(M.front(s * .2 + .08 * math.cos(a), .46 - .05 * math.sin(a))[0]) for a in np.linspace(0, PI, 9)], .016, 8), 'matte', '#5a4a44')
    deco(M, tf(ball(1), None, M.front(0, .36)[0], (.04, .025, .03)), 'matte', '#e88a90')


@cr('粉彩兔兔石膏', 'chalk', 12)
def _(M):
    f = FLAT(U(E(.62, .58, .66, 0, .05, -.34), S(.5, 0, -.08, .36), *[CAP((s * .2, 0, .74), (s * .28, .06, 1.24), .14, .12) for s in (-1, 1)], *[E(.16, .24, .12, s * .28, -.48, -.86) for s in (-1, 1)], S(.17, 0, .62, -.6), k=.08), -.94)
    shell(M, f, 'chalk', vz('#bcd9f2', '#ffd6e4', -.9, 1.1), .05, 76, .005, core='#fff2a8', edge='#ffffff', res=98); M.B = f.grow(.05)
    for s in (-1, 1): deco(M, tf(ball(1), None, M.front(s * .19, .4)[0], (.05, .03, .06)), 'ink', '#2a2024')
    deco(M, tf(ball(1), None, M.front(0, .3)[0], (.04, .025, .03)), 'matte', '#ff8fa4')


@cr('彩虹粉筆磚', 'chalk', 24, 30)
def _(M):
    cs = np.array([lin(x) for x in ('#ff9a9a', '#ffc98a', '#fff0a0', '#b8e8b0', '#a8d8f5', '#d3bcf2')]); shell(M, B(.98, .52, .6, .05), 'chalk', lambda P: cs[np.clip(((P[:, 0] + 1) * 3 + .06 * noise(P, 5)).astype(int), 0, 5)], .08, 66, .008, core='#ffffff', edge='#ffffff')


@cr('粉筆三明治球', 'chalk', 14)
def _(M): shell(M, S(.9), 'chalk', lambda P: np.array([lin(x) for x in ('#7fd0c4', '#ffffff', '#ff9fb8', '#ffe28a')])[np.floor((P[:, 2] + .3 * P[:, 0] + 2) * 5).astype(int) % 4], .08, 60, .01, core='#8f7be0', edge='#ffffff')


@cr('粉筆甜甜圈', 'chalk', 40)
def _(M): shell(M, T(.62, .32), 'chalk', lambda P: mixc('#ffd0dc', '#b7a4ee', sstep(-.2, .2, np.sin(ang(P) * 6 + P[:, 2] * 8))), .06, 70, .008, core='#fff4c4', edge='#ffffff', res=94)


@cr('粉筆蘑菇', 'chalk', 12)
def _(M): shell(M, U(FLAT(E(.92, .92, .78, 0, 0, .1), .05, .12), CAP((0, 0, .1), (0, 0, -.66), .32, .4), k=.06), 'chalk', lambda P: np.where((P[:, 2] > .04)[:, None], mixc('#ffffff', '#7fb8e8', sstep(.17, .2, cells(P, 2.9, 7, .7)[0])), lin('#fdf6ea')), .06, 70, .006, core='#ffb0a0', edge='#ffffff', res=98)


# ---- 蠟 --------------------------------------------------------------------
@cr('紅蠟起司輪', 'wax', 24, 10)
def _(M): shell(M, U(CY(.9, .34, .14), PATH([(-.3, -.9, .0), (.3, -.92, .02)], .04), k=.04), 'wax', '#c9202c', .06, 50, .004, core='#ffdf7a', cmat='silicone', edge='#e8584f')


@cr('蜂蠟方塊', 'wax', 26, 30)
def _(M): shell(M, B(.86, .86, .5, .08).dsp(lambda P: -.03 * sstep(.1, .02, (lambda c: c[1] - c[0])(cells(P * [1, 1, .001], 5, 3, .15))) * sstep(.44, .5, P[:, 2])), 'wax', sp('#f0b030', '#d9901c', 3), .06, 56, .004, core='#ffb300', cmat='gel', edge='#ffe08a', res=100)


@cr('蠟皮梨子', 'wax', 10)
def _(M): shell(M, U(E(.66, .66, .6, 0, 0, -.32), E(.36, .36, .44, .02, 0, .42), k=.28), 'wax', lambda P: mixc('#c8d060', '#f0b04a', np.clip(.4 + .5 * P[:, 0] + .3 * noise(P, 3), 0, 1)), .05, 56, .003, core='#fff6d8', edge='#f6f4c0'); _stem(M, (.02, 0, .8), .34, .035, .1)


@cr('蠟皮檸檬', 'wax', 14, 14)
def _(M): shell(M, U(E(.82, .62, .62), CAP((-.7, 0, 0), (-1.02, 0, 0), .2, .08), CAP((.7, 0, 0), (.96, 0, 0), .22, .1), k=.16).dsp(lambda P: -.014 * sstep(.24, .1, cells(P, 9, 5)[0])), 'wax', '#ffe13a', .055, 56, .003, core='#fff7b0', cmat='gel', edge='#fffbd6', res=92)


@cr('蠟燭淚柱', 'wax', 12)
def _(M):
    dr = [CAP((.5 * math.cos(a), .5 * math.sin(a), .62), (.54 * math.cos(a), .54 * math.sin(a), .62 - l), .08, .1) for a, l in ((4.2, .7), (4.9, 1.0), (5.5, .5), (3.5, .9), (.3, .8), (1.4, .6), (2.4, 1.1))]
    shell(M, X(U(CY(.52, .72, .06), T(.46, .08).at(0, 0, .66), *dr, k=.06), E(.34, .34, .14, 0, 0, .78), k=.06), 'wax', '#f6d9e4', .05, 66, .004, core='#c86a9a', edge='#fff0f6', res=94); M.part(tube(curve3([(0, 0, .6), (.01, 0, .85), (.05, 0, 1.02)], 5), .02, 8), 'matte', '#3a2e2a', 'soft')


@cr('火漆封印', 'wax', 40)
def _(M):
    hd = lambda P: _poly(P[:, 0], P[:, 1], heart2(.34)); r = lambda P: np.hypot(P[:, 0], P[:, 1])
    f = X(E(.92, .92, .26).dsp(lambda P: .07 * noise(P * [1, 1, .1], 2.2, 5) * sstep(.5, .8, r(P))), CY(.6, .2, .04, 0, 0, .3), k=.05).dsp(lambda P: .07 * sstep(.03, -.03, hd(P)) * sstep(0, .06, P[:, 2]))
    shell(M, f, 'wax', '#8f1f3a', .045, 56, .003, core='#ff9ab0', edge='#c9506a', res=104)


@cr('冰柱蠟筆', 'wax', 16, 24)
def _(M): shell(M, U(CY(.34, .8, .04, 0, 0, -.2), RV([(0, .5), (.24, .5), (.09, 1.02), (0, 1.02)], .02), k=.02).rot(0, 62, 0), 'wax', '#3a8fd0', .045, 54, .004, core='#9fd8ff', edge='#cfeaff', res=94)


# ---- 冰雪 ------------------------------------------------------------------
@cr('冰晶球', 'ice', 14)
def _(M): shell(M, S(.9).dsp(ns(3, .02)), 'ice', '#d8efff', .08, 54, .02, core='#5fb8f0', cmat='gel', edge='#ffffff')


@cr('冰磚玫瑰', 'ice', 22, 30)
def _(M): shell(M, B(.8, .8, .8, .12).dsp(ns(2.5, .02, 4)), 'ice', '#e6f6ff', .09, 50, .016, core='#ff7f9f', cmat='gel', edge='#ffffff')


@cr('南極冰山', 'ice', 14, 10)
def _(M):
    rng = np.random.default_rng(6); n = rng.normal(size=(17, 3)); n[:, 2] = np.abs(n[:, 2]) * .8 + .1; n /= np.linalg.norm(n, axis=1)[:, None]; n = n.astype(np.float32); d = rng.uniform(.5, .82, 17).astype(np.float32)
    shell(M, F(lambda P, w: (np.maximum((P @ n.T - d).max(1), -P[:, 2] - .5), None)), 'ice', vz('#8fd0f0', '#ffffff', -.5, .5), .07, 60, .014, core='#3f9fd8', cmat='gel', edge='#ffffff', res=98)


@cr('粉雪球', 'sand', 14)
def _(M): shell(M, S(.9).dsp(lambda P: .03 * noise(P, 6) + .016 * noise(P, 15)), 'powder', '#fbfdff', .1, 58, .02, core='#a8d8f5', edge='#ffffff')


@cr('小雪人', 'powder', 12)
def _(M):
    f = FLAT(U(S(.62, 0, 0, -.42), S(.44, 0, 0, .42), k=.08).dsp(ns(7, .014)), -.94); shell(M, f, 'powder', '#ffffff', .06, 72, .012, core='#9fd4f5', edge='#ffffff', res=94); M.B = f.grow(.06)
    for x, z in ((-.15, .5), (.15, .5), (0, -.16), (0, -.4), (0, -.64)): deco(M, tf(ball(1), None, M.front(x, z)[0], (.05, .035, .05)), 'ink', '#1f1b1e')
    deco(M, tf(lathe([(0, 0), (.07, .02), (.012, .4), (0, .41)], 14), rotm(90, 0, 0), (0, -.44, .4)), 'silicone', '#ff8a2a'); M.part(tube([(math.cos(a) * .42, math.sin(a) * .42, .08) for a in np.linspace(0, TAU, 50, endpoint=False)], .09, 14, True), 'fabric', '#d8404a', 'soft'); M.part(tube([(.24, -.42, .06), (.3, -.62, -.12), (.3, -.66, -.36)], .085, 14), 'fabric', '#d8404a', 'soft')
    for s in (-1, 1): M.part(cat([tube([(s * .58, 0, -.2), (s * 1.0, -.06, .14)], .03, 8), tube([(s * .86, -.04, .03), (s * 1.02, -.04, -.02)], .02, 8)]), 'wood', '#6a4a30', 'soft')


@cr('冰封愛心', 'ice', 8)
def _(M): shell(M, PUFF(heart2(1.), .44, .4).dsp(ns(3, .015, 8)), 'ice', '#e2f3ff', .075, 54, .014, core='#e8334f', cmat='gloss', edge='#ffffff')


# ---- 岩石與泥 --------------------------------------------------------------
@cr('隕石', 'stone', 16, 12)
def _(M): shell(M, S(.84).dsp(lambda P: .13 * fbm(P, 1.4, 3, 7) - .09 * sstep(.36, .1, cells(P, 1.8, 9)[0])), 'stone', sp('#4a4444', '#2e2a2c', 5), .085, 54, .018, core='#ff7a1f', cmat='gel', edge='#8a7a74')


@cr('月球', 'stone', 14, 0)
def _(M):
    cr_ = lambda P: sum((lambda c: -.05 * sstep(.36 * k, .22 * k, c) + .025 * np.exp(-((c - .38 * k) / .05) ** 2))(cells(P, f, s)[0]) for f, s, k in ((1.8, 3, 1), (4.2, 8, .9)))
    shell(M, S(.88).dsp(cr_), 'stone', lambda P: mixc('#8f9096', '#dcdce0', np.clip(.62 + 7 * cr_(P) + .3 * noise(P, 1.6, 2), 0, 1)), .075, 56, .006, core='#ffe28a', edge='#ffffff', res=98)


@cr('小火山', 'stone', 18, 0)
def _(M):
    f = X(FLAT(RV([(0, -.6), (.98, -.6), (.36, .56), (0, .56)], .06).dsp(lambda P: .06 * fbm(P * [1, 1, .4], 3, 3, 3)), -.58), S(.26, 0, 0, .66), k=.06)
    shell(M, f, 'stone', lambda P: mixc('#5a4a48', '#33292a', np.clip(.5 + noise(P, 3), 0, 1)), .07, 64, .016, core='#ff5a14', cmat='gel', edge='#8f7a72', res=96)
    V, N, C, T3 = mesh_field(U(E(.26, .26, .1, 0, 0, .56), *[CAP((.25 * math.cos(a), .25 * math.sin(a), .58), ((.36 + l * .52) * math.cos(a), (.36 + l * .52) * math.sin(a), .6 - l), .08, .06) for a, l in ((4.5, .7), (5.4, .45), (3.4, .5), (.8, .4))], k=.07).c(vz('#ff3a0a', '#ffb52a', 0, .6)), 64); M.part((V, N, T3), 'gel', C, 'soft')


@cr('龜裂地球', 'mud', 14, 0)
def _(M):
    ld = lambda P: sstep(-.02, .05, fbm(P, 1.5, 3, 21)); shell(M, S(.88).dsp(lambda P: .04 * ld(P) + .02 * ld(P) * noise(P, 8)), 'matte', lambda P: (lambda o: o * (1 - sstep(.7, .78, np.abs(P[:, 2]))[:, None]) + lin('#ffffff') * sstep(.7, .78, np.abs(P[:, 2]))[:, None])(mixc('#2f7fc4', '#5fa84a', ld(P))), .08, 56, .004, core='#ff8a2a', cmat='gel', edge='#c9a07a', res=98)


@cr('熔岩球', 'stone', 14, 0)
def _(M):
    w = lambda P: (lambda c: c[1] - c[0])(cells(P, 2.2, 6)); shell(M, S(.86).dsp(lambda P: .06 * sstep(0, .2, w(P)) + .02 * noise(P, 8)), 'stone', lambda P: mixc('#ff6a14', '#2a2224', sstep(.02, .1, w(P))), .08, 58, .01, core='#ff4a0a', cmat='gel', edge='#6a4a40', res=94)


@cr('乾泥巴球', 'mud', 14, 0)
def _(M): shell(M, S(.88).dsp(ns(4, .03, 2)), 'mud', sp('#a07a54', '#866140', 4), .095, 66, .02, core='#5a3a22', cmat='gel', edge='#c49c70')


@cr('紫水晶洞', 'stone', 14, 0)
def _(M): shell(M, E(.92, .8, .82).dsp(lambda P: .07 * fbm(P, 2.4, 3, 4)), 'stone', sp('#8a8078', '#6a625c', 4), .11, 50, .02, core='#8f4fd8', cmat='jelly', edge='#d8b8ff')


@cr('菊石化石', 'stone', 16, 0)
def _(M):
    pts, rs = [], []
    for t in np.linspace(0, 1, 90):
        a = t * TAU * 3; r = .8 * (1 - t) ** .9 + .02; pts.append((r * math.cos(a), 0, r * math.sin(a))); rs.append(.25 * (1 - t) ** .8 + .03)
    shell(M, PATH(pts, rs).dsp(lambda P: .024 * np.cos(np.arctan2(P[:, 2], P[:, 0]) * 34)), 'stone', lambda P: mixc('#7a5a3c', '#d8b482', .5 + .5 * np.cos(np.arctan2(P[:, 2], P[:, 0]) * 34)), .04, 76, .003, core='#e89a4a', edge='#f3dcb4', res=106)


@cr('古董陶罐', 'bisque', 14)
def _(M):
    f = RV(spline2([(0, -.86), (.4, -.86), (.74, -.3), (.7, .14), (.36, .5), (.32, .68), (.44, .82), (0, .8), (-.44, .82), (-.32, .68), (-.36, .5), (-.7, .14), (-.74, -.3), (-.4, -.86)], 5), .02); f = U(f, *[PATH(curve3([(s * .36, 0, .62), (s * .72, 0, .6), (s * .74, 0, .2), (s * .64, 0, .1)], 4), .06) for s in (-1, 1)], k=.04)
    def c(P):
        z = P[:, 2]; k = sstep(.02, .0, np.abs(z + .06 - .07 * (np.abs(((ang(P) * 9 / PI) % 1) * 2 - 1) * 2 - 1)) - .022); k = np.maximum(k, sstep(.012, .0, np.abs(np.abs(z + .06) - .16) - .012)); return mixc('#c4683a', '#2a1c18', k)
    shell(M, f, 'bisque', c, .055, 66, .004, core='#ffcf6a', edge='#e8a57a', res=100)


@cr('海灘鵝卵石', 'stone', 24, 0)
def _(M): shell(M, U(E(.62, .5, .26, 0, 0, -.44), E(.48, .4, .22, .05, -.02, .0), E(.34, .28, .18, -.03, .0, .36), k=.008), 'stone', lambda P: mixc('#6f7478', '#d8d4cc', np.clip(sstep(-.6, .4, P[:, 2]) + .3 * noise(P, 6) + .5 * sstep(.03, .01, np.abs(P[:, 0] * .5 + P[:, 2] - .02)), 0, 1)), .055, 60, .004, core='#8fd8c8', cmat='gel', edge='#f4f0e8', res=94)


# ---- 奇幻 ------------------------------------------------------------------
@cr('鑽石原石', 'ice', 14, 12)
def _(M):
    a = np.arange(8) * TAU / 8; n = [(0, 0, 1, .42)] + [(math.cos(t) * .62, math.sin(t) * .62, .78, .72) for t in a] + [(math.cos(t + .39) * .72, math.sin(t + .39) * .72, -.69, .66) for t in a]; n = np.array(n, np.float32)
    shell(M, F(lambda P, w: ((P @ n[:, :3].T - n[:, 3]).max(1), None)), 'ice', '#e9f8ff', .06, 54, .004, core='#58c8e8', cmat='gel', edge='#ffffff', res=100)


@cr('糖霜骷髏', 'sugar', 10, 0)
def _(M):
    f = X(U(E(.72, .76, .68, 0, .05, .24), B(.4, .4, .34, .16, 0, -.2, -.5), k=.16), *[E(.2, .3, .2, s * .28, -.72, .08) for s in (-1, 1)], CAP((0, -.8, -.2), (0, -.8, -.08), .09, .04), *[B(.018, .2, .1, .01, x, -.68, -.6) for x in (-.2, -.07, .07, .2)], k=.05)
    shell(M, f, 'plaster', '#fff8ee', .055, 66, .004, core='#ff6fb0', edge='#ffffff', res=98); M.B = f.grow(.055)
    fl = [(0, .66, '#ff5f8f'), (-.42, .5, '#4ac0c8'), (.42, .5, '#4ac0c8'), (-.52, -.1, '#ffb52a'), (.52, -.1, '#ffb52a')]
    for x, z, c in fl:
        h = M.front(x, z)
        if h: deco(M, tf(cat([tf(ball(1, .055, .035, .02, 10, 6), rotm(0, 0, k * 72), (.06 * math.cos(k * TAU / 5), .06 * math.sin(k * TAU / 5), 0)) for k in range(5)]), frame(h[1]), h[0]), 'gloss', c); deco(M, tf(ball(.03), None, h[0]), 'gloss', '#fff0a0')


@cr('小木乃伊', 'fabric', 12)
def _(M):
    f = FLAT(U(E(.6, .54, .62, 0, 0, -.32), S(.5, 0, 0, .42), *[CAP((s * .5, -.1, -.1), (s * .78, -.4, .0), .15, .12) for s in (-1, 1)], k=.08), -.88).dsp(lambda P: .035 * ((P[:, 2] * 5.2 + .5 * np.sin(ang(P) + 1) + .22 * np.sin(ang(P) * 2)) % 1))
    shell(M, f, 'fabric', lambda P: mixc('#cbb893', '#f3e8cf', (P[:, 2] * 5.2 + .5 * np.sin(ang(P) + 1) + .22 * np.sin(ang(P) * 2)) % 1), .05, 78, .003, core='#7fc88a', edge='#fff6e2', res=100); M.B = f.grow(.05)
    for s in (-1, 1): h = M.front(s * .17, .46); deco(M, tf(ball(1), None, h[0], (.08, .05, .08)), 'gloss', '#fff4a8'); deco(M, tf(ball(1), None, h[0] + np.array([0, -.04, 0]), (.035, .02, .045)), 'ink', '#1a1614')


@cr('陶瓷小鳥', 'ceramic', 14, 32)
def _(M):
    f = U(E(.56, .76, .56, 0, .08, -.1), S(.4, 0, -.44, .4), CAP((0, .6, -.04), (0, 1.15, .28), .24, .1), *[E(.1, .44, .28, s * .5, .16, -.06).rot(0, 0, 0) for s in (-1, 1)], CAP((0, -.78, .38), (0, -1.0, .33), .09, .02), k=.07); f = FLAT(f, -.58)
    shell(M, f, 'ceramic', lambda P: mixc('#ffffff', '#3a6fb0', sstep(.1, .5, np.sin(P[:, 1] * 13) * np.sin(P[:, 2] * 15 + 2 * P[:, 0])) * sstep(-.3, .0, P[:, 1])), .045, 66, .002, core='#ffcf5a', edge='#ffffff', res=98)
    M.B = f.grow(.045)
    for s in (-1, 1): h = M.hit((s * 3, -.58, .46), (-s, 0, 0)); deco(M, tf(ball(.05), None, h[0]), 'ink', '#1c1a20')


@cr('炭烤地瓜', 'mud', 20, 22)
def _(M):
    f = CAP((-.5, 0, 0), (.5, 0, 0), .46).warp(lambda P: P * np.stack([.82 + 0 * P[:, 0], 1 + .5 * np.abs(P[:, 0]) ** 2, 1 + .5 * np.abs(P[:, 0]) ** 2], 1)).bend(.18).dsp(lambda P: .03 * noise(P * [1.4, 2, 2], 3) - .025 * sstep(.75, 1, np.cos(P[:, 0] * 17 + 2 * noise(P, 2))))
    shell(M, f, 'mud', sp('#8a3f3a', '#5e2628', 4), .05, 64, .014, core='#ffab2e', cmat='gel', edge='#e8a86a', res=92)


@cr('石膏莫比烏斯環', 'plaster', 28, 10)
def _(M):
    def f(P, w):
        a = np.arctan2(P[:, 1], P[:, 0]); x, z = np.hypot(P[:, 0], P[:, 1]) - .72, P[:, 2]; c, s = np.cos(a * 1.5), np.sin(a * 1.5); u, v = np.abs(c * x + s * z), np.abs(-s * x + c * z)
        q = np.stack([u - .29, v - .29], 1); return (np.hypot(np.maximum(q[:, 0], 0), np.maximum(q[:, 1], 0)) + np.minimum(q.max(1), 0) - .04) * .75 if 0 else (np.hypot(np.maximum(u - .3, 0), np.maximum(v - .1, 0)) + np.minimum(np.maximum(u - .3, v - .1), 0) - .05) * .7, None
    shell(M, F(f), 'plaster', '#eef3ea', .04, 84, .003, core='#5fc48a', edge='#ffffff', res=108)
