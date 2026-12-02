"""Chapter 4: THE LAVA RUN."""
import math
from engine import *
from stickman import POSES
import motion as M

VO = {
 "c4_01": "The slabs sink after two seconds. Which is generous, because most of this group needs three.",
 "c4_03": "Red just did something helpful. Everyone will pretend it didn't happen.",
 "c4_04": "Purple has been waiting all day to look cool.",
}
LAVA = 605
CAP = 16          # an occupied slab only dips this far: feet always stay above the lava
SLABS = [290, 430, 570, 710, 850, 990]
SHORE_L, SHORE_R = 200, 1100

def shores():
    return platform(-64, SHORE_L, kind="stone", under="dark") + platform(SHORE_R, 1344, kind="stone", under="dark")

LEAVE = {}        # slab index -> time its last occupant jumped off (set per shot)
def slab_y(i, t, stepped, rate=30, leave=None):
    """Slabs dip (at most CAP) while someone stands on them, and only plunge once they're empty."""
    leave = LEAVE if leave is None else leave
    ts = stepped.get(i)
    bob = 2*math.sin(t*2.3 + i)
    if ts is None or t < ts + 0.25: return GROUND + bob
    dip = lambda tt: min(CAP, rate*(tt - ts - 0.25) + 18*(tt - ts - 0.25)**2)
    lv = leave.get(i)
    if lv is None or t < lv: return GROUND + bob*0.5 + dip(t)
    return GROUND + dip(lv) + 70*(t - lv) + 90*(t - lv)**2

def slabs(t, stepped, rate=30, only=None):
    g = ""
    for i, x in enumerate(SLABS):
        if only is not None and i not in only: continue
        y = slab_y(i, t, stepped, rate)
        if y < LAVA + 30:
            g += block(x - 48, y, "slab", w=96, h=56)
    return g

def scene(t, stepped, rate=30, only=None):
    return slabs(t, stepped, rate, only) + lava_sea(t, LAVA) + shores()

def hopper(t, t0, path, stepped_out, hop=0.42, rest=0.06, height=70, who_y=None, stepped=None, rate=30):
    """Hop along a list of x stops (slab centres or shore). Records first landing times. Returns (pose, x, y, ground)."""
    def stop_y(x, tt):
        if x in SLABS: i = SLABS.index(x); return slab_y(i, tt, stepped or {}, rate)
        return GROUND
    tt = t0
    if t < t0: return M.idle("side", t, seed=t0), path[0], stop_y(path[0], t), GROUND
    for a, b in zip(path, path[1:]):
        j = M.jump(t, tt, a, b, stop_y(a, tt), stop_y(b, tt + 0.06 + hop), air=hop, height=height, wind=0.06, settle=rest)
        if b in SLABS: stepped_out.setdefault(SLABS.index(b), tt + 0.06 + hop)
        if j:
            pose, x, y = j
            gr = stop_y(b, t) if abs(x - b) < 50 else (stop_y(a, t) if abs(x - a) < 50 else None)
            return pose, x, y, gr
        tt += 0.06 + hop + rest
    return M.idle("side", t, seed=t0), path[-1], stop_y(path[-1], t), stop_y(path[-1], t)

def plan(paths):
    """Slab first-step times and last-departure times from hop plans. Sets LEAVE."""
    st = {}; lv = {}
    for t0, path, hop, rest in paths:
        tt = t0
        for a, b in zip(path, path[1:]):
            if a in SLABS: lv[SLABS.index(a)] = max(lv.get(SLABS.index(a), -1e9), tt + 0.06)
            if b in SLABS: st[SLABS.index(b)] = min(st.get(SLABS.index(b), 1e9), tt + 0.06 + hop)
            tt += 0.06 + hop + rest
    LEAVE.clear(); LEAVE.update(lv)
    return st

