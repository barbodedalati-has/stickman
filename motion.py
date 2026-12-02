"""Animation layer for the LOCKED stickman: cycles, idles, jumps, shadows, effects.

Everything here produces pose tuples for stickman.draw_stickman(); the character design
(colours, proportions, line weight, cap) is never altered. Squash and stretch come from
poses, never from non-uniform scaling.
"""
import math
from stickman import POSES

def _P(p): return POSES[p] if isinstance(p, str) else p

def _cr(p0, p1, p2, p3, u):
    """Catmull-Rom for a 2-D point."""
    u2, u3 = u*u, u*u*u
    return tuple(0.5*((2*p1[i]) + (-p0[i]+p2[i])*u + (2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*u2
                      + (-p0[i]+3*p1[i]-3*p2[i]+p3[i])*u3) for i in range(2))

def spline_pose(keys, phase, cyclic=True):
    """Smoothly interpolate a list of pose tuples. phase in [0,1) for cyclic lists."""
    n = len(keys)
    if cyclic:
        f = (phase % 1.0)*n; i = int(f); u = f-i
        k = [keys[(i+j) % n] for j in (-1, 0, 1, 2)]
    else:
        f = min(max(phase, 0), 0.9999)*(n-1); i = int(f); u = f-i
        k = [keys[min(max(i+j, 0), n-1)] for j in (-1, 0, 1, 2)]
    out = [k[1][0] if u < 0.5 else k[2][0]]
    for j in range(1, 5): out.append(_cr(k[0][j], k[1][j], k[2][j], k[3][j], u))
    for j in range(5, 9): out.append([_cr(k[0][j][m], k[1][j][m], k[2][j][m], k[3][j][m], u) for m in range(2)])
    return tuple(out)

# ---------------------------------------------------------------- run cycle (side view, facing right)
# One half-cycle with leg A leading; the second half mirrors limbs. Opposite arm swings with each leg.
_BODY = {  # head, neck, shoulder, hip
 "contact": [(16,-226), (12,-202), (10,-184), (0,-110)],
 "down":    [(17,-214), (12,-190), (10,-172), (0,-98)],
 "pass":    [(16,-228), (12,-204), (10,-186), (0,-112)],
 "up":      [(18,-236), (13,-212), (11,-194), (0,-120)],
}
_LIMBS = {  # armA, armB, legA, legB   (legA = leading leg this half)
 "contact": ([(-14,-158),(-30,-140)], [(24,-162),(40,-178)], [(24,-60),(40,-2)],  [(-18,-62),(-40,-30)]),
 "down":    ([(-12,-150),(-28,-132)], [(20,-152),(34,-166)], [(14,-48),(6,0)],    [(-14,-52),(-42,-62)]),
 "pass":    ([(-6,-158),(0,-140)],    [(8,-158),(20,-148)],  [(4,-56),(-8,0)],    [(22,-72),(6,-46)]),
 "up":      ([(26,-170),(42,-188)],   [(-14,-160),(-32,-146)], [(-12,-62),(-34,-18)], [(30,-80),(36,-44)]),
}
def _run_keys():
    keys = []
    for swap in (False, True):
        for k in ("contact", "down", "pass", "up"):
            head, neck, sh, hip = _BODY[k]; aA, aB, lA, lB = _LIMBS[k]
            if swap: aA, aB, lA, lB = aB, aA, lB, lA
            keys.append(("right", head, neck, sh, hip, aA, aB, lA, lB))
    return keys
RUN_KEYS = _run_keys()

def run(t, cadence=1.5, offset=0.0):
    """Full run cycle; cadence = full cycles (two strides) per second."""
    return spline_pose(RUN_KEYS, t*cadence + offset)

# ---------------------------------------------------------------- idle / breathing
def _shift(p, dx, dy): return (p[0]+dx, p[1]+dy)

def idle(base, t, seed=0.0, amount=1.0):
    """Breathing + arm sway + slow weight shift layered on any standing pose."""
    f, head, neck, sh, hip, aL, aR, lL, lR = _P(base)
    br = math.sin(2*math.pi*(t*0.45 + seed))*2.2*amount          # breath (vertical)
    sw = math.sin(2*math.pi*(t*0.23 + seed*1.7))*2.0*amount       # weight shift (horizontal)
    hd = math.sin(2*math.pi*(t*0.31 + seed*0.6))*1.5*amount       # head drift
    head = _shift(head, sw*1.3+hd, br*1.2); neck = _shift(neck, sw*1.1, br); sh = _shift(sh, sw, br*0.9)
    hip = _shift(hip, sw*0.4, br*0.3)
    def arm(a, ph):
        s2 = math.sin(2*math.pi*(t*0.45 + seed + ph))*1.6*amount
        return [_shift(a[0], sw, br*0.9 + s2*0.5), _shift(a[1], sw + s2, br*0.8 + s2)]
    return (f, head, neck, sh, hip, arm(aL, 0.0), arm(aR, 0.3), list(lL), list(lR))

# ---------------------------------------------------------------- jumps
JUMP_KEYS = None
def _jump_keys():
    return [POSES["side"], POSES["land"], POSES["launch"], POSES["leap"], POSES["reach"], POSES["land"], POSES["side"]]

def jump(t, t0, x0, x1, ground0, ground1, air=0.45, height=80, wind=0.10, settle=0.12):
    """Anticipation crouch -> launch -> tuck -> reach -> landing squash -> recover.
    Returns (pose, x, y) or None outside [t0, t0+wind+air+settle)."""
    if t < t0 or t >= t0 + wind + air + settle: return None
    if t < t0 + wind:                       # anticipation crouch on the take-off block
        u = (t-t0)/wind
        return spline_pose([POSES["side"], POSES["land"]], u, cyclic=False) if u < 1 else POSES["land"], x0, ground0
    if t < t0 + wind + air:                 # airborne arc
        u = (t-t0-wind)/air
        x = x0 + (x1-x0)*u; y = ground0 + (ground1-ground0)*u - height*4*u*(1-u)
        pose = spline_pose([POSES["launch"], POSES["leap"], POSES["leap"], POSES["reach"]], u, cyclic=False)
        return pose, x, y
    u = (t-t0-wind-air)/settle              # landing squash, then recover
    return spline_pose([POSES["land"], POSES["land"], POSES["side"]], u, cyclic=False), x1, ground1

# ---------------------------------------------------------------- staging helpers
def shadow(x, ground_y, height_above=0.0, scale=1.0, opacity=0.28):
    """Soft contact shadow: shrinks and fades as the character leaves the ground."""
    k = max(0.25, 1 - height_above/260)
    rx, ry = 34*scale*k, 7*scale*k
    return (f'<ellipse cx="{x:.1f}" cy="{ground_y+2:.1f}" rx="{rx*1.35:.1f}" ry="{ry*1.5:.1f}" fill="#000" opacity="{opacity*k*0.35:.3f}"/>'
            f'<ellipse cx="{x:.1f}" cy="{ground_y+1:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#000" opacity="{opacity*k:.3f}"/>')

def speed_lines(x, y, direction=1, strength=1.0, seed=0, t=0.0):
    """Short white motion streaks trailing behind a fast character (x,y = feet baseline)."""
    if strength <= 0: return ""
    out = []
    for i, (dy, ln) in enumerate([(-190, 70), (-150, 95), (-110, 60), (-60, 80)]):
        jitter = 12*math.sin(t*23 + i*1.7 + seed)
        x0 = x - direction*(40 + jitter); x1 = x0 - direction*ln*strength
        out.append(f'<line x1="{x0:.1f}" y1="{y+dy*0.85:.1f}" x2="{x1:.1f}" y2="{y+dy*0.85:.1f}" stroke="#fff" '
                   f'stroke-width="4" stroke-linecap="round" opacity="{0.55*strength:.2f}"/>')
    return "".join(out)

def impact(x, y, age, color="#fff"):
    """Cartoon impact burst at (x,y); age in seconds since the hit."""
    if age < 0 or age > 0.35: return ""
    u = age/0.35; r0, r1 = 14 + 30*u, 30 + 46*u; op = 1-u
    out = []
    for k in range(8):
        a = k*math.pi/4 + 0.3
        out.append(f'<line x1="{x+r0*math.cos(a):.1f}" y1="{y+r0*math.sin(a):.1f}" x2="{x+r1*math.cos(a):.1f}" '
                   f'y2="{y+r1*math.sin(a):.1f}" stroke="{color}" stroke-width="5" stroke-linecap="round" opacity="{op:.2f}"/>')
    return "".join(out)

# ---------------------------------------------------------------- walk cycle (side view, facing right)
_WB = {"contact": [(4,-230),(3,-206),(3,-186),(0,-112)], "down": [(4,-226),(3,-202),(3,-182),(0,-108)],
       "pass": [(4,-232),(3,-208),(3,-188),(0,-114)], "up": [(4,-234),(3,-210),(3,-190),(0,-116)]}
_WL = {"contact": ([(-8,-150),(-18,-116)], [(10,-150),(22,-116)], [(10,-56),(22,0)],  [(-10,-56),(-22,0)]),
       "down":    ([(-6,-150),(-14,-116)], [(8,-150),(16,-116)],  [(8,-54),(10,0)],   [(-10,-52),(-26,-10)]),
       "pass":    ([(0,-150),(0,-114)],    [(2,-150),(4,-114)],   [(2,-56),(-2,0)],   [(10,-62),(4,-24)]),
       "up":      ([(6,-150),(14,-116)],   [(-6,-150),(-12,-116)],[(-6,-56),(-16,-2)], [(14,-60),(18,-14)])}
def _walk_keys():
    keys = []
    for swap in (False, True):
        for k in ("contact", "down", "pass", "up"):
            head, neck, sh, hip = _WB[k]; aA, aB, lA, lB = _WL[k]
            if swap: aA, aB, lA, lB = aB, aA, lB, lA
            keys.append(("right", head, neck, sh, hip, aA, aB, lA, lB))
    return keys
WALK_KEYS = _walk_keys()
WALK_PX = 76   # ground covered per walk cycle at scale 1.0 (multiply by scale)
RUN_PX = 148   # ground covered per run cycle at scale 1.0

def walk_at(dist, scale):
    """Walk pose phased to distance travelled, so feet stay planted."""
    return spline_pose(WALK_KEYS, dist/(WALK_PX*scale))

def run_at(dist, scale):
    return spline_pose(RUN_KEYS, dist/(RUN_PX*scale))

def climb(phase):
    return spline_pose([POSES["climb_a"], POSES["climb_b"]], phase)
