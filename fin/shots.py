"""Finale: THE LAST BLOCK."""
import math
from engine import *
from stickman import POSES
import motion as M

VO = {
 "f_01": "Everything they've learned. All at once.",
 "f_03": "They've learned to cooperate. It only took four disasters.",
 "f_05": "One gap. Nothing left to build with. Except each other.",
 "f_10": "They didn't save the block. They saved each other. The block just happened to be there.",
}
GB = (927, 89)

def ring(x, y, r, frac, t):
    """Countdown ring: frac of the circle remaining, pulsing."""
    C = 2*math.pi*r; pulse = 1 + 0.06*math.sin(t*10)
    return (f'<circle cx="{x}" cy="{y}" r="{r*pulse:.1f}" fill="none" stroke="#ffffff" stroke-width="5" opacity="0.25"/>'
            f'<circle cx="{x}" cy="{y}" r="{r*pulse:.1f}" fill="none" stroke="#FF4A2A" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{C*frac:.1f} {C:.1f}" transform="rotate(-90 {x} {y})"/>')

# --- f_01: the tower and the countdown ----------------------------------------------------------
def f_01(t):
    ov = ice_floor(GROUND + 20) + ring(GB[0], GB[1], 50, 0.5 - 0.06*t, t)
    for i, (who, x) in enumerate([("green", 520), ("orange", 450), ("yellow", 380), ("red", 300), ("purple", 230), ("blue", 160)]):
        pose = lerp_pose(M.idle("side", t, seed=i*0.3), "peer", 0.0)
        pose = lerp_pose(pose, "land", 0.6*ease(seg(t, 3.6 + i*0.06, 4.0 + i*0.06)))   # everyone crouches, ready
        ov += actor(pose, x, GROUND + 20, who, ground=GROUND + 20)
        if who == "yellow": ov += carried_pig(pose, x, GROUND + 20, SC, 0.55)
    return compose("fin_tower", ov, zoom=1.0 + 0.05*seg(t, 0, 5), cx=640, cy=360, fade=seg(t, 0, 0.4))

# --- f_02: wall-runs and note blocks, all at once -------------------------------------------------
PL, PR = 280, 470            # pillar left x, right pillar x (left faces)
def pillars():
    g = ""
    for k in range(9):
        g += block(PL, GROUND - k*BS, "oak") + block(PR, GROUND - k*BS, "oak")
    return g
def zigzag(t, t0):
    """Wall-run up between the pillars: alternate plants on the right and left faces."""
    plants = []
    for k in range(6):
        y = GROUND - 30 - k*70
        plants.append(((PR - 44, y + 71), False) if k % 2 == 0 else ((PL + BS + 44, y + 71), True))
    if t < t0: return M.idle("side", t), 380, GROUND + 64, GROUND + 64, False
    tt = t0; prev = (380, GROUND + 64)
    for (p, fl) in plants:
        a = arc(t, tt, tt + 0.26, prev, p, 35)
        if a: return air_pose(a[2]), a[0], a[1], None, fl
        tt += 0.26
        if t < tt + 0.12: return "wallplant", p[0], p[1], None, fl
        tt += 0.12; prev = p
    top = (PR + 40, GROUND - 8*BS)
    a = arc(t, tt, tt + 0.35, prev, top, 60)
    if a: return air_pose(a[2]), a[0], a[1], None, False
    return M.idle("side", t), top[0], top[1], top[1], False

NOTES = [(700 + 88*i, GROUND + 40 - 62*i) for i in range(8)]
def f_02(t):
    ov = platform(-64, 1344, kind="grass") .replace("", "", 0)
    ov = platform(-64, 1344, top=GROUND + 64) + pillars()
    for i, (x, y) in enumerate(NOTES):
        hit = 1.2 + i*0.42
        ov += note_block(x, y, NOTE_COLS[i % 7], math.exp(-(t-hit)*3) if t > hit else 0)
    for who, t0 in (("orange", 0.3), ("green", 0.9)):
        pose, x, y, g, fl = zigzag(t, t0)
        ov += actor(pose, x, y, who, ground=g, flip=fl)
    # Purple taps out the beat on the note-block staircase
    tt = 0.8; prev = (620, GROUND + 64); pp = None
    for i, (x, y) in enumerate(NOTES):
        tgt = (x + 32, y)
        j = M.jump(t, tt, prev[0], tgt[0], prev[1], tgt[1], air=0.30, height=50, wind=0.06, settle=0.06)
        if j: pp = (j[0], j[1], j[2]); break
        tt += 0.42; prev = tgt
    if pp is None: pp = (M.idle("side", t), prev[0], prev[1]) if t >= tt else ("side", 620, GROUND + 64)
    ov += actor(pp[0], pp[1], pp[2], "purple", ground=pp[2])
    cam = 90*ease(seg(t, 1.0, 5.5))
    return compose("c1_gaps", ov, zoom=1.12, cx=640, cy=470 - cam)

