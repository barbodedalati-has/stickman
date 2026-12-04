"""THE MARATHON - Chapter 1: THE ORIGINAL."""
from marathon.common import *
VO = {
 "m1_01": "The plan is simple. Replay each season in order. Every episode they finish becomes a file the glitch can't touch.",
 "m1_03": "This is where it started. One desktop. One house. And a lot of curiosity.",
 "m1_06": "Red has learned that windows close. Everyone else is about to learn it too.",
 "m1_08": "One episode saved. Hundreds to go.",
}
card1 = m_card("CHAPTER 1", "THE ORIGINAL", "orange")

def m1_01(t):
    """Orange shoves the ALL EPISODES folder aside, and the desktop opens up into a world."""
    ov = taskbar(); fx = 640
    if t < 2.0: pose, ox = walker(t, 0.2, 200, 540, 190, seed=0.3)
    else:
        push = seg(t, 2.2, 4.2); fx = 640 + 260*ease(push); ox = 540 + 260*ease(push)
        pose = lerp_pose(M.walk_at(260*ease(push), SC), "throw", 0.55) if 2.2 < t < 4.2 else M.idle("side", t)
    ov += folder(fx, GROUND - 46, 1.3, "ALL EPISODES") + actor(pose, ox, GROUND, "orange", ground=GROUND)
    z = 1.0 + 0.9*easein(seg(t, 5.5, 9.4))
    return compose("desktop", ov, zoom=z, cx=lerp(640, 420, seg(t, 5.5, 9.4)), cy=lerp(360, 420, seg(t, 5.5, 9.4)),
                   flash=ease(seg(t, 8.9, 9.8)) - 0, fade=seg(t, 0, 0.3))

ISLANDS = [(220, 300, 1.4), (560, 200, 1.0), (900, 320, 1.6), (1120, 180, 0.9)]
def m1_02(t):
    """A tour of the desktop world: floating folder islands, hanging windows, cursor clouds."""
    ov = taskbar()
    for k, (x, y, s) in enumerate(ISLANDS): ov += folder(x, y + 8*math.sin(t*1.3 + k), s)
    ov += window(380, 120 + 6*math.sin(t), 160, 100) + window(980, 60 + 6*math.sin(t + 1), 140, 90)
    for i, who in enumerate(["orange", "green", "yellow", "red", "purple", "blue"]):
        pose, x = walker(t, 0.0, 100 - i*80, 2000, 95, seed=i)
        ov += actor(pose, x, GROUND, who, ground=GROUND, scale=SC*0.8)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC*0.8, 0.45)
    u = ease(seg(t, 0, 8))
    return compose("desktop", ov, zoom=1.35 - 0.25*u, cx=lerp(360, 900, u), cy=lerp(300, 400, u), flash=1 - seg(t, 0, 0.6))

def m1_03(t):
    """Orange builds a small wooden house, brick by brick."""
    n = int(max(0, t - 0.5)/0.32) + (1 if t > 0.5 else 0)
    ov = taskbar() + m_house(700, GROUND, n)
    place = (t - 0.5) % 0.32 < 0.14 and n < 23
    pose = lerp_pose(M.idle("side", t, seed=0.3), "throw", 0.7 if place else 0.0)
    ov += actor(pose, 560, GROUND, "orange", ground=GROUND)
    return compose("desktop", ov, zoom=1.25, cx=660, cy=420)

def m1_04(t):
    """The others wander in: Green peeks inside, Yellow and the pig, Red at full speed."""
    ov = taskbar() + m_house(700, GROUND)
    ov += actor(lerp_pose(M.idle("side", t, seed=0.3), "cheer", 0.3*ease(seg(t, 5.5, 6.5))), 560, GROUND, "orange", ground=GROUND, flip=True)
    gp, gx = walker(t, 0.0, -60, 640, 140, seed=0.8)
    if gx >= 640: gp = lerp_pose(M.idle("side", t), "peer", ease(seg(t, 5.0, 5.6)))
    ov += actor(gp, gx, GROUND, "green", ground=GROUND)
    yp, yx = walker(t, 1.6, -80, 420, 130, seed=1.2); ov += actor(yp, yx, GROUND, "yellow", ground=GROUND) + shoulder_pig(yp, yx, GROUND, SC)
    rx = min(320, -120 + 520*max(0, t - 3.6)); rp = M.run_at(rx + 120, SC) if rx < 320 else lerp_pose("land", M.idle("side", t), ease(seg(t, 4.45, 4.8)))
    ov += M.speed_lines(rx, GROUND, 1, 0.6 if rx < 320 and t > 3.6 else 0, t=t) + actor(rp, rx, GROUND, "red", ground=GROUND)
    return compose("desktop", ov, zoom=1.15, cx=560, cy=410)

