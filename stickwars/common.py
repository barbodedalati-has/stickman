"""STICK WARS: THE POWER CLASH - hand-animated look + powers + arena.

Animation style (so it reads as drawn animation, not smooth interpolation):
  * on twos: every shot is sampled at 15 poses/sec and each pose is held for 2 frames
  * line boil: joints wobble a pixel or so on every new drawing
  * smears: fast movers leave fading after-images of their previous drawings
  * hit-stop + impact frames: the action freezes for a beat on big hits, with an inverted flash
  * camera punches / shakes / slight dutch tilt on impacts
"""
import math, os
import numpy as np
from PIL import Image, ImageOps
from engine import *
from stickman import POSES, draw_stickman
import motion as M

def vo(ch, key): return f"stickwars/audio/{ch}/vo/{key}.wav"
DRAW_FPS = 15
FRAME = [0]

# ---------------------------------------------------------------- the hand-drawn layer
def boil(pose, who, amt=1.3):
    """Tiny per-drawing wobble on every joint (classic 'line boil')."""
    P = POSES[pose] if isinstance(pose, str) else pose
    r = np.random.default_rng(FRAME[0]*31 + sum(ord(c) for c in who))
    j = lambda p: (p[0] + r.uniform(-amt, amt), p[1] + r.uniform(-amt, amt))
    return (P[0], j(P[1]), j(P[2]), j(P[3]), j(P[4]), [j(p) for p in P[5]], [j(p) for p in P[6]], [j(p) for p in P[7]], [j(p) for p in P[8]])

def fighter(pose, x, y, who, ground=None, scale=SC, rot=0.0, flip=False, alpha=1.0):
    g = actor(boil(pose, who), x, y, who, ground=ground, scale=scale, rot=rot, flip=flip)
    return g if alpha >= 1 else f'<g opacity="{alpha:.2f}">{g}</g>'

def smear(states, who, scale=SC, flip=False):
    """After-images: states = [(pose, x, y, rot), ...] oldest first, drawn faint behind the current drawing."""
    g = ""
    for k, (p, x, y, rot) in enumerate(states):
        a = 0.12 + 0.14*k
        g += f'<g opacity="{a:.2f}">' + actor(p, x, y, who, scale=scale, rot=rot, flip=flip) + '</g>'
    return g

