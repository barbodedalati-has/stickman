"""Chapter 5: THE ICE SLIDE."""
import math
from engine import *
from stickman import POSES
import motion as M

VO = {
 "c5_01": "Nobody gets left behind. Not today.",
 "c5_04": "Ice. Which is lava's quieter, more embarrassing cousin.",
 "c5_06": "They have thirty seconds.",
}
LAVA = 605; SHORE = 700; CAP = 16
def shore(): return platform(SHORE, 1344, kind="stone", under="dark")

def horiz(x_hip, y_hip, who, pose="reach", scale=SC):
    """Character stretched horizontally, head pointing left, hip at (x_hip, y_hip)."""
    return actor(pose, x_hip, y_hip + 110*scale, who, scale=scale, rot=-90, flip=True)

# --- shot 1: Yellow dives back; the chain forms -----------------------------------------------
PIG_X = 455
def c5_01(t):
    sy = GROUND + min(CAP, 3*t)
    ov = block(PIG_X - 48, sy, "slab", w=96, h=56) + pig(PIG_X, sy, t, 0.8, flip=False)
    ov += lava_sea(t, LAVA) + shore()
    # Yellow
    yh = (565, GROUND - 40)
    if t < 0.6:
        yp = actor(lerp_pose(M.idle("side", t), "land", ease(seg(t, 0.3, 0.6))), 730, GROUND, "yellow", ground=GROUND, flip=True)
    elif t < 1.1:
        u = ease(seg(t, 0.6, 1.1)); x = lerp(730, yh[0], u); y = lerp(GROUND, yh[1] + 110*SC, u) - 50*math.sin(math.pi*u)
        yp = actor(lerp_pose("launch", "reach", u), x, y, "yellow", rot=-90*u, flip=True)
    else:
        dip = 6*math.sin((t-1.1)*3)*math.exp(-(t-1.1)*0.7)
        yp = horiz(yh[0], yh[1] + dip, "yellow")
    # Orange flops down and grabs Yellow's ankle; Green grabs Orange
    if t < 0.85: op = actor(M.idle("side", t, seed=1), 820, GROUND, "orange", ground=GROUND, flip=True)
    else:
        u = ease(seg(t, 0.85, 1.25)); op = actor(lerp_pose("side", "reach", u), lerp(820, 760, u), GROUND - 4*u + 110*SC*u*0 , "orange", rot=-90*u, flip=True) if u < 1 else horiz(760, GROUND - 12, "orange")
    if t < 1.2: gp = actor(M.idle("side", t, seed=2), 960, GROUND, "green", ground=GROUND, flip=True)
    else:
        u = ease(seg(t, 1.2, 1.6)); gp = actor(lerp_pose("side", "reach", u), lerp(960, 900, u), GROUND, "green", rot=-90*u, flip=True) if u < 1 else horiz(900, GROUND - 12, "green")
    others = ""
    for i, (who, x) in enumerate([("red", 1060), ("purple", 1140), ("blue", 1215)]):
        others += actor(lerp_pose(M.idle("side", t, seed=i), "recoil", 0.4*ease(seg(t, 0.6, 1.0))), x, GROUND, who, ground=GROUND, flip=True)
    return compose("lava", ov + others + gp + op + yp, zoom=1.1, cx=700, cy=440, fade=seg(t, 0, 0.3))

