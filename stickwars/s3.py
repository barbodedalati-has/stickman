"""STICK WARS - Chapter 3: THE ELEMENTS."""
from stickwars.common import *
VO = {
 "s3_01": "Fire. Water. Earth. Air. Purple never picks one. Purple uses all four.",
 "s3_06": "This isn't a fight anymore. It's a weather event.",
 "s3_09": "One thing is clear. The six fighters have used everything they have.",
 "s3_11": "Black hasn't thrown a punch yet. Black has been saving it.",
}
card3 = sw_card("CHAPTER 3", "THE ELEMENTS", "purple")
STORM = ("#0A0618", 0.45)
PX, PY = 640, AY - 160      # Purple floating in the middle

def float_purple(t, lift=1.0, pose="float_palms", kinds=("fire", "water"), power=1.0):
    y = AY - 160*lift + 8*math.sin(t*2.2)
    g = fighter(M.idle(pose, t, seed=5, amount=0.6), PX, y, "purple")
    for side, kind in zip(("L", "R"), kinds): g += hand_glow(*hand(pose, PX, y, side=side), kind, power)
    return g, y

def s3_01(t):
    """Purple floats upward, hands glowing in four colours."""
    lift = ease(seg(t, 0.3, 2.5)); cyc = int(t*1.5) % 2
    kinds = (("fire", "water"), ("earth", "air"))[cyc]
    g, y = float_purple(t, lift, kinds=kinds, power=0.6 + 0.4*lift)
    ov = arena(t) + lying(380, AY, "green") + lying(520, AY, "blue", face_up=False)
    ov += fighter(M.idle("stance", t), 260, AY, "red", ground=AY) + fighter(M.idle("stance", t, seed=2), 1010, AY, "yellow", ground=AY, flip=True)
    for k in range(4):   # orbiting element motes
        a = t*2 + k*math.pi/2; ov += glow_circle(PX + 90*math.cos(a), y - 120 + 30*math.sin(a), 8, list(ELEM.values())[k], 0.9, 3)
    return compose("arena_sky", ov + g, zoom=1.15 + 0.15*lift, cx=PX, cy=lerp(420, 330, lift), tint=STORM, fade=seg(t, 0, 0.4))

def s3_02(t):
    """Purple flings a ribbon of fire at Yellow. Yellow's blade cuts it in half."""
    g, y = float_purple(t, kinds=("fire", "fire"))
    ov = arena(t) + g
    hx, hy = hand("float_palms", PX, y, side="R")
    prog = ease(seg(t, 0.5, 1.3)); cut = 1.35
    yx = 1010; yp = lerp_pose(M.idle("stance", t, seed=2), "throw", math.sin(math.pi*seg(t, 1.2, 1.5)))
    if t < cut: ov += fire_ribbon(hx, hy, lerp(hx, yx - 40, prog), AY - 150, t, 1.0)
    else:   # split in two, flaring past on either side
        u = seg(t, cut, cut + 0.8)
        ov += f'<g opacity="{1 - u:.2f}">' + fire_ribbon(hx, hy, yx - 60, AY - 230 - 80*u, t) + fire_ribbon(hx, hy, yx - 60, AY - 60 + 60*u, t) + '</g>'
    ov += fighter(yp, yx, AY, "yellow", ground=AY, flip=True) + sword(*hand(yp, yx, AY, flip=True), lerp(250, 120, math.sin(math.pi*seg(t, 1.2, 1.5))), glow=0.8)
    ov += sparks(yx - 60, AY - 150, t, cut, 16, "#FFB43B")
    return compose("arena_sky", ov, zoom=1.2, cx=820, cy=380, tint=STORM)

