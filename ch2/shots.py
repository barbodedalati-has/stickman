"""Chapter 2: THE WOODEN WALLS."""
import math
from engine import *
from stickman import POSES
import motion as M

VO = {
 "c2_01": "Walls. Which means wall running. Which means somebody is about to hate walls.",
 "c2_02": "That's what practice looks like. Remember it.",
 "c2_04": "They both think they've won. Neither of them noticed what Orange just opened.",
 "c2_06": "A bridge. Built out of sound. And it's not waiting for anyone.",
}

def walls_a():
    """Staircase of oak walls: W1 (2 high), W2 (4 high), W3 (6 high, wide)."""
    g = platform(-64, 624) + platform(704, 1344)          # a pit between W1 and W2
    g += f'<rect x="624" y="{GROUND}" width="80" height="{H-GROUND}" fill="#1E1A22"/>'
    for k in range(2): g += block(560, GROUND - (k+1)*BS, "oak")
    for k in range(3): g += block(704, GROUND - (k+1)*BS, "oak")
    for x in range(848, 1344, BS):
        for k in range(4): g += block(x, GROUND - (k+1)*BS, "oak")
    return g
W1T, W2T, W3T = GROUND-2*BS, GROUND-3*BS, GROUND-4*BS

# --- shot 1: the walls; the group walks in ------------------------------------------------------
ORDER = [("orange", 520), ("green", 430), ("blue", 345), ("purple", 260), ("red", 175), ("yellow", 90)]
def c2_01(t):
    ov = walls_a()
    for i, (who, xe) in enumerate(ORDER):
        pose, x = walker(t, 0.2 + i*0.12, xe - 520, xe, speed=170, seed=i*0.3)
        if t > 3.6 and who in ("blue",):   # Blue looks up the wall, uneasy
            pose = lerp_pose(pose, "recoil", 0.35*ease(seg(t, 3.6, 4.2)))
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    return compose("c1_gaps", ov, zoom=1.0 + 0.04*seg(t, 0, 6.5), cx=760, cy=360, fade=seg(t, 0, 0.3))

# --- shot 2: Orange demonstrates a chained wall run ----------------------------------------------
WATCH = [("blue", 110), ("green", 190), ("purple", 270), ("red", 350), ("yellow", 30)]
def watchers(t, react_t=None):
    g = ""
    for i, (who, x) in enumerate(WATCH):
        pose = M.idle("side", t, seed=i*0.41)
        if react_t is not None: pose = lerp_pose(pose, "cheer", 0.0)
        g += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": g += shoulder_pig(pose, x, GROUND, SC)
    return g

def plant_xy(fx, fy):  # body position so the 'wallplant' foot touches (fx, fy)
    return fx - 52*SC, fy + 84*SC

def orange_wallrun(t, t0=0.4):
    """Run, plant on W1, plant on W2, land on W3 top. Returns (pose, x, y, ground)."""
    x0 = 420; run_end = t0 + 0.45
    if t < t0: return M.idle("side", t, seed=1.1), x0, GROUND, GROUND
    if t < run_end:
        x = sprint_x(t, t0, x0, 330, 0.2); return M.run_at(x-x0, SC), x, GROUND, GROUND
    xa = sprint_x(run_end, t0, x0, 330, 0.2)
    p1 = plant_xy(558, GROUND-96); p2 = plant_xy(702, W2T+30); land = (900, W3T)
    a = arc(t, run_end, run_end+0.28, (xa, GROUND), p1, 40)
    if a: return air_pose(a[2]), a[0], a[1], GROUND
    if t < run_end+0.40: return "wallplant", p1[0], p1[1], GROUND
    a = arc(t, run_end+0.40, run_end+0.72, p1, p2, 70)
    if a: return air_pose(a[2]), a[0], a[1], None
    if t < run_end+0.84: return "wallplant", p2[0], p2[1], None
    a = arc(t, run_end+0.84, run_end+1.30, p2, land, 90)
    if a: return air_pose(a[2]), a[0], a[1], None
    u = seg(t, run_end+1.30, run_end+1.5)
    if u < 1: return M.spline_pose([POSES["land"], POSES["side"]], u, cyclic=False), land[0], land[1], W3T
    # turns back to the group, little bow-like nod
    pose = M.idle("side", t, seed=1.1)
    return lerp_pose(pose, "peer", 0.4*math.sin(math.pi*seg(t, 3.0, 3.8))), land[0], land[1], W3T

