"""THE MARATHON - Chapter 4: SEASON THREE."""
from marathon.common import *
VO = {
 "m4_01": "Nobody gets left behind. Not even in a marathon.",
 "m4_04": "Season three. The biggest cast. The biggest world. And the glitch has learned to build.",
 "m4_07": "Every move they've ever made is a weapon. They just have to remember them all at once.",
 "m4_11": "One file left. And they've already used up every idea they had.",
}
card4 = m_card("CHAPTER 4", "SEASON THREE", "yellow")
CAST = ["orange", "green", "yellow", "red", "purple", "blue"]

def with_giant(fn, t, rise=1.0):
    """Reuse the lava rescue, with the giant looming behind."""
    return fn(t)

# ---- the rescue, staged down a cavern cliff: a chain of upside-down friends hanging toward the pig
CLIFF = 250; EDGE = 560; PIGX = 640; PGY = 662; MTOP = 700   # deeper drop: the chain never reaches the magma
def upside(x, feet_y, who, pose="reach", sway=0.0):
    """Hang head-down with the feet at (x, feet_y)."""
    return actor(pose, x, feet_y + 220*SC, who, rot=180 + sway)

def rescue_scene(t, lift=0.0, pig_gone=False, tile_t=0.0):
    ov = f'<rect x="-40" y="{CLIFF}" width="{EDGE + 40}" height="{H}" fill="#41324A"/>' + mground(-40, EDGE, CLIFF, "basalt")
    if not pig_gone:
        ty = PGY + min(TCAP, 2.2*tile_t)
        ov += hex_tile(PIGX, ty)
    return ov

def m4_01(t):
    """Yellow dives head-first off the cliff for the pig. Orange grabs Yellow's ankle. Green grabs Orange."""
    ov = rescue_scene(t, tile_t=t)
    ov += pig(PIGX, PGY + min(TCAP, 2.2*t), t, 0.75) + magma_sea(t, MTOP)
    for i, (who, x) in enumerate([("red", 160), ("purple", 230), ("blue", 300)]):
        ov += actor(lerp_pose(M.idle("side", t, seed=i), "recoil", 0.45*ease(seg(t, 0.7, 1.1))), x, CLIFF, who, ground=CLIFF)
    sway = 4*math.sin(t*2.3)
    # Green: lies flat at the edge, arms over
    if t < 1.3: ov += actor(M.idle("side", t, seed=0.8), 420, CLIFF, "green", ground=CLIFF)
    else: ov += lying(EDGE - 60, CLIFF - 2, "green", face_up=False, pose="reach", tilt=-4*ease(seg(t, 1.3, 1.7)))
    # Orange: drops over the edge head-first, feet held by Green
    if t < 0.95: ov += actor(M.idle("side", t, seed=0.3), 480, CLIFF, "orange", ground=CLIFF)
    else:
        u = ease(seg(t, 0.95, 1.35)); ov += actor("reach", lerp(480, EDGE + 18, u), lerp(CLIFF, CLIFF + 220*SC, u), "orange", rot=180*u + sway*u)
    # Yellow: dives first, ankle caught by Orange
    yfeet = CLIFF + 196
    if t < 0.55: ov += actor(lerp_pose(M.idle("side", t, seed=0.9), "peer", ease(seg(t, 0.1, 0.5))), 530, CLIFF, "yellow", ground=CLIFF)
    else:
        u = ease(seg(t, 0.55, 1.15)); ov += actor(lerp_pose("launch", "reach", u), lerp(530, EDGE + 40, u), lerp(CLIFF, yfeet + 220*SC, u), "yellow", rot=180*u + 1.5*sway*u)
    return compose("nether", ov, zoom=1.0, fade=seg(t, 0, 0.3))

