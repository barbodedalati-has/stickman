"""THE MARATHON - Chapter 3: SEASON TWO."""
from marathon.common import *
VO = {
 "m3_01": "Season two. Fewer episodes, higher stakes. And now they're being chased by themselves.",
 "m3_04": "Red did something helpful again. This is becoming a pattern.",
 "m3_07": "They can copy anything that's been done. They can't copy what hasn't happened yet.",
}
card3 = m_card("CHAPTER 3", "SEASON TWO", "red")
CAST = ["orange", "green", "yellow", "red", "purple", "blue"]
LAVA = MAGMA; SLABS = TILES

def lava_scene(t, stepped=None, leave=None):
    return magma_scene(t, stepped, leave)

def m3_01(t):
    """A portal on a red world; the cast tumbles out onto the near shore."""
    ov = lava_scene(t) + portal(110, 380, 110*(1 - seg(t, 5.0, 6.0)), t, "#FF8A3B")
    for i, who in enumerate(CAST):
        t0 = 0.4 + i*0.3; x1 = 40 + i*28
        if t < t0: continue
        a = arc(t, t0, t0 + 0.6, (110, 380), (x1, GROUND), 40)
        if a: ov += actor("fall", a[0], a[1], who, rot=300*a[2])
        else:
            p = lerp_pose("land", M.idle("side", t, seed=i), ease(seg(t, t0 + 0.6, t0 + 1.0)))
            ov += actor(p, x1, GROUND, who, ground=GROUND, scale=SC*0.9)
            if who == "yellow": ov += carried_pig("carry", x1, GROUND, SC*0.9, 0.5)
    return compose("nether", ov, zoom=1.1, cx=520, cy=420, flash=0.7*(1 - seg(t, 0, 0.5)))

def chase(t, cast_t0=0.3, ghost_t0=1.1):
    """Cast hops slab to slab; duplicates skim lightly behind (never sinking)."""
    path = [150] + SLABS + [1170]; plans = [(cast_t0 + i*0.22, path, 0.40, 0.10) for i in range(6)]
    st = tplan(plans); ov = tiles(t, st) + magma_sea(t) + ledges(); dummy = {}
    for i, who in enumerate(CAST):
        pose, x, y, g = thopper(t, plans[i][0], path, 0.40, 0.10, 66, st)
        ov += actor(pose, x - i*4, y, who, ground=g)
        if who == "yellow": ov += carried_pig("carry", x - i*4, y, SC, 0.5)
    for i in range(5):   # the duplicates FLY after them, arms out, hovering above the magma
        gx = -80 - i*70 + 230*max(0, t - ghost_t0); gy = GROUND - 90 - 14*math.sin(t*2.6 + i)
        ov += ghost(lerp_pose("glide", "reach", 0.3), gx, gy, t=t, rot=8)
    return ov

def m3_02(t): return compose("nether", chase(t), zoom=1.0)
def m3_03(t): return compose("nether", chase(t + 1.6, ghost_t0=0.4), zoom=1.3, cx=640, cy=470)

def m3_02b(t):
    """Tracking alongside the duplicates as they skim the lava, gaining."""
    gx = -80 + 230*max(0, t + 1.5 - 1.1)
    CAM.update(zoom=1.55, cx=clamp(gx + 120, 300, 1000), cy=470)
    try: return compose("nether", chase(t + 1.5), zoom=1.55)
    finally: CAM.clear()

def m3_02c(t):
    """Blue, last in line, glances back. They're getting closer."""
    CAM.update(zoom=1.45, cx=clamp(330 + 120*t, 300, 1000), cy=460)
    try: return compose("nether", chase(t + 0.4, ghost_t0=0.0), zoom=1.45)
    finally: CAM.clear()

def m3_02d(t):
    """The duplicates fly past overhead and land on the tiles ahead, blocking the way."""
    st = {0: 0.0, 1: 0.0, 2: 0.0}; ov = magma_scene(t, st)
    for i, who in enumerate(CAST):
        x = [TILES[0] - 22, TILES[0] + 22, TILES[1] - 22, TILES[1] + 22, TILES[2] - 22, TILES[2] + 22][i]
        y = tile_y([0, 0, 1, 1, 2, 2][i], t, st)
        p = lerp_pose(M.idle("side", t, seed=i), "recoil", 0.55*ease(seg(t, 3.0 + i*0.08, 3.5 + i*0.08)))
        ov += actor(p, x, y, who, ground=y)
        if who == "yellow": ov += carried_pig("carry", x, y, SC, 0.5)
    for i, ti in enumerate([3, 3, 4, 4, 5]):
        tx = TILES[ti] + (-20 if i % 2 == 0 else 20)
        u = ease(seg(t, 0.8 + i*0.25, 2.6 + i*0.25))
        x = lerp(-120 - i*60, tx, u); y = lerp(200 + 20*i, tile_y(ti, t, {}), u) - 120*math.sin(math.pi*u)
        pose = lerp_pose("glide", M.idle("side", t, seed=i), ease(seg(t, 2.4 + i*0.25, 2.8 + i*0.25)))
        ov += ghost(pose, x, y, t=t, flip=u >= 1, ground=tile_y(ti, t, {}) if u >= 1 else None)
    return compose("nether", ov, zoom=1.0)