# --- shot 2: got it! hauled back as the slab goes under ------------------------------------------
def c5_02(t):
    slab_gone = t > 0.5
    ov = ""
    if t < 0.45: ov += block(PIG_X - 48, GROUND + CAP, "slab", w=96, h=56)
    elif t < 1.2: ov += block(PIG_X - 48, GROUND + CAP + 200*(t - 0.45)**2 + 60*(t - 0.45), "slab", w=96, h=56)
    ov += lava_sea(t, LAVA) + shore()
    pull = ease(seg(t, 0.55, 1.5))
    dx = 230*pull
    # the pig, now in Yellow's hands
    if t < 0.4: ov += pig(PIG_X, GROUND + CAP, t, 0.8)
    yhx = 565 + dx
    ov += horiz(900 + dx*0.35, GROUND - 12, "green") + horiz(760 + dx*0.6, GROUND - 12, "orange")
    if t >= 0.4: ov += pig(yhx - 112, GROUND - 22 + 10*math.sin(t*12)*(1-pull), t, 0.7, rot=-10)
    ov += horiz(yhx, GROUND - 40 + 30*pull, "yellow")
    if 0.45 < t < 1.2:   # sizzling splash where the slab was
        u = (t - 0.45)/0.75
        for k in range(6):
            a = -math.pi/2 + (k-2.5)*0.35; r = 60*u
            ov += f'<circle cx="{PIG_X + r*math.cos(a):.1f}" cy="{LAVA + r*math.sin(a) + 100*u*u:.1f}" r="{6*(1-u)+2:.1f}" fill="#FF7A1F"/>'
    for i, (who, x) in enumerate([("red", 1060), ("purple", 1140), ("blue", 1215)]):
        ov += actor(lerp_pose(M.idle("side", t, seed=i), "cheer", 0.5*ease(seg(t, 1.6, 2.0))), x, GROUND, who, ground=GROUND, flip=True)
    return compose("lava", ov, zoom=1.1 - 0.05*pull, cx=760, cy=440)

# --- shot 3: a pile of panting stickmen; the pig licks Yellow ----------------------------------------
def c5_03(t):
    ov = platform(-64, 1344, kind="stone", under="dark")
    pant = lambda k: 3*math.sin(t*7 + k)
    ov += lying(520, GROUND, "green", tilt=pant(0)) + lying(700, GROUND, "orange", tilt=pant(1), face_up=False)
    ov += lying(640, GROUND - 14, "yellow", tilt=pant(2))
    # pig on Yellow's chest, licking Yellow's face
    lick = max(0, math.sin(math.pi*seg(t, 1.0, 1.4))) + max(0, math.sin(math.pi*seg(t, 1.6, 2.0)))
    ov += pig(590 - 12*lick, GROUND - 34, t, 0.7, flip=True, rot=-8*lick)
    for i, (who, x) in enumerate([("red", 830), ("purple", 920), ("blue", 1000)]):
        ov += actor(M.idle("floor_sit" if who != "purple" else "winded", t, seed=i, amount=2.2), x, GROUND, who, ground=GROUND, flip=True)
    return compose("lava", ov, zoom=1.25, cx=700, cy=470, fade=1 - seg(t, 3.6, 4.0))

# --- shot 4: onto the ice -------------------------------------------------------------------
def c5_04(t):
    ov = ice_floor(GROUND)
    for i, who in enumerate(["green", "orange", "yellow", "red", "purple", "blue"]):
        pose, x = walker(t, 0.2 + i*0.15, -60 - i*80, 760 - i*95, 130, seed=i*0.3)
        wob = 4*math.sin(t*5 + i)*(t > 1.5)
        ov += actor(pose, x, GROUND, who, ground=GROUND, rot=wob)
        if who == "yellow": ov += carried_pig(pose, x, GROUND, SC, 0.55)
    return compose("ice", ov, zoom=1.0 + 0.05*seg(t, 0, 6.5), cx=700, cy=400, fade=seg(t, 0, 0.5))

# --- shot 5: everyone slides; Green surfs, Yellow spins, Red hits a snowbank -------------------------
def snowbank(x):
    return (f'<ellipse cx="{x}" cy="{GROUND+6}" rx="120" ry="70" fill="#FFFFFF"/>'
            f'<ellipse cx="{x-40}" cy="{GROUND-20}" rx="60" ry="40" fill="#F4FAFF"/>'
            f'<ellipse cx="{x+50}" cy="{GROUND-10}" rx="70" ry="44" fill="#EEF6FB"/>')

