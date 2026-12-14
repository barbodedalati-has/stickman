"""STICK WARS - Finale: THE LAST STAND."""
from stickwars.common import *
VO = {
 "sf_01": "They can't beat Black alone. They never could.",
 "sf_03": "So they try something nobody in the tournament has tried. They combine.",
 "sf_05": "Form three. And it's already too late to stop what's coming.",
 "sf_10": "Nobody won. And for once, that was exactly right.",
}
card5 = sw_card("FINALE", "THE LAST STAND", "red")
BX = 960
TEAM = [("green", 140), ("blue", 240), ("red", 340), ("yellow", 440), ("purple", 540)]

def chunks_scene(t, broken=0.0):
    """The arena, re-formed (pillars gone) - only the opening shot shows the chunks drifting back together."""
    return arena(t, broken=broken, pillars=())

def team(t, poses=None, rise=1.0, glow=0.0):
    g = ""
    if glow: g += glow_circle(340, AY - 120, 260, "#FFFFFF", 0.25*glow, 4)
    for i, (who, x) in enumerate(TEAM):
        p = (poses or {}).get(who) or M.idle("winded" if rise < 1 else "stance", t, seed=i, amount=1.6)
        if rise < 1: p = lerp_pose("kneel", p, rise)
        g += fighter(p, x, AY, who, ground=AY)
    return g

def black(t, form=3, power=1.0, pose="arms_crossed"):
    return aura(BX, AY, form, t, power=power) + fighter(M.idle(pose, t, amount=0.4), BX, AY, "black", ground=AY, flip=True)

def sf_01(t):
    """They rise from the rubble, beaten and hurt, and stand together facing Black."""
    rise = ease(seg(t, 0.5, 3.0)); rebuild = 1 - ease(seg(t, 0.0, 2.2))   # chunks grind back into place as they rise
    ov = chunks_scene(t, broken=rebuild) + team(t, rise=rise) + black(t, form=3, power=0.6)
    if rebuild > 0.02: ov += dust(340, AY, t, 1.8, 2.0) + dust(900, AY, t, 2.0, 1.6)
    return compose("arena_sky", ov, zoom=1.05, cx=620, cy=400, tint=("#0A0618", 0.3), fade=seg(t, 0, 0.5))

TOUCH = [("red", 0.8), ("yellow", 1.6), ("purple", 2.6), ("blue", 3.4), ("green", 4.4)]
def sf_02(t):
    """Red looks at Yellow; Yellow nods. Purple points at Blue; Blue grins. Green's arm grabs every hand at once."""
    poses = {"red": lerp_pose("stance", "side", ease(seg(t, 0.5, 0.9))),
             "yellow": lerp_pose("stance", "peer", 0.5*math.sin(math.pi*seg(t, 1.4, 2.0))),
             "purple": lerp_pose("stance", "point", ease(seg(t, 2.3, 2.7))),
             "blue": lerp_pose("stance", "cheer", 0.4*ease(seg(t, 3.2, 3.6)))}
    ov = chunks_scene(t) + team(t, poses=poses, glow=0.5*seg(t, 4.4, 6.0))
    grab = ease(seg(t, 4.4, 5.4))
    if grab > 0:   # Green's arm loops through every hand
        pts = [shoulder("stance", 140, AY)] + [hand("stance", x, AY) for _, x in TEAM[1:]]
        n = 1 + int(grab*(len(pts) - 1))
        path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts[:n + 1])
        ov += f'<path d="{path}" fill="none" stroke="#2DB84C" stroke-width="{10*SC:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    for (who, tt), (_, x) in zip(TOUCH, [(w, dict(TEAM)[w]) for w, _ in TOUCH]): ov += chime_ring(x, AY - 160, t, tt)
    return compose("arena_sky", ov, zoom=1.6, cx=340, cy=AY - 120, tint=("#0A0618", 0.3))

def sf_03(t):
    """They brace together."""
    ov = chunks_scene(t) + team(t, glow=0.6) + black(t, form=3, power=0.7)
    return compose("arena_sky", ov, zoom=1.1 + 0.1*seg(t, 0, 7), cx=560, cy=400, tint=("#0A0618", 0.3))

