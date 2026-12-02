"""Shared scene engine for PARKOUR: THE LAST BLOCK (chapters 2 onward).

Layout is in 1280x720 world units; OS scales the output (1.0 = 720p, 1.5 = 1080p).
Characters come only from the LOCKED stickman module; motion from motion.py.
"""
import os, io, math, subprocess, hashlib, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf, cairosvg
from PIL import Image, ImageDraw, ImageFont
from stickman import draw_stickman, draw_pig, lerp_pose, POSES
import motion as M

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1280, 720, 30, 48000
OS = 1.0; OW, OH = int(W*OS), int(H*OS)
GROUND = 560; BS = 64; SC = 0.85
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u*u*(3-2*u)
def easeout(u): u = clamp(u); return 1-(1-u)**3
def easein(u): u = clamp(u); return u**3
def seg(t, t0, t1): return clamp((t-t0)/(t1-t0)) if t1 > t0 else float(t >= t0)
def lerp(a, b, u): return a + (b-a)*u

# ---------------------------------------------------------------- scenery
PAL = {"grass": ("#5DB548", "#8B5A34", "#6E4527"), "stone": ("#9AA0A6", "#868C92", "#6C7277"),
       "gold": ("#FFD95A", "#F2B829", "#C98F12"), "dark": ("#3A3F47", "#30343B", "#24272C"),
       "oak": ("#C8914F", "#B07B3E", "#8A5D2C"), "slab": ("#7D7672", "#6A625E", "#4E4744"),
       "ice": ("#E8F7FF", "#BFE6F7", "#8CC7E2"), "snow": ("#FFFFFF", "#EEF6FB", "#C9DCE8")}

def block(x, y, kind="grass", size=BS, alpha=1.0, w=None, h=None):
    top, body, edge = PAL[kind]; bw = w or size; bh = h or size
    g = (f'<g opacity="{alpha:.3f}"><rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{body}"/>'
         f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{min(bh, size*0.22):.1f}" fill="{top}"/>'
         f'<rect x="{x:.1f}" y="{y+bh-5:.1f}" width="{bw:.1f}" height="5" fill="{edge}"/>')
    if kind == "oak":  # plank grain lines
        for k in range(1, int(bh//22)+1):
            g += f'<line x1="{x+3:.1f}" y1="{y+k*22:.1f}" x2="{x+bw-3:.1f}" y2="{y+k*22:.1f}" stroke="{edge}" stroke-width="2" opacity="0.5"/>'
    g += f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="none" stroke="{edge}" stroke-width="2"/></g>'
    return g

def column(x, top, kind="grass", depth=3, under="stone"):
    return "".join(block(x, top + k*BS, kind if k == 0 else under) for k in range(depth))

def platform(x0, x1, top=GROUND, depth=3, kind="grass", under="stone"):
    return "".join(column(x, top, kind, depth, under) for x in range(int(x0), int(x1), BS))

NOTE_COLS = ["#FF5D73", "#FFB443", "#FFE14D", "#5BE38C", "#4FC3FF", "#9C7BFF", "#FF7AD9"]
def note_block(x, y, col, glow=0.0, alpha=1.0, dull=False):
    """Glowing note block with a pitch ring and a little note glyph."""
    c = "#6F6A66" if dull else col; g = f'<g opacity="{alpha:.3f}">'
    if glow > 0 and not dull:
        g += f'<rect x="{x-10:.1f}" y="{y-10:.1f}" width="{BS+20}" height="{BS+20}" rx="14" fill="{col}" opacity="{0.35*glow:.2f}"/>'
    g += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{BS}" height="{BS}" rx="6" fill="#2C2A3A"/>'
          f'<rect x="{x+5:.1f}" y="{y+5:.1f}" width="{BS-10}" height="{BS-10}" rx="5" fill="none" stroke="{c}" stroke-width="4"/>'
          f'<circle cx="{x+BS/2:.1f}" cy="{y+BS/2:.1f}" r="{13+6*glow:.1f}" fill="none" stroke="{c}" stroke-width="2" opacity="0.6"/>'
          f'<ellipse cx="{x+28:.1f}" cy="{y+40:.1f}" rx="7" ry="5.5" fill="{c}"/>'
          f'<line x1="{x+34.5:.1f}" y1="{y+40:.1f}" x2="{x+34.5:.1f}" y2="{y+20:.1f}" stroke="{c}" stroke-width="3"/>'
          f'<line x1="{x+34.5:.1f}" y1="{y+20:.1f}" x2="{x+42:.1f}" y2="{y+25:.1f}" stroke="{c}" stroke-width="3"/></g>')
    return g

def lava_sea(t, top=600, x0=-20, x1=1300):
    """Animated lava surface with bubbles and glow."""
    pts = " ".join(f"{x:.0f},{top + 6*math.sin(x/60 + t*2.1) + 3*math.sin(x/23 - t*3.3):.1f}" for x in range(x0, x1+20, 20))
    g = (f'<polygon points="{x0},{H+20} {pts} {x1+20},{H+20}" fill="#FF5A1F"/>'
         f'<polyline points="{pts}" fill="none" stroke="#FFC24A" stroke-width="6" opacity="0.9"/>')
    for i in range(14):
        ph = (t*0.6 + i*0.37) % 1.0; bx = (i*97 + 40) % 1280; by = top + 30 + (i*53) % 90
        r = 4 + 10*ph
        g += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}" fill="#FFB02E" opacity="{(1-ph)*0.8:.2f}"/>'
    return g

