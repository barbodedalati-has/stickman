"""Hook + Chapter 1 of PARKOUR: THE LAST BLOCK.

Backgrounds: ch1/bg/<shot>.png (Nano Banana, no characters).
Characters, blocks, cracks: drawn in code with the LOCKED stickman module.
Audio: locked narrator VO (ch1/vo) + procedural SFX (sfx/).
Usage: python3 ch1/animate_ch1.py [shot ...]   -> ch1/out/<shot>.mp4 and ch1/out/chapter1.mp4
"""
import sys, os, math, io, subprocess
import numpy as np, soundfile as sf, cairosvg
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from stickman import draw_stickman, draw_pig, lerp_pose, POSES

W, H, FPS, SR = 1280, 720, 30, 48000   # W,H = layout (world) units
OS = 1.0; OW, OH = int(W*OS), int(H*OS)  # output size (1.5 = 1920x1080)
CH = os.path.join(ROOT, "ch1"); OUT = os.path.join(CH, "out"); os.makedirs(OUT, exist_ok=True)
GROUND = 560; BS = 64; SC = 0.85

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u*u*(3-2*u)
def seg(t, t0, t1): return clamp((t-t0)/(t1-t0)) if t1 > t0 else float(t >= t0)

def block(x, y, kind="grass", size=BS, alpha=1.0):
    """Flat block, top-left (x,y)."""
    pal = {"grass": ("#5DB548", "#8B5A34", "#6E4527"), "stone": ("#9AA0A6", "#868C92", "#6C7277"),
           "gold": ("#FFD95A", "#F2B829", "#C98F12"), "dark": ("#3A3F47", "#30343B", "#24272C")}[kind]
    top, body, edge = pal; s = size
    return (f'<g opacity="{alpha:.3f}"><rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" fill="{body}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s*0.22:.1f}" fill="{top}"/>'
            f'<rect x="{x:.1f}" y="{y+s-5:.1f}" width="{s}" height="5" fill="{edge}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" fill="none" stroke="{edge}" stroke-width="2"/></g>')

def platform(x0, x1, top=GROUND, depth=3, kind="grass"):
    g = []
    for x in range(int(x0), int(x1), BS):
        for k in range(depth):
            g.append(block(x, top + k*BS, kind if k == 0 else ("stone" if kind == "grass" else kind)))
    return "".join(g)

def run_pose(t, rate=6.0):
    """Grounded run cycle: one foot always planted on the block top."""
    ph = (t*rate) % 2.0; u = ph if ph < 1 else 2-ph
    return lerp_pose("stride", "stride_b", ease(u))

def hop(t, t0, x0, x1, dur, height=70, y=GROUND):
    """Jump arc from x0 to x1 (both on block tops at height y). Returns (x, y, pose) or None."""
    if not (t0 <= t < t0 + dur): return None
    u = (t - t0)/dur
    return x0 + (x1-x0)*u, y - height*4*u*(1-u), "leap"

def walk_pose(t, rate=4.0):
    return lerp_pose("walk", "side", ease(abs(math.sin(math.pi*t*rate/2))))

def crack_path(pts, prog, w=6, glow="#FFF6C8"):
    """Animated fracture polyline: draws first `prog` fraction of its length."""
    if prog <= 0: return ""
    L = [math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1)]; tot = sum(L); want = tot*prog; out = [pts[0]]
    for i, l in enumerate(L):
        if want >= l: out.append(pts[i+1]); want -= l
        else:
            u = want/l; out.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*u, pts[i][1]+(pts[i+1][1]-pts[i][1])*u)); break
    P = " ".join(f"{x:.1f},{y:.1f}" for x, y in out)
    return (f'<polyline points="{P}" fill="none" stroke="#3B2A05" stroke-width="{w+6}" stroke-linejoin="miter" stroke-linecap="round"/>'
            f'<polyline points="{P}" fill="none" stroke="{glow}" stroke-width="{w}" stroke-linejoin="miter" stroke-linecap="round"/>')

