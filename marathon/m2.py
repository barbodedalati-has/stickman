"""THE MARATHON - Chapter 2: SEASON ONE."""
from marathon.common import *
VO = {
 "m2_02": "Season one. Fourteen shorts. Fourteen chances to get something wrong.",
 "m2_06": "Every spider has opinions about guests.",
 "m2_08": "Sound as a path. They've done it before.",
 "m2_12": "It's not just erasing episodes. It's replacing the people in them.",
}
card2 = m_card("CHAPTER 2", "SEASON ONE", "green")
CAST = ["orange", "green", "yellow", "red", "purple", "blue"]

def m2_01(t):
    """A portal opens on the desktop; one by one they leap through."""
    r = 120*ease(seg(t, 0.2, 1.2)); px, py = 940, 400
    ov = taskbar() + portal(px, py, r, t)
    for i, who in enumerate(CAST):
        t0 = 1.6 + i*0.6; x0 = 260 + i*70
        if t < t0: ov += actor(M.idle("side", t, seed=i), x0, GROUND, who, ground=GROUND)
        else:
            u = clamp((t - t0)/0.7)
            if u < 1:
                x = lerp(x0, px, u); y = lerp(GROUND, py + 60, u) - 120*math.sin(math.pi*u); s = SC*(1 - 0.7*easein(u))
                ov += actor(air_pose(u), x, y, who, scale=s, rot=200*easein(u))
        if who == "yellow" and t < t0: ov += shoulder_pig(M.idle("side", t, seed=i), x0, GROUND, SC)
    return compose("desktop", ov, zoom=1.05, cx=640, cy=380, fade=seg(t, 0, 0.3), flash=ease(seg(t, 5.6, 6.5)))

def track_pts(kind, x0=-40, x1=1320): return [(x, track_y(x, kind=kind)) for x in range(x0, x1 + 1, 20)]
def cave_mouth(x, y, r):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*1.1:.0f}" fill="#16121A"/><path d="M{x-r-30},{y+r} Q{x},{y-r*1.6} {x+r+30},{y+r} Z" fill="none" stroke="#6E6058" stroke-width="18"/>'

def m2_02(t):
    """A blocky landscape. The rail track winds into a dark cave."""
    ov = mground(-40, 1320, GROUND + 20, "turf")
    ov += cave_mouth(1080, 470, 110) + rails([(x, 520 - 0.06*(x - 300)) for x in range(-40, 1100, 20)])
    ov += cart(400, 520 - 0.06*100)
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("side", t, seed=i), "peer", 0.3*ease(seg(t, 3.0, 4.0)))
        ov += actor(p, 120 + i*42, GROUND + 20, who, ground=GROUND + 20, scale=SC*0.9)
        if who == "yellow": ov += shoulder_pig(p, 120 + i*42, GROUND + 20, SC*0.9)
    return compose("meadow", ov, zoom=1.0 + 0.06*seg(t, 0, 8), cx=640, cy=400, flash=1 - seg(t, 0, 0.5))

def riders(x, y, ang, t, arms_up=0.0, scale=0.7):
    """The cast squeezed into a cart: upper bodies above the rim."""
    g = cart(x, y, ang, front=False)
    for i, who in enumerate(CAST):
        dx = -55 + i*22
        p = lerp_pose(M.idle("front", t, seed=i, amount=1.5), "cheer", arms_up)
        g += f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})">' + actor(p, x + dx, y - 4, who, scale=scale) + '</g>'
        if who == "yellow": g += f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})">' + pig(x + dx + 4, y - 4 - 232*scale, t, 0.4) + '</g>'
    return g + cart(x, y, ang, front=True)

