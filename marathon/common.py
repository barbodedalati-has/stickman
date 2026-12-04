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

# ================================================================ THE MARATHON's own look (nothing from Parkour)
MPAL = {"turf": ("#A6E05B", "#D9A066", "#A8743F"), "basalt": ("#5B4762", "#41324A", "#2A2130"),
        "court": ("#D8D2B8", "#BDB69A", "#948D70"), "brick": ("#EFE3C4", "#DCCB9F", "#A8925E"), "slate": ("#93A889", "#7A8C6E", "#5B6B52")}
def mblock(x, y, kind="turf", size=BS, w=None, h=None, alpha=1.0):
    top, body, edge = MPAL[kind]; bw = w or size; bh = h or size; r = 8 if kind in ("turf", "court") else 4
    g = (f'<g opacity="{alpha:.3f}"><rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{r}" fill="{body}"/>'
         f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{min(bh, size*0.3):.1f}" rx="{r}" fill="{top}"/>')
    if kind == "brick":
        for k in range(1, 3): g += f'<line x1="{x+3:.1f}" y1="{y + k*bh/3:.1f}" x2="{x+bw-3:.1f}" y2="{y + k*bh/3:.1f}" stroke="{edge}" stroke-width="2" opacity="0.6"/>'
    return g + f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{r}" fill="none" stroke="{edge}" stroke-width="2"/></g>'

def mground(x0, x1, top=GROUND, kind="turf"):
    """A continuous rounded ground strip (not a grid of blocks)."""
    a, b, e = MPAL[kind]
    return (f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="{H - top + 20}" fill="{b}"/>'
            f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="16" rx="8" fill="{a}"/>'
            f'<line x1="{x0}" y1="{top + 16}" x2="{x1}" y2="{top + 16}" stroke="{e}" stroke-width="3"/>')

def note_pad(x, y, col, glow=0.0, alpha=1.0, r=30):
    """A round chime pad that rings when stepped on (The Marathon's take on musical blocks)."""
    g = f'<g opacity="{alpha:.3f}">'
    if glow > 0: g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 16*glow:.1f}" fill="{col}" opacity="{0.35*glow:.2f}"/>'
    g += (f'<ellipse cx="{x:.1f}" cy="{y + 6:.1f}" rx="{r:.1f}" ry="{r*0.45:.1f}" fill="#2B2A36"/>'
          f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r*0.45:.1f}" fill="{col}"/>'
          f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r*0.55:.1f}" ry="{r*0.22:.1f}" fill="#FFFFFF" opacity="{0.35 + 0.5*glow:.2f}"/>')
    return g + '</g>'
PAD_COLS = ["#FF6FB5", "#FFB347", "#FFE45C", "#7BE07B", "#58D5FF", "#A88BFF", "#FF8FD1"]

# ---------------------------------------------------------------- magma world with basalt tiles
MAGMA = 610; TILES = [300, 440, 580, 720, 860, 1000]; TCAP = 14
TLEAVE = {}
def magma_sea(t, top=MAGMA):
    pts = " ".join(f"{x:.0f},{top + 5*math.sin(x/55 + t*1.8) + 3*math.sin(x/19 - t*2.7):.1f}" for x in range(-20, 1320, 20))
    g = (f'<polygon points="-20,{H+20} {pts} 1320,{H+20}" fill="#B42E8C"/>'
         f'<polyline points="{pts}" fill="none" stroke="#FF8FE0" stroke-width="5" opacity="0.9"/>')
    for i in range(12):
        ph = (t*0.5 + i*0.41) % 1.0; bx = (i*113 + 60) % 1280; by = top + 34 + (i*41) % 70
        g += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{3 + 9*ph:.1f}" fill="#FF8FE0" opacity="{(1-ph)*0.7:.2f}"/>'
    return g

def tile_y(i, t, stepped, rate=30):
    """Tiles only dip (at most TCAP) while occupied; they sink once their last rider has left."""
    ts = stepped.get(i); bob = 2*math.sin(t*2.1 + i)
    if ts is None or t < ts + 0.25: return GROUND + bob
    dip = lambda tt: min(TCAP, rate*(tt - ts - 0.25))
    lv = TLEAVE.get(i)
    if lv is None or t < lv: return GROUND + dip(t)
    return GROUND + dip(lv) + 70*(t - lv) + 90*(t - lv)**2