# --- shot 1: establishing; the group on the near shore --------------------------------------------
def c4_01(t):
    LEAVE.clear(); ov = scene(t, {})
    for i, (who, x) in enumerate([("blue", 30), ("yellow", 70), ("red", 105), ("orange", 140), ("purple", 170), ("green", 190)]):
        pose = M.idle("side", t, seed=i*0.37)
        if who == "blue": pose = lerp_pose(pose, "freeze", 0.6*ease(seg(t, 3.2, 3.8)))
        ov += actor(pose, x, GROUND, who, ground=GROUND, scale=SC*0.9)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC*0.9)
    return compose("lava", ov, zoom=1.0 + 0.04*seg(t, 0, 6.5), cx=640, cy=420, fade=seg(t, 0, 0.4))

# --- shot 2: Green runs, Orange glides, Yellow hops with the pig under one arm ---------------------
PATH = [150] + SLABS + [1170]
G_PLAN, Y_PLAN = (0.3, PATH, 0.36, 0.04), (1.3, PATH, 0.44, 0.08)
def c4_02(t):
    st = plan([G_PLAN, Y_PLAN]); ov = scene(t, st); dummy = {}
    gp, gx, gy, gg = hopper(t, *G_PLAN[:2], dummy, hop=G_PLAN[2], rest=G_PLAN[3], height=60, stepped=st)
    yp, yx, yy, yg = hopper(t, *Y_PLAN[:2], dummy, hop=Y_PLAN[2], rest=Y_PLAN[3], height=75, stepped=st)
    ox = -120 + 260*max(0, t - 0.6); oy = GROUND - 95 + 8*math.sin(t*2.4)
    ov += actor(lerp_pose("glide", "surf", 0.2 + 0.1*math.sin(t*3)), ox, oy, "orange")
    ov += actor(gp, gx, gy, "green", ground=gg)
    ov += actor(yp, yx, yy, "yellow", ground=yg)
    ov += carried_pig(M.spline_pose([POSES["carry"], POSES["carry"]], 0, cyclic=False), yx, yy, SC, 0.6)
    return compose("lava", ov, zoom=1.0)

# --- shot 3: Blue freezes; Red hurls Blue to safety -------------------------------------------------
def c4_03(t):
    st = {2: 0.3, 3: 2.95}; LEAVE.clear(); LEAVE.update({2: 2.6})
    ov = scene(t, st, rate=34)
    # Blue: lands on slab 2 (x=570) and freezes as it sinks
    sy = slab_y(2, t, st, 34)
    if t < 2.35:
        tremble = 2*math.sin(t*40)
        bp = (lerp_pose("land", "freeze", ease(seg(t, 0.3, 0.7))), SLABS[2] + tremble, sy, sy, 0)
    else:
        a = arc(t, 2.35, 2.95, (SLABS[2], sy), (SLABS[3], slab_y(3, 2.95, st, 34)), 110)
        if a: bp = ("fall", a[0], a[1], None, 360*a[2]*0.0 + 25*math.sin(a[2]*6))
        else:
            sy3 = slab_y(3, t, st, 34); u = ease(seg(t, 2.95, 3.25))
            bp = (lerp_pose("land", M.idle("side", t), u), SLABS[3], sy3, sy3, 0)
    # Red: from slab 1 leaps to Blue, grabs, throws, then hops clear
    s1 = slab_y(1, t, st, 34)
    if t < 1.6: rp = (M.idle("side", t, seed=2), SLABS[1] - 20, s1, s1)
    elif t < 1.66: rp = ("land", SLABS[1] - 20, s1, s1)
    elif t < 2.05:
        a = arc(t, 1.66, 2.05, (SLABS[1] - 20, s1), (SLABS[2] - 34, slab_y(2, 2.05, st, 34)), 60); rp = (air_pose(a[2]), a[0], a[1], None)
    elif t < 2.55:
        u = ease(seg(t, 2.1, 2.4)); y = slab_y(2, t, st, 34)
        rp = (lerp_pose("land", "throw", u), SLABS[2] - 34, y, y)
    elif t < 3.0:
        a = arc(t, 2.55, 3.0, (SLABS[2] - 34, slab_y(2, 2.55, st, 34)), (SLABS[3] - 40, slab_y(3, 3.0, st, 34)), 70)
        rp = (air_pose(a[2]), a[0], a[1], None)
    else:
        y = slab_y(3, t, st, 34)
        pose = lerp_pose("land", M.idle("side", t, seed=2), ease(seg(t, 3.0, 3.3)))
        pose = lerp_pose(pose, "peer", 0.0)
        rp = (pose, SLABS[3] - 40, y, y)
    ov += actor(rp[0], rp[1], rp[2], "red", ground=rp[3])
    ov += actor(bp[0], bp[1], bp[2], "blue", ground=bp[3], rot=bp[4])
    # splash at Red's heels when slab 2 goes under
    if 2.75 < t < 3.6:
        u = (t - 2.75)/0.85
        for k in range(7):
            a = -math.pi/2 + (k-3)*0.32; r = 70*u
            ov += f'<circle cx="{SLABS[2] + r*math.cos(a):.1f}" cy="{LAVA + r*math.sin(a) + 120*u*u:.1f}" r="{7*(1-u)+2:.1f}" fill="#FF7A1F"/>'
    # Red very deliberately looks away afterwards
    return compose("lava", ov, zoom=1.12, cx=560, cy=430)