def c2_02(t):
    ov = walls_a() + watchers(t)
    pose, x, y, gr = orange_wallrun(t)
    v = 1 if 0.85 < t < 2.2 else 0
    ov += M.speed_lines(x, y, 1, 0.5*v, t=t) + actor(pose, x, y, "orange", ground=gr)
    return compose("c1_gaps", ov, zoom=1.06, cx=640, cy=380)

# --- shot 3: Blue copies it, misses, slides, hangs; Green hauls Blue up ---------------------------
def c2_03(t):
    ov = walls_a()
    for i, (who, x) in enumerate([("purple", 170), ("red", 250), ("yellow", 90), ("orange", 1000)]):
        y = W3T if who == "orange" else GROUND
        pose = M.idle("side", t, seed=i*0.5)
        if who != "orange": pose = lerp_pose(pose, "recoil", 0.4*ease(seg(t, 1.45, 1.8)) - 0.4*ease(seg(t, 5.4, 6.0)))
        ov += actor(pose, x, y, who, ground=y, flip=(who == "orange"))
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    # Blue
    x0 = 400; run_end = 0.5
    p1 = plant_xy(558, GROUND-96); hit = (702 - 46*SC, W2T + 40)
    hang_x, hang_y = 626 - 9*SC, W1T + 214*SC      # hand on W1's top-right corner
    if t < run_end:
        x = sprint_x(t, 0, x0, 300, 0.2); bp = (M.run_at(x-x0, SC), x, GROUND, 0, GROUND)
    elif t < run_end + 0.28:
        a = arc(t, run_end, run_end+0.28, (sprint_x(run_end, 0, x0, 300, 0.2), GROUND), p1, 40); bp = (air_pose(a[2]), a[0], a[1], 0, GROUND)
    elif t < run_end + 0.42:
        bp = ("wallplant", p1[0], p1[1], 0, GROUND)
    elif t < run_end + 0.72:   # weak push: comes up short of W2's top
        a = arc(t, run_end+0.42, run_end+0.72, p1, hit, 30); bp = (air_pose(a[2], False), a[0], a[1], 0, None)
    elif t < 3.3:              # SMACK, then a long slow-motion squeaky slide down W2's face
        u = ease(seg(t, run_end+0.9, 3.3)); bp = (lerp_pose("splat", "fall", 0.3*u), hit[0], lerp(hit[1], GROUND + 40, u), 0, None)
    elif t < 3.55:             # slips into the pit and snatches W1's corner with one hand
        u = ease(seg(t, 3.3, 3.55)); bp = (lerp_pose("fall", "hang", u), lerp(hit[0], hang_x, u), lerp(GROUND + 40, hang_y, u), 0, None)
    elif t < 4.9:
        sway = 5*math.sin((t-3.55)*5)*math.exp(-(t-3.55)*0.6)
        bp = ("hang", hang_x, hang_y, sway, None)
    else:                      # hauled up onto W1 by Green
        u = ease(seg(t, 4.9, 5.5)); pose = lerp_pose("hang", "climb_a", u) if u < 1 else lerp_pose("land", M.idle("side", t, seed=2), ease(seg(t, 5.5, 5.9)))
        bp = (pose, lerp(hang_x, 600, u), lerp(hang_y, W1T, u), 0, W1T if u >= 1 else None)
    pose, x, y, rot, gr = bp
    # Green: watches, then leaps onto W1 and reaches down
    gx0 = 330
    if t < 3.7: gp = (lerp_pose(M.idle("side", t, seed=0.8), "recoil", 0.4*ease(seg(t, 1.45, 1.8))), gx0, GROUND, GROUND)
    elif t < 3.8: gp = (lerp_pose("side", "land", ease((t-3.7)/0.1)), gx0, GROUND, GROUND)
    elif t < 4.25:
        a = arc(t, 3.8, 4.25, (gx0, GROUND), (586, W1T), 70); gp = (air_pose(a[2]), a[0], a[1], GROUND if a[0] < 540 else W1T)
    elif t < 5.6:
        reach = ease(seg(t, 4.3, 4.6)); haul = ease(seg(t, 4.9, 5.4))
        gp = (lerp_pose(lerp_pose("land", "pull", reach), "recoil", 0.6*haul), 586 - 14*haul, W1T, W1T)
    else:
        gp = (M.idle("side", t, seed=0.8), 572, W1T, W1T)
    ov += actor(gp[0], gp[1], gp[2], "green", ground=gp[3])
    ov += actor(pose, x, y, "blue", ground=gr, rot=rot)
    return compose("c1_gaps", ov, zoom=1.1, cx=600, cy=380)

