"""Chapter 3: THE NOTE BLOCK BRIDGE."""
import math
from engine import *
from stickman import POSES
import motion as M

VO = {
 "c3_01": "Every step makes a note. And every note is a clue. If you listen, the bridge tells you where to step.",
 "c3_02": "Purple's figured out the bridge is a song. Red has figured out the bridge is a floor.",
 "c3_04": "For thirty seconds, they are a very organized group.",
 "c3_07": "That was the easy part.",
}
EDGE = 384
NB = [EDGE + 64*i for i in range(16)]     # bridge block x positions
DULL = {5}
def bridge(t, fall=None, shudder=0.0, glow_at=None, upto=16):
    g = ""
    for i, x in enumerate(NB[:upto]):
        y = GROUND + 2*math.sin(t*2 + i*0.7); a = 1.0
        if shudder: y += shudder*math.sin(t*60 + i)
        if fall and fall.get(i) is not None and t >= fall[i]:
            f = t - fall[i]; y += 0.5*1600*f*f; a = max(0, 1 - f*1.2)
        gl = glow_at(i, t) if glow_at else 0.0
        if a > 0: g += note_block(x, y, NOTE_COLS[i % 7], gl, a, dull=(i in DULL))
    return g

def edge_platform(): return platform(-64, EDGE)
def stepping_glow(walker_x):
    """Blocks glow briefly when a foot is on them."""
    def f(i, t):
        return max([math.exp(-abs(x - (NB[i]+32))/26) for x in walker_x(t)] + [0])
    return f

def sawdust(x, y, t, t0):
    g = ""
    for k in range(6):
        ph = ((t - t0)*0.8 + k/6) % 1
        g += f'<rect x="{x + 10 + 6*math.sin(k):.1f}" y="{y + 40*ph:.1f}" width="3" height="3" fill="#C9A06A" opacity="{1-ph:.2f}"/>'
    return g

# --- shot 1: first steps -----------------------------------------------------------------------
def c3_01(t):
    gpose, gx = walker(t, 1.5, 330, 620, 120, seed=0.4)
    ypose, yx = walker(t, 3.0, 250, 520, 120, seed=0.9)
    ov = edge_platform() + bridge(t, glow_at=stepping_glow(lambda tt: [walker(tt, 1.5, 330, 620, 120)[1], walker(tt, 3.0, 250, 520, 120)[1]]))
    for i, (who, x) in enumerate([("red", 60), ("orange", 120), ("blue", 175), ("purple", 300)]):
        ov += actor(M.idle("side", t, seed=i*0.5), x, GROUND, who, ground=GROUND)
    # Yellow, still shaking sawdust out of one ear
    tilt = 8*math.sin(t*9)*(t < 3.0)
    ov += actor(gpose, gx, GROUND, "green", ground=GROUND)
    ov += actor(ypose, yx, GROUND, "yellow", ground=GROUND, rot=tilt) + shoulder_pig(ypose, yx, GROUND, SC)
    pose = POSES[ypose] if isinstance(ypose, str) else ypose
    ov += sawdust(yx + pose[1][0]*SC, GROUND + pose[1][1]*SC, t, 0)
    return compose("c1_void", ov, zoom=1.08, cx=560, cy=430, fade=seg(t, 0, 0.3))

# --- shot 2: Purple hears the song; Red sees a floor -------------------------------------------
GOOD = [i for i in range(16) if i not in DULL]
def c3_02(t):
    def glow(i, tt):
        if i in DULL: return 0
        k = GOOD.index(i); return max(0, math.sin(math.pi*clamp((tt - 1.4 - k*0.18)/0.6)))
    ov = edge_platform() + bridge(t, glow_at=glow)
    ov += actor(M.idle("side", t, seed=0.4), 620, GROUND, "green", ground=GROUND)
    ov += actor(M.idle("side", t, seed=0.9), 520, GROUND, "yellow", ground=GROUND) + shoulder_pig(M.idle("side", t, seed=0.9), 520, GROUND, SC)
    for i, (who, x) in enumerate([("orange", 120), ("blue", 175)]):
        ov += actor(M.idle("side", t, seed=i*0.5), x, GROUND, who, ground=GROUND)
    # Purple: listens (head tilt), then points along the glowing path
    lis = ease(seg(t, 0.2, 0.8)); pt = ease(seg(t, 1.3, 1.6))
    pp = lerp_pose(M.idle("side", t, seed=1.1), "point", pt)
    ov += actor(pp, 330, GROUND, "purple", ground=GROUND, rot=-7*lis*(1-pt))
    # Red: bounces impatiently, stomping the floor
    stomp = abs(math.sin(t*6))
    ov += actor(lerp_pose(M.idle("side", t, seed=2.0), "land", 0.5*stomp), 255, GROUND, "red", ground=GROUND)
    return compose("c1_void", ov, zoom=1.08, cx=560, cy=430)