def m4_02(t):
    """Fingers close around the pig an instant before the tile vanishes. The chain hauls both of them up."""
    up = ease(seg(t, 0.6, 1.7)); dy = -330*up; sway = 4*math.sin(t*2.3)
    ov = rescue_scene(t, pig_gone=t > 0.5, tile_t=6)
    if 0.5 <= t < 1.3: ov += hex_tile(PIGX, PGY + TCAP + 70*(t - 0.5) + 160*(t - 0.5)**2)
    ov += magma_sea(t, MTOP)
    if t < 1.75:
        ov += lying(EDGE - 60 - 40*up, CLIFF - 2, "green", face_up=False, pose="reach")
        ov += actor("reach", EDGE + 18, CLIFF + 220*SC + dy*0.55, "orange", rot=180 + sway)
        yb = CLIFF + 196 + 220*SC + dy
        ov += actor("reach", EDGE + 40, yb, "yellow", rot=180 + 1.5*sway)
        px, py = (PIGX, PGY + TCAP) if t < 0.35 else (EDGE + 46, yb + 120*SC + 40)
        ov += pig(px, py, t, 0.75, rot=0 if t < 0.35 else 160)
    else:   # flopped onto the cliff top
        for i, (who, x, up_) in enumerate([("green", 300, True), ("orange", 420, False), ("yellow", 520, True)]):
            ov += lying(x, CLIFF, who, face_up=up_, tilt=3*math.sin(t*6 + i))
        ov += pig(480, CLIFF - 30, t, 0.6)
    for i, (who, x) in enumerate([("red", 160), ("purple", 230), ("blue", 300)]):
        pose = lerp_pose(M.idle("side", t, seed=i), "pull", 0.6) if t < 1.75 else lerp_pose(M.idle("side", t, seed=i), "cheer", 0.5*ease(seg(t, 1.9, 2.3)))
        ov += actor(pose, x + 120 if t < 1.75 else x + 520, CLIFF, who, ground=CLIFF, flip=t >= 1.75)
    if 0.45 < t < 1.2:
        u = (t - 0.45)/0.75
        for k in range(6):
            a = -math.pi/2 + (k - 2.5)*0.35; r = 60*u
            ov += f'<circle cx="{PIGX + r*math.cos(a):.1f}" cy="{MTOP + r*math.sin(a) + 100*u*u:.1f}" r="{6*(1-u)+2:.1f}" fill="#FF8FE0"/>'
    return compose("nether", ov, zoom=1.0 + 0.15*seg(t, 1.6, 2.4), cx=470, cy=360 - 60*seg(t, 1.6, 2.4))

def m4_03(t):
    """A breathless tangle on the cliff top. The pig licks Yellow's face."""
    CL = GROUND
    ov = mground(-40, 1320, CL, "basalt")
    ov += lying(380, CL, "green", tilt=3*math.sin(t*6)) + lying(500, CL, "orange", face_up=False, tilt=3*math.sin(t*6 + 1))
    ov += actor(M.idle("floor_sit", t, seed=0.9, amount=2.0), 620, CL, "yellow", ground=CL)
    lick = max(0, math.sin(math.pi*seg(t, 1.0, 1.4))) + max(0, math.sin(math.pi*seg(t, 1.6, 2.0)))
    ov += pig(612 + 10*lick, CL - 95 + 4*lick, t, 0.55, flip=True, rot=-10*lick)
    for i, (who, x, rest) in enumerate([("red", 780, "winded"), ("purple", 870, "floor_sit"), ("blue", 960, "winded")]):
        ov += actor(M.idle(rest, t, seed=i, amount=2.2), x, CL, who, ground=CL, flip=True)
    return compose("nether", ov, zoom=1.3, cx=650, cy=470, fade=1 - seg(t, 4.4, 5.0))

def grand_ground(): return mground(-40, 1320, GROUND + 30, "court")