def combo(t, stage):
    """The combined attack forming in front of the team: Red's orb + Purple's four colours + Yellow's blade + Blue's copies + Green's band."""
    ox, oy = 640, AY - 170; g = ""
    if stage >= 4:   # Blue's copies of the whole formation, fanned behind
        for k in range(1, 5):
            g += f'<g opacity="{0.18:.2f}" transform="translate({-30*k},{-40*k*((-1)**k)})">' + charge_orb(ox, oy, t, 1.0) + crescent(ox + 60, oy, 110, 0, col="#FFE76A") + '</g>'
    if stage >= 2:
        for k, (kind, col) in enumerate(ELEM.items()):
            a = t*4 + k*math.pi/2; g += f'<path d="M{540:.0f},{AY - 160} Q{ox - 60 + 50*math.cos(a):.1f},{oy + 60*math.sin(a):.1f} {ox:.1f},{oy:.1f}" fill="none" stroke="{col}" stroke-width="8" opacity="0.85"/>'
    g += charge_orb(ox, oy, t, 1.0 + 0.4*(stage >= 2))
    if stage >= 3: g += crescent(ox + 70, oy, 120, 0, col="#FFE76A")
    if stage >= 5: g += f'<ellipse cx="{ox - 160}" cy="{oy + 20}" rx="330" ry="140" fill="none" stroke="#2DB84C" stroke-width="10" opacity="0.9"/>'
    return g

def sf_04(t):
    """Each one adds their power to Red's cannon."""
    stage = 1 + int(seg(t, 0.8, 8.0)*4.99)
    poses = {"red": "cup_side", "purple": "fire_push" if stage >= 2 else "stance", "yellow": "throw" if stage >= 3 else "stance",
             "blue": "cheer" if stage >= 4 else "stance", "green": "pull" if stage >= 5 else "stance"}
    ov = chunks_scene(t) + team(t, poses=poses, glow=0.4 + 0.15*stage) + combo(t, stage)
    if stage >= 3: ov += sword(*hand("throw", 440, AY), -10, glow=1.0)
    ov += speed_radial(640, AY - 170, t, n=20 + 6*stage, a=0.12*stage)
    return compose("arena_sky", ov, zoom=1.2, cx=480, cy=AY - 150, tint=("#0A0618", 0.3))

def sf_05(t):
    """Black's third form ignites: blinding white, a halo of light stretching into the sky."""
    ign = ease(seg(t, 0.5, 2.5))
    ov = chunks_scene(t) + team(t, glow=0.6)
    ov += f'<rect x="{BX - 60*ign:.1f}" y="0" width="{120*ign:.1f}" height="{AY}" fill="#FFFFFF" opacity="{0.55*ign:.2f}"/>'
    ov += black(t, form=4 if ign > 0.5 else 3, power=0.8 + 0.8*ign, pose="cheer" if ign > 0.5 else "arms_crossed")
    return compose("arena_sky", ov, zoom=1.0, tint=("#0A0618", 0.3*(1 - ign)), flash=0.3*ign*(0.5 + 0.5*math.sin(t*12)))

def sf_06(t):
    """A held breath. Both sides wind up. The mix goes quiet."""
    side = int(t/1.5) % 2
    if side == 0:
        ov = chunks_scene(t) + team(t, poses={"red": "cup_side"}, glow=0.8) + combo(t, 5)
        return compose("arena_sky", ov, zoom=1.8, cx=420, cy=AY - 150, tint=("#000000", 0.35))
    ov = chunks_scene(t) + black(t, form=4, power=1.3, pose="cheer")
    return compose("arena_sky", ov, zoom=1.8, cx=BX, cy=AY - 160, tint=("#000000", 0.35))

def sf_07(t):
    """Both sides fire. A giant rainbow crescent meets a wall of white light."""
    hit = 0.8; ov = chunks_scene(t) + team(t, poses={"red": "fire_push", "purple": "fire_push", "yellow": "throw", "blue": "fire_push", "green": "pull"}) + black(t, form=4, power=1.3, pose="fire_push")
    meet = lerp(640, 760, 0.5 + 0.5*math.sin(t*3)) if t >= hit else None
    cx = lerp(640, 760, seg(t, 0.0, hit)) if t < hit else meet
    wx = lerp(BX - 80, 800, seg(t, 0.0, hit)) if t < hit else meet + 40
    for k, col in enumerate(("#FF5A1F", "#FFB43B", "#FFE76A", "#7BE07B", "#2FC3D6", "#A88BFF")):
        ov += crescent(cx - k*14, AY - 170, 150 - k*10, 0, col=col, alpha=0.8)
    ov += f'<rect x="{wx:.1f}" y="{AY - 420}" width="70" height="460" fill="#FFFFFF" opacity="0.95"/>' + glow_circle(wx + 35, AY - 190, 160, "#FFFFFF", 0.6)
    if t > hit: ov += speed_radial(cx + 40, AY - 180, t, n=70, a=0.6) + sparks(cx + 40, AY - 180, t, hit + ((t*7) % 1)/7, 20, "#FFFFFF")
    return compose("arena_sky", ov, zoom=1.0 + 0.1*seg(t, hit, 6), cx=700, cy=380, flash=ease(seg(t, 4.2, 5.5)))

