"""STICK WARS - Chapter 2: SIX BLUES."""
from stickwars.common import *
VO = {
 "s2_01": "Five of them are fake. Red has one shot to guess.",
 "s2_05": "Blue doesn't fight with one body. Blue fights with an army.",
 "s2_09": "Green forgot one thing: rubber snaps back.",
}
card2 = sw_card("CHAPTER 2", "SIX BLUES", "blue")
CX = 640
RING = [(CX + 260*math.cos(a), a) for a in [k*math.pi/3 + 0.5 for k in range(6)]]

def ring_blues(t, rad=260, alive=None, spin=0.2, pull=0.0):
    g = ""
    for k in range(6):
        if alive is not None and not alive[k]: continue
        a = k*math.pi/3 + 0.5 + t*spin; x = CX + (rad - pull)*math.cos(a)
        depth = math.sin(a)   # fake depth: those "behind" are smaller and higher
        s = SC*(0.82 + 0.18*(depth + 1)/2); y = AY - 30*(1 - (depth + 1)/2)
        g += fighter(M.idle("stance", t, seed=k), x, y, "blue", ground=y, scale=s, flip=x > CX)
    return g

def s2_01(t):
    """Red turns in a slow circle. Every Blue looks identical."""
    ov = arena(t) + ring_blues(t)
    look = math.sin(t*1.4); ov += fighter(lerp_pose(M.idle("stance", t), "recoil", 0.2), CX, AY, "red", ground=AY, flip=look < 0)
    return compose("arena_sky", ov, zoom=1.25, cx=CX, cy=400, fade=seg(t, 0, 0.4))

def s2_02(t):
    """All six rush in. Red ducks, spins, and blasts the nearest one."""
    rush = ease(seg(t, 0.3, 1.0)); ov = arena(t) + ring_blues(t, pull=140*rush, alive=[True]*5 + [t < 1.6])
    if t < 1.0: rp = M.idle("stance", t)
    elif t < 1.4: rp = lerp_pose("stance", "duck", ease(seg(t, 1.0, 1.2)))
    else: rp = lerp_pose("duck", "fire_push", ease(seg(t, 1.4, 1.55)))
    spin = 360*ease(seg(t, 1.2, 1.5)) if t < 1.5 else 0
    ov += fighter(rp, CX, AY, "red", ground=AY, rot=spin*0.05)
    a = 5*math.pi/3 + 0.5 + t*0.2; bx = CX + 120*math.cos(a)
    if 1.5 <= t < 1.7: ov += beam(CX + 50, AY - 150, bx, t, width=24, tip=True)
    ov += puff(bx, AY, t, 1.6) + sparks(bx, AY - 140, t, 1.6, 10, CYAN)
    return compose("arena_sky", ov, zoom=1.35, cx=CX, cy=420)

POPS = [(0.6, 0, "kick"), (1.4, 1, "punch"), (2.1, 2, "punch"), (2.8, 3, "kick"), (3.5, 4, "punch")]
def s2_03(t):
    """A kick. A punch. Each clone vanishes in a puff of smoke, each pop a different pitch."""
    ov = arena(t); alive = [True]*5
    for tp, k, _ in POPS: alive[k] = t < tp
    for k in range(5):
        x = CX + (-1)**k*(110 + 40*k); y = AY
        if alive[k]: ov += fighter(M.idle("stance", t, seed=k), x, y, "blue", ground=y, flip=x > CX)
    rp = M.idle("stance", t); rflip = False
    for tp, k, kind in POPS:
        u = seg(t, tp - 0.2, tp + 0.15)
        if 0 < u < 1:
            rp = lerp_pose("stance", kind, math.sin(math.pi*u)); rflip = (CX + (-1)**k*(110 + 40*k)) < CX
        ov += puff(CX + (-1)**k*(110 + 40*k), AY, t, tp)
    ov += fighter(rp, CX, AY, "red", ground=AY, flip=rflip)
    return compose("arena_sky", ov, zoom=1.35, cx=CX, cy=420)