# --- shot 3: Red stomps the dull block; Orange pulls Red back up --------------------------------
def c3_03(t):
    fall = {5: 0.95}
    ov = edge_platform() + bridge(t, fall=fall)
    hang_x, hang_y = NB[6] - 9*SC + 2, GROUND + 214*SC
    if t < 0.6: rp = (M.idle("side", t, seed=2.0), NB[4]+32, GROUND, GROUND, 0)
    elif t < 0.9:
        a = arc(t, 0.6, 0.9, (NB[4]+32, GROUND), (NB[5]+32, GROUND), 30); rp = (air_pose(a[2]), a[0], a[1], GROUND, 0)
    elif t < 1.0: rp = ("land", NB[5]+32, GROUND, GROUND, 0)
    elif t < 1.35:
        u = (t-1.0)/0.35; rp = (lerp_pose("land", "fall", u), lerp(NB[5]+32, hang_x, u), GROUND + 120*u*u, None, 0)
    elif t < 2.6:
        rp = ("hang", hang_x, hang_y, 5*math.sin((t-1.35)*6)*math.exp(-(t-1.35)), None)
    else:
        u = ease(seg(t, 2.6, 3.2))
        pose = lerp_pose("hang", "climb_a", u) if u < 1 else lerp_pose("land", M.idle("side", t, seed=2), ease(seg(t, 3.2, 3.6)))
        rp = (pose, lerp(hang_x, NB[6]+20, u), lerp(hang_y, GROUND, u), 0, GROUND if u >= 1 else None)
    # Orange hops over and hauls Red up
    if t < 1.5: op = (M.idle("side", t, seed=0.2), NB[8]+20, GROUND)
    elif t < 1.9:
        a = arc(t, 1.5, 1.9, (NB[8]+20, GROUND), (NB[6]+46, GROUND), 40); op = (air_pose(a[2]), a[0], a[1])
    elif t < 3.3:
        op = (lerp_pose(lerp_pose("land", "pull", ease(seg(t, 1.9, 2.2))), "recoil", 0.6*ease(seg(t, 2.6, 3.1))), NB[6]+46, GROUND)
    else: op = (M.idle("side", t, seed=0.2), NB[6]+50, GROUND)
    ov += actor(op[0], op[1], op[2], "orange", ground=GROUND, flip=True)
    ov += actor(rp[0], rp[1], rp[2], "red", ground=rp[3], rot=rp[4])
    ov += M.impact(NB[5]+32, GROUND+10, t-0.95, "#9b948e")
    for i, (who, x) in enumerate([("purple", 300), ("blue", 175)]):
        ov += actor(lerp_pose(M.idle("side", t, seed=i), "recoil", 0.5*math.exp(-max(0, t-1.0)*2)*(t > 1.0)), x, GROUND, who, ground=GROUND)
    return compose("c1_void", ov, zoom=1.12, cx=560, cy=450)

# --- shot 4: marching in time behind Purple --------------------------------------------------------
BEAT = 0.48
LINE = [("purple", 0), ("green", 70), ("yellow", 140), ("orange", 210), ("red", 280), ("blue", 350)]
def march_x(t, lag): return 470 - lag + 64*max(0, t - 0.5)/BEAT     # one block per beat
def c3_04(t):
    xs = [march_x(t, lag) for _, lag in LINE]
    ov = edge_platform() + bridge(t, glow_at=stepping_glow(lambda tt: [march_x(tt, lag) for _, lag in LINE]))
    for who, lag in LINE:
        x = march_x(t, lag); d = x - (470 - lag)
        pose = M.walk_at(d, SC) if t > 0.5 else M.idle("side", t, seed=lag/100)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    return compose("c1_void", ov, zoom=1.0, cx=640, cy=400)

def march_cues(dur=6.5):
    cues = []; k = 0; t = 0.5
    while t < dur - 0.2:
        cues.append((t, "sfx/note_bass.wav", .45))
        if k >= 3: cues.append((t, ["sfx/note_c5.wav", "sfx/note_e5.wav", "sfx/note_g5.wav", "sfx/note_e5.wav"][k % 4], .3))
        if k >= 6: cues.append((t + BEAT/2, "sfx/clap.wav", .3))
        if k >= 9: cues.append((t + BEAT/2, "sfx/note_g4.wav", .22))
        t += BEAT; k += 1
    return cues

