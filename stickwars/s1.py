"""STICK WARS - Chapter 1: THE FIRST STRIKE."""
from stickwars.common import *
VO = {
 "s1_01": "Each one has a power. Nobody knows anyone else's. That's about to change.",
 "s1_05": "Opening moves cancel out. Now they're angry.",
 "s1_07": "Green's arms don't have a limit. Neither does Green's confidence.",
}
card1 = sw_card("CHAPTER 1", "THE FIRST STRIKE", "red")
RX, YX = 330, 950          # Red (left, faces right) vs Yellow (right, faces left)

def s1_01(t):
    """They circle, sizing each other up."""
    ov = arena(t)
    ring = [("red", 300, False), ("green", 440, False), ("purple", 560, False), ("yellow", 760, True), ("blue", 880, True)]
    for i, (who, x0, fl) in enumerate(ring):
        step = 26*math.sin(t*0.9 + i*1.3); x = x0 + step
        moving = abs(math.cos(t*0.9 + i*1.3)) > 0.35
        pose = M.walk_at(abs(step)*3, SC) if moving else M.idle("stance", t, seed=i)
        ov += fighter(lerp_pose(pose, "stance", 0.6), x, AY, who, ground=AY, flip=fl)
    ov += fighter(M.idle("arms_crossed", t), 1050, AY, "black", ground=AY)
    u = ease(seg(t, 0, 10))
    return compose("arena_sky", ov, zoom=1.25 - 0.15*u, cx=lerp(500, 680, u), cy=400, fade=seg(t, 0, 0.4))

def s1_02(t):
    """The stare-down: bouncing on their toes, circling closer, a blade levelled, a fist sparking... then both coil to spring."""
    ov = arena(t)
    gap = lerp(300, 190, ease(seg(t, 0.0, 3.2)))
    circle = 22*math.sin(t*1.8)
    bounce = lambda ph: 7*abs(math.sin(t*2*math.pi*1.25 + ph))
    coil = ease(seg(t, 3.4, 4.6))                                   # anticipation: both sink low, ready to explode
    rp = lerp_pose(lerp_pose(M.idle("stance", t), "duck", 0.15*abs(math.sin(t*7.85))), "duck", 1.0*coil)
    yp = lerp_pose(lerp_pose(M.idle("stance", t, seed=2), "duck", 0.15*abs(math.sin(t*7.85 + 1))), "duck", 1.0*coil)
    point = ease(seg(t, 1.8, 2.3))*(1 - coil)
    yp = lerp_pose(yp, "point", 0.8*point)
    rx = 640 - gap/2 + circle; yx = 640 + gap/2 + circle*0.6
    ry = AY - bounce(0)*(1 - coil); yy = AY - bounce(1.6)*(1 - coil)
    ov += dust(rx, AY, t, 3.6, 1.0) + dust(yx, AY, t, 3.7, 1.0)
    ov += fighter(rp, rx, ry, "red", ground=AY, rot=10*coil) + fighter(yp, yx, yy, "yellow", ground=AY, flip=True, rot=-10*coil)
    hx, hy = hand(yp, yx, yy, flip=True); ang = lerp(220, 180, point) + 25*coil
    ov += sword(hx, hy, ang, glow=0.3 + 0.7*point)
    if 2.2 < t < 2.7:   # glint running along the blade
        u = seg(t, 2.2, 2.7); gx, gy = hx + 100*SC*u*math.cos(math.radians(ang)), hy + 100*SC*u*math.sin(math.radians(ang))
        ov += f'<path d="M{gx:.1f},{gy - 14} L{gx + 3:.1f},{gy - 3} L{gx + 14:.1f},{gy} L{gx + 3:.1f},{gy + 3} L{gx:.1f},{gy + 14} L{gx - 3:.1f},{gy + 3} L{gx - 14:.1f},{gy} L{gx - 3:.1f},{gy - 3} Z" fill="#FFFFFF"/>'
    fx, fy = hand(rp, rx, ry)
    if t > 2.0: ov += glow_circle(fx, fy, 6 + 6*coil, CYAN, 0.4 + 0.5*abs(math.sin(t*14)), 3)   # Red's fist crackles
    for k in range(6):   # wind streaks between them, building
        y = AY - 30 - 45*k; x = (k*230 - 900*t) % 1500 - 100
        ov += f'<line x1="{x:.0f}" y1="{y}" x2="{x + 140:.0f}" y2="{y}" stroke="#FFFFFF" stroke-width="3" opacity="{0.15 + 0.35*coil:.2f}"/>'
    if coil > 0.2: ov += speed_radial(640, AY - 140, t, n=int(20 + 40*coil), a=0.35*coil)
    z = lerp(1.45, 1.85, ease(seg(t, 0.0, 5.8)))
    return compose("arena_sky", ov, zoom=z, cx=640 + circle*0.8, cy=AY - 130 + 40*coil, tint=("#000000", 0.2*coil))

