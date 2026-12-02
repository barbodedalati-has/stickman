"""Chapter 1 additions (engine-based, same layouts as ch1)."""
import math
from engine import *
from stickman import POSES
import motion as M
VO = {}

card1 = chapter_card(1, "THE UNFINISHED COURSE", "red")

# --- the course assembling itself across the sky -------------------------------------------------
def x1_tour(t):
    ov = platform(0, 768)
    rows = [(860 + c*70, 470 - r*90 - c*6) for r in range(4) for c in range(6) if (c + r) % 4 != 3]
    for k, (x, y) in enumerate(rows):
        tk = 0.6 + k*0.32; u = seg(t, tk, tk + 0.3)
        if u > 0:
            s = 48*(0.4 + 0.6*ease(u))*(1 + 0.12*math.sin(math.pi*u)*(u < 1))
            ov += block(x - s/2, y - s/2, "grass", size=s, alpha=ease(u))
    for i, (who, x) in enumerate([("red", 110), ("green", 205), ("yellow", 300), ("blue", 420), ("orange", 515), ("purple", 610)]):
        ov += actor(M.idle("3q", t, seed=i*0.37), x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += pig(x + 44, GROUND, t, 0.9, ground=GROUND)
    u = ease(seg(t, 0, 10))
    return compose("c1_start", ov, zoom=1.6 - 0.55*u, cx=lerp(1050, 640, u), cy=lerp(250, 380, u), fade=seg(t, 0, 0.6))

# --- Red peels off the pillar, climbs up, dizzy -----------------------------------------------------
def gaps_layout():
    ov = platform(0, 256) + column(320, GROUND) + column(448, GROUND)
    ov += "".join(block(576, GROUND - 2*BS + k*BS, "grass" if k == 0 else "stone") for k in range(5))
    return ov + platform(704, 1280)

def stars(x, y, t):
    g = ""
    for k in range(3):
        a = t*5 + k*2.09; sx, sy = x + 30*math.cos(a), y + 8*math.sin(a)
        pts = " ".join(f"{sx + (7 if j % 2 == 0 else 3)*math.cos(j*math.pi/5):.1f},{sy + (7 if j % 2 == 0 else 3)*math.sin(j*math.pi/5):.1f}" for j in range(10))
        g += f'<polygon points="{pts}" fill="#FFD65A"/>'
    return g

def x1_redpeel(t):
    ov = gaps_layout(); top = GROUND - 2*BS
    if t < 0.6: rp = ("splat", 548, GROUND + 110, None, 0)
    elif t < 2.6:
        u = (t - 0.6)/2.0; rp = (M.climb(u*4), 548, lerp(GROUND + 110, top, ease(u)), None, 0)
    elif t < 2.9: rp = (lerp_pose("climb_a", "land", ease(seg(t, 2.6, 2.9))), lerp(548, 600, ease(seg(t, 2.6, 2.9))), top, top, 0)
    else:
        sway = 10*math.sin((t - 2.9)*3.2)
        rp = (lerp_pose(M.idle("side", t, amount=2.5), "fall", 0.25), 604, top, top, sway)
    ov += actor(rp[0], rp[1], rp[2], "red", ground=rp[3], rot=rp[4])
    if t > 2.9:
        pose = POSES["side"]; ov += stars(604 + rp[4]*0.8, top - 228*SC, t)
    for i, (who, x) in enumerate([("green", 780), ("orange", 850), ("purple", 920), ("blue", 990), ("yellow", 1060)]):
        pose = M.idle("side", t, seed=i, amount=1.0)
        if who == "green": pose = lerp_pose(pose, "recoil", 0.25 + 0.2*abs(math.sin(t*9))*(t > 3.0))   # laughing
        if who == "orange": pose = lerp_pose(pose, M.idle("shrug", t), ease(seg(t, 3.6, 4.0)))
        ov += actor(pose, x, GROUND, who, ground=GROUND, flip=True)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC, flip=True)
    return compose("c1_gaps", ov, zoom=1.15, cx=700, cy=420)