def s2_04(t):
    """Two clones pin Red's arms. Red spins free in a burst of light."""
    ov = arena(t)
    burst = seg(t, 2.6, 2.8)
    for side in (-1, 1):
        x = CX + side*60 + side*260*easeout(seg(t, 2.6, 3.2))
        if t < 3.2: ov += fighter(lerp_pose("pull", "fall", burst), x, AY - 80*burst*math.sin(math.pi*seg(t, 2.6, 3.2)), "blue", ground=AY, flip=side > 0, rot=side*120*burst)
        ov += puff(CX + side*320, AY, t, 3.2)
    struggle = 5*math.sin(t*20)*(t < 2.6)
    rp = lerp_pose("freeze", "cheer", ease(seg(t, 2.55, 2.7)))
    ov += fighter(rp, CX + struggle, AY, "red", ground=AY)
    if t >= 2.55: ov += glow_circle(CX, AY - 120, 120*seg(t, 2.55, 2.8), CYAN, 0.8*(1 - seg(t, 2.8, 3.6)))
    return compose("arena_sky", ov, zoom=1.5, cx=CX, cy=430)

def s2_05(t):
    """The last Blue grins. A hundred clones appear around the arena."""
    ov = arena(t)
    ov += fighter(M.idle("stance", t), 380, AY, "red", ground=AY)
    ov += fighter(lerp_pose(M.idle("stance", t, seed=9), "shrug", 0.5*ease(seg(t, 0.4, 0.9))), 760, AY, "blue", ground=AY, flip=True)
    rr = np.random.default_rng(7); n = int(100*ease(seg(t, 1.2, 3.0)))
    spots = [(rr.uniform(60, 1220), rr.uniform(0, 1)) for _ in range(100)]
    for k, (x, d) in enumerate(sorted(spots, key=lambda s: s[1])[:n]):
        s = SC*(0.45 + 0.4*d)                       # every clone stands on the arena floor
        ov += fighter(M.idle("stance", t, seed=k), x, AY, "blue", ground=AY, scale=s, flip=x > 640, alpha=0.65 + 0.35*d)
    return compose("arena_sky", ov, zoom=1.0 + 0.3*(1 - ease(seg(t, 0.8, 3.0))), cx=700, cy=400)

def s2_06(t):
    """Yellow spins a crescent through a dozen clones. Purple raises an earth wall against a dozen more."""
    ov = arena(t)
    wall = ease(seg(t, 2.6, 3.2)); ov += earth_column(860, AY, 220*wall, 70) + earth_column(930, AY, 240*wall, 70)
    for k in range(12):   # left wave of clones, cut by the spinning crescent
        x = 150 + k*35; tp = 1.0 + k*0.06
        if t < tp: ov += fighter(M.run_at(t*300 + k*20, SC*0.7), x + 120*t, AY, "blue", scale=SC*0.7)
        ov += puff(x + 120*tp, AY, t, tp)
    for k in range(12):   # right wave of clones, bonking into the wall
        x = 1250 - 260*max(0, t - 2.0) + k*30; tp = 3.3 + k*0.08
        if t < tp and x > 960: ov += fighter(M.run_at(t*300 + k*20, SC*0.7), x, AY, "blue", scale=SC*0.7, flip=True)
        ov += puff(980, AY, t, tp)
    spin = t*900
    ov += fighter("throw", 420, AY, "yellow", ground=AY, rot=0) + sword(*hand("throw", 420, AY), spin, glow=1.0)
    if 0.8 < t < 1.8: ov += crescent(260 + 500*seg(t, 0.8, 1.8), AY - 70, 80, spin*0.3)
    ov += fighter(lerp_pose("stance", "float_palms", wall), 760, AY, "purple", ground=AY)
    ov += hand_glow(*hand("float_palms", 760, AY), "earth", wall)
    return compose("arena_sky", ov, zoom=1.0)

def s2_07(t):
    """Yellow and Purple share a look. A truce... for now."""
    ov = arena(t)
    ov += fighter(lerp_pose(M.idle("stance", t, seed=2), "side", 0.5), 560, AY, "yellow", ground=AY)
    ov += fighter(lerp_pose(M.idle("stance", t, seed=5), "side", 0.5), 720, AY, "purple", ground=AY, flip=True, rot=-6*math.sin(math.pi*seg(t, 1.5, 2.2)))
    ov += fighter(lerp_pose(M.idle("side", t), "peer", 0.0), 560, AY, "yellow", ground=AY, rot=6*math.sin(math.pi*seg(t, 2.4, 3.1)), alpha=0)
    return compose("arena_sky", ov, zoom=1.9, cx=640, cy=AY - 120)