STONES = [(300, 470, "f"), (430, 400, "w"), (560, 330, "f"), (690, 260, "w"), (820, 190, "f"), (960, 130, "F")]
def stone_top(k):
    x, y, kind = STONES[k]
    return (x, y - 30) if kind in "fF" else (x, y)
def stones(t, chime_at=None):
    g = ""
    for k, (x, y, kind) in enumerate(STONES):
        if kind == "f": g += folder(x, y, 1.0)
        elif kind == "F": g += folder(x, y, 2.2)
        else:
            c = max([math.exp(-(t - ca)*5) for ca in (chime_at or {}).get(k, []) if t > ca] + [0])
            g += window(x - 70, y, 140, 80, chime=c)
    return g

CLIMB = [("orange", 0.3), ("green", 0.9), ("purple", 1.5), ("red", 2.1), ("yellow", 2.7), ("blue", 3.3)]
def climber_state(t, t0, k_who):
    path = [(200 - k_who*30, GROUND)] + [stone_top(k) for k in range(len(STONES))]
    path[-1] = (path[-1][0] - 60 + k_who*24, path[-1][1] - 2)
    tt = t0
    if t < t0: return M.idle("side", t, seed=k_who), path[0][0], path[0][1], path[0][1]
    for a, b in zip(path, path[1:]):
        j = M.jump(t, tt, a[0], b[0], a[1], b[1], air=0.34, height=55, wind=0.06, settle=0.08)
        if j: return j[0], j[1], j[2], (b[1] if abs(j[1] - b[0]) < 40 else (a[1] if abs(j[1] - a[0]) < 40 else None))
        tt += 0.48
    return M.idle("side", t, seed=k_who), path[-1][0], path[-1][1], path[-1][1]

def m1_05(t):
    """Up a tower of folders and windows into the sky."""
    chimes = {}
    for who, t0 in CLIMB:
        for k, (_, _, kind) in enumerate(STONES):
            if kind == "w": chimes.setdefault(k, []).append(t0 + 0.48*k + 0.40)
    ov = taskbar() + stones(t, chimes)
    for i, (who, t0) in enumerate(CLIMB):
        pose, x, y, g = climber_state(t, t0, i); ov += actor(pose, x, y, who, ground=g)
        if who == "yellow": ov += shoulder_pig(pose, x, y, SC)
    u = ease(seg(t, 0.5, 7.5))
    return compose("desktop", ov, zoom=1.2, cx=lerp(420, 860, u), cy=lerp(430, 230, u))

def m1_06(t):
    """Red kicks a window closed. It snaps shut like a trap. Green, leaning on it, topples."""
    ov = taskbar(); shut = easein(seg(t, 1.15, 1.3))
    ov += window(560, 380, 200, 180, shut=shut)
    kick = math.sin(math.pi*seg(t, 0.8, 1.4))
    ov += actor(lerp_pose(M.idle("side", t, seed=2), "throw", kick), 500, GROUND, "red", ground=GROUND)
    if t < 1.3: gp, rot = lerp_pose(M.idle("side", t, seed=0.8), "peer", 0.8), 0
    else: gp, rot = lerp_pose("peer", "fall", ease(seg(t, 1.3, 1.6))), -70*easein(seg(t, 1.3, 1.75))
    ov += actor(gp, 800, GROUND, "green", ground=GROUND, rot=rot, flip=True)
    for i, (who, x) in enumerate([("blue", 980), ("purple", 1060), ("yellow", 1140)]):
        p = lerp_pose(M.idle("side", t, seed=i), "recoil", 0.5*math.exp(-max(0, t - 1.3)*2)*(t > 1.3))
        ov += actor(p, x, GROUND, who, ground=GROUND, flip=True)
        if who == "yellow": ov += shoulder_pig(p, x, GROUND, SC, flip=True)
    shake = 6*math.exp(-(t - 1.3)*10)*math.sin(t*80) if t > 1.3 else 0
    return compose("desktop", ov, zoom=1.12, cx=760 + shake, cy=420)