def sf_07b(t):
    """The team strains to push the combined attack forward. Green's band stretches thin. Everyone yells."""
    ov = chunks_scene(t)
    poses = {"red": "fire_push", "purple": "fire_push", "yellow": "throw", "blue": "fire_push", "green": "pull"}
    strain = 6*math.sin(t*35)
    for i, (who, x) in enumerate(TEAM): ov += fighter(poses[who], x + strain*(i % 2), AY, who, ground=AY)
    ov += f'<ellipse cx="{340}" cy="{AY - 150}" rx="{300 + 30*math.sin(t*20)}" ry="{120 - 20*seg(t, 0, 6)}" fill="none" stroke="#2DB84C" stroke-width="{10 - 5*seg(t, 0, 6):.1f}"/>'
    for k, col in enumerate(("#FF5A1F", "#FFB43B", "#FFE76A", "#7BE07B", "#2FC3D6", "#A88BFF")):
        ov += beam(620, AY - 200 + k*12, 1280, t, width=12, cols=(col, "#FFFFFF"), tip=False)
    ov += speed_radial(900, AY - 170, t, n=50, a=0.4)
    return compose("arena_sky", ov, zoom=1.5, cx=440, cy=AY - 150, tint=("#000000", 0.15))

def sf_08(t):
    """Total white. Silence. Then a single clear bell."""
    ov = f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
    ov += f'<circle cx="640" cy="360" r="{6 + 4*math.sin(t*3)}" fill="#FFF6C8" opacity="{seg(t, 2.0, 2.4)*(1 - seg(t, 5.0, 6.0)):.2f}"/>'
    return compose(None, ov, black=True)

HEAP = [("red", 560, 0, True, 2), ("green", 640, 14, False, -4), ("blue", 600, 28, True, 5), ("yellow", 680, 40, False, -3), ("purple", 620, 52, True, 4), ("black", 670, 64, False, -2)]
def heap_laughing(t, scale=SC, drop_from=None):
    """The six in a heap. With drop_from, each one falls out of the sky and lands on the pile in turn."""
    g = ""
    for k, (who, x, h, up, tilt) in enumerate(HEAP):
        rest_y = AY + 40 - h; breathe = 1.2*math.sin(t*1.6 + k*0.9)          # slow, natural breathing
        pose = "fall" if who != "red" else "side"
        if drop_from is not None:
            tl = drop_from + k*0.45
            if t < tl - 0.9: continue
            if t < tl:   # falling, turning to lie flat
                u = clamp(1 - (tl - t)/0.9); y = lerp(-240, rest_y - 90*scale, u*u)
                g += actor("fall", x, y + 110*scale, who, scale=scale, rot=(-90 if up else 90)*u); continue
            bounce = 10*math.exp(-(t - tl)*9)*abs(math.sin((t - tl)*18))
            g += lying(x, rest_y - bounce, who, scale=scale, face_up=up, pose=pose, tilt=tilt); continue
        g += lying(x, rest_y + breathe*0.4, who, scale=scale, face_up=up, pose=pose, tilt=tilt + 0.6*breathe)
    return g

def sf_09(t):
    """The light fades. A grassy field under a clear sky. One by one they drop out of the sky onto a heap, laughing."""
    ov = heap_laughing(t, drop_from=1.6) if t < 5.0 else heap_laughing(t)
    return compose("field", ov, zoom=1.0 + 0.25*ease(seg(t, 0.5, 9.0)), cx=620, cy=460, flash=1 - ease(seg(t, 0, 2.5)))

def sf_10(t):
    ov = heap_laughing(t)
    return compose("field", ov, zoom=1.6, cx=620, cy=AY - 20)

def gate_field(x, base, open_u):
    gw = 200; doors = gw/2*(1 - open_u)
    g = f'<rect x="{x - gw/2 - 30}" y="{base - 240}" width="{gw + 60}" height="240" fill="#8A7E86"/>'
    g += f'<path d="M{x - gw/2},{base} V{base - 170} Q{x},{base - 250} {x + gw/2},{base - 170} V{base} Z" fill="#FFF6D8"/>'
    g += f'<rect x="{x - gw/2}" y="{base - 180}" width="{doors:.1f}" height="180" fill="#7A6A72" stroke="#3A3036" stroke-width="3"/>'
    g += f'<rect x="{x + gw/2 - doors:.1f}" y="{base - 180}" width="{doors:.1f}" height="180" fill="#7A6A72" stroke="#3A3036" stroke-width="3"/>'
    return g