def s2_07b(t):
    """Hide and seek: Blues peek out from behind every pillar. Red can't tell which is real."""
    ov = arena(t)
    peeks = [(260, 0.4, -1), (520, 1.2, 1), (980, 2.0, -1), (260, 2.8, 1), (520, 3.6, -1)]
    for px, tp, side in peeks:
        a = math.sin(math.pi*seg(t, tp, tp + 0.9))
        if a > 0: ov += fighter(M.idle("peer", t, seed=px), px + side*(20 + 30*a), AY, "blue", ground=AY, flip=side < 0, alpha=a)
    for px in (260, 520, 980): ov += f'<rect x="{px - 26}" y="{AY - 220}" width="52" height="220" fill="#B8AC9C" stroke="#7A6E60" stroke-width="3"/>'
    look = (int(t*1.25) % 2 == 0)
    ov += fighter(M.idle("stance", t), 760, AY, "red", ground=AY, flip=look)
    return compose("arena_sky", ov, zoom=1.15, cx=640, cy=400)

def s2_08(t):
    """In the chaos, the real Blue sneaks up behind Green and clubs them."""
    ov = arena(t)
    gp = M.idle("stance", t, seed=4) if t < 2.0 else lerp_pose("stance", "fall", ease(seg(t, 2.0, 2.3)))
    ov += fighter(gp, 760, AY, "green", ground=AY, rot=-60*ease(seg(t, 2.0, 2.5)))
    bx = lerp(300, 690, ease(seg(t, 0.3, 1.7)))
    bp = M.walk_at(bx - 300, SC) if t < 1.7 else lerp_pose("side", "throw", math.sin(math.pi*seg(t, 1.8, 2.2)))
    ov += fighter(lerp_pose(bp, "duck", 0.35*(t < 1.7)), bx, AY, "blue", ground=AY)
    if 2.0 <= t < 3.4: ov += stars(760, AY - 210, t) if False else sparks(740, AY - 200, t, 2.0, 8, "#FFFFFF")
    return compose("arena_sky", ov, zoom=1.6, cx=600, cy=430)

def s2_09(t):
    """Green's stretchy body flies off the arena, hits the elastic limit, and snaps back into Blue."""
    ov = arena(t); anchor = shoulder("side", 760, AY)
    if t < 1.4:
        u = easeout(seg(t, 0.0, 1.4)); gx = lerp(760, 1320, u); gy = lerp(AY, AY + 80, u)
        ov += stretch_arm(980, AY - 200, gx - 20, gy - 160, t, wob=0.4) if t > 0.6 else ""
        ov += fighter("fall", gx, gy, "green", rot=-120*u)
        bp = M.idle("side", t)
    elif t < 1.9:
        u = easein(seg(t, 1.4, 1.9)); gx = lerp(1320, 640, u); gy = lerp(AY + 80, AY - 40, u)
        ov += smear([("launch", gx + 80, gy, -90), ("launch", gx + 40, gy, -90)], "green", flip=True) + fighter("launch", gx, gy, "green", rot=-90, flip=True)
        bp = M.idle("side", t)
    else:   # out cold, instantly
        bp = "fall"
        ov += lying(720, AY, "green", tilt=2)
    if t < 1.9: ov += fighter(bp, 640, AY, "blue", ground=AY)
    elif t < 2.5:
        bx, by, br = knock(t, 1.9, 640, -320, AY, 70, 0.6); ov += fighter("fall", bx, by, "blue", rot=br)
    else: ov += lying(320, AY, "blue", face_up=False, tilt=-2)
    ov += f'<line x1="980" y1="{AY - 220}" x2="980" y2="{AY}" stroke="#B8AC9C" stroke-width="40"/>' if False else ""
    ov += explosion(640, AY - 120, t, 1.9, 0.5) + dust(400, AY, t, 2.4, 1.2)
    return compose("arena_sky", ov, zoom=1.0)

def s2_10(t):
    """Green and Blue lie on the ground, seeing stars."""
    ov = arena(t) + lying(720, AY, "green", tilt=2*math.sin(t*3)) + lying(320, AY, "blue", face_up=False, tilt=2*math.sin(t*3 + 1))
    for k, x in enumerate((700, 300)):
        for j in range(3):
            a = t*5 + j*2.09 + k
            ov += f'<circle cx="{x + 30*math.cos(a):.1f}" cy="{AY - 50 + 8*math.sin(a):.1f}" r="5" fill="#FFD65A"/>'
    return compose("arena_sky", ov, zoom=1.5, cx=520, cy=AY - 60)