def m1_07(t):
    """Green tries a floating window... it closes underneath. A folder bounces Green back up."""
    ov = taskbar() + folder(500, 520, 1.6)
    shut = easein(seg(t, 1.4, 1.55)); ov += window(560, 260, 160, 90, shut=shut)
    if t < 1.0:
        a = arc(t, 0.4, 1.0, (360, GROUND), (640, 262), 60) if t > 0.4 else None
        gp = (air_pose(a[2]), a[0], a[1]) if a else (lerp_pose("side", "land", seg(t, 0.25, 0.4)), 360, GROUND)
    elif t < 1.5: gp = (M.idle("side", t), 640, 262)
    elif t < 2.1:
        u = (t - 1.5)/0.6; gp = ("fall", lerp(640, 520, u), 262 + (520 - 30 - 262)*u*u)
    elif t < 3.2:
        a = arc(t, 2.1, 3.2, (520, 490), (820, GROUND), 240); gp = (M.spline_pose([POSES["launch"], POSES["leap"], POSES["reach"]], a[2], cyclic=False), a[0], a[1])
    else: gp = (lerp_pose("land", M.idle("side", t), ease(seg(t, 3.2, 3.5))), 820, GROUND)
    squash = math.exp(-(t - 2.1)*8)*(t > 2.1)
    ov = ov.replace(folder(500, 520, 1.6), folder(500, 520 + 8*squash, 1.6))
    ov += actor(gp[0], gp[1], gp[2], "green", ground=GROUND if gp[1] > 760 or gp[1] < 380 else None, rot=360*ease(seg(t, 2.2, 3.1)))
    return compose("desktop", ov, zoom=1.1, cx=600, cy=380)

def m1_08(t):
    """At the top: the first episode file glows green and locks in."""
    ov = folder(640, 520, 4.2)
    for i, who in enumerate(["blue", "yellow", "red", "orange", "green", "purple"]):
        x = 470 + i*68; p = M.idle("side", t, seed=i)
        p = lerp_pose(p, M.idle("cheer", t, seed=i), ease(seg(t, 1.3 + i*0.08, 1.7 + i*0.08)))
        ov += actor(p, x, 520 - 130, who, ground=520 - 130)
        if who == "yellow": ov += shoulder_pig(p, x, 390, SC)
    st = "saved" if t > 1.2 else "plain"; rise = ease(seg(t, 0.0, 1.0))
    ov += file_icon(640, 210 - 30*rise, 1.4, st, glow=1.0 if t > 1.2 else 0.5, alpha=rise)
    return compose("desktop", ov, zoom=1.1, cx=640, cy=320)

FOLDERS9 = [(520, 200), (760, 150), (980, 260), (640, 420), (1100, 400), (860, 470)]
def m1_09(t):
    """Behind them, a black hole spreads across the desktop, eating folders in a perfect circle."""
    ov = taskbar() + m_house(1060, GROUND)
    hx, hy = 260, 300; r = lerp(20, 170, ease(seg(t, 0.3, 6.0)))
    for k, (x, y) in enumerate(FOLDERS9):
        u = easein(seg(t, 1.5 + k*0.7, 2.8 + k*0.7)); a = u*5
        px = lerp(x, hx, u) + 40*(1 - u)*math.sin(a)*u; py = lerp(y, hy, u)
        if u < 1: ov += folder(px, py, 1.0*(1 - 0.8*u), rot=200*u)
    ov = black_hole(hx, hy, r, t) + ov
    for i, who in enumerate(["orange", "green", "purple", "red", "yellow", "blue"]):
        p = lerp_pose(M.idle("side", t, seed=i), "recoil", 0.55*ease(seg(t, 2.0 + i*0.1, 2.5 + i*0.1)))
        ov += actor(p, 680 + i*80, GROUND, who, ground=GROUND, flip=True)
        if who == "yellow": ov += shoulder_pig(p, 680 + i*80, GROUND, SC, flip=True)
    return compose("desktop", ov, zoom=1.0)