def hex_tile(x, y, alpha=1.0):
    w, h = 50, 22
    pts = f"{x-w},{y+h/2} {x-w*0.6},{y-0.0} {x+w*0.6},{y-0.0} {x+w},{y+h/2} {x+w*0.6},{y+h} {x-w*0.6},{y+h}"
    return (f'<g opacity="{alpha:.2f}"><polygon points="{pts}" fill="#5B4762" stroke="#2A2130" stroke-width="3"/>'
            f'<rect x="{x-w*0.6:.1f}" y="{y+h:.1f}" width="{w*1.2:.1f}" height="50" fill="#41324A"/></g>')

def tiles(t, stepped, rate=30, only=None):
    g = ""
    for i, x in enumerate(TILES):
        if only is not None and i not in only: continue
        y = tile_y(i, t, stepped, rate)
        if y < MAGMA + 40: g += hex_tile(x, y)
    return g

def ledges():
    return mground(-40, 200, kind="basalt") + mground(1100, 1320, kind="basalt")

def magma_scene(t, stepped=None, leave=None, only=None):
    TLEAVE.clear(); TLEAVE.update(leave or {})
    return tiles(t, stepped or {}, only=only) + magma_sea(t) + ledges()

def tplan(paths):
    st = {}; lv = {}
    for t0, path, hop, rest in paths:
        tt = t0
        for a, b in zip(path, path[1:]):
            if a in TILES: lv[TILES.index(a)] = max(lv.get(TILES.index(a), -1e9), tt + 0.06)
            if b in TILES: st[TILES.index(b)] = min(st.get(TILES.index(b), 1e9), tt + 0.06 + hop)
            tt += 0.06 + hop + rest
    TLEAVE.clear(); TLEAVE.update(lv); return st

def thopper(t, t0, path, hop, rest, height, stepped, rate=30):
    def sy(x, tt): return tile_y(TILES.index(x), tt, stepped, rate) if x in TILES else GROUND
    tt = t0
    if t < t0: return M.idle("side", t, seed=t0), path[0], sy(path[0], t), GROUND
    for a, b in zip(path, path[1:]):
        j = M.jump(t, tt, a, b, sy(a, tt), sy(b, tt + 0.06 + hop), air=hop, height=height, wind=0.06, settle=rest)
        if j:
            pose, x, y = j
            return pose, x, y, (sy(b, t) if abs(x - b) < 50 else (sy(a, t) if abs(x - a) < 50 else None))
        tt += 0.06 + hop + rest
    return M.idle("side", t), path[-1], sy(path[-1], t), sy(path[-1], t)

# ---------------------------------------------------------------- house, chapter cards, pile, credits
def m_house(x, base, n_visible=99):
    walls = [(c, r) for r in range(3) for c in range(4)]; roof = [(c, 3) for c in range(-1, 5)] + [(c, 4) for c in range(0, 4)] + [(c, 5) for c in range(1, 3)]
    g = ""; b = 34
    for k, (c, r) in enumerate(walls + roof):
        if k >= n_visible: break
        g += mblock(x - 2*b + c*b, base - (r + 1)*b, "brick" if r < 3 else "slate", size=b)
    if n_visible >= len(walls):
        g += f'<rect x="{x-12}" y="{base-50}" width="24" height="50" rx="10" fill="#6A5A48"/><rect x="{x+28}" y="{base-80}" width="22" height="22" fill="#FFF3C4"/>'
    return g