def s2_11(t):
    """Beside them, Purple raises both palms. The sky darkens. The arena begins to shake."""
    dark = ease(seg(t, 0.8, 4.0)); ov = arena(t)
    ov += lying(720, AY, "green") + lying(320, AY, "blue", face_up=False)
    pp = lerp_pose(M.idle("side", t, seed=5), "float_palms", ease(seg(t, 0.4, 1.2)))
    ov += fighter(pp, 940, AY, "purple", ground=AY)
    for side, kind in (("L", "fire"), ("R", "water")): ov += hand_glow(*hand(pp, 940, AY, side=side), kind, ease(seg(t, 1.0, 2.0)))
    flash = 0.5 if 5.5 < t < 5.6 else 0
    shake = 4*dark*math.sin(t*50)
    return compose("arena_sky", ov, zoom=1.2, cx=640 + shake, cy=400, tint=("#0A0618", 0.55*dark), flash=flash, fade=1 - seg(t, 7.4, 8.0))

SHOTS = [
 ("card2", 5.0, twos(card2), [(0.2, "sfx/whoosh.wav", .3)]),
 ("s2_01", 8.0, twos(s2_01), [(0.0, "sfx/whisper.wav", .3), (1.4, vo("s2", "s2_01"), 1.0)]),
 ("s2_02", 6.0, twos(s2_02, impacts=[1.6]), [(0.3, "sfx/unison_steps.wav", .5), (1.0, "sfx/whoosh.wav", .4), (1.5, "sfx/charge_hum.wav", .2), (1.6, "sfx/pop_in.wav", .7)]),
 ("s2_03", 6.0, twos(s2_03, impacts=[0.6, 2.8]), [(tp - 0.15, "sfx/whoosh.wav", .3) for tp, _, _ in POPS] + [(tp, f"sfx/{p}.wav", .7) for (tp, _, _), p in zip(POPS, ["pop_lo", "pop_in", "pop_hi", "pop_lo", "pop_hi"])]),
 ("s2_04", 6.0, twos(s2_04, impacts=[2.6], tilt=kick_tilt([2.6])), [(0.3, "sfx/grab.wav", .5), (1.0, "sfx/breath.wav", .4), (2.3, "sfx/charge_hum.wav", .3), (2.6, "sfx/bass_hit.wav", .6), (3.2, "sfx/pop_lo.wav", .6), (3.25, "sfx/pop_hi.wav", .6)]),
 ("s2_05", 8.0, twos(s2_05), [(1.2, "sfx/shimmer.wav", .7), (3.8, vo("s2", "s2_05"), 1.0)]),
 ("s2_06", 7.0, twos(s2_06), [(0.6, "sfx/slice_sing.wav", .5), (0.8, "sfx/whoosh.wav", .5)] + [(1.0 + k*0.06, "sfx/pop_in.wav", .2) for k in range(0, 12, 2)]
          + [(2.6, "sfx/rumble_grind.wav", .4)] + [(3.3 + k*0.08, "sfx/bonk.wav", .2) for k in range(0, 12, 3)]),
 ("s2_07", 5.0, twos(s2_07), [(1.5, "sfx/breath.wav", .3)]),
 ("s2_07b", 6.0, twos(s2_07b), [(0.4 + k*0.8, "sfx/pop_hi.wav", .15) for k in range(5)] + [(0.0, "sfx/whisper.wav", .35)]),
 ("s2_08", 5.0, twos(s2_08, impacts=[2.0]), [(0.3, "sfx/footsteps.wav", .15), (2.0, "sfx/bonk.wav", .8)]),
 ("s2_09", 7.5, twos(s2_09, impacts=[1.9], tilt=kick_tilt([1.9])), [(0.0, "sfx/up_whistle.wav", .4), (1.35, "sfx/whip_crack.wav", .7), (1.9, "sfx/palm_slap.wav", .9), (1.9, "sfx/bass_hit.wav", .5), (4.6, vo("s2", "s2_09"), 1.0)]),
 ("s2_10", 5.0, twos(s2_10), [(0.5, "sfx/dizzy.wav", .4)]),
 ("s2_11", 8.0, twos(s2_11, tilt=lambda t: 0.8*math.sin(t*40)*seg(t, 2, 7)), [(1.0, "sfx/thunder.wav", .7), (3.0, "sfx/rumble_grind.wav", .4), (5.5, "sfx/thunder.wav", .6)]),
]
