"""THE MARATHON thumbnail (1280x720): the cast facing the giant of deleted files."""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from marathon.common import *

def outlined(x, y, text, size, fill, sw=10, anchor="start"):
    t = text.replace("&", "&amp;")
    base = f'x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" text-anchor="{anchor}"'
    return (f'<text {base} fill="#0B0814" stroke="#0B0814" stroke-width="{sw}" stroke-linejoin="round">{t}</text>'
            f'<text {base} fill="{fill}">{t}</text>')

T = 2.3
ov = f'<rect width="{W}" height="{H}" fill="#07060E"/>'
for k in range(6, 0, -1):   # purple glitch glow behind the giant
    ov += f'<circle cx="1010" cy="300" r="{120 + k*55}" fill="#6B3FD1" opacity="{0.05 + 0.015*(6 - k):.3f}"/>'
ov += giant(1010, 1020, 3.6, M.idle("front", T, amount=1.2), T, alpha=0.95)
for k, (x, y) in enumerate([(870, 120), (1150, 200), (940, 470), (1180, 520), (820, 330)]):   # deleted files flaking off it
    ov += file_icon(x, y, 0.6, "dim", alpha=0.55)
# the folder they're saving, glowing gold between the cast and the giant
FX, FY = 700, 400
ov += folder(FX, FY, 1.25, None, glow=1.0)
for k in range(12):
    a = k*math.pi/6
    ov += f'<line x1="{FX + 70*math.cos(a):.1f}" y1="{FY + 60*math.sin(a):.1f}" x2="{FX + 130*math.cos(a):.1f}" y2="{FY + 110*math.sin(a):.1f}" stroke="#FFE27A" stroke-width="5" opacity="0.4" stroke-linecap="round"/>'
# the cast along the bottom, Orange out front pointing at the giant
GY = 712
ov += f'<ellipse cx="330" cy="{GY}" rx="320" ry="22" fill="#FFE27A" opacity="0.10"/>'
for who, x in [("purple", 70), ("blue", 150), ("red", 230), ("yellow", 470), ("green", 550)]:
    ov += draw_stickman(M.idle("side", T, seed=x/100), x, GY - 6, 0.92, who=who)
ov += pig(146, GY - 6 - 232*0.92, T, 0.55)
ov += draw_stickman(lerp_pose("side", "point", 0.9), 350, GY, 1.1, who="orange")
# glitch bars only around the giant
import numpy as np
r = np.random.default_rng(9)
for k in range(7):
    y = r.uniform(80, 680); h = r.uniform(4, 16); x = r.uniform(760, 1100); w = r.uniform(120, 420)
    ov += f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{["#FF3BD5", "#3BFFF0", "#FFFFFF"][k % 3]}" opacity="0.22"/>'
# title, top-left
ov += outlined(38, 100, "THE", 64, "#FFFFFF", sw=12)
ov += outlined(28, 218, "MARATHON", 132, "#FFD23F", sw=16)
ov += outlined(42, 272, "SAVE EVERY EPISODE", 40, "#FFFFFF", sw=8)
img = compose(None, ov, black=True)
img.save(os.path.join(ROOT, "marathon_thumbnail.png")); print(img.size)