def m2_03(t):
    """The roller coaster through the cave."""
    pts = track_pts("wave"); ov = rails(pts)
    cx = 120 + 150*t; cy = track_y(cx); ang = math.degrees(math.atan(40/140*math.cos(cx/140)))
    ov += riders(cx, cy - 4, ang, t, arms_up=0.4*(math.sin(cx/140) > 0.6))
    for k in range(6):
        sx = (k*240 - 90*t) % 1500 - 100
        ov += f'<polygon points="{sx},0 {sx+50},0 {sx+25},{90 + 30*(k % 2)}" fill="#2A2430"/>'
    return compose("cave", ov, zoom=1.25, cx=cx + 120, cy=440, fade=seg(t, 0, 0.4))

def m2_04(t):
    """The big drop: everyone throws their arms up."""
    pts = track_pts("drop"); ov = rails(pts)
    x = lerp(140, 1200, easein(seg(t, 0.6, 5.5)) if t < 5.5 else 1)
    y = track_y(x, kind="drop"); slope = (track_y(x + 2, kind="drop") - track_y(x - 2, kind="drop"))/4
    up = ease(seg(t, 1.6, 2.2))
    ov += riders(x, y - 4, math.degrees(math.atan(slope)), t, arms_up=up)
    return compose("cave", ov, zoom=1.15, cx=clamp(x + 60, 400, 900), cy=clamp(y - 60, 300, 450), fade=1 - seg(t, 5.4, 6.0))

def m2_05(t):
    """Cave spiders drop from the ceiling. The cast ducks."""
    ov = rails(track_pts("flat")); cx = 520 + 30*t
    for k, (sx, t0) in enumerate([(380, 0.6), (620, 1.2), (820, 1.7), (500, 2.3)]):
        y = lerp(-40, 300 + 60*(k % 2), easeout(seg(t, t0, t0 + 0.7))) + 6*math.sin(t*3 + k)
        ov += spider(sx, y, 1.1, t, thread_from=-20)
    duck = ease(seg(t, 1.0, 1.4))
    g = cart(cx, 520, 0, front=False)
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("front", t, seed=i, amount=1.5), "freeze", duck)
        g += actor(p, cx - 55 + i*22, 516 + 22*duck, who, scale=0.7)
    ov += g + cart(cx, 520, 0, front=True)
    return compose("cave", ov, zoom=1.15, cx=620, cy=380)

def m2_06(t):
    """Green fires an arrow at a web and cuts a rope. A cart peels off the track."""
    ov = rails(track_pts("flat")) + web(900, 170, 120)
    rope_cut = 1.55
    # a spider's cargo cart hangs from a rope tied into the web
    hang_y = 430 if t < rope_cut else min(520, 430 + 0.5*1800*(t - rope_cut)**2)
    peel = max(0, t - 2.0)
    kx = 900 + 140*peel; ky = hang_y + (60*peel*peel if t > 2.0 else 0); kang = 35*ease(seg(t, 2.0, 3.0))
    if t < rope_cut: ov += f'<line x1="900" y1="230" x2="900" y2="{hang_y - 40}" stroke="#C9B08A" stroke-width="4"/>'
    ov += spider(900, hang_y - 70, 1.0, t) if t < rope_cut else spider(kx, ky - 64, 1.0, t)
    ov += cart(kx, ky, kang)
    # Green, in the coaster cart, draws and shoots
    g = cart(420, 520, 0, front=False)
    for i, who in enumerate(CAST):
        p = M.idle("front", t, seed=i, amount=1.4) if who != "green" else lerp_pose("side", "throw", 0.4)
        g += actor(p, 365 + i*22, 516, who, scale=0.7)
    ov += g + cart(420, 520, 0, front=True)
    ov += bow_prop(410, 430, 0.7, draw=ease(seg(t, 0.3, 1.1))*(t < 1.15))
    if 1.15 <= t < 1.55:
        u = (t - 1.15)/0.4; ov += arrow_prop(lerp(420, 900, u), lerp(430, 240, u), -21)
    ov += M.impact(900, 240, t - 1.55, "#E4E7EE")
    return compose("cave", ov, zoom=1.0)