def m4_04(t):
    """They look up at season three: castles, villages, mobs... and a dark shape in the sky."""
    ov = grand_ground() + dragon(lerp(1400, -200, seg(t, 0.5, 9.0)), 140 + 20*math.sin(t), 1.3, t)
    for k, x in enumerate((900, 1010, 1120)): ov += slime(x, GROUND + 30, 0.7, t, k)
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("side", t, seed=i), "peer", -0.0)
        p = lerp_pose(p, "recoil", 0.25*ease(seg(t, 1.0 + i*0.1, 1.6 + i*0.1)))
        ov += actor(p, 120 + i*70, GROUND + 30, who, ground=GROUND + 30)
        if who == "yellow": ov += carried_pig("carry", 120 + i*70, GROUND + 30, SC, 0.5)
    u = ease(seg(t, 0, 9))
    return compose("grand", ov, zoom=1.3 - 0.3*u, cx=lerp(400, 640, u), cy=lerp(470, 360, u), fade=seg(t, 0, 0.5))

def m4_05(t):
    """Mobs everywhere: slimes bounce at them, the cast hops right over."""
    ov = grand_ground()
    for k in range(5):
        sx = 1300 - 160*t + k*150; ov += slime(sx, GROUND + 30, 0.8, t, k*0.7)
    for i, who in enumerate(CAST):
        x = 200 + i*80; hop = max(0, math.sin(math.pi*((t*1.6 + i*0.25) % 1)))*(t > 1.0)
        p = air_pose(0.5) if hop > 0.2 else M.run_at(t*200 + i*30, SC)
        ov += actor(p, x, GROUND + 30 - 70*hop, who, ground=GROUND + 30)
        if who == "yellow": ov += carried_pig("carry", x, GROUND + 30 - 70*hop, SC, 0.5)
    return compose("grand", ov, zoom=1.15, cx=560, cy=420)

def m4_05b(t):
    """Each of the giant's footsteps shakes the whole world."""
    stomps = [0.8, 2.4, 4.0, 5.6]; ov = grand_ground()
    last = max([s0 for s0 in stomps if t >= s0] + [-9]); k = t - last
    leg_y = lerp(-200, GROUND + 30, easein(seg(t, last - 0.5, last))) if t < last + 0.6 else lerp(GROUND + 30, -300, ease(seg(t, last + 0.6, last + 1.4)))
    nxt = min([s0 for s0 in stomps if s0 > t] + [99])
    if nxt - t < 0.5: leg_y = lerp(-300, GROUND + 30, easein(1 - (nxt - t)/0.5))
    ov += f'<line x1="1060" y1="-200" x2="1060" y2="{leg_y - 30:.1f}" stroke="#A9AAB3" stroke-width="70" stroke-linecap="round" opacity="0.92"/>'
    ov += f'<ellipse cx="1080" cy="{leg_y - 20:.1f}" rx="90" ry="34" fill="#A9AAB3" opacity="0.92"/>'
    hit = math.exp(-k*6) if k >= 0 else 0
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("side", t, seed=i), "land", 0.5*hit)
        ov += actor(p, 200 + i*90, GROUND + 30 - 18*hit*abs(math.sin(i)), who, ground=GROUND + 30, rot=6*hit*math.sin(i*2))
        if who == "yellow": ov += carried_pig("carry", 200 + i*90, GROUND + 30, SC, 0.5)
    for j in range(8):   # dust kicked up on impact
        if 0 <= k < 1.0: ov += f'<circle cx="{1000 + j*25:.1f}" cy="{GROUND + 20 - 60*k*(1 + j % 3)/3:.1f}" r="{8 + 18*k:.1f}" fill="#D8D2B8" opacity="{0.6*(1-k):.2f}"/>'
    shake = 14*hit*math.sin(t*60)
    return compose("grand", ov, zoom=1.08, cx=640 + shake, cy=380 + shake*0.5)

