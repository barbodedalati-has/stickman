"""Shared props for THE MARATHON (desktop world, files, glitch, coaster, spiders, the giant)."""
import math, base64, io, os
import numpy as np
from PIL import Image
from engine import *
from stickman import POSES, draw_stickman
import motion as M

AUD = os.path.join(ROOT, "marathon", "audio")
def vo(ch, key): return f"marathon/audio/{ch}/vo/{key}.wav"

# ---------------------------------------------------------------- desktop world
def taskbar(y=GROUND, x0=-20, x1=1300):
    g = f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{H-y+20}" fill="#3B3F4C"/>'
    g += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="10" fill="#5A6070"/>'
    for i in range(8):
        g += f'<rect x="{40 + i*70}" y="{y+30}" width="44" height="44" rx="8" fill="#4E5363"/>'
    return g

def folder(x, y, s=1.0, label=None, glow=0.0, alpha=1.0, rot=0.0):
    w, h = 96*s, 72*s; g = f'<g opacity="{alpha:.3f}" transform="rotate({rot:.1f} {x:.1f} {y:.1f})">'
    if glow: g += f'<rect x="{x-w/2-12:.1f}" y="{y-h/2-14:.1f}" width="{w+24:.1f}" height="{h+28:.1f}" rx="16" fill="#FFE27A" opacity="{0.35*glow:.2f}"/>'
    g += (f'<path d="M{x-w/2:.1f},{y-h/2+8*s:.1f} h{w*0.38:.1f} l{8*s:.1f},{-12*s:.1f} h{w*0.62-8*s:.1f} v{h:.1f} h{-w:.1f} Z" fill="#E3A12F"/>'
          f'<rect x="{x-w/2:.1f}" y="{y-h/2+12*s:.1f}" width="{w:.1f}" height="{h-12*s:.1f}" rx="{5*s:.1f}" fill="#F7C75A"/>')
    g += '</g>'
    if label: g += svg_text(x, y + h/2 + 22*s, label, int(16*s), "#FFFFFF")
    return g

def file_icon(x, y, s=1.0, state="plain", alpha=1.0, glow=0.0):
    w, h = 54*s, 70*s; fold = 16*s
    body = {"plain": "#F4F6FA", "saved": "#E9FFF0", "dim": "#8A8D96", "dead": "#3A3C44"}[state]
    g = f'<g opacity="{alpha:.3f}">'
    if glow: g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{52*s:.1f}" fill="{"#5BE38C" if state == "saved" else "#FFE27A"}" opacity="{0.3*glow:.2f}"/>'
    g += (f'<path d="M{x-w/2:.1f},{y-h/2:.1f} h{w-fold:.1f} l{fold:.1f},{fold:.1f} v{h-fold:.1f} h{-w:.1f} Z" fill="{body}" stroke="#9AA0AD" stroke-width="{2*s:.1f}"/>'
          f'<path d="M{x+w/2-fold:.1f},{y-h/2:.1f} v{fold:.1f} h{fold:.1f}" fill="#C8CDD8"/>')
    for k in range(3):
        g += f'<line x1="{x-w/2+9*s:.1f}" y1="{y-h/2+28*s+k*11*s:.1f}" x2="{x+w/2-9*s:.1f}" y2="{y-h/2+28*s+k*11*s:.1f}" stroke="#B9BFCB" stroke-width="{3*s:.1f}"/>'
    if state == "saved":
        g += f'<polyline points="{x-12*s:.1f},{y+12*s:.1f} {x-3*s:.1f},{y+22*s:.1f} {x+15*s:.1f},{y+2*s:.1f}" fill="none" stroke="#2DB84C" stroke-width="{6*s:.1f}" stroke-linecap="round"/>'
    return g + '</g>'

def window(x, y, w=180, h=120, shut=0.0, alpha=1.0, chime=0.0):
    """Desktop window; shut 0..1 snaps its lid closed like a trap."""
    g = f'<g opacity="{alpha:.3f}">'
    if chime: g += f'<rect x="{x-8}" y="{y-8}" width="{w+16}" height="{h+16}" rx="12" fill="#FFFFFF" opacity="{0.3*chime:.2f}"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#D7D9DE" stroke="#8D93A0" stroke-width="3"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="8" fill="#9AA0AD"/>'
    for k, c in enumerate(("#F2C200", "#2DB84C", "#9AA0AD")):
        g += f'<circle cx="{x + 14 + k*16}" cy="{y + 11}" r="5" fill="{c}"/>'
    inner = (h - 30)*(1 - shut)
    g += f'<rect x="{x+8}" y="{y+26}" width="{w-16}" height="{max(0, inner):.1f}" fill="#F4F6FA"/>'
    return g + '</g>'