# --- shot 4: a lava burst launches Purple, who flips and sticks the landing --------------------------
def c4_04(t):
    LEAVE.clear()
    ov = slabs(t, {}, only=[1, 4, 5])
    burst = 0 if t < 0.8 else max(0, math.sin(math.pi*min(1, (t-0.8)/1.4)))
    if burst > 0:
        h = 260*burst; x = SLABS[1] + 78
        ov += f'<path d="M{x-40},{LAVA} Q{x-30},{LAVA-h} {x},{LAVA-h-20} Q{x+30},{LAVA-h} {x+40},{LAVA} Z" fill="#FF6A1F"/>'
        ov += f'<path d="M{x-18},{LAVA} Q{x-12},{LAVA-h*0.8} {x},{LAVA-h*0.85} Q{x+12},{LAVA-h*0.8} {x+18},{LAVA} Z" fill="#FFC24A"/>'
    ov += lava_sea(t, LAVA) + shores()
    if t < 0.85:
        pp = (lerp_pose(M.idle("side", t, seed=1.1), "freeze", 0.3*seg(t, 0.5, 0.85)), SLABS[1], GROUND, GROUND, 0)
    elif t < 2.25:
        a = arc(t, 0.85, 2.25, (SLABS[1], GROUND), (SLABS[4], GROUND), 300)
        u = a[2]; rot = 360*ease(seg(u, 0.25, 0.8))
        pose = M.spline_pose([POSES["launch"], POSES["leap"], POSES["leap"], POSES["reach"]], u, cyclic=False)
        pp = (pose, a[0], a[1], GROUND if abs(a[0] - SLABS[4]) < 50 else None, rot)
    else:
        u = ease(seg(t, 2.25, 2.5))
        pose = lerp_pose("land", "side", u) if t < 2.6 else lerp_pose(M.idle("side", t, seed=1.1), "point", 0.5*ease(seg(t, 2.8, 3.1)))
        pp = (pose, SLABS[4], GROUND, GROUND, 0)
    ov += actor(pp[0], pp[1], pp[2], "purple", ground=pp[3], rot=pp[4])
    return compose("lava", ov, zoom=1.04, cx=640, cy=400)