def s3_03(t):
    """A wave of water rises behind Purple and crashes forward."""
    g, y = float_purple(t, kinds=("water", "water"))
    rise = ease(seg(t, 0.3, 2.0)); crash = easein(seg(t, 2.6, 3.6)); hit = 3.3
    ov = arena(t) + g
    if t < hit + 0.8: ov += f'<g opacity="{1 - seg(t, hit + 0.3, hit + 0.8):.2f}">' + water_wave(PX - 260 - 340*crash, AY, 260*rise*(1 - 0.4*crash), t, 520) + '</g>'
    if t < hit: ov += fighter(lerp_pose(M.idle("stance", t), "recoil", 0.6*rise), 200, AY, "red", ground=AY)
    elif t < hit + 0.7:   # swept off their feet and tumbling back
        kx, ky, kr = knock(t, hit, 200, -130, AY, 80, 0.7); ov += fighter("fall", kx, ky, "red", rot=kr*0.6)
    else: ov += fighter(lerp_pose("kneel", M.idle("stance", t), ease(seg(t, hit + 1.4, hit + 2.2))), 70, AY, "red", ground=AY)
    if t > hit:   # spray + puddle
        u = t - hit
        for k in range(14):
            a = -math.pi*(0.15 + 0.7*k/13); sp = 160 + 40*(k % 3)
            ov += f'<circle cx="{150 + sp*u*math.cos(a):.1f}" cy="{AY - 60 + sp*u*math.sin(a) + 300*u*u:.1f}" r="{6 - 3*min(1, u):.1f}" fill="#8FE8F5" opacity="{max(0, 1 - u):.2f}"/>'
        ov += f'<ellipse cx="140" cy="{AY + 2}" rx="{120*min(1, u*2):.1f}" ry="8" fill="#2FC3D6" opacity="{0.6*(1 - seg(t, hit + 1.0, hit + 2.5)):.2f}"/>'
    return compose("arena_sky", ov, zoom=1.0, tint=STORM)

def s3_04(t):
    """Red fires straight through the wave. Steam explodes everywhere."""
    hit = 1.0; ov = arena(t)
    if t < hit + 0.2: ov += water_wave(320 - 140*seg(t, 0, hit), AY, 240, t, 520)
    ov += fighter("fire_push" if t > 0.3 else "cup_side", 160, AY, "red", ground=AY)
    hx, hy = hand("fire_push", 160, AY)
    if 0.3 < t < hit + 0.6: ov += beam(hx + 10, hy, lerp(hx, 900, seg(t, 0.3, hit)), t, width=40)
    steam = ease(seg(t, hit, hit + 0.8)); clear = ease(seg(t, hit + 1.8, hit + 4.6))
    for k in range(18):
        a = k*0.35; r = 80 + 520*steam + 200*clear
        ov += f'<circle cx="{560 + r*math.cos(a)*0.9:.1f}" cy="{AY - 150 + r*math.sin(a)*0.5 - 80*clear:.1f}" r="{90 + 60*steam:.1f}" fill="#F2F4F8" opacity="{0.55*steam*(1 - clear) + 0.12*steam:.2f}"/>'
    return compose("arena_sky", ov, zoom=1.0, tint=STORM, flash=0.6*math.exp(-(t - hit)*5)*(t > hit))

def fog(t, amt=1.0):
    return "".join(f'<ellipse cx="{(k*170 + 40*t) % 1500 - 100:.0f}" cy="{AY - 100 - 60*(k % 3):.0f}" rx="260" ry="90" fill="#E8EAF0" opacity="{0.5*amt:.2f}"/>' for k in range(9))

def s3_05(t):
    """In the fog: silhouettes moving, a glint of a blade."""
    ov = arena(t)
    for who, x0, v in (("yellow", 200, 120), ("red", 1100, -90), ("purple", 620, 30)):
        x = x0 + v*t; ov += fighter(M.run_at(abs(v)*t, SC) if who != "purple" else M.idle("float_palms", t), x, AY if who != "purple" else AY - 140, who, flip=v < 0, alpha=0.35)
    ov += fog(t, 0.55 - 0.25*seg(t, 0, 6)) + (sparks(200 + 120*3.0, AY - 160, t, 3.0, 6, "#FFFFFF"))
    return compose("arena_sky", ov, zoom=1.1, tint=STORM)