def m3_04(t):
    """Blue freezes. A duplicate reaches for Blue's arm. Red grabs the real Blue and hurls Blue forward."""
    st = {2: 0.3, 3: 2.95}; ov = lava_scene(t, st, {2: 2.6})
    sy = tile_y(2, t, st)
    if t < 2.35: bp = (lerp_pose("land", "freeze", ease(seg(t, 0.3, 0.7))), SLABS[2] + 2*math.sin(t*40), sy, sy, 0)
    else:
        a = arc(t, 2.35, 2.95, (SLABS[2], sy), (SLABS[3], tile_y(3, 2.95, st)), 110)
        if a: bp = ("fall", a[0], a[1], None, 25*math.sin(a[2]*6))
        else:
            sy3 = tile_y(3, t, st); bp = (lerp_pose("land", M.idle("side", t), ease(seg(t, 2.95, 3.25))), SLABS[3], sy3, sy3, 0)
    # the duplicate glides in from the left, reaching
    gx = lerp(150, SLABS[2] - 60, ease(seg(t, 0.4, 2.3))) if t < 2.6 else lerp(SLABS[2] - 60, SLABS[2] - 140, ease(seg(t, 2.6, 3.4)))
    ov += ghost(lerp_pose("glide", "reach", 0.6), gx, GROUND - 80 - 10*math.sin(t*2.6), t=t, rot=8)   # flying in, reaching
    s1 = tile_y(1, t, st)
    if t < 1.6: rp = (M.idle("side", t, seed=2), SLABS[1] - 20, s1, s1)
    elif t < 2.05:
        a = arc(t, 1.6, 2.05, (SLABS[1] - 20, s1), (SLABS[2] - 34, tile_y(2, 2.05, st)), 60); rp = (air_pose(a[2]), a[0], a[1], None)
    elif t < 2.55: y = tile_y(2, t, st); rp = (lerp_pose("land", "throw", ease(seg(t, 2.1, 2.4))), SLABS[2] - 34, y, y)
    elif t < 3.0:
        a = arc(t, 2.55, 3.0, (SLABS[2] - 34, tile_y(2, 2.55, st)), (SLABS[3] - 40, tile_y(3, 3.0, st)), 70); rp = (air_pose(a[2]), a[0], a[1], None)
    else: y = tile_y(3, t, st); rp = (lerp_pose("land", M.idle("side", t, seed=2), ease(seg(t, 3.0, 3.3))), SLABS[3] - 40, y, y)
    ov += actor(rp[0], rp[1], rp[2], "red", ground=rp[3]) + actor(bp[0], bp[1], bp[2], "blue", ground=bp[3], rot=bp[4])
    return compose("nether", ov, zoom=1.12, cx=560, cy=430)

def m3_05(t):
    """The duplicates copy every move: Green waves, a duplicate waves back. Green jumps, it jumps."""
    ov = magma_scene(t)
    act = lambda tt: (lerp_pose(M.idle("side", tt), "wave", ease(seg(tt, 0.6, 0.9)) - ease(seg(tt, 2.2, 2.5))), 0)
    def green_at(tt):
        if 3.0 < tt < 3.6: return lerp_pose("land", "launch", seg(tt, 3.0, 3.6)), 70*math.sin(math.pi*seg(tt, 3.1, 3.6))
        return act(tt)
    gp, gh = green_at(t); dp, dh = green_at(t - 0.35)   # the copy lags a beat behind
    ov += actor(gp, SLABS[3], GROUND - gh, "green", ground=GROUND)
    ov += ghost(dp, SLABS[2], GROUND - 8 - dh, t=t, flip=True)
    return compose("nether", ov, zoom=1.6, cx=(SLABS[2] + SLABS[3])/2, cy=440)