def m4_06(t):
    """The giant from the lava has followed them. It towers over the whole world."""
    ov = grand_ground() + giant(820, GROUND + 30, 2.6, M.idle("front", t, amount=2.0), t)
    ov += glitch_bars(t, 0.25*(0.5 + 0.5*math.sin(t*4)))
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("side", t, seed=i), "freeze", 0.6*ease(seg(t, 2.0, 2.6)))
        ov += actor(p, 160 + i*60, GROUND + 30, who, ground=GROUND + 30, scale=SC*0.8)
        if who == "yellow": ov += carried_pig("carry", 160 + i*60, GROUND + 30, SC*0.8, 0.45)
    u = ease(seg(t, 0, 9))
    return compose("grand", ov, zoom=1.6 - 0.6*u, cx=lerp(820, 640, u), cy=lerp(200, 360, u))

def m4_07(t):
    """Close on the giant: its patches flicker with half-remembered scenes."""
    ov = giant(640, GROUND + 380, 3.2, M.idle("front", t, amount=1.5), t)
    for k, name in enumerate(["desktop", "meadow", "nether", "cave", "desktop", "meadow"]):
        a = k*1.05 + t*0.25; fl = 0.5 + 0.5*math.sin(t*5 + k*2)
        ov += scene_frame(640 + 260*math.cos(a), 260 + 120*math.sin(a), 150, 84, name, alpha=0.4 + 0.5*fl)
    return compose("grand", ov, zoom=1.0, tint=("#000000", 0.25))

WALLS = [(380, 4), (520, 6)]
def m4_08(t):
    """They fight back with every move from every season."""
    ov = grand_ground()
    for x, n in WALLS:
        for k in range(n): ov += mblock(x, GROUND + 30 - (k + 1)*BS, "court")
    ov += giant(1080, GROUND + 30, 2.4, M.idle("front", t, amount=1.6), t)
    # Orange: wall run up between the walls
    plants = [((520 - 44, GROUND - 60 + 71), False), ((444 + 44, GROUND - 150 + 71), True), ((520 - 44, GROUND - 240 + 71), False)]
    tt = 0.4; prev = (300, GROUND + 30); op = (M.idle("side", t), 300, GROUND + 30, False)
    for p, fl in plants:
        a = arc(t, tt, tt + 0.3, prev, p, 40)
        if a: op = (air_pose(a[2]), a[0], a[1], fl); break
        tt += 0.3
        if t < tt + 0.12: op = ("wallplant", p[0], p[1], fl); break
        tt += 0.12; prev = p
    else:
        top = (552, GROUND + 30 - 6*BS)
        a = arc(t, tt, tt + 0.4, prev, top, 60); op = (air_pose(a[2]), a[0], a[1], False) if a else (M.idle("cheer", t), top[0], top[1], False)
    ov += actor(op[0], op[1], op[2], "orange", flip=op[3])
    # Purple: note-block rhythm
    for k in range(4):
        hit = (t*2.2) % 4
        ov += note_pad(672 + k*70, GROUND - 2, PAD_COLS[k], math.exp(-abs(hit - k)*4))
    ov += actor(lerp_pose(M.idle("side", t), "land", 0.4*abs(math.sin(math.pi*t*2.2))), 700 + 70*(int(t*2.2) % 4), GROUND - 34, "purple")
    # Yellow: swings on a rope like a web line
    ang = 50*math.sin(t*2.0); ax, ay = 860, 120; L2 = 300
    yx, yy = ax + L2*math.sin(math.radians(ang)), ay + L2*math.cos(math.radians(ang))
    ov += f'<line x1="{ax}" y1="{ay}" x2="{yx:.1f}" y2="{yy - 230*SC:.1f}" stroke="#E4E7EE" stroke-width="3"/>' + actor("hold_up", yx, yy, "yellow", rot=-ang*0.6)
    # Green: slab-style hops between two blocks
    hop = abs(math.sin(math.pi*t*1.3)); gx = 190 + 60*math.sin(math.pi*t*0.65)
    ov += mblock(140, GROUND - 6, "court", w=96, h=36) + mblock(230, GROUND - 6, "court", w=96, h=36)
    ov += actor(air_pose(0.5) if hop > 0.3 else "land", gx, GROUND - 6 - 60*hop, "green")
    return compose("grand", ov, zoom=1.0)