def m2_07(t):
    """Out of the cave and into daylight."""
    ov = mground(-40, 1320, GROUND + 20, "turf") + rails([(x, 520) for x in range(-40, 1320, 20)])
    ov += cave_mouth(120, 470, 110)
    x = 160 + 190*t; ov += riders(x, 516, 0, t, arms_up=ease(seg(t, 1.5, 2.2)))
    return compose("meadow", ov, zoom=1.1, cx=clamp(x + 100, 400, 900), cy=400, flash=0.6*(1 - seg(t, 0, 0.6)))

WALL = [(820 + c*66, 210 + r*66) for r in range(4) for c in range(5)]
BR = [(320 + i*70, GROUND - 32) for i in range(8)]
def m2_08(t):
    """A wall of note blocks. Purple taps a rhythm, they stomp in time, and the notes fly out to build a bridge."""
    ov = mground(-40, 300, GROUND, "turf") + mground(900, 1320, GROUND, "turf")
    for k, (x, y) in enumerate(WALL):
        fly = k < 8 and t > 3.0 + k*0.32
        if fly:
            u = ease(seg(t, 3.0 + k*0.32, 3.4 + k*0.32)); bx, by = BR[k]
            ov += note_pad(lerp(x, bx, u) + 32, lerp(y, by, u) + 32, PAD_COLS[k % 7], 1 - u)
        else:
            beat = math.exp(-((t*2.1) % 1)*6) if 0.8 < t < 3.0 and k % 3 == int(t*2.1) % 3 else 0
            gone = seg(t, 5.7 + (k - 8)*0.07, 6.0 + (k - 8)*0.07) if k >= 8 else 0   # the rest of the wall pops away
            if gone < 1: ov += note_pad(x + 32, y + 32 - 30*gone, PAD_COLS[k % 7], beat + gone, alpha=1 - gone)
    for i, who in enumerate(CAST):
        stomp = abs(math.sin(math.pi*t*2.1)) if 0.8 < t < 3.0 else 0
        if who == "purple": p = lerp_pose(M.idle("side", t, seed=i), "point", 0.6 + 0.4*stomp*(t < 3.0))
        else: p = lerp_pose(M.idle("side", t, seed=i), "land", 0.35*stomp)
        if t > 6.0: p, x = walker(t, 6.0 + i*0.1, 60 + i*40, 2000, 150, seed=i)
        else: x = 60 + i*40
        y = GROUND
        ov += actor(p, x, y, who, ground=GROUND if x < 300 or x > 900 else GROUND)
        if who == "yellow": ov += shoulder_pig(p, x, y, SC)
    return compose("meadow", ov, zoom=1.0)

def m2_08b(t):
    """Across the chime-pad bridge in single file; every footstep rings a note."""
    ov = mground(-40, 300, GROUND, "turf") + mground(900, 1320, GROUND, "turf")
    xs = [walker(t, 0.3 + i*0.45, 40 + i*30 - i*30, 1250, 120, seed=i)[1] - i*70 for i in range(6)]
    def glow(k):
        px = BR[k][0] + 32
        return max([math.exp(-abs(x - px)/22) for x in xs] + [0])
    for k, (bx, by) in enumerate(BR): ov += note_pad(bx + 32, by + 32, PAD_COLS[k % 7], glow(k))
    for i, who in enumerate(CAST):
        pose, x = walker(t, 0.3 + i*0.45, 40, 1250, 120, seed=i); x -= i*70
        ov += actor(pose if x > -40 else M.idle("side", t, seed=i), x, GROUND, who, ground=GROUND)
        if who == "yellow": ov += shoulder_pig(pose, x, GROUND, SC)
    return compose("meadow", ov, zoom=1.15, cx=clamp(xs[2] + 80, 400, 880), cy=420)