def s1_03(t):
    """Red cups both hands at one side. A ball of light builds. Wind swirls, the floor cracks, rocks lift."""
    p = seg(t, 0.6, 7.5); ov = arena(t, cracks=0.4*p)
    pose = lerp_pose(M.idle("stance", t), "cup_side", ease(seg(t, 0.3, 0.9)))
    hx, hy = hand(pose, RX, AY)
    for k in range(10):   # rocks lifting
        rx = RX - 180 + k*42; lift = p*(30 + 40*(k % 3)) + 6*math.sin(t*4 + k)
        if p > 0.15: ov += f'<polygon points="{rx},{AY - lift} {rx + 14},{AY - lift - 10} {rx + 26},{AY - lift + 2} {rx + 12},{AY - lift + 10}" fill="#8A7A6E"/>'
    for k in range(6):    # wind
        a = t*5 + k; ov += f'<path d="M{RX - 160 + 60*math.cos(a):.0f},{AY - 60 - 40*k} q60,-20 120,0" fill="none" stroke="#FFFFFF" stroke-width="3" opacity="{0.35*p:.2f}"/>'
    ov += fighter(pose, RX, AY - 2*p*math.sin(t*50), "red", ground=AY) + charge_orb(hx - 6, hy - 6, t, power=p)
    if p > 0.6: ov += speed_radial(hx, hy, t, n=30, a=0.25*(p - 0.6))
    return compose("arena_sky", ov, zoom=1.5 + 0.3*p, cx=RX + 40, cy=AY - 120)

def s1_04(t):
    """Yellow draws the blade and swings a wide arc. A glowing crescent flies off it."""
    ov = arena(t)
    draw_u = ease(seg(t, 0.4, 0.9)); swing = ease(seg(t, 1.8, 2.2))
    pose = lerp_pose(M.idle("stance", t, seed=2), "throw", swing)
    hx, hy = hand(pose, YX, AY, flip=True)
    ang = lerp(250, 150, swing) if t > 0.9 else lerp(90, 250, draw_u)
    ov += fighter(pose, YX, AY, "yellow", ground=AY, flip=True) + sword(hx, hy, ang, glow=0.4 + 0.6*swing)
    if t > 2.0:
        u = t - 2.0; ov += crescent(hx - 80 - 600*u, hy - 10, 70, 180, alpha=min(1, u*6))
    if 1.85 < t < 2.25:
        ov += f'<path d="M{hx - 30},{hy - 120} A140,140 0 0,0 {hx - 30},{hy + 120}" fill="none" stroke="#FFF1A8" stroke-width="22" opacity="0.6"/>'   # swing smear
    return compose("arena_sky", ov, zoom=1.45, cx=YX - 150, cy=AY - 130)