# --- shot 4: Yellow vs Red race up the final wall; Orange opens the trapdoor -----------------------
WALL_X0, WALL_X1, WALL_TOP = 576, 768, GROUND - 6*BS
TD0, TD1 = 600, 744           # trapdoor span on the wall top
def big_wall(open_u=0.0):
    g = platform(-64, 1344)
    for x in range(WALL_X0, WALL_X1, BS):
        for k in range(6): g += block(x, GROUND-(k+1)*BS, "oak")
    # Orange's ledge + lever on the right
    for x in range(960, 1344, BS):
        for k in range(5): g += block(x, GROUND-(k+1)*BS, "oak")
    if open_u > 0:
        g += f'<rect x="{TD0}" y="{WALL_TOP}" width="{TD1-TD0}" height="{GROUND-WALL_TOP}" fill="#2A1C10"/>'
        a = 92*easeout(open_u)
        half = (TD1-TD0)/2
        g += f'<g transform="rotate({a:.1f} {TD0} {WALL_TOP})"><rect x="{TD0}" y="{WALL_TOP-6}" width="{half:.1f}" height="12" fill="#B07B3E" stroke="#8A5D2C" stroke-width="2"/></g>'
        g += f'<g transform="rotate({-a:.1f} {TD1} {WALL_TOP})"><rect x="{TD1-half:.1f}" y="{WALL_TOP-6}" width="{half:.1f}" height="12" fill="#B07B3E" stroke="#8A5D2C" stroke-width="2"/></g>'
    return g

def lever(x, y, u):
    a = -40 + 80*ease(u)
    return (f'<rect x="{x-10}" y="{y-10}" width="20" height="10" fill="#555"/>'
            f'<g transform="rotate({a:.1f} {x} {y-6})"><line x1="{x}" y1="{y-6}" x2="{x}" y2="{y-46}" stroke="#666" stroke-width="6" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y-48}" r="8" fill="#E33"/></g>')

def climber(t, who, x_face, t0, t1, shove_seed):
    """Run up to the wall, climb its left face (shoving), step onto the top. Returns (pose, x, y, ground, rot)."""
    climb_h = GROUND - WALL_TOP
    if t < t0: return M.idle("side", t, seed=shove_seed), x_face - 200, GROUND, GROUND, 0
    if t < t0 + 0.55:
        d = 200*ease((t-t0)/0.55); return M.run_at(d, SC), x_face - 200 + d, GROUND, GROUND, 0
    if t < t1:
        u = (t-t0-0.55)/(t1-t0-0.55); y = GROUND - climb_h*u
        shove = 6*math.sin(t*9 + shove_seed)
        return M.climb(u*5), x_face + shove, y, None, 3*math.sin(t*9 + shove_seed)
    u = ease(seg(t, t1, t1+0.3))
    return lerp_pose("land", "side", u), lerp(x_face, x_face + 40, u), WALL_TOP, WALL_TOP, 0

