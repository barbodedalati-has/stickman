"""THE MARATHON - Finale: THE LAST EPISODE."""
from marathon.common import *
VO = {
 "mf_01": "If they can't replay a past episode, they have to make a new one. Right now.",
 "mf_04": "Every episode is a memory. And the glitch can't delete what they refuse to forget.",
 "mf_09": "They didn't just save the episodes. They made one more.",
}
card5 = m_card("FINALE", "THE LAST EPISODE", "purple")
ORDER = [("orange", 420), ("green", 360), ("yellow", 300), ("red", 240), ("purple", 180), ("blue", 120)]
FLOOR = GROUND

def void(t, grid=0.15):
    g = f'<rect width="{W}" height="{H}" fill="#05050A"/>'
    for k in range(0, W + 1, 80): g += f'<line x1="{k}" y1="{FLOOR}" x2="{640 + (k - 640)*3}" y2="{H}" stroke="#2A2A40" stroke-width="2" opacity="{grid*4:.2f}"/>'
    g += f'<line x1="0" y1="{FLOOR}" x2="{W}" y2="{FLOOR}" stroke="#3A3A55" stroke-width="3"/>'
    return g

def cast_line(t, touch=None, crouch=0.0, glow=0.0, pig_on="blue"):
    g = ""
    if glow > 0:
        for k in range(5, 0, -1):
            g += f'<ellipse cx="300" cy="{FLOOR - 110}" rx="{230 + k*26*glow:.1f}" ry="{150 + k*20*glow:.1f}" fill="#FFE27A" opacity="{0.06*glow:.2f}"/>'
    for i, (who, x) in enumerate(ORDER):
        p = M.idle("side", t, seed=i, amount=0.6)
        if who == "orange" and touch is not None: p = lerp_pose(p, "wave", ease(seg(t, touch - 0.8, touch - 0.3)))
        if who != "orange" and touch is not None:
            u = ease(seg(t, touch + (i - 1)*0.6, touch + (i - 1)*0.6 + 0.4)); p = lerp_pose(p, "reach", 0.55*u)
        if crouch: p = lerp_pose(p, "land" if who != "orange" else "crouch_cup", crouch)
        g += actor(p, x, FLOOR, who, ground=FLOOR)
        if who == pig_on: g += pig(x - 4, FLOOR - 232*SC*(1 - 0.35*crouch), t, 0.45)
    return g

def m_giant(t, x=960, s=3.0, pose=None):
    return giant(x, FLOOR + 230, s, pose or M.idle("front", t, amount=1.5), t)

def mf_01(t):
    ov = void(t) + m_giant(t) + cast_line(t)
    return compose(None, ov, black=True, zoom=1.0 + 0.05*seg(t, 0, 8), cx=560, cy=380, fade=seg(t, 0, 0.8))

def mf_02(t):
    """Orange raises a hand. One by one, the others put a hand on Orange's shoulder. The pig lands on top."""
    pig_jump = seg(t, 5.6, 6.2)
    ov = void(t) + m_giant(t) + cast_line(t, touch=1.6, pig_on=None if pig_jump > 0 else "blue")
    if pig_jump > 0:
        a = arc(t, 5.6, 6.2, (116, FLOOR - 232*SC), (416, FLOOR - 232*SC), 160)
        ov += pig(a[0], a[1], t, 0.45) if a else pig(416, FLOOR - 232*SC, t, 0.45)
    return compose(None, ov, black=True, zoom=1.35, cx=360, cy=430)

def mf_03(t):
    """The giant swings. They don't flinch. A faint glow gathers and turns the blow aside."""
    glow = ease(seg(t, 1.0, 2.0)); hit = 1.75
    ang = lerp(-50, 20, easein(seg(t, 0.6, hit))) if t < hit else lerp(20, -35, ease(seg(t, hit, hit + 0.8)))
    arm = f'<g transform="rotate({ang:.1f} 900 100)"><line x1="900" y1="100" x2="900" y2="720" stroke="#A9AAB3" stroke-width="44" stroke-linecap="round" opacity="0.9"/></g>'
    ov = void(t) + m_giant(t) + arm + cast_line(t, touch=-10, glow=glow, pig_on="orange")
    ov += M.impact(470, FLOOR - 160, t - hit, "#FFF1B0")
    shake = 8*math.exp(-(t - hit)*8)*math.sin(t*70) if t > hit else 0
    return compose(None, ov, black=True, zoom=1.0, cx=640 + shake)