# --- shot 5: the final stretch, a chain of hand-catches --------------------------------------------
CHAIN = ["green", "orange", "yellow", "red", "purple", "blue"]
C_PATH = [150] + SLABS + [1150]
def c4_05(t):
    plans = [(0.3 + k*0.16, C_PATH, 0.32, 0.03) for k in range(6)]
    st = plan(plans); ov = scene(t, st, rate=55); dummy = {}
    for k, who in enumerate(CHAIN):
        t0, path, hop, rest = plans[k]
        pose, x, y, g = hopper(t, t0, path, dummy, hop=hop, rest=rest, height=62, stepped=st, rate=55)
        x += -k*6
        if pose != "side" and not isinstance(pose, str):
            pose = lerp_pose(pose, "reach", 0.25)   # arms forward, catching the next hand
        target = 1140 + (5 - k)*34
        if t > t0 + 7*(0.06 + hop + rest):
            u = ease(seg(t, t0 + 7*(0.41), t0 + 7*0.41 + 0.4)); x = lerp(1150, target, u); pose = M.idle("side", t, seed=k)
            y = GROUND; g = GROUND
        ov += actor(pose, x, y, who, ground=g)
        if who == "yellow": ov += carried_pig("carry", x, y, SC, 0.55)
    return compose("lava", ov, zoom=1.0)

# --- shot 6: they collapse on the far shore; one short ---------------------------------------------
def c4_06(t):
    ov = platform(-64, 1344, kind="stone", under="dark")
    spots = [("green", 340), ("orange", 440), ("red", 560), ("purple", 680), ("blue", 790), ("yellow", 900)]
    for i, (who, x) in enumerate(spots):
        if who == "yellow":
            # Yellow sits up, counts, looks left, right... no pig
            if t < 1.6: pose = M.idle("floor_sit", t, seed=0.5, amount=2.0)
            else:
                look = math.sin((t - 1.6)*4) if t < 3.2 else 0
                pose = lerp_pose(M.idle("side", t, seed=0.5), "freeze", ease(seg(t, 3.2, 3.5)))
                ov += actor(pose, x, GROUND, who, ground=GROUND, flip=look < 0); continue
            ov += actor(pose, x, GROUND, who, ground=GROUND); continue
        rest = {"green": "lie", "orange": "winded", "red": "floor_sit", "purple": "winded", "blue": "floor_sit"}[who]
        if rest == "lie":
            ov += lying(x, GROUND, who, tilt=2*math.sin(t*3 + i))   # flat on its back, chest heaving
        else:
            ov += actor(M.idle(rest, t, seed=i, amount=2.4), x, GROUND, who, ground=GROUND)
    return compose("lava", ov, zoom=1.0 + 0.08*seg(t, 2.6, 4.0), cx=900, cy=430)

# --- shot 7: the pig, alone, on a sinking slab ------------------------------------------------------
def c4_07(t):
    y = GROUND + min(CAP, 8*t)
    tremble = 1.2*math.sin(t*45)
    ov = block(640 - 48, y, "slab", w=96, h=56) + pig(640 + tremble, y, t, 0.9) + lava_sea(t, LAVA)
    return compose("lava", ov, zoom=1.6 + 0.15*seg(t, 0, 4), cx=640, cy=520, fade=1 - seg(t, 3.6, 4.0))