def twos(fn, impacts=(), hold=0.13, tilt=None):
    """Wrap a shot: sample on twos, apply hit-stops + impact frames + optional dutch tilt."""
    def g(t):
        te = t
        for ti in sorted(impacts):
            if t >= ti: te -= min(hold, t - ti)
        tq = math.floor(te*DRAW_FPS)/DRAW_FPS; FRAME[0] = int(math.floor(t*DRAW_FPS))
        img = fn(tq)
        for ti in impacts:
            if ti <= t < ti + 0.067: img = ImageOps.invert(img)                 # 2-frame inverted impact frame
            elif ti + 0.067 <= t < ti + hold: img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), 0.55)
        if tilt:
            a = tilt(t)
            if abs(a) > 0.05:
                w, h = img.size; img = img.rotate(a, resample=Image.BICUBIC).resize((int(w*1.06), int(h*1.06)))
                img = img.crop(((img.width - w)//2, (img.height - h)//2, (img.width - w)//2 + w, (img.height - h)//2 + h))
        return img
    return g

def kick_tilt(times, amp=4.0):
    return lambda t: sum(amp*math.exp(-(t - ti)*6)*math.sin((t - ti)*25) for ti in times if t >= ti)

# ---------------------------------------------------------------- the arena
AY = 540   # arena floor
def arena(t, broken=0.0, gate_shut=1.0, pillars=(260, 520, 980), cracks=0.0, chunk_seed=3):
    """Floating stone arena; broken 0..1 splits it into drifting chunks."""
    g = ""
    # gate in the back, centre
    gx = 640; gw = 300
    g += f'<rect x="{gx - gw/2 - 40}" y="{AY - 330}" width="{gw + 80}" height="330" fill="#5A4E58"/>'
    g += f'<path d="M{gx - gw/2},{AY} V{AY - 250} Q{gx},{AY - 360} {gx + gw/2},{AY - 250} V{AY} Z" fill="#2A2028"/>'
    doors = gw/2*gate_shut
    g += f'<rect x="{gx - gw/2}" y="{AY - 260}" width="{doors:.1f}" height="260" fill="#7A6A72" stroke="#3A3036" stroke-width="4"/>'
    g += f'<rect x="{gx + gw/2 - doors:.1f}" y="{AY - 260}" width="{doors:.1f}" height="260" fill="#7A6A72" stroke="#3A3036" stroke-width="4"/>'
    r = np.random.default_rng(chunk_seed)
    xs = list(range(40, 1260, 120))
    for k, x in enumerate(xs):
        dx = (x - 640)/640; dy = r.uniform(-1, 1)
        ox, oy, rot = 60*broken*dx, (40 + 80*abs(dy))*broken*(1 if k % 2 else -0.6), 12*broken*dy
        top = AY + oy + 4*broken*math.sin(t*1.5 + k)
        g += (f'<g transform="rotate({rot:.1f} {x + 60 + ox:.1f} {top:.1f})">'
              f'<rect x="{x + ox:.1f}" y="{top:.1f}" width="120" height="26" fill="#A79A8C"/>'
              f'<polygon points="{x + ox:.1f},{top + 26:.1f} {x + 120 + ox:.1f},{top + 26:.1f} {x + 90 + ox:.1f},{top + 110 + 30*(k % 3):.1f} {x + 30 + ox:.1f},{top + 90:.1f}" fill="#6E6058"/>'
              f'<line x1="{x + ox:.1f}" y1="{top:.1f}" x2="{x + 120 + ox:.1f}" y2="{top:.1f}" stroke="#D2C6B6" stroke-width="4"/></g>')
    for px in pillars:
        if broken > 0.5: continue
        g += f'<rect x="{px - 26}" y="{AY - 220}" width="52" height="220" fill="#B8AC9C" stroke="#7A6E60" stroke-width="3"/>'
        g += f'<rect x="{px - 36}" y="{AY - 236}" width="72" height="20" fill="#CFC3B2"/><rect x="{px - 36}" y="{AY - 14}" width="72" height="14" fill="#CFC3B2"/>'
    if cracks > 0:
        for k in range(10):
            a = k*0.63; L = 60 + 420*cracks
            pts = [(640, AY + 2)]
            for j in range(5): pts.append((640 + L*(j + 1)/5*math.cos(a)*1.6, AY + 2 + 6*math.sin(j*2 + k)))
            g += f'<polyline points="{" ".join(f"{a2:.1f},{b2:.1f}" for a2, b2 in pts)}" fill="none" stroke="#2A2028" stroke-width="3"/>'
    return g

def pillar_broken(px):
    return (f'<rect x="{px - 26}" y="{AY - 120}" width="52" height="120" fill="#B8AC9C" stroke="#7A6E60" stroke-width="3"/>'
            f'<polygon points="{px - 26},{AY - 120} {px - 10},{AY - 150} {px + 4},{AY - 128} {px + 26},{AY - 140} {px + 26},{AY - 120}" fill="#B8AC9C"/>')

# ---------------------------------------------------------------- generic VFX
def glow_circle(x, y, r, col, a=0.5, layers=5):
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*(1 + k*0.35):.1f}" fill="{col}" opacity="{a*(1 - k/layers)/2:.2f}"/>' for k in range(layers))

def speed_radial(cx, cy, t, n=48, col="#FFFFFF", a=0.5):
    r = np.random.default_rng(FRAME[0]); g = ""
    for k in range(n):
        ang = r.uniform(0, 2*math.pi); r0 = r.uniform(260, 420); r1 = r0 + r.uniform(300, 700); w = r.uniform(2, 7)
        g += f'<line x1="{cx + r0*math.cos(ang):.0f}" y1="{cy + r0*math.sin(ang):.0f}" x2="{cx + r1*math.cos(ang):.0f}" y2="{cy + r1*math.sin(ang):.0f}" stroke="{col}" stroke-width="{w:.1f}" opacity="{a:.2f}"/>'
    return g

def explosion(x, y, t, t0, size=1.0, cols=("#FFFFFF", "#FFE27A", "#FF9A3B")):
    if t < t0: return ""
    u = t - t0; g = ""
    if u < 0.6:
        g += f'<circle cx="{x}" cy="{y}" r="{(30 + 260*u)*size:.1f}" fill="none" stroke="#FFFFFF" stroke-width="{max(1, 14*(1 - u/0.6)):.1f}" opacity="{1 - u/0.6:.2f}"/>'
    for k, c in enumerate(cols):
        r = (40 + 90*k)*size*min(1, u*6)*(1 - 0.5*min(1, u)); a = max(0, 1 - u*1.6)
        g += f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{c}" opacity="{a*(0.9 - 0.25*k):.2f}"/>'
    rr = np.random.default_rng(int(x + y))
    for k in range(16):
        a = rr.uniform(0, 2*math.pi); sp = rr.uniform(200, 520)*size
        g += f'<line x1="{x + sp*u*math.cos(a):.1f}" y1="{y + sp*u*math.sin(a):.1f}" x2="{x + sp*u*1.25*math.cos(a):.1f}" y2="{y + sp*u*1.25*math.sin(a):.1f}" stroke="#FFE27A" stroke-width="4" opacity="{max(0, 1 - u*1.4):.2f}"/>'
    for k in range(6):
        a = k*1.05; d = 90*size*min(1, u*2)
        g += f'<circle cx="{x + d*math.cos(a):.1f}" cy="{y + d*math.sin(a) - 40*u:.1f}" r="{(30 + 40*u)*size:.1f}" fill="#8A7A80" opacity="{max(0, 0.5 - u*0.5):.2f}"/>'
    return g

def puff(x, y, t, t0, col="#D8D8E8"):
    if not (t0 <= t < t0 + 0.6): return ""
    u = (t - t0)/0.6; g = ""
    for k in range(7):
        a = k*0.9; d = 40*u
        g += f'<circle cx="{x + d*math.cos(a):.1f}" cy="{y - 110 + d*math.sin(a):.1f}" r="{18 + 30*u:.1f}" fill="{col}" opacity="{0.85*(1 - u):.2f}"/>'
    return g

def sparks(x, y, t, t0, n=12, col="#FFE27A"):
    if not (t0 <= t < t0 + 0.5): return ""
    u = (t - t0)/0.5; r = np.random.default_rng(int(x*3 + y)); g = ""
    for k in range(n):
        a = r.uniform(0, 2*math.pi); s = r.uniform(80, 220)
        g += f'<line x1="{x + s*u*math.cos(a):.1f}" y1="{y + s*u*math.sin(a):.1f}" x2="{x + s*(u + 0.1)*math.cos(a):.1f}" y2="{y + s*(u + 0.1)*math.sin(a):.1f}" stroke="{col}" stroke-width="3" opacity="{1 - u:.2f}"/>'
    return g

def dust(x, y, t, t0, w=1.0):
    if not (t0 <= t < t0 + 0.9): return ""
    u = (t - t0)/0.9
    return "".join(f'<ellipse cx="{x + s*70*w*u:.1f}" cy="{y - 10 - 10*u:.1f}" rx="{(20 + 40*u)*w:.1f}" ry="{(10 + 16*u)*w:.1f}" fill="#C8B8A8" opacity="{0.6*(1 - u):.2f}"/>' for s in (-1, 1))

# ---------------------------------------------------------------- powers
CYAN, CORE = "#7FF3FF", "#FFFFFF"
def charge_orb(x, y, t, power=1.0):
    """Red's Spirit Cannon charging between cupped hands: pale-cyan light, sparks spiralling in."""
    r = 10 + 34*power + 3*math.sin(t*40)
    g = glow_circle(x, y, r, CYAN, 0.9) + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*0.6:.1f}" fill="{CORE}"/>'
    for k in range(8):
        a = t*6 + k*0.785; d = r*2.6*(1 - ((t*2 + k*0.13) % 1))
        g += f'<circle cx="{x + d*math.cos(a):.1f}" cy="{y + d*math.sin(a):.1f}" r="3" fill="{CYAN}"/>'
    return g