def s3_06(t):
    """Yellow charges. Purple lifts a column of earth underneath. Yellow leaps off it and slashes down."""
    ov = arena(t) + fog(t, 0.3*(1 - seg(t, 0, 4)))
    col = ease(seg(t, 0.7, 1.1)); ov += earth_column(560, AY, 200*col)
    if t < 0.9: yx, yy, yp = lerp(200, 540, seg(t, 0, 0.9)), AY, M.run_at(t*400, SC)
    elif t < 1.1: yx, yy, yp = 560, AY - 200*col, "land"
    elif t < 2.0:
        a = arc(t, 1.1, 2.0, (560, AY - 200), (780, AY - 160), 90); yx, yy, yp = a[0], a[1], lerp_pose("launch", "throw", a[2])
    else: yx, yy, yp = 780, AY - 160, "throw"
    ov += earth_column(820, AY, 160*ease(seg(t, 1.4, 1.8)), 120)   # Purple's shield
    ov += fighter(M.idle("float_palms", t, seed=5), 900, AY - 120, "purple") + hand_glow(*hand("float_palms", 900, AY - 120), "earth")
    ov += fighter(yp, yx, yy, "yellow", ground=AY if yy >= AY - 2 else None) + sword(*hand(yp, yx, yy), lerp(-80, 60, seg(t, 1.6, 2.0)), glow=1.0)
    ov += sparks(820, AY - 170, t, 2.0, 18, "#FFFFFF") + dust(560, AY, t, 0.7, 1.4)
    return compose("arena_sky", ov, zoom=1.1, cx=640, cy=400, tint=STORM)

def s3_07(t):
    """Blade against stone: Yellow and Purple trade blows, sparks flying."""
    ov = arena(t)
    hits = [0.6, 1.3, 2.0, 2.6]; yp = M.idle("stance", t, seed=2); sw = 220
    for h in hits:
        u = seg(t, h - 0.15, h + 0.15)
        if 0 < u < 1: yp = lerp_pose(yp, "throw", math.sin(math.pi*u)); sw = 220 - 110*math.sin(math.pi*u)
    ov += fighter(yp, 700, AY, "yellow", ground=AY, flip=True) + sword(*hand(yp, 700, AY, flip=True), sw, glow=0.8)
    for k, h in enumerate(hits):
        rise = ease(seg(t, h - 0.3, h - 0.1)); ov += earth_column(600, AY, 150*rise*(1 - seg(t, h + 0.3, h + 0.5)), 60) if abs(t - h) < 0.5 else ""
        ov += sparks(610, AY - 140, t, h, 14, "#FFFFFF")
    ov += fighter(M.idle("float_palms", t, seed=5), 480, AY - 90, "purple") + hand_glow(*hand("float_palms", 480, AY - 90, side="R"), "earth")
    return compose("arena_sky", ov, zoom=1.6, cx=600, cy=420, tint=STORM)

def s3_08(t):
    """A tornado forms in the centre, pulling everyone in. Blue's clones spin out and vanish."""
    form = ease(seg(t, 0.2, 1.8)); ov = arena(t) + tornado(640, AY, t, 520*form, 240*form, 0.9)
    for k in range(10):
        a = t*3 + k*0.63; r = 260 - 40*t*form
        x = 640 + r*math.cos(a); y = AY - 60 - 50*k % 300
        tp = 1.5 + k*0.35
        if t < tp: ov += fighter("fall", x, y, "blue", scale=SC*0.6, rot=a*80)
        ov += puff(x, y + 110, t, tp)
    for who, x0 in (("red", 200), ("yellow", 1080)):
        pull = 40*math.sin(t*3); ov += fighter(lerp_pose("stance", "recoil", 0.6), x0 + (pull if x0 < 640 else -pull), AY, who, ground=AY, flip=x0 > 640)
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.55))

def s3_08b(t):
    """In the eye of the storm, Purple spins with arms wide. Lightning strikes the arena."""
    ov = arena(t) + tornado(640, AY, t, 520, 240, 0.6)
    strikes = [0.8, 2.1, 3.4]
    for k, ts in enumerate(strikes):
        if ts <= t < ts + 0.25:
            x = [380, 900, 560][k]; pts = [(x + 30*math.sin(j*2.3 + k), j*AY/8) for j in range(9)]
            ov += f'<polyline points="{" ".join(f"{a2:.0f},{b2:.0f}" for a2, b2 in pts)}" fill="none" stroke="#FFFFFF" stroke-width="8"/>'
            ov += f'<polyline points="{" ".join(f"{a2:.0f},{b2:.0f}" for a2, b2 in pts)}" fill="none" stroke="#B8C8FF" stroke-width="18" opacity="0.4"/>'
        ov += dust([380, 900, 560][k], AY, t, ts, 1.4)
    ov += fighter("float_palms", 640, AY - 200 + 10*math.sin(t*3), "purple", rot=20*math.sin(t*6))
    flash = max([0.5*math.exp(-(t - ts)*10) for ts in strikes if t >= ts] + [0])
    return compose("arena_sky", ov, zoom=1.15, cx=640, cy=360, tint=("#0A0618", 0.6), flash=flash)

