"""STICK WARS - Chapter 4: THE POWER-UP."""
from stickwars.common import *
VO = {
 "s4_02": "Everyone has a form. Black has three.",
 "s4_04": "Form one. The aura.",
 "s4_08": "Form two. The calm.",
 "s4_12": "Form three has never been used. Nobody knows what it does. Not even Black.",
}
card4 = sw_card("CHAPTER 4", "THE POWER-UP", "yellow")
BX = 900
CAST = [("red", 260, "kneel"), ("yellow", 380, "winded"), ("green", 500, "kneel"), ("blue", 600, "winded"), ("purple", 700, "kneel")]

def faced(t, recoil=0.0, push=0.0, skip=()):
    g = ""
    for i, (who, x, rest) in enumerate(CAST):
        if who in skip: continue
        p = lerp_pose(M.idle(rest, t, seed=i, amount=2.0), "recoil", recoil)
        g += fighter(p, x - push*(1 + 0.2*i), AY, who, ground=AY)
    return g

def black(t, pose="arms_crossed", form=0, power=1.0, x=BX, y=AY):
    g = aura(x, y, form, t, power=power) if form else ""
    return g + fighter(M.idle(pose, t, amount=0.4), x, y, "black", ground=y, flip=True)   # faces left, toward the others

def s4_01(t):
    """Every fighter turns to face Black. Some are on their knees. All of them look terrified."""
    ov = arena(t, pillars=(260, 980)) + pillar_broken(520) + faced(t, recoil=0.3*ease(seg(t, 1.0, 2.0))) + black(t)
    return compose("arena_sky", ov, zoom=1.1, cx=600, cy=400, tint=("#0A0618", 0.3), fade=seg(t, 0, 0.4))

def s4_02(t):
    """Black takes a breath. The ground begins to tremble. Pebbles lift."""
    breath = math.sin(math.pi*seg(t, 0.8, 3.0)); ov = arena(t, pillars=(260, 980)) + pillar_broken(520)
    for k in range(14):
        px = BX - 220 + k*32; lift = 30*breath*(1 + k % 3) + 3*math.sin(t*20 + k)
        ov += f'<rect x="{px}" y="{AY - 6 - lift:.1f}" width="8" height="7" fill="#8A7A6E"/>'
    P = list(POSES["arms_crossed"]); P[1] = (0, -230 - 8*breath); P[2] = (0, -206 - 6*breath); P[3] = (0, -186 - 6*breath)
    ov += fighter(tuple(P), BX, AY, "black", ground=AY)
    shake = 3*breath*math.sin(t*60)
    return compose("arena_sky", ov, zoom=1.8, cx=BX + shake, cy=AY - 110, tint=("#0A0618", 0.3))

def s4_02b(t):
    """Close on the fighters: Red's fist shakes. Blue tries a clone; it flickers out."""
    half = t < 3.0; ov = arena(t, pillars=(260, 980))
    if half:
        p = M.idle("stance", t, amount=0.5); hx, hy = hand(p, 600, AY)
        ov += fighter(p, 600 + 2*math.sin(t*40), AY, "red", ground=AY) + glow_circle(hx, hy, 8, CYAN, 0.6*abs(math.sin(t*9)), 3)
        return compose("arena_sky", ov, zoom=2.2, cx=620, cy=AY - 150, tint=("#0A0618", 0.35))
    fl = 0.5 + 0.5*math.sin(t*30)
    ov += fighter(M.idle("winded", t), 600, AY, "blue", ground=AY) + fighter("winded", 680, AY, "blue", alpha=0.6*fl*(1 - seg(t, 4.6, 5.0)))
    ov += puff(680, AY, t, 5.0)
    return compose("arena_sky", ov, zoom=2.0, cx=640, cy=AY - 130, tint=("#0A0618", 0.35))

def s4_03(t):
    """Black's body ignites in white light. Lines of energy crawl across the arena floor."""
    ign = ease(seg(t, 0.5, 2.0)); ov = arena(t, pillars=(260, 980)) + pillar_broken(520)
    for k in range(12):
        a = k*math.pi/6; L = 600*ease(seg(t, 1.0, 5.0))
        pts = [(BX + L*j/6*math.cos(a)*1.4 + 10*math.sin(j*3 + k), AY + 2 + L*j/6*math.sin(a)*0.08) for j in range(7)]
        ov += f'<polyline points="{" ".join(f"{a2:.1f},{b2:.1f}" for a2, b2 in pts)}" fill="none" stroke="#FFFFFF" stroke-width="3" opacity="{0.8*ign:.2f}"/>'
    ov += faced(t, recoil=0.4) + black(t, form=1, power=ign)
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.35))