def beam(x0, y, x1, t, width=40, cols=(CYAN, CORE), tip=True):
    """Energy beam from x0 to x1 at height y, with a flickering jagged edge."""
    if abs(x1 - x0) < 2: return ""
    d = 1 if x1 > x0 else -1; r = np.random.default_rng(FRAME[0] + int(y)); g = ""
    for k, (w, c, a) in enumerate(((width*1.8, cols[0], 0.35), (width, cols[0], 0.9), (width*0.45, cols[1], 1.0))):
        top = " ".join(f"{x0 + d*s:.0f},{y - w/2 + r.uniform(-3, 3):.0f}" for s in range(0, int(abs(x1 - x0)) + 1, 40))
        bot = " ".join(f"{x0 + d*s:.0f},{y + w/2 + r.uniform(-3, 3):.0f}" for s in range(int(abs(x1 - x0)), -1, -40))
        g += f'<polygon points="{top} {bot}" fill="{c}" opacity="{a}"/>'
    if tip: g += glow_circle(x1, y, width*0.9, cols[0], 0.9) + f'<circle cx="{x1:.1f}" cy="{y:.1f}" r="{width*0.55:.1f}" fill="{cols[1]}"/>'
    return g

def sword(x, y, ang, s=SC, glow=0.0):
    """Yellow's blade held at (x, y) pointing at angle ang (deg)."""
    L = 120*s; c, si = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    g = ""
    if glow: g += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + L*c:.1f}" y2="{y + L*si:.1f}" stroke="#FFF1A8" stroke-width="{18*s:.1f}" opacity="{0.4*glow:.2f}" stroke-linecap="round"/>'
    g += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + L*c:.1f}" y2="{y + L*si:.1f}" stroke="#E8EEF4" stroke-width="{7*s:.1f}" stroke-linecap="round"/>'
    g += f'<line x1="{x - 14*s*si:.1f}" y1="{y + 14*s*c:.1f}" x2="{x + 14*s*si:.1f}" y2="{y - 14*s*c:.1f}" stroke="#C9971E" stroke-width="{6*s:.1f}" stroke-linecap="round"/>'
    return g