def c2_04(t):
    open_u = seg(t, 6.3, 6.6)
    ov = big_wall(open_u) + lever(1000, GROUND-5*BS, seg(t, 5.9, 6.2))
    # Orange on the ledge, pulls the lever
    op = lerp_pose(M.idle("side", t, seed=1.4), "throw", ease(seg(t, 5.7, 5.95)) - ease(seg(t, 6.4, 6.8)))
    ov += actor(op, 1030, GROUND-5*BS, "orange", ground=GROUND-5*BS, flip=True)
    for who, xf, t0, t1, sd in (("yellow", 548, 0.2, 3.2, 0.0), ("red", 536, 0.3, 3.2, 1.7)):
        if t < 6.45:
            pose, x, y, gr, rot = climber(t, who, xf, t0, t1, sd)
            if t > 3.5:   # both celebrate, each sure they won
                pose = lerp_pose(M.idle("cheer", t, seed=sd), "point", 0.0) if who == "red" else M.idle("cheer", t, seed=sd)
                x = 640 if who == "red" else 700
        else:             # the floor vanishes
            u = t - 6.45; x = 640 if who == "red" else 700
            y = WALL_TOP + 0.5*1900*u*u; pose = "fall"; rot = (40 if who == "red" else -50)*u; gr = None
        ov += actor(pose, x, y, who, ground=gr, rot=rot if t >= 6.45 else rot)
        if who == "yellow": ov += shoulder_pig(pose if t < 6.45 else "fall", x, y, SC)
    return compose("c1_gaps", ov, zoom=1.0 + 0.05*seg(t, 0, 6) - 0.05*seg(t, 5.5, 6.2), cx=700, cy=300)

# --- shot 5: Orange peers in, shrugs, hops the hole; the others follow ---------------------------
HOLE0, HOLE1 = 512, 576
def c2_05(t):
    ov = platform(-64, HOLE0) + platform(HOLE1, 1344)
    ov += f'<rect x="{HOLE0}" y="{GROUND}" width="{HOLE1-HOLE0}" height="{H-GROUND}" fill="#1C140C"/>'
    # Orange
    if t < 2.0:
        pose = M.idle("peer", t, seed=0.3) if t < 1.1 else lerp_pose("peer", M.idle("shrug", t, seed=0.3), ease(seg(t, 1.1, 1.4)))
        ov += actor(pose, 480, GROUND, "orange", ground=GROUND)
    else:
        j = M.jump(t, 2.0, 480, 610, GROUND, GROUND, air=0.35, height=55)
        if j: ov += actor(j[0], j[1], j[2], "orange", ground=GROUND)
        else:
            pose, x = walker(t, 2.52, 610, 1500, 160, seed=0.3); ov += actor(pose, x, GROUND, "orange", ground=GROUND)
    # Green, Blue, Purple walk in from the left, each hopping the hole
    for i, who in enumerate(("green", "blue", "purple")):
        t0 = 1.4 + i*0.55; xin = -80 - i*90
        arrive = t0 + (470 - xin)/160
        if t < arrive:
            pose, x = walker(t, t0, xin, 470, 160, seed=i); ov += actor(pose, x, GROUND, who, ground=GROUND)
        else:
            j = M.jump(t, arrive, 470, 620, GROUND, GROUND, air=0.36, height=55 + i*6)
            if j: ov += actor(j[0], j[1], j[2], who, ground=GROUND)
            else:
                pose, x = walker(t, arrive + 0.53, 620, 1500, 160, seed=i); ov += actor(pose, x, GROUND, who, ground=GROUND)
    # echo of the fall: dust puffs rising from the hole
    for k in range(5):
        ph = (t*0.5 + k*0.2) % 1
        ov += f'<circle cx="{HOLE0+20+k*6:.1f}" cy="{GROUND-ph*60:.1f}" r="{6+8*ph:.1f}" fill="#C8A57A" opacity="{0.4*(1-ph):.2f}"/>'
    return compose("c1_gaps", ov, zoom=1.08, cx=600, cy=420)

# --- shot 6: the edge of a huge gap; a bridge of note blocks forms --------------------------------
BRIDGE = [(448 + i*128, GROUND - 6 - 18*math.sin(i/6*math.pi)) for i in range(7)]
def bridge(t, t0=1.2, gap=0.6, vanish=None):
    g = ""
    for i, (x, y) in enumerate(BRIDGE):
        u = seg(t, t0 + i*gap, t0 + i*gap + 0.35)
        if u <= 0: continue
        bob = 3*math.sin(t*2 + i)
        glow = math.exp(-(t - t0 - i*gap)*3) if t >= t0 + i*gap else 0
        alpha = ease(u)
        if vanish and vanish[i] is not None and t >= vanish[i]:
            fall = t - vanish[i]; y += 0.5*1500*fall*fall; alpha *= max(0, 1 - fall*1.5)
        g += note_block(x, y + bob + 30*(1-ease(u)), NOTE_COLS[i], glow, alpha)
    return g