# --- f_03: Yellow and Red boost each other -----------------------------------------------------------
LOW, HIGH = GROUND, GROUND - 3*BS
def f_03(t):
    ov = "".join(block(x, LOW, "grass") for x in range(320, 640, BS)) + "".join(block(x, HIGH, "grass") for x in range(576, 896, BS))
    # Red cups hands; Yellow steps in and springs up; Yellow then hauls Red up
    if t < 2.2: rp = (lerp_pose(M.idle("side", t, seed=2), "boost", ease(seg(t, 0.2, 0.6))), 520, LOW, LOW)
    elif t < 3.4: rp = (lerp_pose("boost", "cheer", ease(seg(t, 2.2, 2.5))*0.6), 520, LOW, LOW)
    elif t < 3.8:
        u = ease(seg(t, 3.4, 3.8)); rp = (lerp_pose("climb_a", "land", u), lerp(560, 600, u), lerp(LOW - 40, HIGH, u), HIGH if u > 0.9 else None)
    else: rp = (lerp_pose("land", M.idle("side", t, seed=2), ease(seg(t, 3.8, 4.1))), 600, HIGH, HIGH)
    if t < 0.7: yp = (M.idle("side", t, seed=0.5), 420, LOW, LOW)
    elif t < 1.0:
        a = arc(t, 0.7, 1.0, (420, LOW), (520 + 20, LOW - 70*SC), 30); yp = (air_pose(a[2]), a[0], a[1], LOW)
    elif t < 1.3: yp = ("land", 540, LOW - 70*SC, LOW)
    elif t < 1.9:
        a = arc(t, 1.3, 1.9, (540, LOW - 70*SC), (690, HIGH), 120); yp = (air_pose(a[2]), a[0], a[1], None)
    elif t < 3.0: yp = (lerp_pose("land", "pull", ease(seg(t, 2.6, 2.9))), 690, HIGH, HIGH) if t > 2.0 else ("land", 690, HIGH, HIGH)
    else: yp = (lerp_pose("pull", "recoil", ease(seg(t, 3.3, 3.7))), 690 - 40*ease(seg(t, 2.9, 3.1)), HIGH, HIGH)
    ov += actor(rp[0], rp[1], rp[2], "red", ground=rp[3])
    ov += actor(yp[0], yp[1], yp[2], "yellow", ground=yp[3], flip=(2.6 < t < 3.9))
    ov += carried_pig("carry", yp[1], yp[2], SC, 0.5, flip=(2.6 < t < 3.9))
    return compose("c1_gaps", ov, zoom=1.15, cx=600, cy=400)