def c5_05(t):
    ov = ice_floor(GROUND, t=t)
    # Green: surfing, smooth and smug
    gx = 100 + 210*t; ov += M.speed_lines(gx, GROUND, 1, 0.5, t=t) + actor(lerp_pose("surf", "surf", 0), gx, GROUND - 2 + 3*math.sin(t*2), "green", ground=GROUND)
    # Yellow: spinning like a top, pig hanging on
    yx = 40 + 170*t; ov += actor("side", yx, GROUND, "yellow", ground=GROUND, rot=0, flip=(int(t*6) % 2 == 0))
    ov += pig(yx + (18 if int(t*6) % 2 == 0 else -18), GROUND - 100, t, 0.5)
    # Red: flailing toward the snowbank... CRUNCH
    if t < 3.0:
        rx = -40 + 330*t; rp = lerp_pose("fall", "surf", 0.3 + 0.3*math.sin(t*9)); rot = 12*math.sin(t*7)
        ov += actor(rp, rx, GROUND, "red", ground=GROUND, rot=rot)
    ov += snowbank(1060)
    if t >= 3.0:
        u = t - 3.0
        ov += f'<g opacity="1">' + actor("splat", 990, GROUND - 40, "red", rot=10) + '</g>'
        ov += snowbank(1060).replace("#FFFFFF", "#FFFFFF")[:0]
        ov += f'<ellipse cx="1000" cy="{GROUND - 110}" rx="44" ry="60" fill="#FFFFFF"/>'   # Red's head and torso buried
        ov += M.impact(1000, GROUND - 120, u, "#dff3ff")
    # Orange, Purple, Blue: wobbling, windmilling arms
    for i, (who, x0, v) in enumerate([("orange", -120, 190), ("purple", -200, 175), ("blue", -280, 150)]):
        x = x0 + v*t; pose = lerp_pose("side", "fall", 0.5 + 0.4*math.sin(t*8 + i*2))
        ov += actor(pose, x, GROUND, who, ground=GROUND, rot=10*math.sin(t*6 + i))
    shake = 6*math.exp(-(t-3.0)*10)*math.sin(t*80) if t > 3.0 else 0
    return compose("ice", ov, zoom=1.0, cx=640 + shake)

# --- shot 6: the tower; a piece of the golden block breaks off ----------------------------------------
GB = (927, 89)   # golden block in the Nano Banana tower plate
def c5_06(t):
    ov = ice_floor(GROUND + 20)
    ov += f'<circle cx="{GB[0]}" cy="{GB[1]}" r="{48 + 6*math.sin(t*8):.1f}" fill="#FF3B1F" opacity="0.25"/>'
    ov += crack_path(jag(GB[0]-22, GB[1]-24, GB[0]+18, GB[1]+26, n=5, amp=8, seed=5), 1, w=3, glow="#FFF1B0")
    if t > 1.0:   # the fragment
        u = t - 1.0; fy = GB[1] + 20 + 0.5*900*u*u; fx = GB[0] + 14 + 20*u
        if fy < GROUND + 20:
            ov += f'<g transform="rotate({u*400:.0f} {fx:.1f} {fy:.1f})"><rect x="{fx-9:.1f}" y="{fy-9:.1f}" width="18" height="18" fill="#F7C531" stroke="#C98F12" stroke-width="2"/></g>'
        else:
            v = u - math.sqrt(2*(GROUND + 20 - GB[1] - 20)/900)
            for k in range(10):
                a = -math.pi*(k+0.5)/10; r = 180*v
                ov += f'<rect x="{fx + r*math.cos(a):.1f}" y="{GROUND + 20 + r*math.sin(a) + 300*v*v:.1f}" width="6" height="6" fill="#FFD95A" opacity="{max(0,1-v*1.6):.2f}"/>'
    for i, (who, x) in enumerate([("green", 520), ("orange", 450), ("yellow", 380), ("red", 300), ("purple", 230), ("blue", 160)]):
        pose = lerp_pose(M.idle("side", t, seed=i*0.3), "peer", 0.35)
        pose = lerp_pose(pose, "recoil", 0.5*math.exp(-max(0, t-1.9)*3)*(t > 1.9))
        ov += actor(pose, x, GROUND + 20, who, ground=GROUND + 20)
        if who == "yellow": ov += carried_pig(pose, x, GROUND + 20, SC, 0.55)
    return compose("fin_tower", ov, zoom=1.0 + 0.06*seg(t, 0, 5.5), cx=640, cy=360, fade=1 - seg(t, 5.0, 5.5))