# --- Blue tiptoes across the gaps --------------------------------------------------------------------
TOPS = [-32 + 128*k for k in range(12)]
def x1_bluetip(t):
    ov = "".join(column(x, GROUND) for x in range(-64, 1344, 2*BS))
    stops = TOPS[2:8]; tt = 0.4; bp = None
    for a, b in zip(stops, stops[1:]):
        if t < tt + 0.7:   # wobble, arms out, gathering courage
            w = math.sin((t - tt)*14)*(1 - seg(t, tt + 0.5, tt + 0.7))
            bp = (lerp_pose(M.idle("freeze", t, amount=1.5), "glide", 0.6), a, GROUND, w*6); break
        tt += 0.7
        j = M.jump(t, tt, a, b, GROUND, GROUND, air=0.45, height=32, wind=0.08, settle=0.12)
        if j: bp = (lerp_pose(j[0], "glide", 0.5), j[1], j[2], 0); break
        tt += 0.65
    if bp is None: bp = (lerp_pose(M.idle("side", t), "cheer", 0.4*ease(seg(t, tt, tt + 0.4))), stops[-1], GROUND, 0)
    ov += actor(bp[0], bp[1], bp[2], "blue", ground=GROUND, rot=bp[3])
    # Green, already across, taps a foot and beckons
    tap = abs(math.sin(t*7))
    gp = lerp_pose(M.idle("side", t, seed=0.4), "point", 0.5 + 0.3*math.sin(t*3))
    ov += actor(lerp_pose(gp, "land", 0.15*tap), TOPS[9] + 20, GROUND, "green", ground=GROUND, flip=True)
    return compose("c1_skim", ov, zoom=1.25, cx=clamp(bp[1] + 120, 400, 900), cy=430)

# --- up the rising staircase before it falls away ------------------------------------------------------
STEPS = [(470 + i*BS*1.2 + 32, GROUND - i*34) for i in range(9)]
def x1_climb(t):
    ov = platform(0, 384); cast = ["green", "orange", "purple", "red", "yellow", "blue"]
    last_arrive = {}
    for k, who in enumerate(cast):
        t0 = 0.3 + k*0.32; stops = [(330 - k*45, GROUND)] + STEPS; tt = t0; pp = None
        for i, (a, b) in enumerate(zip(stops, stops[1:])):
            last_arrive[i] = max(last_arrive.get(i, 0), tt + 0.36)
            j = M.jump(t, tt, a[0], b[0], a[1], b[1], air=0.30, height=40, wind=0.03, settle=0.03)
            if j and pp is None: pp = j
            tt += 0.36
        if t < t0: pp = (M.idle("side", t, seed=k), 330 - k*45, GROUND)
        if pp is None: pp = ("leap", STEPS[-1][0] + 60*(t - tt), STEPS[-1][1] - 200*(t - tt))
        ov += actor(pp[0], pp[1], pp[2], who, ground=pp[2] if pp[0] != "leap" else None)
        if who == "yellow": ov += shoulder_pig(pp[0], pp[1], pp[2], SC)
    for i, (x, y) in enumerate(STEPS):
        fall = seg(t, last_arrive.get(i, 9) + 0.5, last_arrive.get(i, 9) + 1.3)
        ov += block(x - 32, y + 500*fall*fall, "stone", alpha=1 - 0.6*fall)
    return compose("c1_void", ov, zoom=1.0 + 0.08*seg(t, 0, 7), cx=760, cy=380)

SHOTS = [
 ("card1", 5.0, card1, [(0.3, "sfx/footsteps.wav", .2)]),
 ("x1_tour", 10.0, x1_tour, [(0.0, "sfx/wind.wav", .35)] + [(0.6 + k*0.32, "sfx/pop_in.wav", .2) for k in range(18)]),
 ("x1_redpeel", 7.0, x1_redpeel, [(0.6, "sfx/stone_scrape.wav", .35), (1.6, "sfx/stone_scrape.wav", .3), (2.9, "sfx/dizzy.wav", .5), (4.6, "sfx/dizzy.wav", .35)]),
 ("x1_bluetip", 8.5, x1_bluetip, [(1.1 + k*1.35, "sfx/foot_plant.wav", .3) for k in range(5)] + [(0.0, "sfx/wind.wav", .2)]),
 ("x1_climb", 7.0, x1_climb, [(0.3, "sfx/footsteps.wav", .3), (1.4, "sfx/footsteps.wav", .3), (2.5, "sfx/rumble_grind.wav", .15)]
          + [(1.5 + k*0.45, "sfx/clunk.wav", .2) for k in range(6)]),
]