def s3_09(t):
    """Green and Blue wake up... and get spun up into the storm."""
    ov = arena(t) + tornado(640, AY, t, 520, 240, 0.9)
    for who, x0, t0 in (("green", 420, 1.0), ("blue", 860, 1.6)):
        if t < t0: ov += fighter(lerp_pose("fall", "kneel", ease(seg(t, 0.2, 0.8))), x0, AY, who, ground=AY)
        else:
            u = t - t0; a = u*6; r = 200*max(0.2, 1 - u*0.3)
            ov += fighter("fall", 640 + r*math.cos(a), AY - 60 - 120*u, who, rot=a*60)
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.55))

def s3_10(t):
    """Red and Yellow, back to back in the storm. Both exhausted. Both hurt."""
    ov = arena(t) + tornado(640, AY, t, 520, 240, 0.35)
    ov += fighter(M.idle("winded", t, seed=1, amount=2.4), 600, AY, "red", ground=AY, flip=True)
    ov += fighter(M.idle("winded", t, seed=2, amount=2.4), 680, AY, "yellow", ground=AY) + sword(*hand("winded", 680, AY), 90, glow=0.2)
    return compose("arena_sky", ov, zoom=1.9, cx=640, cy=AY - 110, tint=("#0A0618", 0.5))

def s3_11(t):
    """The tornado calms. Silence. Purple lies on the ground, powers spent."""
    calm = ease(seg(t, 1.2, 3.4)); ov = arena(t) + tornado(640, AY, t*(1 - calm*0.8), 520*(1 - calm), 240*(1 - calm), 0.9*(1 - calm))
    drop, land = 2.4, 3.0
    if t < drop:   # straining in the eye of the storm; the glows sputter and die
        y = AY - 230 + 6*math.sin(t*25)*seg(t, 0.8, 2.4)
        pp = lerp_pose(M.idle("float_palms", t, seed=5), "winded", ease(seg(t, 1.6, 2.4)))
        ov += fighter(pp, 640, y, "purple")
        power = (1 - seg(t, 0.6, 2.2))*(0.5 + 0.5*(int(t*12) % 2))
        for side, kind in (("L", "fire"), ("R", "air")):
            if power > 0.05: ov += hand_glow(*hand(pp, 640, y, side=side), kind, power)
    elif t < land: u = easein(seg(t, drop, land)); ov += fighter("fall", 640, lerp(AY - 230, AY, u) + 110*SC*seg(t, land - 0.15, land), "purple", rot=-90*u)
    else:
        ov += lying(640, AY, "purple", tilt=1)
        for j in range(3):
            a = t*5 + j*2.09; ov += f'<circle cx="{600 + 30*math.cos(a):.1f}" cy="{AY - 50 + 8*math.sin(a):.1f}" r="5" fill="#FFD65A"/>'
    ov += dust(640, AY, t, land, 1.6)
    for who, x in (("red", 420), ("yellow", 860), ("green", 260), ("blue", 1020)):
        ov += fighter(M.idle("winded", t, seed=x/100, amount=2.0), x, AY, who, ground=AY, flip=x > 640)
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.5*(1 - calm) + 0.2))

def s3_12(t):
    """From behind the broken pillar, Black finally steps forward. Arms still crossed."""
    ov = arena(t, pillars=(260, 980)) + pillar_broken(520) + lying(760, AY, "purple")
    bx = lerp(520, 640, ease(seg(t, 1.2, 4.5)))
    steps = abs(math.sin(math.pi*t*0.8))
    ov += fighter(lerp_pose("arms_crossed", "walk", 0.25*steps*(t < 4.5)), bx, AY, "black", ground=AY)
    for who, x in (("red", 300), ("yellow", 920), ("green", 180), ("blue", 1060)):
        ov += fighter(lerp_pose(M.idle("winded", t, seed=x/100), "recoil", 0.5*ease(seg(t, 2.0, 2.6))), x, AY, who, ground=AY, flip=x > 640)
    return compose("arena_sky", ov, zoom=lerp(1.0, 1.6, ease(seg(t, 0, 7))), cx=lerp(640, bx, ease(seg(t, 0, 7))), cy=lerp(380, AY - 120, ease(seg(t, 0, 7))),
                   tint=("#0A0618", 0.25), fade=1 - seg(t, 8.4, 9.0))