SCENES = ["desktop", "meadow", "cave", "nether", "grand", "desktop", "meadow", "nether"]
def ring_of_scenes(t, n=8, cx=300, cy=FLOOR - 120, form=1.0, bright=0.5):
    g = ""
    for k, name in enumerate(SCENES[:n]):
        a = k*2*math.pi/n + t*0.35; r = 260*form
        g += scene_frame(cx + r*math.cos(a), cy + 0.55*r*math.sin(a), 140, 80, name, alpha=form, glow=bright)
    return g

def mf_04(t):
    form = ease(seg(t, 0.3, 2.5)); bright = 0.4 + 0.6*seg(t, 2, 9)
    ov = void(t) + m_giant(t) + ring_of_scenes(t, form=form, bright=bright) + cast_line(t, touch=-10, glow=0.6 + 0.4*bright, pig_on="orange")
    return compose(None, ov, black=True, zoom=1.15, cx=480, cy=400)

def mf_05(t):
    """Orange plants both feet and crouches. The whole group coils like a spring."""
    ov = void(t) + m_giant(t) + ring_of_scenes(t, bright=1.0) + cast_line(t, touch=-10, crouch=ease(seg(t, 0.8, 2.0)), glow=1.0, pig_on="orange")
    return compose(None, ov, black=True, zoom=1.0 + 0.25*ease(seg(t, 0, 6)), cx=380, cy=430)

def mf_06(t):
    """They launch as one: a human rocket straight through the giant's chest."""
    chest = (960, FLOOR + 230 - 150*3.0); u = easein(seg(t, 0.25, 1.2))
    ov = void(t)
    if t < 1.2: ov += m_giant(t)
    else: ov += m_giant(t).replace('opacity="0.90"', 'opacity="0.60"') + M.impact(chest[0], chest[1], t - 1.2, "#FFFFFF")
    for i, (who, _) in enumerate(ORDER):
        x = lerp(300, chest[0] + 200, u) - i*26; y = lerp(FLOOR - 60, chest[1] + 60, u) + i*10
        if t < 0.25: x, y = ORDER[i][1], FLOOR
        p = "land" if t < 0.25 else "launch"
        ov += M.speed_lines(x, y, 1, 0.8*(0.25 < t < 1.3), t=t, seed=i) + actor(p, x, y, who, rot=60*(t > 0.25))
    return compose(None, ov, black=True, zoom=1.0, flash=max(0.9*math.exp(-(t - 1.2)*3)*(t > 1.2), ease(seg(t, 3.2, 4.0))))

def mf_07(t):
    """Time slows. The giant shatters into thousands of file icons, drifting up like fireflies."""
    ov = void(t) + m_giant(t, pose="front").replace("<g opacity", "<g data-x opacity")[:0]
    ov += giant(960, FLOOR + 230, 3.0, "front", t, shatter=seg(t, 0, 1.5))
    r = np.random.default_rng(5)
    for k in range(140):
        x0, y0 = 960 + r.normal(0, 130), FLOOR + 230 - r.uniform(0, 700)
        vy = r.uniform(25, 70); dx = 20*math.sin(t*1.3 + k)
        y = y0 - vy*t; alpha = min(1, t*2)*(0.5 + 0.5*math.sin(t*3 + k))
        if y > -40: ov += file_icon(x0 + dx, y, 0.32, "saved" if k % 3 == 0 else "plain", alpha=alpha, glow=0.6)
    for i, (who, _) in enumerate(ORDER):   # the cast drifting through, slow
        x = 860 + i*40 + 30*t; y = 260 + i*18 - 10*t
        ov += actor("leap", x, y, who, scale=SC*0.8, rot=20 + 5*i + 4*t)
    return compose(None, ov, black=True, zoom=1.0 + 0.1*seg(t, 0, 8), cx=900, cy=320, flash=1 - ease(seg(t, 0, 1.2)))

def mf_08(t):
    """They land in the dark. Then the dark lights up: every file in the archive, restored."""
    ov = void(t, grid=0.15 + 0.2*seg(t, 2, 6))
    for k in range(13*5):
        c, rr = k % 13, k // 13; x, y = 100 + c*90, 70 + rr*70
        tk = 2.0 + math.hypot(x - 640, y - 200)/600*2.2
        if t > tk: ov += file_icon(x, y, 0.5, "saved", glow=math.exp(-(t - tk)*2), alpha=ease(seg(t, tk, tk + 0.3)))
    for i, (who, x) in enumerate(ORDER):
        land = 0.3 + i*0.12
        if t < land + 0.5:
            u = clamp((t - land)/0.5); y = lerp(-60, FLOOR, u*u); p = "fall"
        else: y = FLOOR; p = lerp_pose("land", M.idle("side", t, seed=i), ease(seg(t, land + 0.5, land + 0.9)))
        if t > 3.0: p = lerp_pose(p, M.idle("cheer", t, seed=i), ease(seg(t, 3.0 + i*0.1, 3.4 + i*0.1)))
        ov += actor(p, x + 150, y, who, ground=FLOOR)
        if who == "orange": ov += pig(x + 146, y - 232*SC, t, 0.45)
    return compose(None, ov, black=True, zoom=1.0)