def house(x, base, n_visible=99, pop_t=None, t=0.0):
    """Small house built brick by brick: 4x3 oak walls + 2 stone roof rows + door."""
    bricks = [(c, r) for r in range(3) for c in range(4)]
    roof = [(c, 3) for c in range(-1, 5)] + [(c, 4) for c in range(0, 4)]
    g = ""; b = 34
    for k, (c, r) in enumerate(bricks + roof):
        if k >= n_visible: break
        kind = "oak" if r < 3 else "stone"
        g += block(x - 2*b + c*b, base - (r + 1)*b, kind, size=b)
    if n_visible >= len(bricks): g += f'<rect x="{x-12}" y="{base-48}" width="24" height="48" fill="#4A3220"/>'
    return g

def black_hole(x, y, r, t, eye=0.0):
    g = ""
    for k in range(6, 0, -1):
        rr = r*(1 + k*0.12)
        g += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rr:.1f}" ry="{rr*0.92:.1f}" fill="#5A2E8C" opacity="{0.08*k/6+0.04:.2f}"/>'
    for k in range(5):
        a = t*90*(1 + k*0.2) + k*70
        g += (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r*(1.05 - k*0.12):.1f}" ry="{r*(0.55 - k*0.06):.1f}" fill="none" stroke="#B48CFF" '
              f'stroke-width="3" opacity="0.5" transform="rotate({a:.1f} {x:.1f} {y:.1f})"/>')
    g += f'<circle cx="{x + eye*r*0.25:.1f}" cy="{y:.1f}" r="{r*0.62:.1f}" fill="#07040D"/>'
    return g

def portal(x, y, r, t, col="#B48CFF"):
    g = f'<ellipse cx="{x}" cy="{y}" rx="{r*0.62:.1f}" ry="{r:.1f}" fill="#120A24"/>'
    for k in range(6):
        a = t*200 + k*60
        g += (f'<ellipse cx="{x}" cy="{y}" rx="{r*0.62*(1 - k*0.12):.1f}" ry="{r*(1 - k*0.12):.1f}" fill="none" stroke="{col}" '
              f'stroke-width="{5 - k*0.6:.1f}" stroke-dasharray="{20 + k*6} {14}" transform="rotate({a:.1f} {x} {y})" opacity="{0.9 - k*0.12:.2f}"/>')
    return g

def glitch_bars(t, strength=1.0, seed=0):
    if strength <= 0: return ""
    r = np.random.default_rng(int(t*30) + seed); g = ""
    for k in range(int(6*strength) + 1):
        y = r.uniform(0, H); h = r.uniform(4, 26); x = r.uniform(-200, 600); w = r.uniform(300, 1200)
        col = ["#FF3BD5", "#3BFFF0", "#FFFFFF", "#000000"][r.integers(4)]
        g += f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{col}" opacity="{0.25*strength:.2f}"/>'
    return g

# ---------------------------------------------------------------- season one: coaster, spiders, web, bow
def rails(pts, col="#6B6F7A"):
    P = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    g = f'<polyline points="{P}" fill="none" stroke="{col}" stroke-width="6"/>'
    for (x0, y0), (x1, y1) in zip(pts[::3], pts[1::3]):
        g += f'<line x1="{x0:.1f}" y1="{y0+4:.1f}" x2="{x0:.1f}" y2="{y0+14:.1f}" stroke="#5A4630" stroke-width="5"/>'
    return g

def track_y(x, t=0.0, kind="wave"):
    if kind == "wave": return 520 + 40*math.sin(x/140)
    if kind == "drop": return 300 + 260/(1 + math.exp(-(x - 640)/60))
    return 520