def m_card(label, title, who="orange"):
    """Chapter card: a desktop window that opens, with the chapter title as its file name."""
    def fn(t):
        o = ease(seg(t, 0.2, 0.7))*(1 - seg(t, 4.3, 4.9)); w, h = 760*o + 40, 300*o + 20; x, y = W/2 - w/2, H/2 - h/2
        ov = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14" fill="#1C1E28" stroke="#5A6070" stroke-width="3"/>'
              f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="34" rx="14" fill="#3B3F4C"/>')
        for k, c in enumerate(("#F2C200", "#2DB84C", "#9AA0AD")): ov += f'<circle cx="{x + 22 + k*22:.1f}" cy="{y + 17:.1f}" r="7" fill="{c}" opacity="{o:.2f}"/>'
        ov += svg_text(W/2, H/2 - 30, label, 28, "#9AA0AD", opacity=o, weight="normal") + svg_text(W/2, H/2 + 40, title, 62, opacity=o)
        ov += file_icon(W/2 - 330, H/2 + 10, 1.0, "saved" if t > 2.0 else "plain", alpha=o, glow=0.5*o)
        ov += glitch_bars(t, 0.6*math.exp(-t*3))
        x2 = -80 + 300*t
        ov += actor(M.run_at(x2 + 80, 0.45), x2, H - 70, who, scale=0.45)
        return compose(None, ov, black=True)
    return fn

MPILE = [("red", 620, 0, True, 3), ("green", 690, 14, False, -5), ("purple", 580, 26, False, 6), ("yellow", 655, 40, True, -3),
         ("blue", 610, 54, False, 4), ("orange", 660, 68, True, -2)]
def m_pile(t, t_land=0.3, scale=SC):
    """Everyone dogpiles next to the folder; Red ends up at the very bottom."""
    g = ""
    for k, (who, x, h, up, tilt) in enumerate(MPILE):
        tl = t_land + k*0.16; fy = GROUND - h
        if t < tl:
            u = clamp(1 - (tl - t)/0.8); y = lerp(-220, fy - 90*scale, u*u)
            g += actor("fall", x, y + 110*scale, who, scale=scale, rot=(-90 if up else 90)*u)
        else: g += lying(x, fy, who, scale=scale, face_up=up, pose="fall" if who != "red" else "side", tilt=tilt)
    return g

def m_credits(dur):
    """End credits as a file browser: each cast member is a saved file."""
    names = [("orange", "Orange"), ("green", "Green"), ("yellow", "Yellow"), ("red", "Red"), ("purple", "Purple"), ("blue", "Blue")]
    def fn(t):
        ov = (f'<rect x="140" y="70" width="1000" height="560" rx="16" fill="#1C1E28" stroke="#5A6070" stroke-width="3"/>'
              f'<rect x="140" y="70" width="1000" height="40" rx="16" fill="#3B3F4C"/>' + svg_text(640, 98, "ALL EPISODES / The Marathon / cast", 20, "#BFC4D0", weight="normal"))
        for k, (who, label) in enumerate(names):
            tk = 0.6 + k*0.5; a = ease(seg(t, tk, tk + 0.3))
            x = 260 + (k % 3)*380; y = 230 + (k // 3)*190
            ov += file_icon(x - 60, y, 1.1, "saved", alpha=a, glow=0.4*a)
            ov += actor(M.idle(lerp_pose("front", "wave", 0.5 + 0.5*math.sin(t*4 + k)), t, seed=k), x + 40, y + 60, who, scale=0.42) if a > 0.5 else ""
            ov += svg_text(x - 10, y + 80, label, 26, opacity=a)
        pa = ease(seg(t, 4.0, 4.4))
        ov += pig(640, 600, t, 0.6) + svg_text(760, 594, "and the pig", 22, "#BFC4D0", opacity=pa, weight="normal") if pa > 0 else ""
        e = ease(seg(t, 7.0, 7.6))
        if e > 0:
            ov += f'<rect width="{W}" height="{H}" fill="#05050A" opacity="{0.85*e:.2f}"/>'
            ov += svg_text(640, 330, "No pigs were harmed.", 34, "#BFBFBF", opacity=e, weight="normal")
            ov += svg_text(640, 380, "No episodes were lost.", 34, "#BFBFBF", opacity=ease(seg(t, 8.0, 8.6)), weight="normal")
            ov += svg_text(640, 470, "THE END", 60, opacity=ease(seg(t, 9.5, 10.2)))
        return compose(None, ov, black=True, fade=1 - seg(t, dur - 1.0, dur))
    return fn