SHOTS = [
 ("c4_01", 6.5, c4_01, [(0.5, "ch4/vo/c4_01.wav", 1.0), (0.0, "sfx/gurgle.wav", .2), (3.0, "sfx/gurgle.wav", .2)]),
 ("c4_02", 6.0, c4_02, [(0.3, "sfx/stone_scrape.wav", .3), (1.0, "sfx/gurgle.wav", .4), (0.8, "sfx/whoosh.wav", .25),
                        (2.2, "sfx/gurgle.wav", .4), (3.2, "sfx/gurgle.wav", .4), (1.8, "sfx/stone_scrape.wav", .3), (4.4, "sfx/gurgle.wav", .35)]),
 ("c4_03", 7.5, c4_03, [(0.3, "sfx/stone_scrape.wav", .3), (0.9, "sfx/gurgle.wav", .4), (1.7, "sfx/whoosh.wav", .3),
                        (2.35, "sfx/grab.wav", .55), (2.75, "sfx/lava_splash.wav", .6), (3.0, "sfx/foot_plant.wav", .4), (3.5, "ch4/vo/c4_03.wav", 1.0)]),
 ("c4_04", 7.0, c4_04, [(0.8, "sfx/eruption.wav", .7), (1.0, "sfx/whoosh.wav", .45), (2.25, "sfx/foot_plant.wav", .5), (2.9, "ch4/vo/c4_04.wav", 1.0)]),
 ("c4_05", 5.5, c4_05, [(0.6 + k*0.42, "sfx/clap.wav", .35) for k in range(8)] + [(0.3, "sfx/gurgle.wav", .4), (1.8, "sfx/gurgle.wav", .4), (3.2, "sfx/gurgle.wav", .35)]),
 ("c4_06", 6.0, c4_06, [(0.0, "sfx/snow_thud.wav", .3), (3.2, "sfx/string_hold.wav", .45)]),
 ("c4_07", 4.0, c4_07, [(0.0, "sfx/string_hold.wav", .35), (0.0, "sfx/gurgle.wav", .3), (2.3, "sfx/oink_small.wav", .7)]),
]

# ================================================================ additions
card4 = chapter_card(4, "THE LAVA RUN", "orange")

def bursts(t, xs=(360, 500, 780, 1060), period=3.0):
    g = ""
    for k, x in enumerate(xs):
        ph = ((t + k*0.8) % period)/1.2
        if ph < 1:
            h = 160*math.sin(math.pi*ph)
            g += f'<path d="M{x-26},{LAVA} Q{x-18},{LAVA-h} {x},{LAVA-h-14} Q{x+18},{LAVA-h} {x+26},{LAVA} Z" fill="#FF6A1F"/>'
            for j in range(4):
                a = -math.pi/2 + (j - 1.5)*0.5; r = h*0.7
                g += f'<circle cx="{x + r*0.4*math.cos(a)*ph*3:.1f}" cy="{LAVA - h + 20 + 60*ph*ph:.1f}" r="5" fill="#FFC24A" opacity="{1-ph:.2f}"/>'
    return g

def x4_pan(t):
    LEAVE.clear()
    ov = slabs(t, {}) + bursts(t) + lava_sea(t, LAVA) + shores()
    u = ease(seg(t, 0, 8))
    return compose("lava", ov, zoom=1.5 - 0.4*u, cx=lerp(1000, 640, u), cy=lerp(470, 400, u), fade=seg(t, 0, 0.6))

def x4_orange(t):
    LEAVE.clear()
    ov = slabs(t, {}) + lava_sea(t, LAVA) + shores()
    ox = 100 + 150*t; oy = GROUND - 110 + 8*math.sin(t*2.2)
    f, head, neck, sh, hip, aL, aR, lL, lR = POSES["glide"]
    w = lambda k: 7*math.sin(t*3.4 + k)
    gpose = (f, head, neck, sh, hip, [aL[0], (aL[1][0], aL[1][1] + w(0.6))], [aR[0], (aR[1][0], aR[1][1] - w(0.6))],
             [(lL[0][0]-4, lL[0][1]), (lL[1][0]-10, lL[1][1]-6)], [(lR[0][0]-4, lR[0][1]), (lR[1][0]-12, lR[1][1]-6)])
    for k in range(5):
        y = 420 + k*28; pts = " ".join(f"{x},{y + 5*math.sin(x/40 + t*3 + k):.1f}" for x in range(0, 1300, 40))
        ov += f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="2" opacity="0.10"/>'
    ov += M.speed_lines(ox, oy, 1, 0.35, t=t) + actor(gpose, ox, oy, "orange")
    return compose("lava", ov, zoom=1.6, cx=ox + 60, cy=470)