FILES = [(380 + c*104, 405 + r*88) for r in range(2) for c in range(6)]
def mf_09(t):
    """The desktop returns. ALL EPISODES sits in the centre, full and bright. A new file appears: The Marathon."""
    ov = taskbar() + folder(640, 250, 1.7, "ALL EPISODES", glow=0.6 + 0.3*math.sin(t*2))
    for k, (x, y) in enumerate(FILES):
        tk = 0.4 + k*0.12
        if t > tk: ov += file_icon(x, y, 0.85, "saved", glow=math.exp(-(t - tk)*3), alpha=ease(seg(t, tk, tk + 0.2)))
    nf = ease(seg(t, 2.6, 3.2))
    if nf > 0:
        ov += file_icon(1050, 300, 1.3*nf, "saved", glow=1.0) + svg_text(1050, 380, "The Marathon", 22, "#FFFFFF", opacity=nf)
    for i, (who, x) in enumerate(ORDER):
        p = M.idle("side", t, seed=i); ov += actor(p, 60 + (x - 120)*0.55, GROUND, who, ground=GROUND, scale=SC*0.8)
        if who == "orange": ov += pig(60 + 300*0.55 - 4, GROUND - 232*SC*0.8, t, 0.4)
    return compose("desktop", ov, zoom=1.0, flash=1 - seg(t, 0, 0.8))

def mf_10(t):
    """A happy dogpile beside the folder. The pig oinks from the top. Red, at the very bottom, gives a thumbs-up."""
    ov = taskbar() + folder(980, GROUND - 46, 1.3, "ALL EPISODES", glow=0.5) + m_pile(t, 0.3)
    if t > 1.3: ov += pig(664, GROUND - 92, t, 0.5)
    ov += thumbs_up(560, GROUND + 2, SC*1.25, "#E0262B", ease(seg(t, 2.6, 3.1)))
    return compose("desktop", ov, zoom=1.35, cx=680, cy=470, fade=1 - seg(t, 4.2, 4.3))

end_card = m_card("ALL EPISODES  /  NEW FILE", "THE MARATHON", "orange")

credits = m_credits(18.0)

def bell(x, y, s=1.0, ring=0.0):
    a = 18*math.sin(ring*20)*math.exp(-ring*3) if ring > 0 else 0
    return (f'<g transform="rotate({a:.1f} {x} {y - 30*s})"><path d="M{x - 26*s},{y + 14*s} Q{x - 26*s},{y - 30*s} {x},{y - 32*s} Q{x + 26*s},{y - 30*s} {x + 26*s},{y + 14*s} Z" fill="#F2C200"/>'
            f'<rect x="{x - 32*s}" y="{y + 10*s}" width="{64*s}" height="{8*s}" rx="{4*s}" fill="#F2C200"/><circle cx="{x}" cy="{y + 24*s}" r="{7*s}" fill="#F2C200"/></g>')

def subscribe(t):
    """Pls subscribe: the cast runs in, Red smacks the button, the bell rings, everyone waves."""
    ov = taskbar()
    press = math.sin(math.pi*seg(t, 2.0, 2.3)); done = t > 2.15
    bw, bh = 380*(1 - 0.06*press), 96*(1 - 0.1*press); bx, by = 640 - bw/2, 230 - bh/2
    ov += f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="48" fill="{"#5A6070" if done else "#CC1F1F"}"/>'
    ov += svg_text(640, 246, "SUBSCRIBED" if done else "SUBSCRIBE", 40, "#FFFFFF")
    ov += bell(880, 230, 1.2, max(0, t - 2.6)) + (f'<circle cx="905" cy="200" r="12" fill="#CC1F1F"/>' if t > 2.6 else "")
    ov += svg_text(640, 120, "pls subscribe!", 46, "#FFD65A", opacity=ease(seg(t, 3.2, 3.6)))
    for i, who in enumerate(["orange", "green", "yellow", "purple", "blue"]):
        pose, x = walker(t, 0.1 + i*0.12, -80 - i*70, 360 + i*80 if i < 2 else 760 + (i - 2)*80, 220, seed=i)
        if t > 3.2: pose = M.idle(lerp_pose("front", "wave", 0.5 + 0.5*math.sin(t*5 + i)), t, seed=i)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
        if who == "orange": ov += pig(x - 4, GROUND - 232*SC, t, 0.42)
    # Red: runs in, leaps up and smacks the button
    if t < 1.5: rp, rx, ry = M.run_at(t*300, SC), -100 + 300*t + 230, GROUND
    elif t < 2.2:
        a = arc(t, 1.5, 2.2, (590, GROUND), (590, GROUND - 60), 200); rp, rx, ry = M.spline_pose([POSES["launch"], POSES["hold_up"]], a[2], cyclic=False), a[0], a[1]
    elif t < 2.7:
        a = arc(t, 2.2, 2.7, (590, GROUND - 60), (590, GROUND), 20); rp, rx, ry = "hold_up", a[0], a[1]
    else: rp, rx, ry = (M.idle(lerp_pose("front", "cheer", 0.7), t), 590, GROUND)
    ov += actor(rp, rx, ry, "red", ground=GROUND)
    for k in range(10):   # little confetti once subscribed
        if t > 2.2:
            u = t - 2.2; a = k*0.63
            ov += f'<rect x="{640 + 200*u*math.cos(a):.1f}" y="{230 + 200*u*math.sin(a) + 160*u*u:.1f}" width="8" height="8" fill="{PAD_COLS[k % 7]}" opacity="{max(0, 1 - u/2):.2f}"/>'
    return compose("desktop", ov, zoom=1.0, fade=seg(t, 0, 0.4)*(1 - seg(t, 6.4, 7.0)))