def jag(x0, y0, x1, y1, n=9, amp=26, seed=1):
    r = np.random.default_rng(seed); pts = []
    for i in range(n+1):
        u = i/n; off = 0 if i in (0, n) else r.uniform(-amp, amp)
        pts.append((x0+(x1-x0)*u, y0+(y1-y0)*u+off))
    return pts

_bg_cache = {}
def bg(name):
    if name not in _bg_cache:
        p = os.path.join(CH, "bg", f"{name}.png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
            # cover-fit to 1280x720
            r = max(OW/im.width, OH/im.height); im = im.resize((math.ceil(im.width*r), math.ceil(im.height*r)), Image.LANCZOS)
            l = (im.width-OW)//2; tp = (im.height-OH)//2; im = im.crop((l, tp, l+OW, tp+OH))
        else:  # placeholder only used when no Nano Banana frame exists
            im = Image.new("RGB", (OW, OH), (120, 170, 220))
        _bg_cache[name] = im
    return _bg_cache[name]

def compose(bgname, overlay_svg, zoom=1.0, cx=W/2, cy=H/2, fade=1.0, black=False):
    base = Image.new("RGB", (OW, OH), (0, 0, 0)) if black else bg(bgname).copy()
    if zoom != 1.0:  # camera: crop the background first...
        w, h = W/zoom, H/zoom; l = clamp(cx-w/2, 0, W-w); t = clamp(cy-h/2, 0, H-h)
        base = base.crop((round(l*OS), round(t*OS), round((l+w)*OS), round((t+h)*OS))).resize((OW, OH), Image.LANCZOS)
    else:
        l, t = 0.0, 0.0
    if overlay_svg:  # ...then draw the vector layer straight at output size, so it stays razor sharp
        k = OS*zoom
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{OW}" height="{OH}">'
               f'<g transform="scale({k:.5f}) translate({-l:.3f},{-t:.3f})">{overlay_svg}</g></svg>')
        ov = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")
        base.paste(ov, (0, 0), ov)
    if fade < 1.0:
        base = Image.blend(Image.new("RGB", (OW, OH)), base, clamp(fade))
    return base

# ---------------------------------------------------------------- shots
# Each shot: (name, duration, frame_fn(t)->Image, audio cues [(time, file, gain)])
CAST_X = {"red": 110, "green": 205, "yellow": 300, "blue": 420, "orange": 515, "purple": 610}

def h1(t):
    if t < 0.8:
        return compose(None, "", black=True)
    if t >= 8.2:  # title card
        u = seg(t, 8.2, 8.6)
        im = Image.new("RGB", (OW, OH), (8, 8, 10)); d = ImageDraw.Draw(im)
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(78*OS))
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(40*OS))
        c = tuple(int(v*u) for v in (255, 214, 90))
        d.text((OW/2, OH/2-40*OS), "PARKOUR:", font=f2, fill=c, anchor="mm")
        d.text((OW/2, OH/2+30*OS), "THE LAST BLOCK", font=f1, fill=c, anchor="mm")
        return im
    tt = t-0.8
    ov = crack_path(jag(470, 250, 745, 480, n=9, amp=22, seed=3), ease(seg(tt, 0.1, 1.4)))
    ov += crack_path(jag(610, 370, 690, 532, n=5, amp=14, seed=9), ease(seg(tt, 1.0, 1.8)), w=4)
    return compose("h1_golden", ov, zoom=1.0+0.08*seg(tt, 0, 7.4), fade=seg(tt, 0, 0.12))

import motion as M
CYCLE_PX = 126  # ground covered by one full run cycle at SC (keeps planted feet from skating)

def actor(pose, x, y, who, ground=None, scale=SC, flip=False):
    """Character with a soft contact shadow on `ground` (None = nothing underneath)."""
    sh = M.shadow(x, ground, max(0, ground - y), scale/SC) if ground is not None else ""
    return sh + draw_stickman(pose, x, y, scale, who=who, flip=flip)

def pig_idle(x, y, t, scale=0.9, seed=0.0):
    sniff = -1.5*abs(math.sin(2*math.pi*(t*0.9 + seed)))
    return M.shadow(x + 4*scale, y, 0, scale*0.7) + draw_pig(x, y + sniff, scale)