SHOTS = [
 ("card3", 5.0, twos(card3), [(0.2, "sfx/whoosh.wav", .3)]),
 ("s3_01", 10.0, twos(s3_01), [(0.3, "sfx/crystal_sweep.wav", .4), (0.0, "sfx/wind.wav", .3), (2.0, vo("s3", "s3_01"), 1.0)]),
 ("s3_02", 6.0, twos(s3_02, impacts=[1.35]), [(0.5, "sfx/flame.wav", .7), (1.25, "sfx/whoosh.wav", .4), (1.35, "sfx/sizzle.wav", .6), (1.35, "sfx/clang.wav", .35)]),
 ("s3_03", 6.0, twos(s3_03, impacts=[3.3], tilt=kick_tilt([3.3])), [(0.3, "sfx/surf.wav", .7), (2.6, "sfx/surf.wav", .8), (3.3, "sfx/lava_splash.wav", .7), (3.3, "sfx/snow_thud.wav", .5), (4.0, "sfx/snow_thud.wav", .35)]),
 ("s3_04", 6.0, twos(s3_04, impacts=[1.0], tilt=kick_tilt([1.0])), [(0.3, "sfx/charge_hum.wav", .3), (1.0, "sfx/sizzle.wav", .8), (1.0, "sfx/bass_hit.wav", .6)]),
 ("s3_05", 6.0, twos(s3_05), [(0.0, "sfx/wind.wav", .4), (3.0, "sfx/clang.wav", .3), (1.0, "sfx/footsteps.wav", .15)]),
 ("s3_06", 7.0, twos(s3_06, impacts=[2.0], tilt=kick_tilt([2.0])), [(0.0, "sfx/footsteps.wav", .3), (0.7, "sfx/eruption.wav", .45), (1.1, "sfx/whoosh.wav", .4), (2.0, "sfx/clang.wav", .9), (4.0, vo("s3", "s3_06"), 1.0)]),
 ("s3_07", 6.0, twos(s3_07, impacts=[0.6, 2.0]), [(h, "sfx/clang.wav", .5) for h in (0.6, 1.3, 2.0, 2.6)] + [(h - 0.25, "sfx/stone_scrape.wav", .25) for h in (0.6, 1.3, 2.0, 2.6)]),
 ("s3_08", 8.0, twos(s3_08), [(0.2, "sfx/wind.wav", .6), (2.0, "sfx/wind.wav", .5)] + [(1.5 + k*0.35, "sfx/pop_hi.wav", .3) for k in range(10)]),
 ("s3_08b", 6.0, twos(s3_08b, impacts=[0.8, 3.4]), [(0.0, "sfx/wind.wav", .5)] + [(ts, "sfx/thunder.wav", .55) for ts in (0.8, 2.1, 3.4)] + [(ts, "sfx/crack_sharp.wav", .4) for ts in (0.8, 2.1, 3.4)]),
 ("s3_09", 6.0, twos(s3_09), [(0.0, "sfx/wind.wav", .5), (1.0, "sfx/up_whistle.wav", .35), (1.6, "sfx/up_whistle.wav", .3)]),
 ("s3_10", 7.0, twos(s3_10), [(0.0, "sfx/wind.wav", .3), (0.5, "sfx/breath.wav", .5), (1.0, vo("s3", "s3_09"), 1.0)]),
 ("s3_11", 7.0, twos(s3_11, impacts=[3.0]), [(0.0, "sfx/wind.wav", .3), (0.6, "sfx/fizzle.wav", .5), (1.6, "sfx/fizzle.wav", .35), (2.4, "sfx/fall_whistle.wav", .3), (3.0, "sfx/snow_thud.wav", .7), (3.2, "sfx/dizzy.wav", .35), (4.6, "sfx/tiny_note.wav", .5)]),
 ("s3_12", 9.0, twos(s3_12), [(1.2 + k*1.1, "sfx/distant_thud.wav", .55) for k in range(3)] + [(2.0, "sfx/bell.wav", .6), (4.4, vo("s3", "s3_11"), 1.0)]),
]
