"""LOCKED stickman design (v1). Import draw_stickman() for every scene; do not restyle."""
import math

# ---- LOCKED SPEC -----------------------------------------------------------
RED   = "#E0262B"   # body, head, limbs (the ONE body colour)
BLUE  = "#1F5FD1"   # cap (the ONE accessory)
R     = 24          # head radius = 1 unit (all proportions derive from this)
STROKE = 10         # limb/torso stroke width (≈0.42 R), round caps + joins
# Neutral pose, feet at y=0, y grows downward (SVG). Height ≈ 10.7 R incl. cap.
# ---------------------------------------------------------------------------

POSES = {
 # name: (facing, head, neck, shoulder, hip, [elbowL, handL], [elbowR, handR], [kneeL, footL], [kneeR, footR])
 "front": ("front", (0,-230),(0,-206),(0,-185),(0,-110), [(-28,-150),(-38,-112)], [(28,-150),(38,-112)], [(-16,-55),(-26,0)], [(16,-55),(26,0)]),
 "3q":    ("3q",    (2,-230),(2,-206),(2,-185),(0,-110), [(-20,-150),(-28,-112)], [(24,-150),(32,-112)], [(-10,-55),(-16,0)], [(14,-55),(20,0)]),
 "side":  ("right", (0,-230),(0,-206),(0,-185),(0,-110), [(-4,-148),(-2,-110)], [(4,-148),(10,-110)], [(-4,-55),(-6,0)], [(4,-55),(2,0)]),
 "back":  ("back",  (0,-230),(0,-206),(0,-185),(0,-110), [(-28,-150),(-38,-112)], [(28,-150),(38,-112)], [(-16,-55),(-26,0)], [(16,-55),(26,0)]),
 "walk":  ("right", (6,-230),(4,-206),(3,-185),(0,-110), [(-16,-152),(-28,-120)], [(20,-152),(34,-122)], [(-8,-56),(-26,-2)], [(18,-58),(30,0)]),
 "run":   ("right", (24,-222),(18,-198),(14,-180),(0,-108), [(-14,-152),(-36,-136)], [(36,-156),(52,-180)], [(-12,-56),(-46,-38)], [(38,-70),(28,-18)]),
 "jump":  ("front", (0,-272),(0,-248),(0,-228),(0,-152), [(-30,-262),(-46,-298)], [(30,-262),(46,-298)], [(-24,-112),(-30,-72)], [(24,-112),(30,-72)]),
 "wave":  ("front", (0,-230),(0,-206),(0,-185),(0,-110), [(-28,-150),(-38,-112)], [(34,-208),(40,-252)], [(-16,-55),(-26,0)], [(16,-55),(26,0)]),
 "sit":   ("right", (2,-180),(2,-156),(2,-136),(0,-62),  [(8,-100),(30,-74)], [(12,-100),(36,-76)], [(36,-62),(36,0)], [(42,-62),(42,0)]),
}

def _pl(pts, tx, ty, s):
    return " ".join(f"{tx+x*s:.1f},{ty+y*s:.1f}" for x,y in pts)

def _cap(hx, hy, facing, s):
    r = R*s; Rr = r*1.08; band = hy - r*0.22
    half = math.sqrt(Rr**2 - (r*0.22)**2)
    out = [f'<path d="M{hx-half:.1f},{band:.1f} A{Rr:.1f},{Rr:.1f} 0 0 1 {hx+half:.1f},{band:.1f} Z" fill="{BLUE}"/>',
           f'<circle cx="{hx:.1f}" cy="{hy-Rr:.1f}" r="{3*s:.1f}" fill="{BLUE}"/>']
    bh = r*0.40
    if facing == "front":
        out.append(f'<rect x="{hx-r*1.25:.1f}" y="{band-bh/2:.1f}" width="{r*2.5:.1f}" height="{bh:.1f}" rx="{bh/2:.1f}" fill="{BLUE}"/>')
    elif facing == "3q":
        out.append(f'<rect x="{hx-r*0.55:.1f}" y="{band-bh/2:.1f}" width="{r*2.15:.1f}" height="{bh:.1f}" rx="{bh/2:.1f}" fill="{BLUE}"/>')
    elif facing in ("right", "left"):
        d = 1 if facing == "right" else -1
        x0, x1 = hx + d*r*0.6, hx + d*r*1.95
        out.append(f'<rect x="{min(x0,x1):.1f}" y="{band-bh/2:.1f}" width="{abs(x1-x0):.1f}" height="{bh:.1f}" rx="{bh/2:.1f}" fill="{BLUE}"/>')
    # back: dome only (no brim visible)
    return "".join(out)

# Supporting cast: same locked build, one solid colour each, NO accessory (the cap is Red's alone).
CAST = {"red": RED, "green": "#2DB84C", "yellow": "#F2C200", "blue": "#35A7F2",
        "orange": "#F57C1F", "purple": "#8E44C9"}
PIG_PINK, PIG_DARK = "#F4A3B5", "#D9738C"

def draw_pig(x=0, y=0, scale=1.0, facing=1):
    """Boxy pink pig, feet baseline at (x, y). ~1.6u tall. facing=1 right, -1 left."""
    s = scale; f = facing
    def X(v): return x + f*v*s
    def rect(x0, y0, w, h, c, rx=3):
        xa = min(X(x0), X(x0+w))
        return f'<rect x="{xa:.1f}" y="{y+y0*s:.1f}" width="{abs(w)*s:.1f}" height="{h*s:.1f}" rx="{rx*s:.1f}" fill="{c}"/>'
    g = [rect(-20,-10,7,10,PIG_DARK,2), rect(10,-10,7,10,PIG_DARK,2),
         rect(-24,-34,46,26,PIG_PINK,6), rect(14,-44,22,22,PIG_PINK,5),
         rect(31,-36,8,9,PIG_DARK,2), rect(16,-50,6,7,PIG_DARK,2),
         f'<circle cx="{X(28):.1f}" cy="{y-39*s:.1f}" r="{2.2*s:.1f}" fill="#2a2a2a"/>']
    return "<g>" + "".join(g) + "</g>"

def draw_stickman(pose="front", x=0, y=0, scale=1.0, who="red", flip=False):
    """Return SVG markup with the character's feet baseline at (x, y).
    who='red' is THE locked stickman (red + blue cap). Other names in CAST use the same build, no cap.
    flip=True mirrors the pose horizontally (faces left)."""
    facing, head, neck, sh, hip, aL, aR, lL, lR = POSES[pose]
    if flip:
        m = lambda p: (-p[0], p[1])
        head, neck, sh, hip = m(head), m(neck), m(sh), m(hip)
        aL, aR, lL, lR = [list(map(m, a)) for a in (aL, aR, lL, lR)]
        facing = {"right": "left", "3q": "3q"}.get(facing, facing)
    col = CAST[who]
    s = scale; st = f'stroke="{col}" stroke-width="{STROKE*s:.1f}" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    parts = [f'<polyline points="{_pl([hip]+lL, x,y,s)}" {st}/>',
             f'<polyline points="{_pl([hip]+lR, x,y,s)}" {st}/>',
             f'<polyline points="{_pl([neck,hip], x,y,s)}" {st}/>',
             f'<polyline points="{_pl([sh]+aL, x,y,s)}" {st}/>',
             f'<polyline points="{_pl([sh]+aR, x,y,s)}" {st}/>']
    hx, hy = x+head[0]*s, y+head[1]*s
    parts.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{R*s:.1f}" fill="{col}"/>')
    if who == "red":
        parts.append(_cap(hx, hy, facing, s))
    return "<g>" + "".join(parts) + "</g>"