MID = 640
def s1_05(t):
    """Red fires. The beam meets the crescent in midair. Both explode into sparks."""
    ov = arena(t); hit = 0.75
    rp = "fire_push" if t > 0.15 else "cup_side"
    hx, hy = hand(rp, RX, AY)
    if t < hit + 0.3: ov += beam(hx + 10, hy, lerp(hx + 10, MID, clamp(t/hit)), t, width=44)
    cx = lerp(YX - 160, MID + 40, clamp(t/hit))
    if t < hit: ov += crescent(cx, hy - 6, 72, 180)
    push = easeout(seg(t, hit, hit + 0.5))
    ov += fighter(rp if t < hit + 0.4 else lerp_pose(rp, "stance", ease(seg(t, hit + 0.4, hit + 0.9))), RX - 40*push, AY, "red", ground=AY)
    ov += fighter(lerp_pose("stance", "recoil", push*(1 - seg(t, 1.6, 2.2))), YX + 40*push, AY, "yellow", ground=AY, flip=True)
    ov += explosion(MID, hy, t, hit, size=1.1) + sparks(MID, hy, t, hit, 22)
    if hit <= t < hit + 0.5: ov += speed_radial(MID, hy, t, n=36, a=0.5)
    return compose("arena_sky", ov, zoom=1.2, cx=640, cy=420)

def s1_06(t):
    """No more long range: Red and Yellow close the distance and trade blows."""
    ov = arena(t)
    # exchanges: (time, who attacks, kind)
    ex = [(0.8, "red", "punch"), (1.6, "yellow", "slash"), (2.3, "red", "kick"), (3.2, "yellow", "slash"), (4.0, "red", "punch")]
    rx, yx = 560, 720; rp, yp = M.idle("stance", t), M.idle("stance", t, seed=2); sw = 210; trail_r, trail_y = [], []
    for te, who, kind in ex:
        u = seg(t, te - 0.18, te + 0.18)
        if 0 < u < 1:
            hitpose = {"punch": "punch", "kick": "kick", "slash": "throw"}[kind]; k = math.sin(math.pi*u)
            if who == "red": rp = lerp_pose(rp, hitpose, k); rx += 30*k; yp = lerp_pose(yp, "recoil", 0.6*k*(u > 0.5)); yx += 25*k*(u > 0.5)
            else: yp = lerp_pose(yp, hitpose, k); yx -= 30*k; sw = 210 - 80*k; rp = lerp_pose(rp, "duck", 0.7*k)
    ov += fighter(rp, rx, AY, "red", ground=AY) + fighter(yp, yx, AY, "yellow", ground=AY, flip=True)
    hx, hy = hand(yp, yx, AY, flip=True); ov += sword(hx, hy, sw, glow=0.5)
    for te, who, kind in ex: ov += sparks(640, AY - 150, t, te, 10, "#FFFFFF")
    return compose("arena_sky", ov, zoom=1.7, cx=640, cy=430)

def s1_07(t):
    """Green stretches an arm across the whole arena, wraps Purple's ankle, and yanks. Purple spins into a pillar."""
    ov = arena(t, pillars=(260, 980) if t > 2.6 else (260, 520, 980))
    gx = 180; gp = lerp_pose(M.idle("stance", t, seed=4), "throw", ease(seg(t, 0.3, 0.7)))
    sx, sy = shoulder(gp, gx, AY)
    px0 = 1000; reach = ease(seg(t, 0.5, 1.3)); yank = seg(t, 1.6, 2.5)
    if t < 1.6:
        ankle = (px0 - 10, AY - 10); tip = (lerp(sx, ankle[0], reach), lerp(sy, ankle[1], reach))
        ov += fighter(M.idle("side", t, seed=5), px0, AY, "purple", ground=AY, flip=True)
    else:
        u = easein(yank); px = lerp(px0, 540, u); py = AY - 120*math.sin(math.pi*u)
        if t < 2.5: ov += smear([(lerp_pose("fall", "fall", 0), px + 40, py, 400*u - 40), (lerp_pose("fall", "fall", 0), px + 20, py, 400*u - 20)], "purple") + fighter("fall", px, py, "purple", rot=400*u)
        else:
            ov += pillar_broken(520) + fighter(lerp_pose("fall", "kneel", ease(seg(t, 3.0, 3.6))), 560, AY, "purple", ground=AY, rot=-80*(1 - ease(seg(t, 2.8, 3.4))))
        tip = (px - 10, py - 10)
    if t < 2.5: ov += stretch_arm(sx, sy, tip[0], tip[1], t, wob=1.0 - 0.6*yank)
    ov += fighter(gp, gx, AY, "green", ground=AY)
    ov += dust(530, AY, t, 2.5, 1.6) + (explosion(520, AY - 120, t, 2.5, 0.4, ("#D8CCBA", "#B8AC9C", "#8A7E70")) if t > 2.5 else "")
    return compose("arena_sky", ov, zoom=1.0)