def m3_06(t):
    """Orange notices the pattern, and stands perfectly still. The music drops away."""
    ov = lava_scene(t)
    ov += actor(M.idle("side", t, seed=1, amount=0.15), SLABS[4], GROUND, "orange", ground=GROUND)
    for i, x in enumerate((SLABS[3] + 10, SLABS[2] + 20, SLABS[1] + 10)):
        stop = ease(seg(t, 1.0 + i*0.2, 1.6 + i*0.2))
        p = lerp_pose(M.run_at(t*300 + i*40, SC), "side", stop)
        ov += ghost(p, x - 120*(1 - stop), GROUND - 8, t=t)
    return compose("nether", ov, zoom=1.3 + 0.2*seg(t, 0, 7), cx=SLABS[3], cy=440)

def m3_07(t):
    """The duplicates freeze mid-step, twitching, unsure."""
    ov = lava_scene(t)
    ov += actor(M.idle("side", t, seed=1, amount=0.15), SLABS[4], GROUND, "orange", ground=GROUND)
    for i, x in enumerate((SLABS[3] + 10, SLABS[2] + 20, SLABS[1] + 10)):
        tw = 4*math.sin(t*31 + i)*(0.5 + 0.5*math.sin(t*2))
        ov += ghost(lerp_pose("walk", "side", 0.4), x + tw, GROUND - 8, t=t, rot=tw)
    ov += glitch_bars(t, 0.35*(0.5 + 0.5*math.sin(t*3)))
    return compose("nether", ov, zoom=1.25, cx=SLABS[2] + 60, cy=440)

def m3_08(t):
    """Orange does something new: a backflip off a sinking slab, onto a duplicate's shoulders, and away."""
    st = {4: 0.0}; ov = lava_scene(t, st, {4: 0.9})
    dx = SLABS[3] + 10
    shatter = t > 1.85
    if not shatter: ov += ghost(M.idle("side", t), dx, GROUND - 8, t=t)
    else: ov += dust(dx, GROUND - 120, t, 1.85, n=26)
    if t < 0.6: op = (lerp_pose("side", "land", ease(seg(t, 0.3, 0.6))), SLABS[4], tile_y(4, t, st), 0)
    elif t < 1.5:
        a = arc(t, 0.6, 1.5, (SLABS[4], tile_y(4, 0.6, st)), (dx, GROUND - 8 - 150*SC), 120)
        op = (M.spline_pose([POSES["launch"], POSES["leap"], POSES["leap"], POSES["reach"]], a[2], cyclic=False), a[0], a[1], -360*ease(a[2]))
    elif t < 1.85: op = ("land", dx, GROUND - 8 - 150*SC, 0)
    else:
        a = arc(t, 1.85, 2.9, (dx, GROUND - 8 - 150*SC), (150, GROUND), 160)
        op = (air_pose(a[2]), a[0], a[1], 0) if a else (lerp_pose("land", M.idle("side", t), ease(seg(t, 2.9, 3.2))), 150, GROUND, 0)
    ov += actor(op[0], op[1], op[2], "orange", ground=GROUND if op[1] < 200 else None, rot=op[3], flip=t > 1.85)
    return compose("nether", ov, zoom=1.15, cx=520, cy=420)

def m3_09(t):
    """Slow-motion replay of the flip."""
    CAM.update(zoom=1.7, cx=lerp(SLABS[4], SLABS[3], ease(seg(t, 0, 5))), cy=lerp(450, 400, seg(t, 0, 5)))
    try: return m3_08(0.5 + t*0.3)
    finally: CAM.clear()

def m3_10(t):
    """The duplicates crumble into gray dust. Season two's files lock in."""
    ov = lava_scene(t)
    for i, x in enumerate((SLABS[2] + 20, SLABS[1] + 10, SLABS[0] + 10)):
        t0 = 0.4 + i*0.35
        ov += ghost("side", x, GROUND - 8, t=t, alpha=0.8*(1 - seg(t, t0, t0 + 0.2))) + dust(x, GROUND - 110, t, t0, n=22)
    for k in range(8):
        tk = 2.4 + k*0.22
        ov += file_icon(260 + k*110, 170, 0.7, "saved" if t > tk else "plain", glow=math.exp(-(t - tk)*3) if t > tk else 0, alpha=ease(seg(t, 2.0, 2.4)))
    for i, who in enumerate(["orange", "green", "red", "purple", "blue", "yellow"]):
        p = lerp_pose(M.idle("side", t, seed=i), "cheer", 0.6*ease(seg(t, 4.3, 4.7)))
        ov += actor(p, 1130 + (i % 3)*45, GROUND, who, ground=GROUND, flip=True, scale=SC*0.85)
    return compose("nether", ov, zoom=1.0)