SHOTS = [
 ("card5", 5.0, card5, [(0.3, "sfx/footsteps.wav", .2)]),
 ("mf_01", 8.0, mf_01, [(0.0, "sfx/string_hold.wav", .5), (4.0, "sfx/string_hold.wav", .45), (1.8, vo("mf", "mf_01"), 1.0), (0.0, "sfx/groan.wav", .25)]),
 ("mf_02", 8.0, mf_02, [(1.0, "sfx/whoosh.wav", .2)] + [(1.6 + i*0.6, f"sfx/{n}.wav", .5) for i, n in enumerate(["note_c4", "note_g4", "note_a4", "note_c5", "note_e5"])]
          + [(5.9, "sfx/tiny_note.wav", .6), (6.2, "sfx/oink_small.wav", .5)]),
 ("mf_03", 7.0, mf_03, [(0.6, "sfx/whoosh.wav", .7), (1.0, "sfx/crystal_sweep.wav", .3), (1.75, "sfx/bass_hit.wav", .55), (1.8, "sfx/palm_slap.wav", .5)]),
 ("mf_04", 11.0, mf_04, [(0.3, "sfx/crystal_sweep.wav", .3), (1.5, vo("mf", "mf_04"), 1.0), (5.5, "sfx/montage_sfx.wav", .5)]),
 ("mf_05", 6.0, mf_05, [(0.8, "sfx/creak.wav", .45), (2.6, "sfx/breath.wav", .6)]),
 ("mf_06", 4.0, mf_06, [(0.25, "sfx/whoosh.wav", .8), (0.25, "sfx/orch_hit.wav", .9), (1.2, "sfx/shatter.wav", .6)]),
 ("mf_07", 10.0, mf_07, [(0.0, "sfx/tiny_chimes.wav", .55), (4.0, "sfx/tiny_chimes.wav", .45)]),
 ("mf_08", 8.0, mf_08, [(0.4, "sfx/snow_thud.wav", .4), (2.0, "sfx/crystal_sweep.wav", .8), (2.2, "sfx/clicks_cascade.wav", .55)]),
 ("mf_09", 9.0, mf_09, [(0.4 + k*0.12, "sfx/tiny_note.wav", .2) for k in range(12)] + [(2.6, "sfx/saved.wav", .7), (3.6, vo("mf", "mf_09"), 1.0)]),
 ("mf_10", 5.0, mf_10, [(0.6, "sfx/snow_thud.wav", .4), (1.4, "sfx/snow_thud.wav", .35), (2.0, "sfx/oink_proud.wav", .7), (3.6, "sfx/record_scratch.wav", .7)]),
 ("mf_end", 5.0, end_card, []),
 ("subscribe", 7.0, subscribe, [(0.1, "sfx/footsteps.wav", .3), (1.5, "sfx/whoosh.wav", .4), (2.1, "sfx/click_place.wav", .8), (2.15, "sfx/saved.wav", .55),
                                (2.6, "sfx/tiny_note.wav", .6), (2.8, "sfx/tiny_note.wav", .5), (3.3, "sfx/oink_proud.wav", .55)]),
 ("credits", 18.0, credits, [(0.6 + k*0.5, "sfx/saved.wav", .15) for k in range(6)] + [(4.0, "sfx/oink_small.wav", .5), (9.5, "sfx/bass_hit.wav", .4)]),
]