def ice_floor(y=GROUND, x0=-20, x1=1300, t=0):
    g = f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{H-y+20}" fill="#CFEFFF"/>'
    g += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="8" fill="#F4FCFF"/>'
    for i in range(10):
        sx = (i*157 - t*40) % 1400 - 60
        g += f'<line x1="{sx:.1f}" y1="{y+24+i%3*18:.1f}" x2="{sx+70:.1f}" y2="{y+24+i%3*18:.1f}" stroke="#fff" stroke-width="3" opacity="0.7"/>'
    return g

def golden(x, y, s=1.0, glow=1.0, cracks=0):
    """Code-drawn golden block (for wide shots)."""
    sz = 56*s; g = ""
    for k in range(4, 0, -1):
        r = sz*0.5 + k*12*s*glow
        g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFD95A" opacity="{0.10*glow:.2f}"/>'
    g += f'<rect x="{x-sz/2:.1f}" y="{y-sz/2:.1f}" width="{sz:.1f}" height="{sz:.1f}" rx="{4*s:.1f}" fill="#F7C531"/>'
    g += f'<rect x="{x-sz/2:.1f}" y="{y-sz/2:.1f}" width="{sz:.1f}" height="{sz*0.25:.1f}" rx="{4*s:.1f}" fill="#FFE27A"/>'
    for k in range(cracks):
        r = np.random.default_rng(k+3); pts = [(x + r.uniform(-0.4, 0.4)*sz, y - sz/2)]
        for j in range(4): pts.append((pts[-1][0] + r.uniform(-0.2, 0.2)*sz, pts[-1][1] + sz/4))
        g += f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="#5A3D00" stroke-width="{2.5*s:.1f}"/>'
    return g

def crack_path(pts, prog, w=6, glow="#FFF6C8"):
    if prog <= 0: return ""
    L = [math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1)]; want = sum(L)*prog; out = [pts[0]]
    for i, l in enumerate(L):
        if want >= l: out.append(pts[i+1]); want -= l
        else:
            u = want/l; out.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*u, pts[i][1]+(pts[i+1][1]-pts[i][1])*u)); break
    P = " ".join(f"{x:.1f},{y:.1f}" for x, y in out)
    return (f'<polyline points="{P}" fill="none" stroke="#3B2A05" stroke-width="{w+6}" stroke-linecap="round"/>'
            f'<polyline points="{P}" fill="none" stroke="{glow}" stroke-width="{w}" stroke-linecap="round"/>')

def jag(x0, y0, x1, y1, n=9, amp=26, seed=1):
    r = np.random.default_rng(seed); pts = []
    for i in range(n+1):
        u = i/n; off = 0 if i in (0, n) else r.uniform(-amp, amp)
        pts.append((x0+(x1-x0)*u, y0+(y1-y0)*u+off))
    return pts

# ---------------------------------------------------------------- characters
def actor(pose, x, y, who, ground=None, scale=SC, rot=0.0, flip=False, shadow_x=None):
    """Character (feet baseline at x,y) with optional contact shadow and rotation about the hip."""
    sh = M.shadow(shadow_x if shadow_x is not None else x, ground, max(0, ground - y), scale/SC) if ground is not None else ""
    body = draw_stickman(pose, x, y, scale, who=who, flip=flip)
    if rot:
        body = f'<g transform="rotate({rot:.2f} {x:.1f} {y-110*scale:.1f})">{body}</g>'
    return sh + body

def lying(x, ground, who, scale=SC, face_up=True, pose="side", tilt=0.0):
    """Character lying on the ground (rotated 90 degrees), body centred near x."""
    rot = -90 + tilt if face_up else 90 + tilt
    return actor(pose, x, ground + 110*scale - 5*scale, who, scale=scale, rot=rot)