# --- shot 5: the pig hops down... HONK ------------------------------------------------------------
def c3_05(t):
    shud = 4*seg(t, 1.1, 1.3)*math.exp(-max(0, t-1.3)*0.8)
    ov = edge_platform() + bridge(t, shudder=shud)
    for i, (who, lag) in enumerate(LINE):
        x = march_x(4.0, lag) - 120
        freeze = ease(seg(t, 1.05, 1.25))
        pose = lerp_pose(M.idle("side", t, seed=i*0.3), "freeze", 0.7*freeze)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow":
            yx = x
            if t < 0.5: ov += shoulder_pig(pose, x, GROUND, SC)
    if t >= 0.5:
        a = arc(t, 0.5, 1.0, (yx - 14, GROUND - 160*SC), (yx + 40, GROUND), 30)
        px, py = (a[0], a[1]) if a else (yx + 40, GROUND)
        ov += pig(px, py, t, 0.6, ground=GROUND)
    return compose("c1_void", ov, zoom=1.15, cx=560, cy=440, cy_shake=None) if False else compose("c1_void", ov, zoom=1.15, cx=560 + shud*2*math.sin(t*50), cy=440)

# --- shot 6: the bridge collapses; everyone sprints; Blue makes the last leap ----------------------
RIGHT0 = 1024
def c3_06_runner(t, x0, target, t0=0.55, speed=330):
    """Sprint right, jump the final gap at 1000, stop at target."""
    t_edge = t0 + max(0, (935 - x0))/speed
    if t < t0: return M.idle("side", t, seed=x0/100), x0, GROUND, GROUND
    if t < t_edge:
        x = x0 + speed*(t-t0); return M.run_at(x-x0, SC), x, GROUND, GROUND
    j = M.jump(t, t_edge, 935, 1050, GROUND, GROUND, air=0.32, height=70, wind=0.03, settle=0.08)
    if j: return j[0], j[1], j[2], GROUND if (j[1] < 960 or j[1] > RIGHT0) else None
    t1 = t_edge + 0.43; d = clamp((t - t1)*speed*0.8, 0, abs(target - 1050))
    if d >= abs(target - 1050): return M.idle("side", t, seed=x0/50), target, GROUND, GROUND
    return M.run_at(d, SC), 1050 + d, GROUND, GROUND

def c3_06(t):
    fall = {i: 0.55 + 0.30*i for i in range(9)}
    ov = edge_platform() + bridge(t, fall=fall, upto=9) + platform(RIGHT0, 1344)
    for who, x0, tg in (("purple", 720, 1290), ("orange", 650, 1235), ("red", 590, 1180), ("green", 530, 1125), ("yellow", 470, 1072)):
        pose, x, y, gr = c3_06_runner(t, x0, tg)
        if who in ("green", "yellow") and t > 3.1:   # grab Blue and yank
            u = ease(seg(t, 3.1, 3.3)); h = ease(seg(t, 3.5, 3.9))
            pose = lerp_pose(lerp_pose(M.idle("side", t), "pull", u), "recoil", 0.7*h)
        ov += actor(pose, x, y, who, ground=gr, flip=(who in ("green", "yellow") and t > 3.1))
        if who == "yellow": ov += shoulder_pig(pose, x, y, SC, flip=t > 3.1)
    # Blue: last, the blocks vanishing right behind every step
    if t < 0.7: bp = (lerp_pose(M.idle("side", t), "freeze", 0.6), 430, GROUND, GROUND, 0)
    elif t < 2.7:
        x = 430 + 260*(t-0.7); bp = (M.run_at(x-430, SC), x, GROUND, GROUND, 0)
    elif t < 3.05:   # the leap comes up short...
        hx, hy = 1024 - 9*SC, GROUND + 214*SC
        a = arc(t, 2.7, 3.05, (950, GROUND), (hx, hy), 90); bp = (lerp_pose(air_pose(a[2], False), "hang", a[2]**3), a[0], a[1], None, 0)
    elif t < 3.5:    # ...one hand on the edge
        bp = ("hang", 1024 - 9*SC, GROUND + 214*SC, 6*math.sin((t-3.05)*9), None)
    else:            # Green and Yellow haul Blue up
        u = ease(seg(t, 3.5, 3.9))
        pose = lerp_pose("hang", "climb_a", u) if u < 1 else lerp_pose("land", M.idle("side", t), ease(seg(t, 3.9, 4.2)))
        bp = (pose, lerp(1024 - 9*SC, 1040, u), lerp(GROUND + 214*SC, GROUND, u), 0, GROUND if u >= 1 else None)
    ov += actor(bp[0], bp[1], bp[2], "blue", ground=bp[3])
    v = 1 if 0.7 < t < 2.9 else 0
    ov += M.speed_lines(bp[1], bp[2], 1, 0.6*v, t=t)
    return compose("c1_void", ov, zoom=1.0, fade=1 - seg(t, 5.8, 6.5))