def c2_06(t):
    ov = platform(-64, 384)
    for i, (who, xe) in enumerate([("orange", 350), ("green", 295), ("blue", 240), ("purple", 185)]):
        pose, x = walker(t, 0, xe - 300, xe, 170, seed=i*0.3)
        pose = lerp_pose(pose, "peer", 0.3*ease(seg(t, 2.2, 2.8)))
        ov += actor(pose, x, GROUND, who, ground=GROUND)
    # Red and Yellow stagger back in, dusty, late
    for i, (who, xe) in enumerate([("red", 130), ("yellow", 75)]):
        pose, x = walker(t, 3.6 + i*0.25, xe - 140, xe, 120, seed=2+i)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
        if t > 3.6: ov += f'<circle cx="{x-10:.1f}" cy="{GROUND-120:.1f}" r="14" fill="#C8A57A" opacity="{0.35*max(0,1-(t-3.6)/2):.2f}"/>'
    ov += bridge(t)
    return compose("c1_void", ov, zoom=1.0 + 0.05*seg(t, 0, 7.5), cx=640, cy=420)

# --- shot 7: clunk... clunk... clunk -------------------------------------------------------------
def c2_07(t):
    ov = platform(-64, 384)
    van = [None]*7; van[6], van[5], van[4] = 0.6, 1.6, 2.6
    for i, (who, x) in enumerate([("orange", 350), ("green", 295), ("blue", 240), ("purple", 185), ("red", 130), ("yellow", 75)]):
        hit = max([math.exp(-(t-v)*4) if t > v else 0 for v in (0.6, 1.6, 2.6)])
        pose = lerp_pose(M.idle("side", t, seed=i*0.3), "recoil", 0.5*hit)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    ov += bridge(t, t0=-10, vanish=van)
    shake = sum(5*math.exp(-(t-v)*10)*math.sin(t*70) for v in (0.6, 1.6, 2.6) if t > v)
    return compose("c1_void", ov, zoom=1.08, cx=700 + shake, cy=430, fade=1 - seg(t, 3.4, 4.0))

SHOTS = [
 ("c2_01", 6.5, c2_01, [(0.3, "sfx/footsteps.wav", .25), (1.4, "sfx/footsteps.wav", .2), (0.9, "ch2/vo/c2_01.wav", 1.0)]),
 ("c2_02", 6.0, c2_02, [(0.4, "sfx/footsteps.wav", .3), (1.13, "sfx/foot_plant.wav", .5), (1.25, "sfx/whoosh.wav", .3),
                        (1.65, "sfx/wall_triple.wav", .55), (2.7, "sfx/foot_plant.wav", .4), (3.4, "ch2/vo/c2_02.wav", 1.0)]),
 ("c2_03", 6.5, c2_03, [(0.0, "sfx/footsteps.wav", .3), (0.78, "sfx/foot_plant.wav", .5), (1.25, "sfx/thud_slide.wav", .35),
                        (1.4, "sfx/squeak_slide.wav", .5), (3.5, "sfx/clap.wav", .4), (3.8, "sfx/whoosh.wav", .3), (4.85, "sfx/grab.wav", .6)]),
 ("c2_04", 9.0, c2_04, [(0.3, "sfx/footsteps.wav", .3), (0.9, "sfx/stone_scrape.wav", .25), (2.0, "sfx/stone_scrape.wav", .25),
                        (3.3, "sfx/clap.wav", .35), (3.5, "ch2/vo/c2_04.wav", 1.0), (5.9, "sfx/clunk.wav", .35),
                        (6.1, "sfx/creak.wav", .55), (6.35, "sfx/hollow_drop.wav", .6), (6.5, "sfx/fall_whistle.wav", .45),
                        (8.2, "sfx/distant_thud.wav", .7)]),
 ("c2_05", 6.0, c2_05, [(1.15, "sfx/wobble.wav", .25), (2.0, "sfx/whoosh.wav", .25), (2.5, "sfx/footsteps.wav", .2)]),
 ("c2_06", 9.0, c2_06, [(0.0, "sfx/footsteps.wav", .25), (1.6, "ch2/vo/c2_06.wav", 1.0)]
          + [(1.2 + i*0.6, f"sfx/{n}.wav", .4) for i, n in enumerate(["note_c4", "note_g4", "note_a4", "note_c5", "note_e5", "note_g5", "note_c5"])]
          + [(3.6, "sfx/footsteps.wav", .2)]),
 ("c2_07", 4.0, c2_07, [(0.6, "sfx/clunk.wav", .7), (1.6, "sfx/clunk.wav", .7), (2.6, "sfx/clunk.wav", .75)]),
]