SHOTS = [
 ("c5_01", 6.0, c5_01, [(0.6, "sfx/whoosh.wav", .4), (0.9, "sfx/grab.wav", .5), (1.25, "sfx/grab.wav", .45), (0.0, "sfx/gurgle.wav", .3), (2.2, "ch5/vo/c5_01.wav", 1.0)]),
 ("c5_02", 4.5, c5_02, [(0.4, "sfx/grab.wav", .5), (0.45, "sfx/lava_splash.wav", .6), (0.5, "sfx/sizzle.wav", .4), (0.6, "sfx/stone_scrape.wav", .45), (1.55, "sfx/snow_thud.wav", .5)]),
 ("c5_03", 4.0, c5_03, [(1.0, "sfx/lick.wav", .6), (1.6, "sfx/lick.wav", .5), (2.3, "sfx/oink.wav", .5)]),
 ("c5_04", 7.5, c5_04, [(0.2, "sfx/footsteps.wav", .2), (1.0, "sfx/ice_crackle.wav", .35), (1.4, "ch5/vo/c5_04.wav", 1.0), (3.5, "sfx/ice_crackle.wav", .3)]),
 ("c5_05", 5.5, c5_05, [(0.0, "sfx/skate.wav", .45), (0.4, "sfx/wobble.wav", .35), (1.6, "sfx/wobble.wav", .3), (3.0, "sfx/snow_thud.wav", .7), (2.0, "sfx/skate.wav", .3)]),
 ("c5_06", 5.5, c5_06, [(1.0, "sfx/crack_sharp.wav", .4), (1.95, "sfx/shatter.wav", .55), (3.2, "ch5/vo/c5_06.wav", 1.0)]),
]

# ================================================================ additions
card5 = chapter_card(5, "THE ICE SLIDE", "blue")

def x5_strain(t):
    """Close on the chain: Yellow's fingers stretching for the pig."""
    CAM.update(zoom=lerp(1.9, 1.6, seg(t, 0, 7)), cx=lerp(520, 600, seg(t, 0, 7)), cy=500)
    try: return c5_01(2.5 + t*0.4)
    finally: CAM.clear()

def x5_ice_slip(t):
    ov = ice_floor(GROUND)
    for i, who in enumerate(["green", "orange", "yellow", "red"]):
        pose, x = walker(t, 0, 520 - i*95, 2000, 120, seed=i*0.3)
        ov += actor(pose, x, GROUND, who, ground=GROUND, rot=3*math.sin(t*5 + i))
        if who == "yellow": ov += carried_pig(pose, x, GROUND, SC, 0.55)
    # Blue slips: feet shoot forward, arms windmill... Purple catches Blue's hand
    if t < 1.2: pose, bx, rot = M.walk_at(t*110, SC), 160 + 110*t, 0
    elif t < 3.2:
        u = (t - 1.2)/2.0; bx = 292 + 30*math.sin(u*5); rot = -25*ease(seg(t, 1.2, 1.6)) + 10*math.sin(t*9)
        pose = lerp_pose("fall", "side", 0.3 + 0.3*math.sin(t*12))
    else:
        u = ease(seg(t, 3.2, 3.7)); bx = 292; rot = lerp(-15, 0, u); pose = lerp_pose("fall", M.idle("side", t), u)
    ov += actor(pose, bx, GROUND, "blue", ground=GROUND, rot=rot)
    pp = M.walk_at(t*110, SC) if t < 2.4 else lerp_pose("pull", M.idle("side", t), ease(seg(t, 3.4, 3.9)))
    ov += actor(pp, 360 if t >= 2.4 else min(360, 90 + 110*t), GROUND, "purple", ground=GROUND, flip=t >= 2.4)
    return compose("ice", ov, zoom=1.15, cx=420, cy=420)