def pig(x, y, t=0.0, scale=0.9, flip=False, rot=0.0, ground=None):
    sniff = -1.5*abs(math.sin(2*math.pi*t*0.9))
    sh = M.shadow(x + 4*scale, ground, max(0, ground-y), scale*0.7) if ground is not None else ""
    g = draw_pig(x, y + sniff, scale, -1 if flip else 1)
    if rot: g = f'<g transform="rotate({rot:.1f} {x:.1f} {y-25*scale:.1f})">{g}</g>'
    return sh + g

def carried_pig(pose, x, y, s, scale=0.8, flip=False):
    pose = POSES[pose] if isinstance(pose, str) else pose
    hx, hy = pose[6][1]
    if flip: hx = -hx
    return draw_pig(x + hx*s - (30*scale if not flip else -30*scale), y + hy*s + 26*scale, scale, -1 if flip else 1)

def sprint_x(t, t0, x0, vmax=360, accel_t=0.3):
    tau = max(0.0, t - t0)
    return x0 + (vmax*tau*tau/(2*accel_t) if tau < accel_t else vmax*accel_t/2 + vmax*(tau-accel_t))

def thumbs_up(x, y, scale=SC, color="#E0262B", u=1.0):
    """A raised arm with a thumbs-up, rising from y by u (0..1)."""
    s = scale; top = y - 70*s*u
    return (f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{top:.1f}" stroke="{color}" stroke-width="{10*s:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{x:.1f}" cy="{top:.1f}" r="{9*s:.1f}" fill="{color}"/>'
            f'<line x1="{x:.1f}" y1="{top:.1f}" x2="{x:.1f}" y2="{top-18*s:.1f}" stroke="{color}" stroke-width="{7*s:.1f}" stroke-linecap="round"/>')

# ---------------------------------------------------------------- compositing
_bg_cache = {}
def bg(name):
    if name not in _bg_cache:
        for d in ("bg", "ch1/bg"):
            p = os.path.join(ROOT, d, f"{name}.png")
            if os.path.exists(p): break
        im = Image.open(p).convert("RGB")
        r = max(OW/im.width, OH/im.height); im = im.resize((math.ceil(im.width*r), math.ceil(im.height*r)), Image.LANCZOS)
        l = (im.width-OW)//2; tp = (im.height-OH)//2; _bg_cache[name] = im.crop((l, tp, l+OW, tp+OH))
    return _bg_cache[name]

CAM = {}   # optional camera override for coverage/replay shots: zoom, cx, cy
def compose(bgname, overlay_svg, zoom=1.0, cx=W/2, cy=H/2, fade=1.0, black=False, flash=0.0, tint=None):
    if CAM:
        zoom = CAM.get("zoom", zoom); cx = CAM.get("cx", cx); cy = CAM.get("cy", cy); fade = CAM.get("fade", fade)
    base = Image.new("RGB", (OW, OH), (0, 0, 0)) if black else bg(bgname).copy()
    if zoom != 1.0:
        w, h = W/zoom, H/zoom; l = clamp(cx-w/2, 0, W-w); t = clamp(cy-h/2, 0, H-h)
        base = base.crop((round(l*OS), round(t*OS), round((l+w)*OS), round((t+h)*OS))).resize((OW, OH), Image.LANCZOS)
    else:
        l, t = 0.0, 0.0
    if overlay_svg:
        k = OS*zoom
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{OW}" height="{OH}">'
               f'<g transform="scale({k:.5f}) translate({-l:.3f},{-t:.3f})">{overlay_svg}</g></svg>')
        ov = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")
        base.paste(ov, (0, 0), ov)
    if tint:
        col, a = tint; base = Image.blend(base, Image.new("RGB", (OW, OH), col), clamp(a))
    if flash > 0:
        base = Image.blend(base, Image.new("RGB", (OW, OH), (255, 250, 230)), clamp(flash))
    if fade < 1.0:
        base = Image.blend(Image.new("RGB", (OW, OH)), base, clamp(fade))
    return base

def card(lines, u=1.0, bgcol=(8, 8, 10), col=(255, 214, 90)):
    """Text card: lines = [(text, size, dy)]."""
    im = Image.new("RGB", (OW, OH), bgcol); d = ImageDraw.Draw(im)
    c = tuple(int(bgcol[i] + (col[i]-bgcol[i])*clamp(u)) for i in range(3))
    for text, size, dy in lines:
        d.text((OW/2, OH/2 + dy*OS), text, font=ImageFont.truetype(FONT, int(size*OS)), fill=c, anchor="mm")
    return im

# ---------------------------------------------------------------- audio + render
def make_vo(chdir, lines):
    """Generate narration lines in the locked voice (cached by text)."""
    from narrate import narrate
    vd = os.path.join(chdir, "vo"); os.makedirs(vd, exist_ok=True)
    for k, text in lines.items():
        p = os.path.join(vd, f"{k}.wav"); tag = p + ".txt"
        h = hashlib.md5(text.encode()).hexdigest()
        if os.path.exists(p) and os.path.exists(tag) and open(tag).read() == h: continue
        narrate(text, p); open(tag, "w").write(h)