def s4_04(t):
    """The outline turns gold. Spikes flare outward. A wind blows every fighter back."""
    gold = ease(seg(t, 0.5, 1.3)); push = 120*easeout(seg(t, 1.0, 2.5))
    ov = arena(t, pillars=(260, 980)) + pillar_broken(520) + faced(t, recoil=0.7*gold, push=push)
    ov += black(t, form=2 if gold > 0.5 else 1, power=0.8 + 0.5*gold)
    for k in range(8):
        y = AY - 40 - 50*k; x = BX - 200 - (t*700 + k*90) % 900
        ov += f'<line x1="{x:.0f}" y1="{y}" x2="{x - 160:.0f}" y2="{y}" stroke="#FFF1B0" stroke-width="4" opacity="{0.5*gold:.2f}"/>'
    if 0.9 < t < 1.6: ov += speed_radial(BX, AY - 110, t, n=40, col="#FFE27A", a=0.45)
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.35))

PULSE = 1.9; SPD = 360
def ring_r(t): return 60 + 900*(t - PULSE)
def pop_time(x0):
    """When this clone meets the shockwave (or touches the aura, whichever comes first)."""
    tt = PULSE
    while tt < 6:
        x = x0 + SPD*tt
        if BX - x <= max(110, ring_r(tt)): return tt
        tt += 1/60
    return 6
def s4_05(t):
    """Blue's whole clone army charges Black. One pulse of the aura erases each clone the instant it hits."""
    ov = arena(t, pillars=(260, 980)) + black(t, form=2, power=1.0 + 0.6*math.exp(-(t - PULSE)*4)*(t > PULSE))
    for k in range(40):
        x0 = 380 - (k % 10)*60 - (k // 10)*25; y = AY; tp = pop_time(x0)
        x = min(x0 + SPD*t, BX - 110)
        if t < tp: ov += fighter(M.run_at(x, SC*0.7), x, y, "blue", ground=AY, scale=SC*0.7)
        ov += puff(min(x0 + SPD*tp, BX - 110), y, t, tp)
    if t > PULSE:
        u = t - PULSE; ov += f'<circle cx="{BX}" cy="{AY - 110}" r="{ring_r(t):.1f}" fill="none" stroke="#FFE27A" stroke-width="{max(1, 30*(1 - u)):.1f}" opacity="{max(0, 1 - u):.2f}"/>'
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.35))

def s4_06(t):
    """Red fires a full-power beam. Black raises one finger and stops it dead."""
    ov = arena(t, pillars=(260, 980)) + black(t, pose="point" if t > 0.8 else "arms_crossed", form=2)
    rp = "fire_push" if t > 0.3 else "cup_side"; ov += fighter(rp, 300, AY, "red", ground=AY)
    hx, hy = hand(rp, 300, AY); tipx = BX - 60
    if 0.3 < t < 3.0:
        ov += beam(hx + 10, hy, lerp(hx, tipx, seg(t, 0.3, 0.8)), t, width=46*(1 - seg(t, 2.0, 3.0)))
        if t > 0.8: ov += sparks(tipx, hy, t, 0.8 + ((t*6) % 1)/6, 10, CYAN)
    if t > 3.0: ov += f'<circle cx="{tipx}" cy="{hy}" r="{6 + 30*seg(t, 3.0, 3.4):.1f}" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="{1 - seg(t, 3.0, 3.6):.2f}"/>'
    return compose("arena_sky", ov, zoom=1.25, cx=620, cy=AY - 140, tint=("#0A0618", 0.35))

def s4_07(t):
    """Yellow slashes. Black catches the blade between two fingers. A silent beat."""
    ov = arena(t, pillars=(260, 980)) + black(t, pose="punch" if t > 0.9 else "arms_crossed", form=2)
    if t < 0.9: yx, yp = lerp(500, BX - 150, ease(seg(t, 0.1, 0.9))), M.run_at(t*400, SC)
    else: yx, yp = BX - 150, "throw"
    ov += fighter(yp, yx, AY, "yellow", ground=AY) + sword(*hand(yp, yx, AY), 0 if t > 0.9 else -60, glow=0.8)
    return compose("arena_sky", ov, zoom=1.8, cx=BX - 80, cy=AY - 150, tint=("#0A0618", 0.35))