def m1_10(t):
    """They run. The hole keeps growing behind them."""
    ov = taskbar() + black_hole(140, 330, lerp(180, 260, seg(t, 0, 7)), t)
    for i, who in enumerate(["red", "green", "orange", "purple", "yellow", "blue"]):
        x0 = 520 - i*60; x = x0 + 300*max(0, t - 0.4 - i*0.08)
        ov += actor(M.run_at(x - x0, SC), x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(M.run_at(x - x0, SC), x, GROUND, SC)
    ov += glitch_bars(t, 0.4)
    return compose("desktop", ov, zoom=1.15, cx=lerp(520, 860, seg(t, 0, 7)), cy=420)

def m1_11(t):
    """It swallows the house... then stops, and turns toward the cast."""
    bricks = 22; hx, hy = 330, 300
    ov = taskbar()
    for k in range(bricks):
        c, r = (k % 4, k // 4) if k < 12 else ((k - 12) % 6 - 1, 3 + (k - 12)//6)
        x0, y0 = 760 - 68 + c*34, GROUND - (r + 1)*34
        u = easein(seg(t, 0.3 + k*0.09, 1.3 + k*0.09))
        if u < 1: ov += mblock(lerp(x0, hx, u), lerp(y0, hy, u), "brick" if r < 3 else "slate", size=34*(1 - 0.8*u))
    spin_slow = 1 - 0.85*ease(seg(t, 3.4, 4.2))
    eye = ease(seg(t, 4.3, 5.0))
    ov = black_hole(hx, hy, 210, t*spin_slow, eye=eye) + ov
    for i, who in enumerate(["orange", "green", "purple", "red", "yellow", "blue"]):
        p = lerp_pose(M.idle("side", t, seed=i, amount=0.4), "freeze", ease(seg(t, 4.4, 4.9)))
        ov += actor(p, 900 + i*62, GROUND, who, ground=GROUND, flip=True)
        if who == "yellow": ov += shoulder_pig(p, 900 + i*62, GROUND, SC, flip=True)
    z = 1.0 + 0.35*ease(seg(t, 4.3, 6.2))
    return compose("desktop", ov, zoom=z, cx=lerp(640, 360, seg(t, 4.3, 6.2)), cy=lerp(360, 300, seg(t, 4.3, 6.2)), fade=1 - seg(t, 6.6, 7.0))

SHOTS = [
 ("card1", 5.0, card1, [(0.3, "sfx/footsteps.wav", .2)]),
 ("m1_01", 10.0, m1_01, [(0.2, "sfx/footsteps.wav", .2), (1.0, vo("m1", "m1_01"), 1.0), (2.2, "sfx/stone_scrape.wav", .35), (8.8, "sfx/whoosh.wav", .4)]),
 ("m1_02", 9.0, m1_02, [(0.0, "sfx/wind.wav", .3), (0.4, "sfx/win_open.wav", .2)]),
 ("m1_03", 10.0, m1_03, [(0.5 + k*0.32, "sfx/click_place.wav", .35) for k in range(22)] + [(5.0, vo("m1", "m1_03"), 1.0)]),
 ("m1_04", 8.0, m1_04, [(0.0, "sfx/footsteps.wav", .2), (1.8, "sfx/footsteps.wav", .2), (3.6, "sfx/footsteps.wav", .35), (5.6, "sfx/oink_small.wav", .3)]),
 ("m1_05", 10.0, m1_05, [(t0 + 0.48*k + 0.40, "sfx/win_open.wav" if STONES[k][2] == "w" else "sfx/foot_plant.wav", .25)
                        for _, t0 in CLIMB for k in range(len(STONES))]),
 ("m1_06", 8.0, m1_06, [(0.8, "sfx/whoosh.wav", .3), (1.25, "sfx/win_close.wav", .7), (1.6, "sfx/snow_thud.wav", .35), (2.4, vo("m1", "m1_06"), 1.0)]),
 ("m1_07", 6.0, m1_07, [(0.4, "sfx/whoosh.wav", .25), (1.45, "sfx/win_close.wav", .6), (1.6, "sfx/fall_whistle.wav", .25), (2.1, "sfx/boing.wav", .6)]),
 ("m1_08", 10.0, m1_08, [(1.2, "sfx/saved.wav", .7), (1.4, "sfx/clap.wav", .25), (2.6, vo("m1", "m1_08"), 1.0)]),
 ("m1_09", 8.0, m1_09, [(0.3, "sfx/suction.wav", .55), (4.0, "sfx/suction.wav", .45)]),
 ("m1_10", 7.0, m1_10, [(0.4, "sfx/footsteps.wav", .35), (1.6, "sfx/footsteps.wav", .35), (2.8, "sfx/footsteps.wav", .3), (0.0, "sfx/suction.wav", .35), (2.0, "sfx/glitch.wav", .2)]),
 ("m1_11", 7.0, m1_11, [(0.3, "sfx/suction.wav", .5), (4.5, "sfx/heartbeat.wav", .7)]),
]