# --- shot 7: burning sky; one drop of lava ---------------------------------------------------------
def haze(t):
    g = ""
    for k in range(6):
        y = 200 + k*60; pts = " ".join(f"{x},{y + 6*math.sin(x/40 + t*3 + k):.1f}" for x in range(0, 1300, 40))
        g += f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="2" opacity="0.12"/>'
    return g

def c3_07(t):
    ov = platform(-64, 1344, kind="stone", under="dark") + haze(t)
    for i, (who, x) in enumerate([("blue", 520), ("green", 600), ("yellow", 440), ("red", 360), ("orange", 680), ("purple", 760)]):
        pose = M.idle("side", t, seed=i*0.4)
        if who == "blue": pose = lerp_pose(pose, "recoil", 0.8*ease(seg(t, 2.6, 2.8)) - 0.3*ease(seg(t, 3.4, 4.0)))
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    # the drop
    if t < 2.6:
        y = -20 + 0.5*1100*max(0, t-1.4)**2 if t > 1.4 else -20
        ov += f'<ellipse cx="560" cy="{min(y, GROUND):.1f}" rx="7" ry="10" fill="#FF6A1F"/><circle cx="560" cy="{min(y, GROUND)-3:.1f}" r="4" fill="#FFC24A"/>'
    else:
        u = seg(t, 2.6, 4.5)
        ov += f'<ellipse cx="560" cy="{GROUND:.1f}" rx="{10+6*u:.1f}" ry="4" fill="#3A1A10" opacity="0.8"/>'
        for k in range(4):
            ph = ((t-2.6)*0.7 + k*0.25) % 1
            ov += f'<circle cx="{560 + 8*math.sin(k*2 + t*3):.1f}" cy="{GROUND - 10 - 80*ph:.1f}" r="{5+10*ph:.1f}" fill="#eee" opacity="{0.5*(1-ph)*(1-u*0.5):.2f}"/>'
    return compose("heat", ov, zoom=1.0 + 0.05*seg(t, 0, 5.5), cx=560, cy=420, fade=seg(t, 0, 0.6))

def first_cues():
    c = [(2.0, "sfx/note_c5.wav", .4), (2.53, "sfx/note_e5.wav", .4), (3.07, "sfx/note_g5.wav", .4), (3.6, "sfx/note_c5.wav", .35),
         (4.1, "sfx/note_g4.wav", .4), (4.65, "sfx/note_a4.wav", .4), (5.2, "sfx/note_c4.wav", .4)]
    return c

SHOTS = [
 ("c3_01", 8.0, c3_01, [(0.4, "ch3/vo/c3_01.wav", 1.0)] + first_cues()),
 ("c3_02", 6.0, c3_02, [(0.4, "ch3/vo/c3_02.wav", 1.0)] + [(1.4 + k*0.18, f"sfx/{n}.wav", .18) for k, n in enumerate(["note_c5", "note_e5", "note_g5", "note_c5", "note_e5", "note_g5"])]),
 ("c3_03", 4.2, c3_03, [(0.88, "sfx/buzzer.wav", .55), (1.0, "sfx/fall_whistle.wav", .3), (1.3, "sfx/grab.wav", .45), (1.85, "sfx/foot_plant.wav", .4), (2.65, "sfx/grab.wav", .5)]),
 ("c3_04", 6.5, c3_04, [(1.6, "ch3/vo/c3_04.wav", 1.0)] + march_cues(6.5)),
 ("c3_05", 3.5, c3_05, [(0.0, "sfx/note_bass.wav", .4), (0.48, "sfx/note_c5.wav", .3), (0.98, "sfx/honk.wav", .7), (1.15, "sfx/clunk.wav", .4)]),
 ("c3_06", 6.5, c3_06, [(0.55, "sfx/cascade_down.wav", .5), (0.55, "sfx/footsteps.wav", .35), (1.6, "sfx/footsteps.wav", .35),
                        (2.7, "sfx/whoosh.wav", .4), (3.05, "sfx/grab.wav", .5), (3.5, "sfx/grab.wav", .45), (4.0, "sfx/low_note.wav", .55)]),
 ("c3_07", 7.0, c3_07, [(2.6, "sfx/sizzle.wav", .6), (3.6, "ch3/vo/c3_07.wav", 1.0)]),
]