def s1_07b(t):
    """Green gloats, stretching. Behind, Purple climbs out of the rubble, elements crackling in both hands."""
    ov = arena(t, pillars=(260, 980)) + pillar_broken(520)
    # Green celebrates: a string of excited hops back and forth, ending in a spin jump
    hops = [(0.2, 260, 330, 0), (0.95, 330, 260, 0), (1.7, 260, 340, 0), (2.45, 340, 270, 0), (3.3, 270, 300, 360)]
    gx, gy, gp, grot, gfl = 300, AY, M.idle("cheer", t, seed=4), 0, False
    for t0, xa, xb, spin in hops:
        j = M.jump(t, t0, xa, xb, AY, AY, air=0.5 if spin else 0.4, height=95 if spin else 70, wind=0.08, settle=0.1)
        if j:
            gp, gx, gy = j; gfl = xb < xa
            if j[2] < AY - 2: gp = lerp_pose(gp, "cheer", 0.6)          # arms up in the air
            grot = spin*ease(seg(t, t0 + 0.08, t0 + 0.58)) if spin else 0
            break
    else:
        if t > 4.0: gx, gp = 300, M.idle("cheer", t, seed=4)
    ov += fighter(gp, gx, gy, "green", ground=AY, rot=grot, flip=gfl)
    up = ease(seg(t, 1.5, 3.5)); pp = lerp_pose("kneel", "stance", up)
    ov += fighter(pp, 600, AY, "purple", ground=AY, flip=True)
    if up > 0.6:
        for side, kind in (("L", "fire"), ("R", "air")): ov += hand_glow(*hand(pp, 600, AY, flip=True, side=side), kind, 0.6 + 0.4*math.sin(t*12))
    return compose("arena_sky", ov, zoom=1.4, cx=460, cy=AY - 140)

def s1_08(t):
    """Behind a pillar, Black watches with arms crossed. Does nothing."""
    ov = arena(t) + fighter(M.idle("arms_crossed", t, amount=0.3), 1010, AY, "black", ground=AY)
    return compose("arena_sky", ov, zoom=lerp(1.5, 2.0, ease(seg(t, 0, 6))), cx=1000, cy=AY - 120, tint=("#000000", 0.15))

def s1_09(t):
    """Red looks around. Where is Blue?"""
    ov = arena(t)
    look = math.sin(t*2.0); ov += fighter(M.idle("stance", t), 640, AY, "red", ground=AY, flip=look < 0)
    return compose("arena_sky", ov, zoom=1.8, cx=640, cy=AY - 130)

def s1_10(t):
    """Six Blues step out of the shadows around the arena, all facing Red."""
    ov = arena(t) + f'<rect width="{W}" height="{H}" fill="#0C0A18" opacity="{0.35*seg(t, 0, 1.5):.2f}"/>'
    ov += fighter(lerp_pose(M.idle("stance", t), "recoil", 0.3*ease(seg(t, 2.6, 3.2))), 640, AY, "red", ground=AY)
    spots = [(200, 0.8), (330, 1.1), (470, 1.4), (810, 1.25), (950, 0.95), (1090, 1.55)]
    for k, (x, t0) in enumerate(spots):
        a = ease(seg(t, t0, t0 + 0.6))
        if a > 0:
            fl = x > 640; xo = x + (-40 if not fl else 40)*(1 - a)
            ov += fighter(M.idle("stance", t, seed=k), xo, AY, "blue", ground=AY, flip=fl, alpha=a)
    return compose("arena_sky", ov, zoom=1.0 + 0.1*ease(seg(t, 3.0, 8.0)), cx=640, cy=380, fade=1 - seg(t, 7.4, 8.0))