def bridge_cues():
    cues = []; notes = ["note_c4", "note_g4", "note_a4", "note_c5", "note_e5", "note_g5", "note_e5", "note_c5"]
    for i in range(3):
        for k, (bx, _) in enumerate(BR):
            tt = 0.3 + i*0.45 + (bx + 32 - 40 + i*70)/120
            if tt < 8.0: cues.append((tt, f"sfx/{notes[k]}.wav", .3 - 0.07*i))
    return cues

def m2_09(t):
    """The pig does parkour between floating blocks. Yellow catches it at every gap."""
    blocks = [(260 + i*170, 420 - 40*(i % 2)) for i in range(6)]
    ov = mground(-40, 1320, GROUND + 20, "turf")
    for x, y in blocks: ov += mblock(x - 32, y, "turf")
    tt = 0.4; px, py, prot = blocks[0][0], blocks[0][1], 0
    for k, (a, b) in enumerate(zip(blocks, blocks[1:])):
        aa = arc(t, tt, tt + 0.6, a, b, 90)
        if aa: px, py, prot = aa[0], aa[1], 360*aa[2]*(k % 2); break
        tt += 0.9; px, py = b
    ov += pig(px, py, t, 0.7, rot=prot)
    # Yellow runs underneath, hands up, ready to catch
    yx = clamp(px - 10, 200, 1150); catching = abs(px - yx) < 40
    yp = lerp_pose(M.run_at(yx, SC), "cheer", 0.6)
    ov += actor(yp, yx, GROUND + 20, "yellow", ground=GROUND + 20)
    for i, who in enumerate(["orange", "green", "red", "purple", "blue"]):
        ov += actor(M.idle("side", t, seed=i), 1180 + (i % 3)*30 - 60*(i//3), GROUND + 20, who, ground=GROUND + 20, flip=True, scale=SC*0.85)
    return compose("meadow", ov, zoom=1.05, cx=clamp(px, 450, 830), cy=400)

def m2_10(t):
    """Fourteen files line up in the sky and lock in, one after another."""
    ov = mground(-40, 1320, GROUND + 20, "turf")
    for k in range(14):
        x = 120 + k*80; y = 170 + 40*math.sin(k*0.7)
        tk = 0.6 + k*0.3; st = "saved" if t > tk else "plain"
        ov += file_icon(x, y, 0.75, st, glow=math.exp(-(t - tk)*3) if t > tk else 0, alpha=ease(seg(t, 0.1 + k*0.05, 0.5 + k*0.05)))
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("side", t, seed=i), M.idle("cheer", t, seed=i), ease(seg(t, 5.0, 5.4)))
        ov += actor(p, 380 + i*90, GROUND + 20, who, ground=GROUND + 20)
        if who == "yellow": ov += shoulder_pig(p, 380 + i*90, GROUND + 20, SC)
    return compose("meadow", ov, zoom=1.0)

def m2_11(t):
    """The glitch returns. Gray, hollow duplicates step out of the dark."""
    dark = ease(seg(t, 0.3, 1.5))
    ov = mground(-40, 1320, GROUND + 20, "turf")
    ov += f'<rect width="{W}" height="{H}" fill="#06040A" opacity="{0.55*dark:.2f}"/>'
    tear = 160*ease(seg(t, 0.8, 2.0))
    ov += f'<ellipse cx="300" cy="380" rx="{tear*0.7:.1f}" ry="{tear*1.4:.1f}" fill="#000"/>' + glitch_bars(t, 0.7*dark)
    for i in range(6):
        t0 = 2.0 + i*0.45
        if t > t0:
            pose, x = walker(t, t0, 300, 300 + 240, 90, seed=i)
            ov += ghost(pose, x - i*55, GROUND + 20, ground=GROUND + 20, t=t, alpha=0.8*ease(seg(t, t0, t0 + 0.5)))
    for i, who in enumerate(CAST):
        p = lerp_pose(M.idle("side", t, seed=i), "recoil", 0.6*ease(seg(t, 2.4, 3.0)))
        ov += actor(p, 820 + i*70, GROUND + 20, who, ground=GROUND + 20, flip=True)
        if who == "yellow": ov += shoulder_pig(p, 820 + i*70, GROUND + 20, SC, flip=True)
    return compose("meadow", ov, zoom=1.0)

def m2_12(t):
    """The duplicates stop. Waiting."""
    ov = mground(-40, 1320, GROUND + 20, "turf") + f'<rect width="{W}" height="{H}" fill="#06040A" opacity="0.55"/>'
    for i in range(6):
        ov += ghost(M.idle("side", t, seed=i, amount=0.3), 540 - i*55, GROUND + 20, ground=GROUND + 20, t=t)
    ov += glitch_bars(t, 0.3)
    return compose("meadow", ov, zoom=lerp(1.6, 1.9, seg(t, 0, 6)), cx=430, cy=440, fade=1 - seg(t, 5.4, 6.0))

SHOTS = [
 ("card2", 5.0, card2, [(0.3, "sfx/footsteps.wav", .2)]),
 ("m2_01", 6.5, m2_01, [(0.2, "sfx/crystal_sweep.wav", .35)] + [(1.6 + i*0.6, "sfx/whoosh.wav", .3) for i in range(6)]),
 ("m2_02", 8.0, m2_02, [(0.0, "sfx/wind.wav", .3), (1.0, vo("m2", "m2_02"), 1.0)]),
 ("m2_03", 10.0, m2_03, [(0.0, "sfx/rattle.wav", .45), (4.0, "sfx/rattle.wav", .45), (2.2, "sfx/whoosh.wav", .25), (6.0, "sfx/whoosh.wav", .25)]),
 ("m2_04", 6.0, m2_04, [(0.0, "sfx/rattle.wav", .4), (1.6, "sfx/fall_whistle.wav", .35), (2.0, "sfx/whoosh.wav", .5)]),
 ("m2_05", 6.5, m2_05, [(0.0, "sfx/rattle.wav", .3), (0.6, "sfx/skitter.wav", .5), (1.7, "sfx/skitter.wav", .45), (2.6, "sfx/skitter.wav", .4)]),
 ("m2_06", 7.0, m2_06, [(0.3, "sfx/stone_scrape.wav", .15), (1.15, "sfx/bow.wav", .7), (1.55, "sfx/grab.wav", .5), (2.0, "sfx/rattle.wav", .35), (3.6, vo("m2", "m2_06"), 1.0)]),
 ("m2_07", 5.5, m2_07, [(0.0, "sfx/rattle.wav", .35), (1.6, "sfx/clap.wav", .2)]),
 ("m2_08", 10.0, m2_08, [(0.8 + k/2.1, f"sfx/{['note_bass', 'note_c5', 'clap'][k % 3]}.wav", .35) for k in range(5)]
          + [(3.0 + k*0.32, f"sfx/{n}.wav", .35) for k, n in enumerate(["note_c4", "note_g4", "note_a4", "note_c5", "note_e5", "note_g5", "note_e5", "note_c5"])]
          + [(4.3, vo("m2", "m2_08"), 1.0), (6.1, "sfx/footsteps.wav", .25)]),
 ("m2_08b", 8.0, m2_08b, bridge_cues() + [(0.3, "sfx/footsteps.wav", .15)]),
 ("m2_10", 8.0, m2_10, [(0.6 + k*0.3, "sfx/tiny_note.wav", .3) for k in range(14)] + [(4.8, "sfx/saved.wav", .6), (5.0, "sfx/chime_up.wav", .4)]),
 ("m2_11", 8.0, m2_11, [(0.3, "sfx/glitch.wav", .5), (1.0, "sfx/reverse_chime.wav", .55), (2.0, "sfx/unison_steps.wav", .55)]),
 ("m2_12", 6.0, m2_12, [(0.4, vo("m2", "m2_12"), 1.0), (0.0, "sfx/static.wav", .2)]),
]