# ================================================================ additions
card2 = chapter_card(2, "THE WOODEN WALLS", "orange")

def x2_green(t):
    """Green nails the wall run on the first try, right behind Orange."""
    ov = walls_a()
    for i, (who, x) in enumerate([("blue", 110), ("purple", 190), ("red", 270), ("yellow", 30)]):
        pose = M.idle("side", t, seed=i*0.41)
        if who == "blue": pose = lerp_pose(pose, "recoil", 0.3*ease(seg(t, 1.4, 2.0)))
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    op = lerp_pose(M.idle("side", t, seed=1.1), "peer", 0.35*math.sin(math.pi*seg(t, 3.0, 3.8)))   # a small approving nod
    ov += actor(op, 900, W3T, "orange", ground=W3T, flip=True)
    pose, x, y, gr = orange_wallrun(t, t0=0.5)
    if x == 900 and y == W3T: x = 990
    ov += M.speed_lines(x, y, 1, 0.5 if 0.95 < t < 2.3 else 0, t=t) + actor(pose, x, y, "green", ground=gr)
    return compose("c1_gaps", ov, zoom=1.06, cx=640, cy=380)

def x2_purple(t):
    """Purple simply floats up the walls."""
    ov = walls_a()
    for i, (who, x) in enumerate([("blue", 110), ("red", 270), ("yellow", 30)]):
        pose = M.idle("side", t, seed=i*0.41)
        if who in ("blue", "red"): pose = lerp_pose(pose, "recoil", 0.5*ease(seg(t, 1.5, 2.2)))   # jaws drop
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    for who, x in (("orange", 900), ("green", 990)):
        ov += actor(M.idle("side", t, seed=x/300), x, W3T, who, ground=W3T, flip=True)
    u = ease(seg(t, 0.6, 4.6))
    x = lerp(400, 1080, u); y = lerp(GROUND, W3T, ease(seg(t, 0.6, 3.6))) - 60*math.sin(math.pi*u) + 6*math.sin(t*2.4)
    land = seg(t, 4.6, 5.0)
    pose = lerp_pose("glide", "side", land) if land > 0 else "glide"
    ov += actor(pose, x, y if land == 0 else W3T, "purple", ground=W3T if x > 848 else (GROUND if x < 560 else None))
    return compose("c1_gaps", ov, zoom=1.06, cx=680, cy=360)