def sf_11(t):
    """The gate appears at the edge of the field and swings open on its own. Red, still on the ground, gives a thumbs-up."""
    appear = ease(seg(t, 0.3, 1.5))
    ov = f'<g opacity="{appear:.2f}">' + gate_field(1100, AY + 20, ease(seg(t, 1.5, 3.5))) + '</g>' + heap_laughing(t*0.4)
    ov += thumbs_up(520, AY + 40, SC*1.2, "#E0262B", ease(seg(t, 3.8, 4.3)))
    return compose("field", ov, zoom=1.0, fade=1 - seg(t, 6.4, 7.0))

end_card = sw_card("", "STICK WARS: THE POWER CLASH", "red")

def subscribe(t):
    """Pls subscribe: the fighters run in, Red smacks the button with a mini Spirit Cannon, the bell rings."""
    ov = f'<rect width="{W}" height="{H}" fill="#3A3444"/>' + speed_radial(640, 230, t, n=30, a=0.15)
    press = math.sin(math.pi*seg(t, 2.0, 2.3)); done = t > 2.15
    bw, bh = 380*(1 - 0.06*press), 96*(1 - 0.1*press)
    ov += f'<rect x="{640 - bw/2:.1f}" y="{230 - bh/2:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="48" fill="{"#5A6070" if done else "#CC1F1F"}"/>'
    ov += svg_text(640, 246, "SUBSCRIBED" if done else "SUBSCRIBE", 40, "#FFFFFF")
    ov += svg_text(640, 120, "pls subscribe!", 46, "#FFD65A", opacity=ease(seg(t, 3.2, 3.6)))
    for i, who in enumerate(["green", "blue", "yellow", "purple", "black"]):
        target = [300, 400, 860, 960, 1060][i]; pose, x = walker(t, 0.1 + i*0.12, -80 - i*70 if target < 640 else 1360 + i*60, target, 260, seed=i)
        if t > 3.2: pose = M.idle(lerp_pose("front", "wave", 0.5 + 0.5*math.sin(t*5 + i)), t, seed=i)
        ov += fighter(pose, x, 600, who, ground=600, flip=x > 640 and t < 3.2)
    rp = "cup_side" if t < 1.8 else ("fire_push" if t < 2.5 else M.idle(lerp_pose("front", "cheer", 0.7), t))
    ov += fighter(rp, 560, 600, "red", ground=600)
    if 1.9 < t < 2.2: ov += beam(620, 450, 640, t, width=20) + charge_orb(630, 300, t, 0.4)
    if t < 1.9: ov += charge_orb(*hand("cup_side", 560, 600), t, seg(t, 0.6, 1.9))
    return compose(None, ov, black=True, fade=seg(t, 0, 0.4)*(1 - seg(t, 6.4, 7.0)))

def credits(t):
    names = [("red", "Red - Spirit Cannon"), ("blue", "Blue - Mirror Clones"), ("green", "Green - Elastic Limbs"),
             ("yellow", "Yellow - Crescent Blade"), ("purple", "Purple - Elemental Dance"), ("black", "Black - Final Form")]
    ov = f'<rect width="{W}" height="{H}" fill="#3A3444"/>' + svg_text(640, 90, "THE FIGHTERS", 40, "#FFD65A")
    for k, (who, label) in enumerate(names):
        a = ease(seg(t, 0.5 + k*0.6, 0.9 + k*0.6)); y = 170 + k*72
        ov += fighter(lerp_pose("stance", "wave", 0.5 + 0.5*math.sin(t*4 + k)), 440, y + 34, who, scale=0.24, alpha=a) if a > 0 else ""
        ov += svg_text(490, y + 14, label, 30, "#FFFFFF", anchor="start", opacity=a)
    e = ease(seg(t, 7.5, 8.2))
    if e > 0:
        ov += f'<rect width="{W}" height="{H}" fill="#0C0A10" opacity="{0.9*e:.2f}"/>'
        ov += svg_text(640, 330, "No stick figures were harmed.", 34, "#BFBFBF", opacity=e, weight="normal")
        ov += svg_text(640, 450, "THE END", 60, "#FFFFFF", opacity=ease(seg(t, 9.0, 9.6)))
    return compose(None, ov, black=True, fade=1 - seg(t, 14.0, 15.0))