def _load48(path):
    a, sr = sf.read(os.path.join(ROOT, path), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a)*SR/sr))*sr/SR, np.arange(len(a)), a).astype(np.float32)
    return a

def render_shot(args):
    modname, idx, outdir = args
    import importlib; mod = importlib.import_module(modname)
    name, dur, fn, cues = mod.SHOTS[idx]
    n = int(round(dur*FPS)); vid = os.path.join(outdir, f"{name}_v.mp4"); wav = os.path.join(outdir, f"{name}.wav")
    mix = np.zeros(int(dur*SR)+1, np.float32)
    for t0, f, g in cues:
        a = _load48(f)*g; i = int(t0*SR); j = min(len(mix), i+len(a))
        if j > i: mix[i:j] += a[:j-i]
    mix = np.tanh(mix*1.1)/1.1; sf.write(wav, mix, SR)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
                          "-tune", "animation", vid], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(fn(k/FPS).tobytes())
    p.stdin.close(); p.wait()
    out = os.path.join(outdir, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", out], check=True)
    os.remove(vid); os.remove(wav)
    return out

def render_chapter(modname, outdir, final_path, only=None, workers=8):
    import importlib; mod = importlib.import_module(modname); os.makedirs(outdir, exist_ok=True)
    idxs = [i for i, s in enumerate(mod.SHOTS) if not only or s[0] in only]
    with ProcessPoolExecutor(workers) as ex:
        outs = list(ex.map(render_shot, [(modname, i, outdir) for i in idxs]))
    if not only:
        lst = os.path.join(outdir, "list.txt")
        open(lst, "w").write("".join(f"file '{o}'\n" for o in outs))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", final_path], check=True)
        os.remove(lst)
    return outs

# ---------------------------------------------------------------- choreography helpers
def arc(t, t0, t1, p0, p1, h):
    """Parabolic jump from p0 to p1 between t0 and t1; returns (x, y, u) or None."""
    if not (t0 <= t < t1): return None
    u = (t-t0)/(t1-t0)
    return lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) - h*4*u*(1-u), u

def air_pose(u, land_soon=True):
    keys = [POSES["launch"], POSES["leap"], POSES["leap"]] + ([POSES["reach"]] if land_soon else [])
    return M.spline_pose(keys, u, cyclic=False)

def walker(t, t0, x0, x1, speed=150, scale=SC, seed=0.0, idle_pose="side"):
    """Walk from x0 to x1 starting at t0 (feet planted), then idle. Returns (pose, x)."""
    d = clamp((t - t0)*speed, 0, abs(x1-x0)); x = x0 + (d if x1 >= x0 else -d)
    if t < t0 or d >= abs(x1-x0):
        return M.idle(idle_pose, t, seed=seed), x
    return M.walk_at(d, scale), x

def shoulder_pig(pose, x, y, s, scale=0.55, flip=False):
    """Pig riding on the character's shoulder."""
    pose = POSES[pose] if isinstance(pose, str) else pose
    sx, sy = pose[3]
    if flip: sx = -sx
    return draw_pig(x + sx*s - (20*scale if not flip else -20*scale), y + sy*s + 4, scale, -1 if flip else 1)


def svg_text(x, y, text, size, color="#FFD65A", anchor="middle", opacity=1.0, weight="bold"):
    text = text.replace("&", "&amp;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-weight="{weight}" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}" opacity="{opacity:.2f}">{text}</text>')

def chapter_card(number, title, who="red"):
    """Animated chapter title card: a cast member runs across under the title."""
    def fn(t):
        a = ease(seg(t, 0.2, 0.9))*(1 - seg(t, 4.3, 4.9))
        ov = svg_text(W/2, H/2 - 50, f"CHAPTER {number}" if number else "FINALE", 30, "#BFBFBF", opacity=a, weight="normal")
        ov += svg_text(W/2, H/2 + 20, title, 64, opacity=a)
        ov += f'<line x1="{W/2 - 260*a:.1f}" y1="{H/2 + 52}" x2="{W/2 + 260*a:.1f}" y2="{H/2 + 52}" stroke="#FFD65A" stroke-width="3" opacity="{a:.2f}"/>'
        x = -80 + 300*t
        ov += f'<line x1="0" y1="{H - 120}" x2="{W}" y2="{H - 120}" stroke="#2a2a30" stroke-width="2"/>'
        ov += actor(M.run_at(x + 80, 0.5), x, H - 120, who, scale=0.5)
        if who == "yellow": ov += shoulder_pig(M.run_at(x + 80, 0.5), x, H - 120, 0.5, 0.35)
        return compose(None, ov, black=True)
    return fn