def crescent(x, y, r, ang=0.0, alpha=1.0, col="#FFE76A"):
    """A glowing crescent slash wave flying along its own facing."""
    a = math.radians(ang); g = f'<g opacity="{alpha:.2f}" transform="rotate({ang:.1f} {x:.1f} {y:.1f})">'
    g += (f'<path d="M{x:.1f},{y - r:.1f} Q{x + r*1.3:.1f},{y:.1f} {x:.1f},{y + r:.1f} Q{x + r*0.55:.1f},{y:.1f} {x:.1f},{y - r:.1f} Z" fill="{col}" opacity="0.5"/>'
          f'<path d="M{x:.1f},{y - r*0.85:.1f} Q{x + r*1.05:.1f},{y:.1f} {x:.1f},{y + r*0.85:.1f} Q{x + r*0.6:.1f},{y:.1f} {x:.1f},{y - r*0.85:.1f} Z" fill="#FFFFFF"/>')
    return g + '</g>'

def stretch_arm(sx, sy, tx, ty, t, wob=1.0, col="#2DB84C", s=SC):
    """Green's elastic arm from the shoulder to a target, wobbling like rubber."""
    mx, my = (sx + tx)/2, (sy + ty)/2 - 30*wob*math.sin(t*14)
    return (f'<path d="M{sx:.1f},{sy:.1f} Q{mx:.1f},{my:.1f} {tx:.1f},{ty:.1f}" fill="none" stroke="{col}" stroke-width="{10*s:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{9*s:.1f}" fill="{col}"/>')

ELEM = {"fire": "#FF8A2A", "water": "#2FC3D6", "earth": "#9A6A3A", "air": "#F4F6FA"}
def hand_glow(x, y, kind, power=1.0): return glow_circle(x, y, 10 + 8*power, ELEM[kind], 0.8, 4)

def fire_ribbon(x0, y0, x1, y1, t, prog=1.0):
    pts = []
    for k in range(21):
        u = k/20*prog; pts.append((lerp(x0, x1, u), lerp(y0, y1, u) + 26*math.sin(u*12 + t*18)))
    P = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    return (f'<polyline points="{P}" fill="none" stroke="#FF5A1F" stroke-width="34" stroke-linecap="round" opacity="0.55"/>'
            f'<polyline points="{P}" fill="none" stroke="#FFB43B" stroke-width="18" stroke-linecap="round"/>'
            f'<polyline points="{P}" fill="none" stroke="#FFF2B0" stroke-width="6" stroke-linecap="round"/>')

def water_wave(x, base, h, t, w=420):
    top = " ".join(f"{x + k*w/20:.1f},{base - h*math.sin(math.pi*k/20)**1.2 - 10*math.sin(k + t*8):.1f}" for k in range(21))
    curl = f'<path d="M{x + w*0.55:.1f},{base - h:.1f} q{60},{-30} {50},{40}" fill="none" stroke="#E9FBFF" stroke-width="10" stroke-linecap="round"/>'
    return f'<polygon points="{x},{base} {top} {x + w},{base}" fill="#2FC3D6" opacity="0.85"/>' + curl + f'<polyline points="{top}" fill="none" stroke="#B8F4FF" stroke-width="6"/>'

def earth_column(x, base, h, w=90):
    return (f'<polygon points="{x - w/2},{base} {x - w/2 + 8},{base - h} {x + w/2 - 8},{base - h} {x + w/2},{base}" fill="#9A6A3A" stroke="#5E3E1E" stroke-width="4"/>'
            f'<rect x="{x - w/2 + 8}" y="{base - h:.1f}" width="{w - 16}" height="14" fill="#B58554"/>')