# --- f_04: Blue's block cracks; Blue jumps anyway ---------------------------------------------------
def f_04(t):
    ov = "".join(block(x, GROUND - 40, "grass") for x in range(640, 960, BS))
    if t < 3.4:   # Blue's cracked block (crumbles away once Blue has jumped)
        cr = seg(t, 0.4, 1.0)
        ov += block(260, GROUND, "stone") + crack_path(jag(268, GROUND + 4, 316, GROUND + 60, n=4, amp=8, seed=2), cr, w=3, glow="#ffffff")
    for i, (who, x) in enumerate([("green", 700), ("orange", 760), ("purple", 820), ("red", 880), ("yellow", 940)]):
        pose = M.idle("side", t, seed=i, amount=1.0)
        if t > 4.2: pose = lerp_pose(pose, M.idle("cheer", t, seed=i), ease(seg(t, 4.2, 4.5)))
        ov += actor(pose, x, GROUND - 40, who, ground=GROUND - 40, flip=True)
    if t < 1.0: bp = (M.idle("side", t), 292, GROUND, GROUND)
    elif t < 3.0:   # frozen. breathe.
        breath = 0.5 + 0.5*math.sin((t-1.0)*2.2)
        bp = (lerp_pose(M.idle("freeze", t, amount=2.5), "side", 0.35*breath*seg(t, 2.0, 3.0)), 292, GROUND, GROUND)
    elif t < 3.15: bp = ("land", 292, GROUND, GROUND)
    elif t < 3.75:
        a = arc(t, 3.15, 3.75, (292, GROUND), (660, GROUND - 40), 130); bp = (air_pose(a[2]), a[0], a[1], None)
    else: bp = (lerp_pose("land", M.idle("side", t), ease(seg(t, 3.75, 4.05))), 660, GROUND - 40, GROUND - 40)
    ov += actor(bp[0], bp[1], bp[2], "blue", ground=bp[3])
    if t > 3.4:   # the cracked block crumbles away
        u = t - 3.4
        for k in range(6):
            ov += block(260 + (k % 3)*21, GROUND + (k//3)*21 + 0.5*900*u*u, "stone", size=21, alpha=max(0, 1 - u))
    tint = ("#000000", 0.25*seg(t, 1.0, 1.5)*(1 - seg(t, 3.0, 3.3)))
    return compose("c1_gaps", ov, zoom=1.12 + 0.08*seg(t, 1.0, 3.0) - 0.08*seg(t, 3.0, 3.3), cx=480, cy=420, tint=tint)

# --- f_05: one gap left; the golden block cracking --------------------------------------------------
def f_05(t):
    ov = "".join(block(x, GROUND, "grass") for x in range(100, 484, BS))
    ov += "".join(block(x, 300, "gold") for x in range(980, 1180, BS)) + golden(1080, 230, 1.2, 1.0, cracks=3 + int(t))
    ov += ring(1080, 230, 58, max(0.004, 0.08 - 0.011*t), t)
    for i, (who, x) in enumerate([("blue", 160), ("purple", 220), ("red", 280), ("yellow", 340), ("green", 400), ("orange", 455)]):
        pose = lerp_pose(M.idle("side", t, seed=i*0.3), "peer", 0.3)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "blue": ov += shoulder_pig(pose, x, GROUND, SC, 0.5)
    return compose("c1_gaps", ov, zoom=1.0 + 0.06*seg(t, 0, 5), cx=640, cy=400)

# --- f_06: the stack ---------------------------------------------------------------------------------
S2 = 0.5; SX = 380
STACK = [("green", 0.4), ("yellow", 1.2), ("red", 2.0), ("purple", 2.8), ("blue", 3.6)]
def stack_y(k):   # feet height of the k-th climber (0 = Green on Orange's hands)
    return GROUND - 74*S2 - k*186*S2
def f_06(t, launch=None):
    ov = "".join(block(x, GROUND, "grass") for x in range(100, 484, BS))
    ov += "".join(block(x, 300, "gold") for x in range(980, 1180, BS)) + golden(1080, 230, 1.2, 1.0, cracks=7)
    sway = 2*math.sin(t*2.5)
    ov += actor(M.idle("crouch_cup", t, amount=0.6), SX, GROUND, "orange", ground=GROUND, scale=S2)
    for k, (who, t0) in enumerate(STACK):
        ty = stack_y(k); tx = SX + sway*k
        if t < t0: pose, x, y = M.idle("side", t, seed=k), 160 + k*40, GROUND
        elif t < t0 + 0.45:
            a = arc(t, t0, t0 + 0.45, (160 + k*40, GROUND), (tx, ty), 60 + 40*k); pose, x, y = air_pose(a[2]), a[0], a[1]
        else: pose, x, y = lerp_pose("land", M.idle("front", t, seed=k, amount=0.5), ease(seg(t, t0 + 0.45, t0 + 0.7))), tx, ty
        ov += actor(pose, x, y, who, ground=GROUND if y == GROUND else None, scale=S2)
    # the pig, last, on Blue's head
    t0 = 4.4; ty = stack_y(4) - 232*S2
    if t < t0: ov += pig(150, GROUND, t, 0.45, ground=GROUND)
    else:
        a = arc(t, t0, t0 + 0.45, (150, GROUND), (SX + sway*5, ty), 260)
        px, py = (a[0], a[1]) if a else (SX + sway*5, ty)
        ov += pig(px - 10, py, t, 0.45)
    return compose("c1_gaps", ov, zoom=1.0)

# --- f_07: LAUNCH ---------------------------------------------------------------------------------
ORDER7 = ["green", "yellow", "red", "purple", "blue"]
def f_07(t):
    ov = "".join(block(x, GROUND, "grass") for x in range(100, 484, BS))
    ov += "".join(block(x, 300, "gold") for x in range(980, 1180, BS)) + golden(1080, 230, 1.2, 1.0, cracks=8)
    heave = ease(seg(t, 0.0, 0.3))
    ov += actor(lerp_pose("crouch_cup", "cheer", heave), SX, GROUND, "orange", ground=GROUND, scale=S2)
    # slow-motion spiral: real time runs at ~40% after the heave
    tau = 0.3 + max(0, t - 0.3)*0.42 if t > 0.3 else t
    for k, who in enumerate(ORDER7):
        y0 = stack_y(k); start = 0.25 + k*0.05
        if tau < start:
            ov += actor("front", SX, y0, who, scale=S2); continue
        u = clamp((tau - start)/1.6)
        end = (1010 - k*60, 250 + k*38)
        x = lerp(SX, end[0], u); y = lerp(y0, end[1], u) - (90 - k*10)*math.sin(math.pi*u)
        ov += M.speed_lines(x, y, 1, 0.5*(1-u), t=t, seed=k) + actor(M.spline_pose([POSES["launch"], POSES["leap"], POSES["reach"]], u, cyclic=False), x, y, who, scale=S2*1.1, rot=20*math.sin(u*math.pi + k))
        if who == "blue": ov += pig(x - 6, y - 232*S2*1.1, t, 0.45, rot=30*math.sin(u*5))
    return compose("c1_gaps", ov, zoom=1.0 + 0.1*ease(seg(t, 0.3, 4.5)), cx=760, cy=330)

# --- f_08: Purple's palm hits the block -----------------------------------------------------------
CR = [jag(470, 250, 745, 480, n=9, amp=22, seed=3), jag(610, 370, 690, 532, n=5, amp=14, seed=9), jag(462, 500, 750, 215, n=9, amp=20, seed=21)]
def f_08(t):
    seal = ease(seg(t, 0.9, 2.2))
    glowcol = "#FFF6C8" if seal < 0.5 else "#FFFFFF"
    ov = "".join(crack_path(c, 1, w=6 + 10*seal, glow=glowcol) for c in CR)
    if t > 1.0:   # light pouring out of the seams
        for k in range(12):
            a = k*math.pi/6 + t*0.3; r0 = 200; r1 = 200 + 500*seal
            ov += f'<line x1="{610 + r0*math.cos(a):.1f}" y1="{365 + r0*math.sin(a):.1f}" x2="{610 + r1*math.cos(a):.1f}" y2="{365 + r1*math.sin(a):.1f}" stroke="#FFF6C8" stroke-width="{14*seal:.1f}" opacity="{0.5*seal:.2f}" stroke-linecap="round"/>'
    # Purple's arm slamming in from the left, palm flat on the face
    reach = easeout(seg(t, 0.2, 0.5))
    hx = lerp(-60, 520, reach); hy = 380
    ov += (f'<line x1="-80" y1="{hy + 60}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#8E44C9" stroke-width="34" stroke-linecap="round"/>'
           f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="30" fill="#8E44C9"/>')
    ov += M.impact(hx + 20, hy, t - 0.5, "#ffffff")
    shake = 10*math.exp(-(t-0.5)*9)*math.sin(t*80) if t > 0.5 else 0
    return compose("h1_golden", ov, zoom=1.15, cx=620 + shake, cy=370, flash=ease(seg(t, 3.4, 4.5)))

# --- f_09: the course rebuilds; they land in a heap --------------------------------------------------
PILE = [  # who, hip x, height above platform, face-up?, tilt   (Red at the very bottom)
    ("red", 640, 0, True, 0), ("orange", 668, 16, False, -4), ("green", 610, 30, True, 5),
    ("yellow", 660, 44, False, 3), ("purple", 625, 58, True, -6), ("blue", 650, 74, False, 2)]
def heap(t, t_land=3.0, scale=SC, exclude=()):
    """The cast lands one by one into a single stacked pile on the golden platform."""
    g = ""
    for k, (who, x, h, up, tilt) in enumerate(PILE):
        if who in exclude: continue
        tl = t_land + k*0.15; final_y = GROUND - h
        if t < tl:   # falling in, rotating to lie flat
            u = clamp(1 - (tl - t)/0.9); y = lerp(-220, final_y - 100*scale, u*u)
            g += actor("fall", x, y + 110*scale, who, scale=scale, rot=(-90 if up else 90)*u)
        else:
            g += lying(x, final_y, who, scale=scale, face_up=up, pose="fall" if who != "red" else "side", tilt=tilt)
    return g

def f_09(t):
    ov = ""
    spots = [(80 + c*96, 150 + r*95) for r in range(4) for c in range(13) if (c + r) % 5 != 4]   # tidy rows, gaps in a pattern
    for k, (x, y) in enumerate(spots):
        tk = 0.2 + (x/1280)*2.2 + (y - 150)/95*0.12
        u = seg(t, tk, tk + 0.25)
        if u > 0:
            s = BS*0.6*(0.3 + 0.7*ease(u))*(1 + 0.15*math.sin(math.pi*u)*(u < 1))
            ov += block(x - s/2, y - s/2, ["grass", "oak", "stone"][k % 3], size=s, alpha=ease(u))
    ov += "".join(block(x, GROUND, "gold") for x in range(480, 800, BS))
    ov += heap(t)
    return compose("c1_start", ov, zoom=1.0 + 0.1*seg(t, 3.0, 6.0), cx=640, cy=470, flash=1 - seg(t, 0, 0.8))

# --- f_10: Blue emerges, pig on head ----------------------------------------------------------------
TOP = GROUND - 74    # top of the pile
def blue_up(t):
    """Blue, the one on top, sits up out of the pile and gets to its feet (pig on Blue's head)."""
    u = ease(seg(t, 0.4, 1.6))
    if u < 1:
        g = actor(lerp_pose("fall", "land", u), 650, TOP + 110*SC*(1-u)*0.9, "blue", rot=90*(1-u))
        hx = 650 + 80*(1-u); hy = TOP - 200*SC*u - 10
    else:
        g = actor(M.idle("freeze", t, amount=1.2), 650, TOP, "blue"); hx, hy = 650, TOP - 230*SC
    return g + pig(hx - 8, hy - 4, t, 0.5, rot=12*(1-u))

def f_10(t):
    ov = "".join(block(x, GROUND, "gold") for x in range(480, 800, BS)) + heap(99, 0, exclude=("blue",)) + blue_up(t)
    return compose("c1_start", ov, zoom=1.35, cx=640, cy=470)

def f_11(t):
    ov = "".join(block(x, GROUND, "gold") for x in range(480, 800, BS)) + heap(99, 0, exclude=("blue",)) + blue_up(9)
    # Red, squashed at the very bottom, raises one hand out of the pile: thumbs up
    ov += thumbs_up(588, GROUND - 6, SC*1.25, "#E0262B", ease(seg(t, 0.4, 0.9)))
    return compose("c1_start", ov, zoom=1.35, cx=620, cy=480, fade=1 - seg(t, 1.6, 1.7))

def end_card(t):
    return card([("PARKOUR:", 40, -40), ("THE LAST BLOCK", 78, 30)], u=seg(t, 0.3, 1.2))

SHOTS = [
 ("f_01", 5.0, f_01, [(1.0, "ch5/vo/c5_06.wav", 0.0), (1.2, "fin/vo/f_01.wav", 1.0), (0.0, "sfx/heartbeat.wav", .35)]),
 ("f_02", 6.0, f_02, [(0.56 + k*0.38, "sfx/foot_plant.wav", .4) for k in range(6)] + [(1.16 + k*0.38, "sfx/foot_plant.wav", .3) for k in range(6)]
          + [(1.2 + i*0.42, f"sfx/{n}.wav", .35) for i, n in enumerate(["note_c4", "note_g4", "note_a4", "note_c5", "note_e5", "note_g5", "note_e5", "note_c5"])]),
 ("f_03", 6.5, f_03, [(0.95, "sfx/foot_plant.wav", .4), (1.3, "sfx/whoosh.wav", .45), (2.0, "sfx/palm_slap.wav", .6), (2.3, "fin/vo/f_03.wav", 1.0), (3.4, "sfx/grab.wav", .4)]),
 ("f_04", 5.5, f_04, [(0.4, "sfx/crack_sharp.wav", .4), (1.0, "sfx/heartbeat.wav", .7), (3.15, "sfx/whoosh.wav", .5), (3.75, "sfx/foot_plant.wav", .5),
                      (4.2, "sfx/clap.wav", .35), (4.6, "sfx/oink.wav", .6)]),
 ("f_05", 6.5, f_05, [(0.0, "sfx/string_hold.wav", .45), (0.6, "fin/vo/f_05.wav", 1.0), (2.0, "sfx/crack_sharp.wav", .2)]),
 ("f_06", 5.3, f_06, [(0.0, "sfx/string_hold.wav", .3)] + [(t0 + 0.45, f"sfx/{n}.wav", .5) for (w, t0), n in zip(STACK, ["note_c4", "note_g4", "note_c5", "note_e5", "note_g5"])]
          + [(4.85, "sfx/chime_up.wav", .35)]),
 ("f_07", 4.5, f_07, [(0.25, "sfx/orch_hit.wav", .75), (0.3, "sfx/whoosh.wav", .6)]),
 ("f_08", 4.5, f_08, [(0.5, "sfx/palm_slap.wav", .8), (0.55, "sfx/bass_hit.wav", .5), (0.9, "sfx/crystal_sweep.wav", .7)]),
 ("f_09", 6.0, f_09, [(0.1, "sfx/clicks_cascade.wav", .55), (3.0, "sfx/snow_thud.wav", .5), (3.3, "sfx/snow_thud.wav", .4), (3.6, "sfx/distant_thud.wav", .6)]),
 ("f_10", 10.0, f_10, [(1.6, "sfx/oink_proud.wav", .7), (2.4, "fin/vo/f_10.wav", 1.0)]),
 ("f_11", 3.0, f_11, [(0.5, "sfx/clap.wav", .2), (1.55, "sfx/record_scratch.wav", .7)]),
 ("f_end", 5.0, end_card, []),
]

# ================================================================ additions
card6 = chapter_card(None, "THE LAST BLOCK", "yellow")

def xf_climb2(t):
    """Red and Blue wall-run the pillars; Yellow hops the note blocks with the pig."""
    ov = platform(-64, 1344, top=GROUND + 64) + pillars()
    for i, (x, y) in enumerate(NOTES):
        hit = 1.0 + i*0.42
        ov += note_block(x, y, NOTE_COLS[i % 7], math.exp(-(t-hit)*3) if t > hit else 0)
    for who, t0 in (("red", 0.3), ("blue", 1.0)):
        pose, x, y, g, fl = zigzag(t, t0)
        ov += actor(pose, x, y, who, ground=g, flip=fl)
    tt = 0.6; prev = (620, GROUND + 64); pp = None
    for i, (x, y) in enumerate(NOTES):
        tgt = (x + 32, y)
        j = M.jump(t, tt, prev[0], tgt[0], prev[1], tgt[1], air=0.30, height=50, wind=0.06, settle=0.06)
        if j: pp = (j[0], j[1], j[2]); break
        tt += 0.42; prev = tgt
    if pp is None: pp = (M.idle("side", t), prev[0], prev[1]) if t >= tt else ("side", 620, GROUND + 64)
    ov += actor(pp[0], pp[1], pp[2], "yellow", ground=pp[2]) + carried_pig(pp[0], pp[1], pp[2], SC, 0.5)
    cam = 90*ease(seg(t, 1.0, 5.5))
    return compose("c1_gaps", ov, zoom=1.12, cx=640, cy=470 - cam)

def xf_slowmo(t):
    u = seg(t, 0, 6)
    CAM.update(zoom=lerp(1.8, 1.4, u), cx=lerp(470, 900, ease(u)), cy=lerp(430, 260, ease(u)))
    try: return f_07(0.3 + t*0.45)
    finally: CAM.clear()

def xf_rebuild(t):
    ov = ""
    spots = [(60 + c*80, 110 + r*85) for r in range(5) for c in range(15) if (c + 2*r) % 6 != 5]
    for k, (x, y) in enumerate(spots):
        tk = 0.3 + math.hypot(x - 640, y - 300)/700*4.0
        u = seg(t, tk, tk + 0.3)
        if u > 0:
            s = 48*(0.3 + 0.7*ease(u))*(1 + 0.15*math.sin(math.pi*u)*(u < 1))
            ov += block(x - s/2, y - s/2, ["grass", "oak", "stone", "grass"][k % 4], size=s, alpha=ease(u))
    ov += golden(640, 300, 1.3, 1.0 + 0.3*math.sin(t*3))
    for k in range(10):
        a = k*math.pi/5 + t*0.4; r1 = 60 + 300*seg(t, 0, 3)
        ov += f'<line x1="{640 + 50*math.cos(a):.1f}" y1="{300 + 50*math.sin(a):.1f}" x2="{640 + r1*math.cos(a):.1f}" y2="{300 + r1*math.sin(a):.1f}" stroke="#FFF1B0" stroke-width="6" opacity="{0.35*(1 - seg(t, 4, 8)):.2f}" stroke-linecap="round"/>'
    return compose("c1_start", ov, zoom=1.0 + 0.08*seg(t, 0, 8), cx=640, cy=330, flash=1 - seg(t, 0, 0.6))

CREDITS = [("PARKOUR: THE LAST BLOCK", 44, None), ("", 20, None), ("STARRING", 24, None),
           ("RED", 34, "red"), ("GREEN", 34, "green"), ("YELLOW", 34, "yellow"), ("BLUE", 34, "blue"),
           ("ORANGE", 34, "orange"), ("PURPLE", 34, "purple"), ("AND THE PIG", 34, "pig"), ("", 20, None),
           ("__cast__", 150, None), ("No pigs were harmed.", 30, None), ("", 60, None), ("THE END", 52, None)]
def credits(t):
    ov = ""; y0 = H + 40 - 62*t; y = y0
    for text, size, who in CREDITS:
        if -80 < y < H + 80:
            if text == "__cast__":   # the whole cast, waving goodbye
                for k, c in enumerate(["red", "green", "yellow", "blue", "orange", "purple"]):
                    wave = lerp_pose("front", "wave", 0.5 + 0.5*math.sin(t*5 + k))
                    ov += actor(M.idle(wave, t, seed=k), W/2 - 250 + k*90, y + 110, c, scale=0.45)
                ov += pig(W/2 + 300, y + 110, t, 0.6)
            else:
                ov += svg_text(W/2, y, text, size, "#FFD65A" if size >= 34 else "#BFBFBF", weight="bold" if size >= 30 else "normal")
        y += size + 26
    last = y0 + sum(s + 26 for _, s, _ in CREDITS[:-1])
    if last < H/2: ov = ov.replace(f'y="{last:.1f}"', f'y="{H/2:.1f}"')
    return compose(None, ov, black=True, fade=1 - seg(t, 21.0, 22.0))

SHOTS += [
 ("card6", 5.0, card6, [(0.3, "sfx/footsteps.wav", .2)]),
 ("xf_climb2", 6.0, xf_climb2, [(0.56 + k*0.38, "sfx/foot_plant.wav", .35) for k in range(6)] + [(1.26 + k*0.38, "sfx/foot_plant.wav", .3) for k in range(6)]
          + [(0.96 + i*0.42, f"sfx/{n}.wav", .3) for i, n in enumerate(["note_g5", "note_e5", "note_c5", "note_g4", "note_c5", "note_e5", "note_g5", "note_c5"])]),
 ("xf_slowmo", 6.0, xf_slowmo, [(0.0, "sfx/wind.wav", .35), (0.0, "sfx/string_hold.wav", .3)]),
 ("xf_rebuild", 8.0, xf_rebuild, [(0.2, "sfx/clicks_cascade.wav", .45), (3.5, "sfx/clicks_cascade.wav", .35), (0.0, "sfx/crystal_sweep.wav", .35)]),
 ("credits", 22.0, credits, [(0.0, "sfx/note_c4.wav", .3), (0.5, "sfx/note_e5.wav", .25), (1.0, "sfx/note_g5.wav", .25), (20.6, "sfx/oink_proud.wav", .5)]),
]