def cart(x, y, ang=0.0, front=True):
    w, h = 150, 46
    g = f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})">'
    if front:
        g += f'<rect x="{x-w/2:.1f}" y="{y-h:.1f}" width="{w}" height="{h}" rx="6" fill="#7A7F8C" stroke="#4E5260" stroke-width="3"/>'
        g += f'<rect x="{x-w/2:.1f}" y="{y-h:.1f}" width="{w}" height="10" fill="#9AA0AD"/>'
    for dx in (-48, 48): g += f'<circle cx="{x+dx:.1f}" cy="{y+2:.1f}" r="11" fill="#3A3D48"/>'
    return g + '</g>'

def spider(x, y, s=1.0, t=0.0, thread_from=None):
    g = ""
    if thread_from is not None: g += f'<line x1="{x:.1f}" y1="{thread_from:.1f}" x2="{x:.1f}" y2="{y-14*s:.1f}" stroke="#DADDE4" stroke-width="2"/>'
    for side in (-1, 1):
        for k in range(4):
            a = (0.5 + k*0.35)*side; wig = 6*math.sin(t*18 + k + side)
            kx, ky = x + side*24*s, y - 10*s + k*7*s
            g += (f'<polyline points="{x:.1f},{y:.1f} {kx:.1f},{ky - 8*s + wig:.1f} {x + side*38*s:.1f},{y + 14*s + k*6*s:.1f}" '
                  f'fill="none" stroke="#1A1A20" stroke-width="{4*s:.1f}" stroke-linejoin="round"/>')
    g += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{16*s:.1f}" ry="{13*s:.1f}" fill="#1A1A20"/>'
    g += f'<circle cx="{x-5*s:.1f}" cy="{y-3*s:.1f}" r="{2.6*s:.1f}" fill="#E7E44C"/><circle cx="{x+5*s:.1f}" cy="{y-3*s:.1f}" r="{2.6*s:.1f}" fill="#E7E44C"/>'
    return g

def web(x, y, r=110, alpha=1.0):
    g = f'<g opacity="{alpha:.2f}">'
    for k in range(8):
        a = k*math.pi/4; g += f'<line x1="{x}" y1="{y}" x2="{x + r*math.cos(a):.1f}" y2="{y + r*math.sin(a):.1f}" stroke="#E4E7EE" stroke-width="2"/>'
    for ring in (0.3, 0.55, 0.8, 1.0):
        pts = " ".join(f"{x + r*ring*math.cos(k*math.pi/4):.1f},{y + r*ring*math.sin(k*math.pi/4):.1f}" for k in range(9))
        g += f'<polyline points="{pts}" fill="none" stroke="#E4E7EE" stroke-width="1.6"/>'
    return g + '</g>'

def bow_prop(x, y, s=SC, draw=0.0):
    """Bow held at (x, y), facing right; draw 0..1 pulls the string back."""
    top, bot = (x + 8*s, y - 46*s), (x + 8*s, y + 46*s); pull = x - 30*s*draw
    return (f'<path d="M{top[0]:.1f},{top[1]:.1f} Q{x + 40*s:.1f},{y:.1f} {bot[0]:.1f},{bot[1]:.1f}" fill="none" stroke="#8A5A2C" stroke-width="{6*s:.1f}" stroke-linecap="round"/>'
            f'<polyline points="{top[0]:.1f},{top[1]:.1f} {pull:.1f},{y:.1f} {bot[0]:.1f},{bot[1]:.1f}" fill="none" stroke="#EEE" stroke-width="2"/>')

def arrow_prop(x, y, ang=0.0):
    return (f'<g transform="rotate({ang:.1f} {x:.1f} {y:.1f})"><line x1="{x-40:.1f}" y1="{y:.1f}" x2="{x+20:.1f}" y2="{y:.1f}" stroke="#7A5A30" stroke-width="4"/>'
            f'<polygon points="{x+20:.1f},{y-6:.1f} {x+34:.1f},{y:.1f} {x+20:.1f},{y+6:.1f}" fill="#9AA0AD"/></g>')