# ================================================================ additions
card3 = chapter_card(3, "THE NOTE BLOCK BRIDGE", "purple")

def x3_test(t):
    """Blue tests the first note block with one toe... ting... and hops right back."""
    ov = edge_platform() + bridge(t, glow_at=lambda i, tt: math.exp(-(tt - 2.05)*4) if (i == 0 and tt > 2.05) else 0)
    for i, (who, x) in enumerate([("red", 60), ("orange", 120), ("purple", 200), ("yellow", 260), ("green", 300)]):
        pose = M.idle("side", t, seed=i*0.5)
        if who == "green": pose = lerp_pose(pose, "shrug", 0.6*ease(seg(t, 3.6, 4.2)))
        ov += actor(pose, x, GROUND, who, ground=GROUND, rot=(-8*math.sin(math.pi*seg(t, 3.6, 4.6)) if who == "green" else 0))
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    if t < 1.6: bp = (lerp_pose(M.idle("side", t, seed=1.3), "peer", ease(seg(t, 0.5, 1.2))), 350, GROUND)
    elif t < 2.05:
        a = arc(t, 1.6, 2.05, (350, GROUND), (410, GROUND), 22); bp = (lerp_pose("peer", "land", a[2]), a[0], a[1])
    elif t < 2.25: bp = ("freeze", 410, GROUND)
    elif t < 2.65:
        a = arc(t, 2.25, 2.65, (410, GROUND), (340, GROUND), 40); bp = ("recoil", a[0], a[1])
    else: bp = (lerp_pose("recoil", M.idle("side", t, seed=1.3), ease(seg(t, 2.65, 3.2))), 340, GROUND)
    ov += actor(bp[0], bp[1], bp[2], "blue", ground=GROUND)
    return compose("c1_void", ov, zoom=1.25, cx=360, cy=440, fade=seg(t, 0, 0.4))

def x3_march2(t):
    CAM.update(zoom=1.45, cx=march_x(t, 120) + 20, cy=470)
    try: return c3_04(t)
    finally: CAM.clear()

def x3_frozen(t):
    """Very slowly, every head turns to the pig."""
    u = ease(seg(t, 0.0, 4.5))
    CAM.update(zoom=lerp(2.2, 1.15, u), cx=lerp(march_x(4.0, 140) - 80, 560, u), cy=lerp(520, 440, u))
    try: return c3_05(1.4 + t*0.35)
    finally: CAM.clear()

def x3_breathe(t):
    ov = edge_platform() + platform(384, 1344)
    for i, (who, x) in enumerate([("blue", 380), ("yellow", 470), ("green", 560), ("red", 650), ("orange", 740), ("purple", 830)]):
        if t < 4.2:
            pose = lerp_pose(M.idle("side", t, seed=i, amount=2.5), "land", 0.6) if who != "blue" else M.idle("sit", t, amount=2.5)
            ov += actor(pose, x, GROUND, who, ground=GROUND)
        else:
            pose, xx = walker(t, 4.2 + i*0.1, x, 2000, 110, seed=i); ov += actor(pose, xx, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig("side", x if t < 4.2 else walker(t, 4.2 + 0.1, x, 2000, 110)[1], GROUND, SC)
    return compose("c1_void", ov, zoom=1.05, cx=640, cy=420, tint=("#FF7A2A", 0.35*seg(t, 3.0, 7.0)))

SHOTS += [
 ("card3", 5.0, card3, [(0.3, "sfx/footsteps.wav", .2)]),
 ("x3_test", 6.0, x3_test, [(2.05, "sfx/tiny_note.wav", .5), (2.3, "sfx/whoosh.wav", .25), (3.8, "sfx/wobble.wav", .2)]),
 ("x3_march2", 6.0, x3_march2, march_cues(6.0)),
 ("x3_frozen", 5.0, x3_frozen, [(0.6, "sfx/oink_small.wav", .4)]),
 ("x3_breathe", 7.5, x3_breathe, [(0.0, "sfx/wind.wav", .25), (4.3, "sfx/footsteps.wav", .25)]),
]
