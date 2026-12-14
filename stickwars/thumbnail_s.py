"""STICK WARS thumbnail (1280x720): Red's Spirit Cannon vs Black's aura, colliding mid-frame."""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from stickwars.common import *
FRAME[0] = 7; T = 1.3

def outlined(x, y, text, size, fill, sw=12, anchor="middle"):
    t = text.replace("&", "&amp;")
    base = f'x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" text-anchor="{anchor}"'
    return (f'<text {base} fill="#0C0A10" stroke="#0C0A10" stroke-width="{sw}" stroke-linejoin="round">{t}</text><text {base} fill="{fill}">{t}</text>')

GY = 700; S = 1.45; MIDX, MIDY = 640, 470
ov = arena(T, pillars=(150, 1130)).replace(f'y="{AY}', f'y="{AY}')
ov = f'<g transform="translate(0,{GY - AY})">' + arena(T, pillars=()) + '</g>'
ov += f'<rect width="{W}" height="{H}" fill="#0A0618" opacity="0.35"/>'
ov += speed_radial(MIDX, MIDY, T, n=70, a=0.35)
# Black, right, in the deep red aura, firing back
ov += aura(1010, GY, 3, T, s=S, power=1.15)
ov += draw_stickman(boil("fire_push", "black"), 1010, GY, S, who="black", flip=True)
bhx, bhy = hand("fire_push", 1010, GY, S, flip=True)
ov += beam(bhx - 10, bhy, MIDX + 30, T, width=70, cols=("#FF5A5A", "#FFFFFF"), tip=False)
# Red, left, firing the Spirit Cannon
rhx, rhy = hand("fire_push", 270, GY, S)
ov += beam(rhx + 10, rhy, MIDX - 30, T, width=78, tip=False)
ov += draw_stickman(boil("fire_push", "red"), 270, GY, S, who="red")
# the collision
cy = (rhy + bhy)/2
ov += glow_circle(MIDX, cy, 120, "#FFFFFF", 1.0, 6) + f'<circle cx="{MIDX}" cy="{cy}" r="70" fill="#FFFFFF"/>'
ov += sparks(MIDX, cy, 0.25, 0.0, 26, "#FFFFFF") + sparks(MIDX, cy, 0.18, 0.0, 18, "#FFE27A")
# the other four, small, watching from the edges
for who, x, fl in (("yellow", 470, False), ("green", 400, False), ("blue", 810, True), ("purple", 880, True)):
    ov += draw_stickman(boil("stance", who), x, GY, 0.62, who=who, flip=fl)
# title
ov += f'<path d="M300,150 L980,132 L968,212 L312,228 Z" fill="#B3122E"/>'
ov += outlined(640, 118, "STICK WARS", 118, "#FFFFFF", sw=16) + outlined(640, 200, "THE POWER CLASH", 54, "#FFD23F", sw=10)
img = compose("arena_sky", ov, zoom=1.0)
img.save(os.path.join(ROOT, "stickwars_thumbnail.png")); print(img.size)