def s4_08(t):
    """Green stretches in from behind. Black doesn't turn. The arm is flicked away like a rubber band."""
    ov = arena(t, pillars=(260, 980)) + black(t, pose="arms_crossed", form=2)
    gx = 1220
    if t < 1.2:
        sx, sy = shoulder("throw", gx, AY, flip=True); reach = ease(seg(t, 0.2, 1.0))
        ov += stretch_arm(sx, sy, lerp(sx, BX + 20, reach), AY - 160, t) + fighter("throw", gx, AY, "green", ground=AY, flip=True)
    else:
        u = t - 1.2; x = gx + 300*u; y = AY - 300*u + 200*u*u
        ov += fighter("fall", x, y, "green", rot=600*u)
    ov += sparks(BX + 20, AY - 160, t, 1.2, 8, "#FFFFFF")
    return compose("arena_sky", ov, zoom=1.2, cx=980, cy=AY - 160, tint=("#0A0618", 0.35))

def s4_09(t):
    """Purple throws all four elements at once. They hit the aura and simply dissipate."""
    ov = arena(t, pillars=(260, 980)) + black(t, form=2, power=1.0 + 0.3*math.sin(t*8))
    ov += fighter("fire_push", 420, AY, "purple", ground=AY)
    hx, hy = hand("fire_push", 420, AY)
    for k, kind in enumerate(ELEM):
        prog = seg(t, 0.4 + k*0.15, 1.2 + k*0.15); fade = 1 - seg(t, 1.6, 2.4)
        y = hy - 40 + k*26
        if prog > 0: ov += f'<g opacity="{fade:.2f}">' + beam(hx + 10, y, lerp(hx, BX - 120, prog), t, width=16, cols=(ELEM[kind], "#FFFFFF"), tip=False) + '</g>'
    ov += sparks(BX - 120, AY - 150, t, 1.6, 20, "#FFE27A")
    return compose("arena_sky", ov, zoom=1.2, cx=680, cy=AY - 150, tint=("#0A0618", 0.35))

def s4_10(t):
    """The outline changes again: deep red. The floor cracks into a spider web."""
    red = ease(seg(t, 0.5, 1.5)); ov = arena(t, pillars=(260, 980), cracks=ease(seg(t, 1.5, 4.0)))
    ov += faced(t, recoil=0.6) + black(t, pose="fire_push" if t > 1.4 else "arms_crossed", form=3 if red > 0.5 else 2, power=1.0 + 0.3*red)
    return compose("arena_sky", ov, zoom=1.0, tint=("#2A0610", 0.35*red + 0.2), flash=0.35*math.exp(-(t - 1.5)*6)*(t > 1.5))

def s4_11(t):
    """Black slams the floor. The entire arena breaks apart into floating chunks."""
    slam = 0.9; br = easeout(seg(t, slam, slam + 2.5))
    ov = arena(t, broken=br, pillars=() if br > 0 else (260, 980))
    up = seg(t, 0.2, 0.8); P = lerp_pose("cheer", "duck", ease(seg(t, 0.7, slam)))
    ov += aura(BX, AY, 3, t, power=1.3) + fighter(P if t < 1.4 else lerp_pose("duck", "side", ease(seg(t, 1.4, 2.0))), BX, AY - 20*up*(t < slam), "black", ground=AY)
    for i, (who, x, rest) in enumerate(CAST):
        if t < slam: ov += fighter(lerp_pose(M.idle(rest, t, seed=i), "recoil", 0.6), x, AY, who, ground=AY); continue
        # slow-motion tumble: blasted back, then drifting and turning slowly down through the breaking arena
        t0 = slam + 0.05*i; u = clamp((t - t0)/6.0); sl = easeout(u)
        kx = x - (150 + 45*i)*sl; ky = AY - 170*math.sin(math.pi*min(1, u*1.6)*0.6) + 140*u*u + 40*br*(i % 2)
        kr = -(60 + 25*i)*u*6 + 8*math.sin(t*2 + i)
        flail = 0.5 + 0.5*math.sin(t*2.6 + i*1.3)                         # arms and legs flail, slowly
        ov += smear([(lerp_pose("fall", "leap", flail), kx + 14, ky + 4, kr + 6)], who) + fighter(lerp_pose("fall", "leap", flail), kx, ky, who, rot=kr)
    ov += explosion(BX, AY, t, slam, 1.4, ("#FFFFFF", "#FF5A5A", "#B3122E"))
    return compose("arena_sky", ov, zoom=1.0, tint=("#2A0610", 0.35))