SHOTS = [
 ("card5", 5.0, twos(card5), [(0.2, "sfx/whoosh.wav", .3)]),
 ("sf_01", 8.0, twos(sf_01), [(0.0, "sfx/string_hold.wav", .5), (4.0, "sfx/string_hold.wav", .45), (0.0, "sfx/rumble_grind.wav", .35), (2.0, "sfx/stone_slam.wav", .35), (2.6, vo("sf", "sf_01"), 1.0)]),
 ("sf_02", 7.0, twos(sf_02), [(tt, f"sfx/{n}.wav", .5) for (w, tt), n in zip(TOUCH, ["note_c4", "note_g4", "note_c5", "note_e5", "note_g5"])] + [(5.4, "sfx/tiny_note.wav", .6), (4.4, "sfx/boing.wav", .25)]),
 ("sf_03", 7.0, twos(sf_03), [(0.6, vo("sf", "sf_03"), 1.0), (0.0, "sfx/wind.wav", .25)]),
 ("sf_04", 10.0, twos(sf_04, tilt=lambda t: 0.6*math.sin(t*30)*seg(t, 6, 10)), [(0.5, "sfx/charge_hum.wav", .5), (2.4, "sfx/flame.wav", .35), (2.5, "sfx/surf.wav", .25), (2.6, "sfx/wind.wav", .3),
                                                                                   (4.2, "sfx/slice_sing.wav", .4), (5.8, "sfx/shimmer.wav", .45), (7.4, "sfx/boing.wav", .35), (6.0, "sfx/charge_hum.wav", .5)]),
 ("sf_05", 8.0, twos(sf_05), [(0.5, "sfx/crystal_sweep.wav", .6), (0.6, "sfx/whoosh.wav", .6), (1.4, "sfx/orch_hit.wav", .5), (3.0, vo("sf", "sf_05"), 1.0)]),
 ("sf_06", 6.0, twos(sf_06), [(0.0, "sfx/breath.wav", .4), (3.0, "sfx/heartbeat.wav", .5)]),
 ("sf_07", 6.0, twos(sf_07, impacts=[0.8], hold=0.3, tilt=kick_tilt([0.8], 8)), [(0.0, "sfx/whoosh.wav", .8), (0.8, "sfx/orch_hit.wav", 1.0), (0.8, "sfx/eruption.wav", .9), (0.8, "sfx/thunder.wav", .6), (2.5, "sfx/crackle.wav", .5)]),
 ("sf_07b", 7.0, twos(sf_07b, tilt=lambda t: 1.2*math.sin(t*40)), [(0.0, "sfx/crackle.wav", .6), (0.0, "sfx/charge_hum.wav", .5), (2.0, "sfx/laugh.wav", 0.0), (3.0, "sfx/charge_hum.wav", .5), (0.5, "sfx/whip_crack.wav", .3)]),
 ("sf_08", 6.0, twos(sf_08), [(2.0, "sfx/bell.wav", .8)]),
 ("sf_09", 10.0, twos(sf_09), [(0.8, "sfx/wind.wav", .4), (1.0, "sfx/birds.wav", .6)] + [(1.6 + k*0.45, "sfx/snow_thud.wav", .4) for k in range(6)] + [(4.6, "sfx/laugh.wav", .6), (7.0, "sfx/laugh.wav", .45)]),
 ("sf_10", 8.0, twos(sf_10), [(0.0, "sfx/birds.wav", .4), (0.3, "sfx/laugh.wav", .45), (1.6, vo("sf", "sf_10"), 1.0)]),
 ("sf_11", 7.0, twos(sf_11), [(0.0, "sfx/birds.wav", .3), (1.5, "sfx/creak.wav", .6), (4.0, "sfx/clap.wav", .2), (4.5, "sfx/bell_lo.wav", .6)]),
 ("sf_end", 5.0, twos(end_card), [(0.2, "sfx/orch_hit.wav", .4)]),
 ("subscribe", 7.0, twos(subscribe, impacts=[2.0]), [(0.1, "sfx/footsteps.wav", .3), (0.6, "sfx/charge_hum.wav", .3), (2.0, "sfx/click_place.wav", .8), (2.05, "sfx/saved.wav", .55),
                                                     (2.6, "sfx/tiny_note.wav", .6), (2.8, "sfx/tiny_note.wav", .5), (3.3, "sfx/laugh.wav", .3)]),
 ("credits", 15.0, twos(credits), [(0.5 + k*0.6, "sfx/pop_hi.wav", .25) for k in range(6)] + [(9.0, "sfx/bell.wav", .4)]),
]