def slime(x, y, s=1.0, t=0.0, phase=0.0):
    b = abs(math.sin(t*3 + phase)); h = 46*s*(1 - 0.18*(1 - b)); w = 50*s*(1 + 0.12*(1 - b)); yy = y - 30*b*s
    return (M.shadow(x, y, 30*b*s, 0.8*s) + f'<rect x="{x-w/2:.1f}" y="{yy-h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{8*s:.1f}" fill="#7BD957" opacity="0.92"/>'
            f'<rect x="{x-w/2+8*s:.1f}" y="{yy-h+8*s:.1f}" width="{w-16*s:.1f}" height="{h-16*s:.1f}" rx="{5*s:.1f}" fill="#9BEA79"/>')

def dragon(x, y, s=1.0, t=0.0):
    f = math.sin(t*4)*0.6
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})" opacity="0.85">'
            f'<path d="M-60,0 Q0,-10 60,0 Q80,6 96,-6 L110,-2 Q96,10 70,10 Q0,18 -60,8 Q-90,10 -120,30 Q-96,6 -60,0 Z" fill="#2A2238"/>'
            f'<path d="M-10,0 Q{-40},{-80*f - 20:.1f} {-90},{-60*f - 40:.1f} Q-40,{-10:.1f} 10,0 Z" fill="#2A2238"/>'
            f'<path d="M10,0 Q{40},{-80*f - 20:.1f} {90},{-60*f - 40:.1f} Q40,{-10:.1f} 30,4 Z" fill="#2A2238"/></g>')

# ---------------------------------------------------------------- the glitch's duplicates and the giant
def ghost(pose, x, y, ground=None, scale=SC, rot=0.0, flip=False, alpha=0.8, t=0.0):
    jit = 2*math.sin(t*37 + x) if t else 0
    return f'<g opacity="{alpha:.2f}">' + actor(pose, x + jit, y, "ghost", ground=ground, scale=scale, rot=rot, flip=flip) + '</g>'

GIANT_PATCHES = [(0.0, -150), (-20, -190), (24, -120), (-8, -80), (10, -210), (0, -230)]
def giant(x, y, s, pose="front", t=0.0, alpha=0.9, shatter=0.0):
    """Huge hollow gray figure stitched from deleted episode files, flickering."""
    if shatter >= 1: return ""
    g = f'<g opacity="{alpha*(1 - shatter):.2f}">' + draw_stickman(pose, x, y, s, who="ghost") + '</g>'
    P = POSES[pose] if isinstance(pose, str) else pose
    pts = [P[1], P[2], P[3], P[4], P[5][0], P[6][0], P[7][0], P[8][0], P[5][1], P[6][1]]
    for k, (px, py) in enumerate(pts):
        fl = 0.5 + 0.5*math.sin(t*9 + k*1.7)
        if fl > 0.25: g += file_icon(x + px*s, y + py*s, 0.45*s/2.5, "dim", alpha=0.55*fl*(1 - shatter))
    return g

_thumbs = {}
def scene_frame(x, y, w, h, name, alpha=1.0, glow=0.0):
    """A small framed still of an earlier world (embedded image)."""
    if name not in _thumbs:
        for d in ("bg", "ch1/bg"):
            p = os.path.join(ROOT, d, f"{name}.png")
            if os.path.exists(p): break
        im = Image.open(p).convert("RGB").resize((240, 135)); buf = io.BytesIO(); im.save(buf, "PNG")
        _thumbs[name] = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    g = f'<g opacity="{alpha:.2f}">'
    if glow: g += f'<rect x="{x-w/2-10:.1f}" y="{y-h/2-10:.1f}" width="{w+20:.1f}" height="{h+20:.1f}" rx="10" fill="#FFF1B0" opacity="{0.35*glow:.2f}"/>'
    g += (f'<image x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" href="{_thumbs[name]}" preserveAspectRatio="none"/>'
          f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="#FFFFFF" stroke-width="3"/>')
    return g + '</g>'

def dust(x, y, t, t0, n=14, col="#A9AAB3"):
    if t < t0: return ""
    u = t - t0; r = np.random.default_rng(int(x*7 + y)); g = ""
    for k in range(n):
        a = r.uniform(0, 2*math.pi); sp = r.uniform(40, 140)
        g += f'<rect x="{x + sp*u*math.cos(a):.1f}" y="{y + sp*u*math.sin(a) + 120*u*u:.1f}" width="6" height="6" fill="{col}" opacity="{max(0, 1 - u*1.2):.2f}"/>'
    return g