def m4_09(t):
    """The giant swings. Purple dives, Yellow ducks, Green vaults... and frozen Blue finally runs."""
    sw = seg(t, 0.8, 1.6); ang = lerp(-60, 70, easein(sw)) if t < 1.6 else lerp(70, 40, ease(seg(t, 1.6, 3.0)))
    arm = f'<g transform="rotate({ang:.1f} 1200 120)"><line x1="1200" y1="120" x2="1200" y2="760" stroke="#A9AAB3" stroke-width="40" stroke-linecap="round" opacity="0.9"/></g>'
    ov = grand_ground() + arm
    dodge = ease(seg(t, 1.0, 1.3))
    ov += actor(lerp_pose(M.idle("side", t), "glide", dodge), 520, GROUND + 30 - 40*dodge, "purple", rot=-70*dodge)
    ov += actor(lerp_pose(M.idle("side", t), "crouch", dodge), 640, GROUND + 30, "yellow") + carried_pig("crouch", 640, GROUND + 30, SC, 0.45)
    a = arc(t, 1.0, 1.6, (760, GROUND + 30), (900, GROUND + 30), 150)
    ov += actor(air_pose(a[2]) if a else M.idle("side", t), a[0] if a else (760 if t < 1.0 else 900), a[1] if a else GROUND + 30, "green", ground=GROUND + 30)
    if t < 2.4: bp, bx = M.idle("freeze", t, amount=2.5), 380
    else: bx = 380 + 320*(t - 2.4); bp = M.run_at(bx - 380, SC)
    ov += actor(bp, bx, GROUND + 30, "blue", ground=GROUND + 30)
    for i, (who, x) in enumerate([("orange", 250), ("red", 160)]):
        ov += actor(M.idle("side", t, seed=i), x, GROUND + 30, who, ground=GROUND + 30)
    tint = ("#000000", 0.2*seg(t, 1.6, 2.2)*(1 - seg(t, 2.4, 2.8)))
    return compose("grand", ov, zoom=1.05, cx=700, cy=400, tint=tint)

def m4_10(t):
    """Season three's files light up one by one... the last few flicker and fade."""
    ov = grand_ground() + giant(1120, GROUND + 30, 2.4, M.idle("front", t, amount=1.5), t)
    for k in range(10):
        tk = 0.5 + k*0.4; x = 170 + k*86
        if k < 7: st, gl = ("saved" if t > tk else "plain"), (math.exp(-(t - tk)*3) if t > tk else 0)
        else: st, gl = ("plain" if (t < tk or int(t*12) % 2) else "dim"), 0
        alpha = 1.0 if k < 7 or t < tk + 0.8 else 0.3 + 0.3*math.sin(t*20)
        ov += file_icon(x, 180, 0.8, st, glow=gl, alpha=alpha)
    for i, who in enumerate(CAST):
        ov += actor(M.idle("side", t, seed=i), 180 + i*70, GROUND + 30, who, ground=GROUND + 30)
    return compose("grand", ov, zoom=1.0)

def m4_11(t):
    """The giant crushes the last three files in its fist. The final episode goes dark."""
    close = easein(seg(t, 0.8, 1.4))
    ov = giant(820, GROUND + 380, 3.0, lerp_pose("front", "hold_up", 0.6), t)
    fx, fy = 760, 230
    if t < 1.4:
        for k in range(3): ov += file_icon(fx - 60 + k*60, fy, 0.8, "plain", alpha=1 - 0.3*close)
    else: ov += dust(fx, fy, t, 1.4, n=24, col="#F4F6FA")
    hand = 70 - 40*close
    ov += f'<circle cx="{fx}" cy="{fy}" r="{hand:.1f}" fill="none" stroke="#A9AAB3" stroke-width="30" opacity="0.9"/>'
    for i, who in enumerate(CAST):
        ov += actor(M.idle("freeze", t, seed=i, amount=0.3), 180 + i*64, GROUND + 30, who, ground=GROUND + 30)
    dark = ease(seg(t, 1.5, 2.5))
    return compose("grand", ov, zoom=1.0, tint=("#000000", 0.55*dark), fade=1 - seg(t, 6.2, 6.8))