def carried_pig(pose, x, y, s, scale):
    """Pig held in the character's hands (follows the hands as they breathe/move)."""
    hx, hy = pose[6][1]
    return draw_pig(x + hx*s - 30*scale, y + hy*s + 26*scale, scale)

def sprint_x(t, t0, x0, vmax=360, accel_t=0.3):
    """Distance covered by a sprint that accelerates for accel_t seconds."""
    tau = max(0.0, t - t0)
    return x0 + (vmax*tau*tau/(2*accel_t) if tau < accel_t else vmax*accel_t/2 + vmax*(tau-accel_t))

def c1_01(t):
    ov = platform(0, 768)
    for i, (who, x) in enumerate(CAST_X.items()):
        u = ease(seg(t, 7.4 + i*0.12, 8.0 + i*0.12))  # second action: they turn toward the course, one after another
        pose = lerp_pose(M.idle("3q", t, seed=i*0.37), M.idle("side", t, seed=i*0.37), u)
        ov += actor(pose, x, GROUND, who, ground=GROUND)
    ov += pig_idle(CAST_X["yellow"]+44, GROUND, t)
    # first action: course blocks pop into place, in order, building a staircase
    spots = [(800 + i*BS, 496 - (i//2)*BS) for i in range(8)]
    for i, (x, y) in enumerate(spots):
        u = seg(t, 1.0 + i*0.75, 1.3 + i*0.75)
        if u > 0:
            over = 1 + 0.12*math.sin(math.pi*u) if u < 1 else 1   # slight overshoot pop
            s = BS*(0.4+0.6*ease(u))*over if u < 1 else BS
            ov += block(x+(BS-s)/2, y+(BS-s)/2, "grass", s, alpha=ease(u))
    return compose("c1_start", ov, zoom=1.0+0.05*seg(t, 0, 11.5), cx=700, cy=400, fade=seg(t, 0, 0.3))

STEPS2 = [896, 1024, 1152]  # single stepping blocks right of the start platform (left x)
def green_state(t):
    """(pose, x, y, ground, speed) for Green's sprint-and-hop."""
    x0 = CAST_X["green"]
    if t < 0.12:  # anticipation: a quick crouch before the dash
        return lerp_pose(M.idle("side", t, seed=0.37), "land", ease(t/0.12)), x0, GROUND, GROUND, 0
    edge = 735; x = sprint_x(t, 0.12, x0)
    if x < edge:
        v = min(360, 360*(t-0.12)/0.3)
        return M.run(0, 0, (x - x0)/CYCLE_PX), x, GROUND, GROUND, v
    # time Green reaches the edge, then a chain of block-to-block jumps
    lo, hi = 0.12, 5.0
    for _ in range(40):
        mid = (lo+hi)/2
        lo, hi = (mid, hi) if sprint_x(mid, 0.12, x0) < edge else (lo, mid)
    tt = hi; pads = [edge] + [x + BS/2 for x in STEPS2] + [1420]
    for a, b in zip(pads, pads[1:]):
        j = M.jump(t, tt, a, b, GROUND, GROUND, air=0.40, height=75, wind=0.05, settle=0.07)
        if j:
            pose, x, y = j; over = any(sx <= x <= sx+BS for sx in STEPS2) or x <= 768
            return pose, x, y, GROUND if over else None, 300
        tt += 0.52
    return "side", 1600, GROUND, None, 0

def c1_02(t):
    ov = platform(0, 768)
    for x in STEPS2:
        ov += "".join(block(x, GROUND + k*BS, "grass" if k == 0 else "stone") for k in range(3))
    gpose, gx, gy, gground, gv = green_state(t)
    # Red, Orange and Purple idle, and flinch back as Green rockets past them
    for i, who in enumerate(("red", "orange", "purple")):
        x = CAST_X[who]; base = M.idle("side", t, seed=0.2 + i*0.41)
        near = math.exp(-((gx - x)/70)**2) if gx > x - 40 else 0
        ov += actor(lerp_pose(base, "recoil", 0.45*near), x, GROUND, who, ground=GROUND)
    # Yellow scoops up the pig (crouch, grab, lift)
    yx = CAST_X["yellow"]; u1 = ease(seg(t, 1.0, 1.4)); u2 = ease(seg(t, 1.55, 2.05))
    if u2 == 0:
        ypose = lerp_pose(M.idle("side", t, seed=0.9), "crouch", u1)
        ov += actor(ypose, yx, GROUND, "yellow", ground=GROUND) + pig_idle(yx+44, GROUND, t)
    else:
        ypose = lerp_pose("crouch", M.idle("carry", t, seed=0.9), u2)
        ov += actor(ypose, yx, GROUND, "yellow", ground=GROUND)
        lift_from = (yx + 44, GROUND); held = carried_pig(ypose, yx, GROUND, SC, 0.9)
        ov += held if u2 > 0.98 else draw_pig(lift_from[0] + (ypose[6][1][0]*SC - 30*0.9 - 44)*u2,
                                               GROUND + (ypose[6][1][1]*SC + 26*0.9)*u2, 0.9)
    # Blue peers over the edge, startles, and takes two steps back
    bx = 700 - 26*ease(seg(t, 3.0, 3.25)) - 26*ease(seg(t, 3.35, 3.6))
    stepping = max(math.sin(math.pi*seg(t, 3.0, 3.25)), math.sin(math.pi*seg(t, 3.35, 3.6)))
    bpose = lerp_pose(M.idle("peer", t, seed=1.3, amount=1.6), M.idle("recoil", t, seed=1.3), ease(seg(t, 2.6, 2.9)))
    bpose = lerp_pose(bpose, "land", 0.35*stepping)
    ov += actor(bpose, bx, GROUND, "blue", ground=GROUND)
    ov += M.speed_lines(gx, gy, 1, clamp((gv-200)/160), t=t) + actor(gpose, gx, gy, "green", ground=gground)
    return compose("c1_start", ov, zoom=1.05, cx=640, cy=400)

def c1_03(t):
    # one-block gaps; the third block is a pillar Red smacks into
    ov = platform(0, 256)
    for x in (320, 448):
        ov += "".join(block(x, GROUND + k*BS, "grass" if k == 0 else "stone") for k in range(3))
    ov += "".join(block(576, GROUND - 2*BS + k*BS, "grass" if k == 0 else "stone") for k in range(5))
    ov += platform(704, 1280)
    x0, t_jump, hit = 40, 0.55, 1.47
    if t < t_jump:                     # accelerating sprint, feet planted with the ground
        x = sprint_x(t, 0, x0, vmax=420, accel_t=0.25); y = GROUND
        pose = M.run(0, 0, (x-x0)/CYCLE_PX); ground = GROUND; v = min(420, 420*t/0.25)
    elif t < t_jump + 0.07:            # anticipation crouch at the edge
        x = sprint_x(t_jump, 0, x0, 420, 0.25); y = GROUND
        pose = lerp_pose(M.run(0, 0, (x-x0)/CYCLE_PX), "land", ease((t-t_jump)/0.07)); ground = GROUND; v = 0
    elif t < hit:                      # huge overshooting leap
        xs = sprint_x(t_jump, 0, x0, 420, 0.25)
        u = (t-t_jump-0.07)/(hit-t_jump-0.07); x = xs + (548-xs)*u
        y = GROUND - 170*math.sin(math.pi*u*0.82) + 30*u*u
        pose = M.spline_pose([POSES["launch"], POSES["leap"], POSES["leap"]], u, cyclic=False)
        ground = GROUND if x < 256 or 320 <= x <= 384 or 448 <= x <= 512 else None; v = 420
    else:                              # SMACK, then a slow squeaky slide down the pillar face
        u = ease(seg(t, 1.8, 3.4)); x = 548; y = GROUND - 30 + 140*u
        squash = math.exp(-(t-hit)*9)
        pose = lerp_pose("splat", "land", 0.25*squash); ground = None; v = 0
    ov += M.speed_lines(x, y, 1, clamp((v-250)/170) if t < hit else 0, t=t)
    ov += actor(pose, x, y, "red", ground=ground)
    ov += M.impact(574, GROUND - 160, t - hit)
    shake = 7*math.exp(-(t-hit)*12)*math.sin(t*90) if t > hit else 0
    return compose("c1_gaps", ov, zoom=1.08, cx=520+shake, cy=420+shake*0.5)

def c1_04(t):
    xs = list(range(-64, 1344, 2*BS))
    ov = "".join(block(x, GROUND + k*BS, "grass" if k == 0 else "stone") for x in xs for k in range(3))
    on_block = lambda x: any(b <= x <= b+BS for b in xs)
    # Purple jumps block to block: crouch, spring, tuck, land, repeat
    tops = [-64 + BS/2 + 2*BS*i for i in range(12)]; tt = 0.0
    for a, b in zip(tops, tops[1:]):
        j = M.jump(t, tt, a, b, GROUND, GROUND, air=0.34, height=62, wind=0.06, settle=0.07)
        if j:
            pose, x, y = j; ov += actor(pose, x, y, "purple", ground=GROUND if on_block(x) else None); break
        tt += 0.47
    # Orange glides past in a floating drift, arms rippling, body banking ("Orange doesn't jump")
    gx = -160 + 230*max(0, t-0.4); gy = GROUND - 92 + 10*math.sin(t*2.2)
    f, head, neck, sh, hip, aL, aR, lL, lR = POSES["glide"]
    w = lambda k: 7*math.sin(t*3.4 + k)
    gpose = (f, (head[0]+2*math.sin(t*1.1), head[1]), neck, sh, hip,
             [(aL[0][0], aL[0][1]+w(0)*0.5), (aL[1][0], aL[1][1]+w(0.6))],
             [(aR[0][0], aR[0][1]-w(0)*0.5), (aR[1][0], aR[1][1]-w(0.6))],
             [(lL[0][0]-4, lL[0][1]), (lL[1][0]-10+3*math.sin(t*2.6), lL[1][1]-6)],
             [(lR[0][0]-4, lR[0][1]), (lR[1][0]-12+3*math.sin(t*2.6+1), lR[1][1]-6)])
    ov += M.speed_lines(gx, gy, 1, 0.45, t=t, seed=2)
    ov += actor(gpose, gx, gy, "orange", ground=GROUND if on_block(gx) else None)
    return compose("c1_skim", ov, zoom=1.0+0.04*seg(t, 0, 5.5))

def c1_05(t):
    ov = platform(0, 384)
    # they lean in to watch the staircase rise, then flinch when it starts falling away
    look = 0.35*ease(seg(t, 1.2, 2.0)); flinch = 0.5*ease(seg(t, 5.1, 5.5)) - 0.3*ease(seg(t, 6.5, 7.3))
    def react(base, i): return lerp_pose(lerp_pose(M.idle(base, t, seed=i*0.29), "peer", look), "recoil", max(0, flinch))
    for i, (who, x) in enumerate((("red", 70), ("green", 140), ("blue", 270), ("orange", 330))):
        ov += actor(react("side", i), x, GROUND, who, ground=GROUND, scale=SC*0.95)
    ypose = lerp_pose(M.idle("carry", t, seed=1.7), "recoil", max(0, flinch)*0.5)
    ov += actor(ypose, 205, GROUND, "yellow", ground=GROUND, scale=SC*0.95)
    ov += carried_pig(ypose, 205, GROUND, SC*0.95, 0.8)
    ov += actor(lerp_pose(M.idle("peer", t, seed=2.2), "recoil", max(0, flinch)), 362, GROUND, "purple", ground=GROUND, scale=SC*0.95)
    # staircase rising out of the void, step by step (with a little overshoot)...
    for i in range(9):
        tx, ty = 470 + i*BS*1.2, GROUND - i*34
        u = seg(t, 0.8 + i*0.45, 1.5 + i*0.45); up = ease(u) + 0.08*math.sin(math.pi*u)*(u < 1)
        fall = seg(t, 5.0 + i*0.35, 6.2 + i*0.35)  # ...while its first steps fall away
        y = 800 + (ty-800)*up + 500*fall*fall
        if u > 0: ov += block(tx, y, "stone", alpha=1 - 0.6*fall)
    return compose("c1_void", ov, zoom=1.0+0.06*seg(t, 0, 8), cx=760, cy=420)

def c1_06(t):
    ov = crack_path(jag(470, 250, 745, 480, n=9, amp=22, seed=3), 1)
    ov += crack_path(jag(610, 370, 690, 532, n=5, amp=14, seed=9), 1, w=4)
    ov += crack_path(jag(462, 500, 750, 215, n=9, amp=20, seed=21), ease(seg(t, 0.6, 1.0)), w=7)
    shake = 8*math.exp(-(t-0.6)*8)*math.sin(t*80) if t > 0.6 else 0
    return compose("h1_golden", ov, zoom=1.12, cx=640+shake, fade=1 - seg(t, 2.9, 3.5))

SHOTS = [
 ("h1",    11.0, h1,    [(0.2, "sfx/crack_rising.wav", .55), (1.6, "ch1/vo/h1_urgent.wav", 1.0), (8.2, "sfx/bass_hit.wav", .8)]),
 ("c1_01", 11.5, c1_01, [(0.6, "ch1/vo/c1_01.wav", 1.0)] + [(1.0+i*0.75, "sfx/pop_in.wav", .3) for i in range(8)]),
 ("c1_02",  6.0, c1_02, [(0.2, "sfx/footsteps.wav", .45), (1.0, "ch1/vo/c1_02.wav", 1.0)]),
 ("c1_03",  5.5, c1_03, [(0.0, "sfx/footsteps.wav", .35), (0.6, "sfx/whoosh.wav", .3), (1.5, "sfx/thud_slide.wav", .6), (0.3, "ch1/vo/c1_03.wav", 1.0)]),
 ("c1_04",  5.5, c1_04, [(0.1, "sfx/pitter.wav", .5), (0.6, "sfx/whoosh.wav", .35), (0.9, "ch1/vo/c1_04.wav", 1.0)]),
 ("c1_05",  8.0, c1_05, [(0.5, "sfx/rumble_grind.wav", .15), (1.2, "ch1/vo/c1_05.wav", 1.0)]),
 ("c1_06",  3.5, c1_06, [(0.6, "sfx/crack_sharp.wav", .7)]),
]

def load48(path):
    a, sr = sf.read(os.path.join(ROOT, path), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a)*SR/sr))*sr/SR, np.arange(len(a)), a).astype(np.float32)
    return a