def s4_12(t):
    """Everyone is down. Black stands on the last unbroken slab, looking down... then up at the sky."""
    ov = arena(t, broken=1.0, pillars=())
    for i, (who, x, _) in enumerate(CAST):
        ov += lying(x - 150 - 30*i, AY + 40*(i % 2), who, face_up=i % 2 == 0, tilt=2)
    look = ease(seg(t, 3.0, 4.5))
    P = list(POSES["side"]); P[1] = (6 + 6*look, -228 - 8*look)
    ov += aura(BX, AY, 3, t, power=0.7) + fighter(tuple(P), BX, AY, "black", ground=AY, flip=True)
    u = ease(seg(t, 0, 9))
    return compose("arena_sky", ov, zoom=lerp(1.0, 1.5, u), cx=lerp(640, BX, u), cy=lerp(400, AY - 200, u), tint=("#2A0610", 0.3), fade=1 - seg(t, 8.4, 9.0))

SHOTS = [
 ("card4", 5.0, twos(card4), [(0.2, "sfx/whoosh.wav", .3)]),
 ("s4_01", 7.0, twos(s4_01), [(0.0, "sfx/wind.wav", .3), (1.0, "sfx/breath.wav", .4)]),
 ("s4_02", 7.0, twos(s4_02), [(0.8, "sfx/breath.wav", .6), (1.0, "sfx/rumble_grind.wav", .4), (2.6, vo("s4", "s4_02"), 1.0)]),
 ("s4_02b", 6.0, twos(s4_02b), [(0.0, "sfx/heartbeat.wav", .5), (3.0, "sfx/shimmer.wav", .3), (5.0, "sfx/pop_lo.wav", .4)]),
 ("s4_03", 9.0, twos(s4_03), [(0.5, "sfx/crackle.wav", .6), (1.0, "sfx/charge_hum.wav", .45), (3.0, "sfx/crackle.wav", .5)]),
 ("s4_04", 8.0, twos(s4_04, impacts=[0.9], tilt=kick_tilt([0.9])), [(0.5, "sfx/crystal_sweep.wav", .5), (0.9, "sfx/wind.wav", .7), (0.9, "sfx/orch_hit.wav", .5), (4.3, vo("s4", "s4_04"), 1.0)]),
 ("s4_05", 7.0, twos(s4_05, impacts=[1.9]), [(0.0, "sfx/unison_steps.wav", .5), (1.9, "sfx/bass_hit.wav", .6)] + [(1.95 + k*0.06, "sfx/pop_in.wav", .2) for k in range(8)]),
 ("s4_06", 7.0, twos(s4_06), [(0.3, "sfx/charge_hum.wav", .5), (0.8, "sfx/crackle.wav", .5), (2.2, "sfx/fizzle.wav", .6)]),
 ("s4_07", 6.0, twos(s4_07, impacts=[0.9], hold=0.6), [(0.1, "sfx/footsteps.wav", .25), (0.8, "sfx/whoosh.wav", .4), (0.9, "sfx/clang.wav", .55)]),
 ("s4_08", 7.0, twos(s4_08), [(0.2, "sfx/boing.wav", .4), (1.2, "sfx/whip_crack.wav", .5), (1.25, "sfx/up_whistle.wav", .5), (3.4, vo("s4", "s4_08"), 1.0)]),
 ("s4_09", 6.0, twos(s4_09), [(0.4, "sfx/flame.wav", .4), (0.6, "sfx/surf.wav", .3), (0.8, "sfx/wind.wav", .3), (1.6, "sfx/fizzle.wav", .6)]),
 ("s4_10", 8.0, twos(s4_10, impacts=[1.5]), [(0.5, "sfx/charge_hum.wav", .4), (1.5, "sfx/bass_hit.wav", .8), (1.6, "sfx/crack_sharp.wav", .6), (2.6, "sfx/crack_sharp.wav", .4)]),
 ("s4_11", 8.0, twos(s4_11, impacts=[0.9], hold=0.25, tilt=kick_tilt([0.9], 7)), [(0.2, "sfx/whoosh.wav", .4), (0.9, "sfx/eruption.wav", .9), (0.9, "sfx/stone_slam.wav", .8), (1.6, "sfx/shatter.wav", .5)]),
 ("s4_12", 9.0, twos(s4_12), [(0.0, "sfx/wind.wav", .5), (3.0, "sfx/bell.wav", .55), (2.8, vo("s4", "s4_12"), 1.0)]),
]