def x2_hole(t):
    """Inside the wall: Yellow and Red in a sawdust pile, the pig on Red's head. Then out through a side door."""
    ov = f'<rect x="0" y="0" width="{W}" height="{H}" fill="#24170C"/>'
    for x in range(0, W, 80):
        ov += f'<rect x="{x}" y="0" width="76" height="{H}" fill="#3A2614"/><line x1="{x+38}" y1="0" x2="{x+38}" y2="{H}" stroke="#2C1C0E" stroke-width="2"/>'
    ov += f'<rect x="0" y="0" width="{W}" height="{H}" fill="#000" opacity="0.35"/>'
    door = ease(seg(t, 4.6, 5.2))
    ov += f'<rect x="1040" y="{GROUND-180}" width="110" height="180" fill="#FFE7A8" opacity="{0.15 + 0.85*door:.2f}"/>'
    ov += f'<polygon points="1040,{GROUND} 1150,{GROUND} {1150 - 600*door:.0f},{H} {1040 - 700*door:.0f},{H}" fill="#FFE7A8" opacity="{0.25*door:.2f}"/>'
    ov += f'<ellipse cx="560" cy="{GROUND+20}" rx="260" ry="46" fill="#C9A06A"/><rect x="0" y="{GROUND+20}" width="{W}" height="{H}" fill="#6B4A2A"/>'
    for k in range(10):   # sawdust still drifting down
        ph = (t*0.35 + k/10) % 1
        ov += f'<rect x="{430 + k*27:.1f}" y="{-20 + (GROUND+20)*ph:.1f}" width="3" height="3" fill="#E3C08B" opacity="0.7"/>'
    if t < 2.0:
        ov += lying(520, GROUND + 6, "red", tilt=2) + lying(640, GROUND + 6, "yellow", face_up=False)
        ov += pig(470, GROUND - 6, t, 0.6, rot=-20)
    else:
        u = ease(seg(t, 2.0, 2.8)); w = seg(t, 5.2, 7.6)
        for who, x0, sd in (("red", 520, 0.2), ("yellow", 640, 0.9)):
            if t < 5.2: pose = lerp_pose(M.idle("floor_sit", t, seed=sd), M.idle("side", t, seed=sd), ease(seg(t, 3.2, 3.8))) if u >= 1 else "floor_sit"
            else: pose = M.walk_at((t - 5.2)*120, SC)
            x = x0 + (t - 5.2)*120 if t >= 5.2 else x0
            ov += actor(pose, x, GROUND + 6, who, ground=GROUND + 6, rot=8*math.sin(t*10)*(who == "yellow")*(2.8 < t < 4.0))
            if who == "yellow" and t > 3.6: ov += shoulder_pig(pose, x, GROUND + 6, SC)
        if t < 3.6:
            a = arc(t, 2.0, 2.5, (470, GROUND - 6), (580, GROUND + 6), 40)
            ov += pig(a[0], a[1], t, 0.6) if a else pig(580, GROUND + 6, t, 0.6)
    return compose(None, ov, black=True, fade=seg(t, 0, 0.5)*(1 - seg(t, 7.4, 8.0)))

def x2_walk(t):
    ov = platform(-64, 1344)
    for i, (who, gap) in enumerate([("orange", 0), ("green", 90), ("purple", 180), ("red", 290), ("yellow", 380), ("blue", 560)]):
        sp = 120 if who != "blue" else 105
        pose, x = walker(t, 0, 1180 - gap - 1100, 2000, sp, seed=i)
        if who == "blue" and 2.5 < t < 4.0: pose = lerp_pose(pose, M.idle("side", t), 0.0)
        ov += actor(pose, x, GROUND, who, ground=GROUND, flip=(who == "blue" and 2.5 < t < 3.6))
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    return compose("c1_skim", ov, zoom=1.0 + 0.05*seg(t, 0, 7), cx=640, cy=400)

SHOTS += [
 ("card2", 5.0, card2, [(0.3, "sfx/footsteps.wav", .2)]),
 ("x2_green", 6.0, x2_green, [(0.5, "sfx/footsteps.wav", .3), (1.23, "sfx/foot_plant.wav", .5), (1.75, "sfx/wall_triple.wav", .5), (2.9, "sfx/foot_plant.wav", .4)]),
 ("x2_purple", 6.0, x2_purple, [(0.6, "sfx/whoosh.wav", .3), (2.0, "sfx/wind.wav", .25), (4.7, "sfx/foot_plant.wav", .3)]),
 ("x2_hole", 8.0, x2_hole, [(0.0, "sfx/distant_thud.wav", .5), (0.3, "sfx/stone_scrape.wav", .2), (2.0, "sfx/oink_small.wav", .5), (2.9, "sfx/stone_scrape.wav", .25),
                            (4.6, "sfx/creak.wav", .45), (5.2, "sfx/footsteps.wav", .25)]),
 ("x2_walk", 7.0, x2_walk, [(0.0, "sfx/wind.wav", .3), (0.0, "sfx/footsteps.wav", .2), (2.0, "sfx/footsteps.wav", .2), (4.0, "sfx/footsteps.wav", .2)]),
]