def x4_purple_pose(t):
    LEAVE.clear()
    ov = slabs(t, {}, only=[4, 5]) + lava_sea(t, LAVA) + shores()
    pose = lerp_pose(M.idle("side", t, seed=1.1), "cheer", ease(seg(t, 0.4, 0.9)))
    pose = lerp_pose(pose, "point", ease(seg(t, 2.2, 2.6)))
    ov += actor(pose, SLABS[4], slab_y(4, t, {}), "purple", ground=slab_y(4, t, {}))
    for i, (who, x) in enumerate([("green", 1140), ("yellow", 1190), ("red", 1240), ("blue", 1290)]):
        clap = abs(math.sin(t*5 + i))
        pose = lerp_pose(M.idle("side", t, seed=i), "crouch_cup", 0.0)
        pose = lerp_pose(pose, "freeze", 0.5*clap) if who != "red" else lerp_pose(pose, "shrug", 0.5)
        ov += actor(pose, x, GROUND, who, ground=GROUND, flip=True)
        if who == "yellow": ov += carried_pig("carry", x, GROUND, SC, 0.55, flip=True)
    return compose("lava", ov, zoom=1.15, cx=960, cy=420)

def x4_search(t):
    """Yellow searches everywhere for the pig."""
    ov = platform(-64, 1344, kind="stone", under="dark")
    spots = [("green", 340), ("orange", 440), ("red", 560), ("purple", 680), ("blue", 790)]
    for i, (who, x) in enumerate(spots):
        pose = M.idle({"green": "winded", "orange": "floor_sit", "red": "floor_sit", "purple": "winded", "blue": "floor_sit"}[who], t, seed=i, amount=2.0)
        if who == "green" and t > 5.0: pose = lerp_pose(M.idle("side", t), "point", ease(seg(t, 5.0, 5.4)))
        ov += actor(pose, x, GROUND, who, ground=GROUND, flip=(who == "green" and t > 5.0) is False)
    path = [(900, 0.0), (700, 1.0), (560, 2.0), (560, 3.2), (430, 3.8), (1000, 5.4), (1000, 7.0)]
    for (xa, ta), (xb, tb) in zip(path, path[1:]):
        if ta <= t < tb:
            u = (t - ta)/(tb - ta); x = lerp(xa, xb, ease(u)); moving = abs(xb - xa) > 1
            pose = M.run_at(abs(x - xa), SC) if moving else lerp_pose(M.idle("side", t), "peer", 0.7)
            ov += actor(pose, x, GROUND, "yellow", ground=GROUND, flip=xb < xa); break
    else:
        ov += actor(lerp_pose(M.idle("side", t), "freeze", 0.6), 1000, GROUND, "yellow", ground=GROUND)
    return compose("lava", ov, zoom=1.0)

SHOTS += [
 ("card4", 5.0, card4, [(0.3, "sfx/footsteps.wav", .2)]),
 ("x4_pan", 8.0, x4_pan, [(0.0, "sfx/lava_bed.wav", .45)] + [(0.2 + k*0.75, "sfx/eruption.wav", .12) for k in range(8)]),
 ("x4_orange", 6.0, x4_orange, [(0.0, "sfx/lava_bed.wav", .35), (0.3, "sfx/whoosh.wav", .3), (2.8, "sfx/whoosh.wav", .25)]),
 ("x4_purple_pose", 5.0, x4_purple_pose, [(0.0, "sfx/lava_bed.wav", .25)] + [(0.6 + k*0.62, "sfx/clap.wav", .35) for k in range(6)]),
 ("x4_search", 7.0, x4_search, [(0.0, "sfx/footsteps.wav", .3), (1.9, "sfx/footsteps.wav", .25), (3.8, "sfx/footsteps.wav", .3), (5.2, "sfx/string_hold.wav", .3)]),
]