SHOTS = [
 ("card1", 5.0, twos(card1), [(0.2, "sfx/whoosh.wav", .3)]),
 ("s1_01", 11.0, twos(s1_01), [(1.2, vo("s1", "s1_01"), 1.0), (0.0, "sfx/wind.wav", .25)]),
 ("s1_02", 6.0, twos(s1_02, tilt=lambda t: 1.2*math.sin(t*3)*seg(t, 3.4, 5.0)), [(0.2, "sfx/footsteps.wav", .25), (1.6, "sfx/footsteps.wav", .2), (1.9, "sfx/slice_sing.wav", .3), (2.2, "sfx/tiny_note.wav", .35), (2.0, "sfx/crackle.wav", .25), (3.4, "sfx/heartbeat.wav", .55), (3.6, "sfx/stone_scrape.wav", .3), (3.5, "sfx/wind.wav", .45)]),
 ("s1_03", 9.0, twos(s1_03, tilt=lambda t: 1.5*math.sin(t*30)*seg(t, 5, 8.5)), [(0.6, "sfx/charge_hum.wav", .7), (3.4, "sfx/charge_hum.wav", .6), (1.5, "sfx/stone_scrape.wav", .35), (2.0, "sfx/wind.wav", .4)]),
 ("s1_04", 6.0, twos(s1_04), [(0.4, "sfx/clang.wav", .2), (1.8, "sfx/whoosh.wav", .6), (2.0, "sfx/slice_sing.wav", .6)]),
 ("s1_05", 7.0, twos(s1_05, impacts=[0.75], tilt=kick_tilt([0.75], 5)), [(0.1, "sfx/charge_hum.wav", .35), (0.75, "sfx/orch_hit.wav", .8), (0.75, "sfx/eruption.wav", .5), (3.2, vo("s1", "s1_05"), 1.0)]),
 ("s1_06", 6.0, twos(s1_06, impacts=[0.8, 2.3, 4.0]), [(te, f, .55) for te, f in ((0.8, "sfx/palm_slap.wav"), (1.6, "sfx/clang.wav"), (2.3, "sfx/palm_slap.wav"), (3.2, "sfx/clang.wav"), (4.0, "sfx/palm_slap.wav"))]
          + [(te - 0.15, "sfx/whoosh.wav", .3) for te in (0.8, 1.6, 2.3, 3.2, 4.0)]),
 ("s1_07", 8.0, twos(s1_07, impacts=[2.5], tilt=kick_tilt([2.5])), [(0.5, "sfx/boing.wav", .5), (1.6, "sfx/whip_crack.wav", .5), (1.7, "sfx/up_whistle.wav", .3), (2.5, "sfx/crunch.wav", .8), (2.5, "sfx/stone_slam.wav", .4), (4.2, vo("s1", "s1_07"), 1.0)]),
 ("s1_07b", 7.0, twos(s1_07b), [(t0 + 0.08, "sfx/whoosh.wav", .15) for t0 in (0.2, 0.95, 1.7, 2.45, 3.3)] + [(t0 + 0.5, "sfx/foot_plant.wav", .3) for t0 in (0.2, 0.95, 1.7, 2.45)] + [(3.9, "sfx/foot_plant.wav", .4), (1.0, "sfx/laugh.wav", .25), (2.0, "sfx/stone_scrape.wav", .4), (4.0, "sfx/flame.wav", .3), (4.2, "sfx/crackle.wav", .3)]),
 ("s1_08", 6.0, twos(s1_08), [(1.0, "sfx/hollow_drop.wav", .7)]),
 ("s1_09", 5.0, twos(s1_09), [(0.5, "sfx/breath.wav", .35)]),
 ("s1_10", 8.0, twos(s1_10), [(0.8, "sfx/whisper.wav", .6), (0.8, "sfx/unison_steps.wav", .45)]),
]
