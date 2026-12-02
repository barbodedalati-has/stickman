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
OS = 1.5; OW, OH = int(W*OS), int(H*OS)  # output: 1920x1080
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

def c1_01(t):
    ov = platform(0, 768)
    for who, x in CAST_X.items():
        bob = 2*math.sin(2*math.pi*(t*0.6 + x/300))
        u = ease(seg(t, 7.5 + x/900, 8.2 + x/900))  # second action: everyone turns toward the course
        ov += draw_stickman(lerp_pose("3q", "side", u), x, GROUND + bob*0, SC, who=who)
    ov += draw_pig(CAST_X["yellow"]+44, GROUND, 0.9)
    # first action: course blocks pop into place in midair, one at a time
    spots = [(800 + i*BS, 496 - (i//2)*BS) for i in range(8)]  # ordered staircase, built left to right
    for i, (x, y) in enumerate(spots):
        u = seg(t, 1.0 + i*0.75, 1.3 + i*0.75)
        if u > 0:
            s = BS*(0.4+0.6*ease(u)) if u < 1 else BS
            ov += block(x+(BS-s)/2, y+(BS-s)/2, "grass", s, alpha=ease(u))
    return compose("c1_start", ov, zoom=1.0+0.05*seg(t, 0, 11.5), cx=700, cy=400, fade=seg(t, 0, 0.3))

STEPS2 = [896, 1024, 1152]  # single stepping blocks right of the start platform (left x)
def c1_02(t):
    ov = platform(0, 768)
    for x in STEPS2:
        ov += "".join(block(x, GROUND + k*BS, "grass" if k == 0 else "stone") for k in range(3))
    for who in ("red", "orange", "purple"):
        ov += draw_stickman("side", CAST_X[who], GROUND, SC, who=who)
    # Green sprints off immediately
    ov += draw_stickman(*green_path(t), SC, who="green")
    # Yellow scoops up the pig
    yx = CAST_X["yellow"]; u1 = ease(seg(t, 1.0, 1.5)); u2 = ease(seg(t, 1.6, 2.1))
    pose = lerp_pose("side", "crouch", u1) if u2 == 0 else lerp_pose("crouch", "carry", u2)
    ov += draw_stickman(pose, yx, GROUND, SC, who="yellow")
    px = yx+44 - 18*u2; py = GROUND - (128*SC)*u2
    ov += draw_pig(px, py, 0.9)
    # Blue peers over the edge, then steps back
    bx = 700 - 50*ease(seg(t, 3.0, 3.6)); u3 = ease(seg(t, 2.6, 3.0))
    ov += draw_stickman(lerp_pose("peer", "recoil", u3), bx, GROUND, SC, who="blue")
    return compose("c1_start", ov, zoom=1.05, cx=640, cy=400)

def green_path(t):
    """Green: sprint along the platform, then hop block to block (always lands on a block top)."""
    run_end = 0.2 + (740 - CAST_X["green"])/330
    if t < 0.2: return "side", CAST_X["green"], GROUND
    if t < run_end: return run_pose(t), CAST_X["green"] + 330*(t-0.2), GROUND
    pads = [740] + [x + BS/2 for x in STEPS2] + [1400]
    tt = run_end
    for a, b in zip(pads, pads[1:]):
        h = hop(t, tt, a, b, 0.42)
        if h: return h[2], h[0], h[1]
        tt += 0.42
        if t < tt + 0.08: return "land", b, GROUND   # brief touch-down on the block
        tt += 0.08
    return "side", 1500, GROUND

def c1_03(t):
    # one-block gaps; the third block is a pillar Red smacks into
    ov = platform(0, 256)
    for x in (320, 448):
        ov += "".join(block(x, GROUND + k*BS, "grass" if k == 0 else "stone") for k in range(3))
    ov += "".join(block(576, GROUND - 2*BS + k*BS, "grass" if k == 0 else "stone") for k in range(5))
    ov += platform(704, 1280)
    if t < 0.6:
        x, y, pose = 40 + 340*t, GROUND, run_pose(t, 7)  # grounded stride on the start blocks
    elif t < 1.5:  # big leap, overshooting the single blocks
        u = (t-0.6)/0.9; x = 244 + (548-244)*u; y = GROUND - 170*math.sin(math.pi*u*0.9) + 40*u*u
        pose = "leap"
    else:  # smack, then slow squeaky slide down the pillar face
        u = ease(seg(t, 1.8, 3.4)); x = 548; y = GROUND - 30 + 140*u
        pose = "splat"
    ov += draw_stickman(pose, x, y, SC, who="red")
    shake = 6*math.exp(-(t-1.5)*12)*math.sin(t*90) if t > 1.5 else 0
    return compose("c1_gaps", ov, zoom=1.08, cx=520+shake, cy=420)

def c1_04(t):
    ov = "".join(block(x, GROUND + k*BS, "grass" if k == 0 else "stone")
                 for x in range(-64, 1344, 2*BS) for k in range(3))
    # Purple hops block to block, touching down for a split second on each block top
    tops = [-64 + BS/2 + 2*BS*i for i in range(12)]; hopd, touch = 0.38, 0.07; tt = 0.0; drawn = False
    for a, b in zip(tops, tops[1:]):
        h = hop(t, tt, a, b, hopd, height=60)
        if h: ov += draw_stickman(h[2], h[0], h[1], SC, who="purple"); drawn = True; break
        tt += hopd
        if t < tt + touch: ov += draw_stickman("land", b, GROUND, SC, who="purple"); drawn = True; break
        tt += touch
    # Orange drifts across in a floating glide ("Orange doesn't jump")
    gx = -160 + 230*max(0, t-0.4); gy = GROUND - 90 + 10*math.sin(t*2.2)
    ov += draw_stickman("glide", gx, gy, SC, who="orange")
    return compose("c1_skim", ov, zoom=1.0+0.04*seg(t, 0, 5.5))

def c1_05(t):
    ov = platform(0, 384)
    for who, x in (("red", 70), ("green", 140), ("blue", 270), ("orange", 330)):
        ov += draw_stickman("side", x, GROUND, SC*0.95, who=who)
    ov += draw_stickman("carry", 205, GROUND, SC*0.95, who="yellow")
    ov += draw_stickman("peer", 362, GROUND, SC*0.95, who="purple")
    ov += draw_pig(206, GROUND - 104, 0.8)
    # staircase rising out of the void, step by step...
    for i in range(9):
        tx, ty = 470 + i*BS*1.2, GROUND - i*34
        up = ease(seg(t, 0.8 + i*0.45, 1.5 + i*0.45))
        fall = seg(t, 5.0 + i*0.35, 6.2 + i*0.35)  # ...while its first steps fall away
        y = 800 + (ty-800)*up + 500*fall*fall
        if up > 0: ov += block(tx, y, "stone", alpha=1 - 0.6*fall)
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