def render(shot):
    name, dur, fn, cues = shot
    n = int(round(dur*FPS)); vid = os.path.join(OUT, f"{name}_v.mp4"); wav = os.path.join(OUT, f"{name}.wav")
    mix = np.zeros(int(dur*SR)+1, np.float32)
    for t0, f, g in cues:
        a = load48(f)*g; i = int(t0*SR); j = min(len(mix), i+len(a)); mix[i:j] += a[:j-i]
    mix = np.clip(mix, -0.98, 0.98); sf.write(wav, mix, SR)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-preset", "slow", "-tune", "animation", vid], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(fn(k/FPS).tobytes())
    p.stdin.close(); p.wait()
    out = os.path.join(OUT, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", out], check=True)
    os.remove(vid); os.remove(wav)
    fn(0.0 if name != "h1" else 2.0).save(os.path.join(OUT, f"{name}_first.png"))
    return out

if __name__ == "__main__":
    want = sys.argv[1:]
    outs = [render(s) for s in SHOTS if not want or s[0] in want]
    if not want:
        lst = os.path.join(OUT, "list.txt")
        open(lst, "w").write("".join(f"file '{o}'\n" for o in outs))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                        "-c", "copy", os.path.join(OUT, "chapter1.mp4")], check=True)
        os.remove(lst)
    print("\n".join(outs))