SHOTS = [
 ("card4", 5.0, card4, [(0.3, "sfx/footsteps.wav", .2)]),
 ("m4_01", 6.0, m4_01, [(0.6, "sfx/whoosh.wav", .4), (0.9, "sfx/grab.wav", .5), (1.25, "sfx/grab.wav", .45), (0.0, "sfx/gurgle.wav", .3), (2.2, vo("m4", "m4_01"), 1.0)]),
 ("m4_02", 4.5, m4_02, [(0.4, "sfx/grab.wav", .5), (0.45, "sfx/lava_splash.wav", .6), (0.5, "sfx/sizzle.wav", .4), (0.6, "sfx/stone_scrape.wav", .45), (1.75, "sfx/snow_thud.wav", .55)]),
 ("m4_03", 5.0, m4_03, [(1.0, "sfx/lick.wav", .6), (1.6, "sfx/lick.wav", .5), (2.3, "sfx/oink.wav", .5)]),
 ("m4_04", 10.0, m4_04, [(0.0, "sfx/wind.wav", .4), (2.0, "sfx/screech.wav", .35), (2.6, vo("m4", "m4_04"), 1.0)]),
 ("m4_05", 7.0, m4_05, [(0.0, "sfx/footsteps.wav", .3), (2.0, "sfx/footsteps.wav", .3)] + [(1.0 + k*0.62, "sfx/boing.wav", .12) for k in range(9)]),
 ("m4_05b", 7.0, m4_05b, [(s0, "sfx/bass_hit.wav", .7) for s0 in (0.8, 2.4, 4.0, 5.6)] + [(s0, "sfx/distant_thud.wav", .5) for s0 in (0.8, 2.4, 4.0, 5.6)]),
 ("m4_06", 10.0, m4_06, [(0.0, "sfx/groan.wav", .6), (2.5, "sfx/static.wav", .35), (5.0, "sfx/groan.wav", .5)]),
 ("m4_07", 7.0, m4_07, [(0.0, "sfx/static.wav", .4), (2.0, "sfx/glitch.wav", .25), (4.0, "sfx/static.wav", .3)]),
 ("m4_08", 10.0, m4_08, [(0.7, "sfx/wall_triple.wav", .45)] + [(k/2.2, f"sfx/{['note_c5', 'note_e5', 'note_g5', 'note_bass'][k % 4]}.wav", .25) for k in range(18)]
          + [(0.5, "sfx/whoosh.wav", .2), (3.0, "sfx/whoosh.wav", .2), (1.5, vo("m4", "m4_07"), 1.0)]),
 ("m4_09", 6.5, m4_09, [(0.8, "sfx/whoosh.wav", .7), (1.6, "sfx/snow_thud.wav", .6), (1.8, "sfx/heartbeat.wav", .6), (2.4, "sfx/whoosh.wav", .4)]),
 ("m4_10", 8.0, m4_10, [(0.5 + k*0.4, "sfx/tiny_note.wav", .35) for k in range(7)] + [(3.3, "sfx/buzzer.wav", .45), (3.8, "sfx/static.wav", .35)]),
 ("m4_11", 7.0, m4_11, [(0.8, "sfx/groan.wav", .4), (1.4, "sfx/crunch.wav", .85), (3.4, vo("m4", "m4_11"), 1.0)]),
]