def tornado(x, base, t, h=520, w=260, alpha=1.0):
    g = f'<g opacity="{alpha:.2f}">'
    for k in range(14):
        u = k/13; y = base - u*h; rw = 40 + w*u
        g += f'<ellipse cx="{x + 30*math.sin(t*4 + u*5):.1f}" cy="{y:.1f}" rx="{rw:.1f}" ry="{14 + 10*u:.1f}" fill="none" stroke="#E6E8F0" stroke-width="{6 - 3*u:.1f}" opacity="{0.6 + 0.3*math.sin(t*9 + k):.2f}"/>'
    return g + '</g>'

AURA = {1: ("#FFFFFF", "#FFE27A"), 2: ("#FFD23F", "#FFF6C8"), 3: ("#B3122E", "#FF5A5A"), 4: ("#FFFFFF", "#FFFFFF")}
def aura(x, y, form, t, s=SC, power=1.0):
    """Black's aura: flickering flame spikes around the body (form 1 white, 2 gold, 3 deep red, 4 blinding)."""
    c1, c2 = AURA[form]; cx, cy = x, y - 115*s; r = np.random.default_rng(FRAME[0] + form); g = ""
    for layer, (col, sc_, a) in enumerate(((c1, 1.25, 0.35), (c2, 1.0, 0.6))):
        pts = []
        for k in range(28):
            ang = k*2*math.pi/28; spike = (1.4 if k % 2 == 0 else 1.0)*(1 + r.uniform(-0.1, 0.25))
            rx, ry = 75*s*sc_*spike*power, 150*s*sc_*spike*power
            pts.append((cx + rx*math.sin(ang), cy - ry*math.cos(ang) - (30*s if math.cos(ang) > 0.3 else 0)))
        g += f'<polygon points="{" ".join(f"{a2:.1f},{b2:.1f}" for a2, b2 in pts)}" fill="{col}" opacity="{a}"/>'
    if form == 4: g = glow_circle(cx, cy, 160*s*power, "#FFFFFF", 0.9, 6) + g + f'<ellipse cx="{cx}" cy="{cy - 170*s}" rx="{60*s}" ry="{14*s}" fill="none" stroke="#FFF6C8" stroke-width="5"/>'
    return g

def chime_ring(x, y, t, t0):
    if not (t0 <= t < t0 + 0.8): return ""
    u = (t - t0)/0.8
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{12 + 50*u:.1f}" fill="none" stroke="#FFF6C8" stroke-width="4" opacity="{1 - u:.2f}"/>'

def sw_card(label, title, who="red"):
    """Chapter card: brush-stroke banner with the chapter title (Stick Wars style)."""
    def fn(t):
        o = ease(seg(t, 0.15, 0.6))*(1 - seg(t, 4.3, 4.9)); ov = f'<rect width="{W}" height="{H}" fill="#0C0A10"/>'
        w = 1100*o
        ov += f'<path d="M{640 - w/2:.1f},{320} L{640 + w/2:.1f},{300} L{640 + w/2 - 20:.1f},{420} L{640 - w/2 + 30:.1f},{440} Z" fill="#B3122E" opacity="{0.9*o:.2f}"/>'
        ov += svg_text(640, 300, label, 30, "#D8D2C8", opacity=o, weight="normal") + svg_text(640, 395, title, 70, "#FFFFFF", opacity=o)
        ov += speed_radial(640, 370, t, n=24, a=0.18*o)
        x = 1360 - 340*t
        ov += fighter(M.run_at(1400 - x, 0.45), x, 640, who, scale=0.45, flip=True)
        return compose(None, ov, black=True)
    return fn

def hand(pose, x, y, s=SC, flip=False, side="R"):
    P = POSES[pose] if isinstance(pose, str) else pose
    hx, hy = (P[6] if side == "R" else P[5])[1]
    return (x - hx*s if flip else x + hx*s), y + hy*s

def shoulder(pose, x, y, s=SC, flip=False):
    P = POSES[pose] if isinstance(pose, str) else pose
    return (x - P[3][0]*s if flip else x + P[3][0]*s), y + P[3][1]*s

def knock(t, t0, x0, dx, y0=AY, h=90, dur=0.5):
    """Knock-back arc: (x, y, rot) during [t0, t0+dur], then landed."""
    u = clamp((t - t0)/dur)
    return x0 + dx*easeout(u), y0 - h*4*u*(1 - u), (-1 if dx < 0 else 1)*200*u
