"""YouTube thumbnail: Red holding the golden block. Writes thumbnail.png (1280x720)."""
import math
from engine import *
from stickman import draw_stickman

def outlined(x, y, text, size, fill, stroke="#1A1206", sw=10, anchor="start"):
    t = text.replace("&", "&amp;")
    base = f'x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" text-anchor="{anchor}"'
    return (f'<text {base} fill="{stroke}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round">{t}</text>'
            f'<text {base} fill="{fill}">{t}</text>')

S = 1.9; RX, GY = 400, 700
bx, by, bs = RX, GY - 266*S - 78, 150              # golden block held overhead
ov = f'<rect width="{W}" height="{H}" fill="#0B1020" opacity="0.35"/>'
for k in range(7, 0, -1):                          # golden glow behind the block
    ov += f'<circle cx="{bx}" cy="{by}" r="{80 + k*48}" fill="#FFC83A" opacity="{0.06 + 0.02*(7-k):.2f}"/>'
for k in range(16):                                # light rays
    a = k*math.pi/8 + 0.2
    ov += (f'<line x1="{bx + 90*math.cos(a):.1f}" y1="{by + 90*math.sin(a):.1f}" x2="{bx + 560*math.cos(a):.1f}" y2="{by + 560*math.sin(a):.1f}" '
           f'stroke="#FFF1B0" stroke-width="{18 if k % 2 == 0 else 8}" opacity="0.22" stroke-linecap="round"/>')
ov += f'<ellipse cx="{RX}" cy="{GY+4}" rx="120" ry="18" fill="#000" opacity="0.35"/>'
ov += draw_stickman("hold_up", RX, GY, S, who="red")
# the block: bright gold face, highlight, cracks leaking light
ov += f'<rect x="{bx - bs/2 - 6}" y="{by - bs/2 - 6}" width="{bs + 12}" height="{bs + 12}" rx="14" fill="#7A5200"/>'
ov += f'<rect x="{bx - bs/2}" y="{by - bs/2}" width="{bs}" height="{bs}" rx="10" fill="#F7C531"/>'
ov += f'<rect x="{bx - bs/2}" y="{by - bs/2}" width="{bs}" height="{bs*0.28:.0f}" rx="10" fill="#FFE27A"/>'
ov += f'<rect x="{bx - bs/2 + 14}" y="{by - bs/2 + 14}" width="26" height="26" rx="5" fill="#FFF6D0" opacity="0.8"/>'
ov += crack_path(jag(bx - 60, by - 50, bx + 55, by + 60, n=6, amp=16, seed=3), 1, w=5, glow="#FFFDF0")
ov += crack_path(jag(bx + 5, by - 5, bx + 60, by - 60, n=3, amp=10, seed=8), 1, w=4, glow="#FFFDF0")
for k in range(10):                                # sparkles
    a = k*0.63 + 0.4; r = 120 + (k % 3)*40
    sx, sy = bx + r*math.cos(a), by + r*math.sin(a)*0.8
    if sy > by + bs/2 and abs(sx - bx) < 110: continue   # keep sparkles off Red
    ov += f'<path d="M{sx},{sy-12} L{sx+3},{sy-3} L{sx+12},{sy} L{sx+3},{sy+3} L{sx},{sy+12} L{sx-3},{sy+3} L{sx-12},{sy} L{sx-3},{sy-3} Z" fill="#FFFFFF" opacity="0.9"/>'
# title
ov += outlined(690, 240, "PARKOUR:", 64, "#FFFFFF")
ov += outlined(684, 350, "THE LAST", 96, "#FFD23F", sw=14)
ov += outlined(680, 478, "BLOCK", 136, "#FFD23F", sw=16)
ov += f'<rect x="690" y="522" width="500" height="64" rx="32" fill="#E0262B"/>'
ov += f'<text x="940" y="565" font-family="DejaVu Sans" font-weight="bold" font-size="34" fill="#FFFFFF" text-anchor="middle">9 MINUTES TO SAVE IT</text>'
img = compose("c1_gaps", ov, zoom=1.0)
img.save("thumbnail.png"); print(img.size)