def x5_purple_spin(t):
    ov = ice_floor(GROUND, t=t) + snowbank(1060)
    # Red pops out of the snowbank and shakes the snow off
    if t < 1.2: ov += actor("splat", 990, GROUND - 40, "red", rot=10) + f'<ellipse cx="1000" cy="{GROUND - 110}" rx="44" ry="60" fill="#FFFFFF"/>'
    else:
        u = ease(seg(t, 1.2, 1.6)); ov += actor(lerp_pose("splat", M.idle("side", t, amount=2), u), lerp(990, 930, u), GROUND, "red", ground=GROUND, flip=True, rot=12*math.sin(t*20)*seg(t, 1.6, 2.6)*(1 - seg(t, 2.6, 2.8)))
        for k in range(10):
            ph = seg(t, 1.6, 2.8); a = k*0.63
            ov += f'<circle cx="{930 + 70*ph*math.cos(a):.1f}" cy="{GROUND - 150 + 70*ph*math.sin(a) + 80*ph*ph:.1f}" r="5" fill="#fff" opacity="{1-ph:.2f}"/>'
    # Purple glides past in a graceful spin
    px = 120 + 150*t; ov += actor("surf", px, GROUND, "purple", ground=GROUND, flip=(int(t*4) % 2 == 1))
    for i, (who, x) in enumerate([("green", 1180), ("orange", 1240), ("yellow", 760), ("blue", 680)]):
        ov += actor(M.idle("side", t, seed=i), x, GROUND, who, ground=GROUND, flip=x > 1000)
        if who == "yellow": ov += carried_pig("carry", x, GROUND, SC, 0.55)
    return compose("ice", ov, zoom=1.05, cx=700, cy=400)

def x5_tower_pan(t):
    u = ease(seg(t, 0.3, 7.5))
    ov = f'<circle cx="{GB[0]}" cy="{GB[1]}" r="{48 + 6*math.sin(t*8):.1f}" fill="#FF3B1F" opacity="0.25"/>'
    ov += crack_path(jag(GB[0]-22, GB[1]-24, GB[0]+18, GB[1]+26, n=5, amp=8, seed=5), 1, w=3, glow="#FFF1B0")
    return compose("fin_tower", ov, zoom=lerp(2.2, 1.5, u), cx=lerp(1080, 930, u), cy=lerp(600, 160, u), fade=seg(t, 0, 0.6))

SHOTS += [
 ("card5", 5.0, card5, [(0.3, "sfx/footsteps.wav", .2)]),
 ("x5_strain", 6.5, x5_strain, [(0.0, "sfx/heartbeat.wav", .6), (2.3, "sfx/heartbeat.wav", .5), (0.0, "sfx/lava_bed.wav", .3)]),
 ("x5_ice_slip", 6.0, x5_ice_slip, [(0.0, "sfx/footsteps.wav", .2), (1.2, "sfx/skate.wav", .35), (1.3, "sfx/wobble.wav", .4), (2.5, "sfx/grab.wav", .45), (0.0, "sfx/ice_crackle.wav", .25)]),
 ("x5_purple_spin", 6.0, x5_purple_spin, [(0.0, "sfx/skate.wav", .35), (1.2, "sfx/snow_thud.wav", .35), (1.6, "sfx/wobble.wav", .25)]),
 ("x5_tower_pan", 8.0, x5_tower_pan, [(0.0, "sfx/wind.wav", .4), (2.0, "sfx/heartbeat.wav", .4), (5.0, "sfx/heartbeat.wav", .45)]),
]