def m3_11(t):
    """On the far shore: catching breath, a head count... someone is missing."""
    ov = mground(-40, 1320, GROUND, "basalt")
    for i, (who, x, rest) in enumerate([("green", 320, "winded"), ("orange", 430, "floor_sit"), ("red", 560, "winded"), ("purple", 680, "floor_sit"), ("blue", 790, "winded")]):
        ov += actor(M.idle(rest, t, seed=i, amount=2.3), x, GROUND, who, ground=GROUND)
    look = t > 2.2
    yp = lerp_pose(M.idle("side", t), "freeze", ease(seg(t, 3.6, 4.0)))
    ov += actor(yp, 920, GROUND, "yellow", ground=GROUND, flip=look and (int(t*2) % 2 == 0))
    return compose("nether", ov, zoom=1.0)

def m3_12(t):
    """The pig, alone on the last slab. Behind it, something enormous rises out of the lava."""
    y = GROUND + min(TCAP, 6*t)
    rise = ease(seg(t, 1.6, 6.5))
    ov = giant(800, lerp(LAVA + 900, 960, rise), 3.4, "front", t, alpha=0.85)
    for k in range(6):   # lava streaming off it
        ph = (t*0.8 + k/6) % 1
        ov += f'<circle cx="{720 + k*30:.1f}" cy="{LAVA - 420*rise + 400*ph:.1f}" r="6" fill="#FF7A1F" opacity="{(1-ph)*rise:.2f}"/>'
    ov += hex_tile(470, y) + pig(470, y, t, 0.8) + magma_sea(t)
    return compose("nether", ov, zoom=1.0 + 0.15*ease(seg(t, 0, 7)), cx=600, cy=420, fade=1 - seg(t, 7.4, 8.0))

SHOTS = [
 ("card3", 5.0, card3, [(0.3, "sfx/footsteps.wav", .2)]),
 ("m3_01", 6.5, m3_01, [(0.2, "sfx/crystal_sweep.wav", .3), (0.0, "sfx/lava_bed.wav", .3), (1.2, vo("m3", "m3_01"), 1.0), (1.0, "sfx/snow_thud.wav", .3)]),
 ("m3_02", 6.0, m3_02, [(0.3, "sfx/stone_scrape.wav", .3), (1.0, "sfx/gurgle.wav", .4), (1.1, "sfx/unison_steps.wav", .25), (2.6, "sfx/gurgle.wav", .4), (3.5, "sfx/stone_scrape.wav", .3)]),
 ("m3_02d", 8.0, m3_02d, [(0.8, "sfx/whoosh.wav", .35), (1.3, "sfx/whoosh.wav", .3), (1.8, "sfx/reverse_chime.wav", .35), (2.6, "sfx/foot_plant.wav", .25), (3.0, "sfx/static.wav", .3)]),
 ("m3_04", 7.5, m3_04, [(0.3, "sfx/stone_scrape.wav", .3), (0.9, "sfx/gurgle.wav", .4), (1.6, "sfx/whoosh.wav", .3), (2.35, "sfx/grab.wav", .55),
                        (2.75, "sfx/lava_splash.wav", .6), (3.0, "sfx/foot_plant.wav", .4), (3.5, vo("m3", "m3_04"), 1.0)]),
 ("m3_05", 6.0, m3_05, [(0.6, "sfx/whoosh.wav", .15), (0.95, "sfx/reverse_chime.wav", .25), (3.1, "sfx/whoosh.wav", .3), (3.45, "sfx/whoosh.wav", .25)]),
 ("m3_06", 7.0, m3_06, [(0.0, "sfx/lava_bed.wav", .2), (1.5, "sfx/breath.wav", .6), (4.0, "sfx/breath.wav", .5)]),
 ("m3_07", 6.5, m3_07, [(0.0, "sfx/static.wav", .25), (0.6, vo("m3", "m3_07"), 1.0)]),
 ("m3_08", 4.5, m3_08, [(0.6, "sfx/boing.wav", .55), (1.85, "sfx/shatter.wav", .55), (1.9, "sfx/whoosh.wav", .4), (2.9, "sfx/foot_plant.wav", .4)]),
 ("m3_10", 6.0, m3_10, [(0.4, "sfx/crunch.wav", .35), (0.75, "sfx/crunch.wav", .3), (1.1, "sfx/crunch.wav", .3), (2.4, "sfx/chime_up.wav", .5), (4.3, "sfx/saved.wav", .45)]),
 ("m3_11", 5.5, m3_11, [(0.0, "sfx/breath.wav", .4), (2.2, "sfx/footsteps.wav", .2), (3.8, "sfx/string_hold.wav", .3)]),
 ("m3_12", 8.0, m3_12, [(0.0, "sfx/lava_bed.wav", .35), (1.2, "sfx/oink_small.wav", .7), (2.2, "sfx/roar.wav", .8), (2.0, "sfx/groan.wav", .4)]),
]
