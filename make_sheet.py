import sys; sys.path.insert(0, "/home/user/stickman")
from stickman import draw_stickman, RED, BLUE, R, STROKE
W, H = 1600, 1120
INK, MUTE, LINE = "#1d1d1f", "#6b6b70", "#d9d6cf"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="#faf8f3"/>',
     f'<text x="60" y="78" font-size="40" font-weight="700" fill="{INK}">STICKMAN — CHARACTER SHEET</text>',
     f'<text x="60" y="112" font-size="18" fill="{MUTE}">Design v1 · LOCKED for all scenes · one body colour, one accessory</text>',
     f'<rect x="1330" y="50" width="210" height="52" rx="26" fill="none" stroke="{RED}" stroke-width="3"/>',
     f'<text x="1435" y="84" font-size="20" font-weight="700" fill="{RED}" text-anchor="middle">🔒 LOCKED v1</text>']
# Turnaround
o.append(f'<text x="60" y="170" font-size="22" font-weight="700" fill="{INK}">TURNAROUND</text>')
base = 500
for i in range(0, 11):
    yy = base - i*R
    o.append(f'<line x1="120" x2="1040" y1="{yy}" y2="{yy}" stroke="{LINE}" stroke-width="1" stroke-dasharray="{"0" if i==0 else "4 6"}"/>')
    if i % 2 == 0: o.append(f'<text x="100" y="{yy+5}" font-size="12" fill="{MUTE}" text-anchor="end">{i}u</text>')
for j,(p,lab) in enumerate([("front","FRONT"),("3q","3/4"),("side","SIDE"),("back","BACK")]):
    cx = 220 + j*235
    o.append(draw_stickman(p, cx, base, 1.0))
    o.append(f'<text x="{cx}" y="{base+36}" font-size="16" font-weight="700" fill="{INK}" text-anchor="middle">{lab}</text>')
# Spec panel
px = 1100
o.append(f'<text x="{px}" y="170" font-size="22" font-weight="700" fill="{INK}">PALETTE</text>')
for k,(c,name,use) in enumerate([(RED,"Stick Red",RED+" · body, head, limbs"),(BLUE,"Cap Blue",BLUE+" · cap only")]):
    yy = 200 + k*80
    o.append(f'<rect x="{px}" y="{yy}" width="60" height="60" rx="10" fill="{c}"/>')
    o.append(f'<text x="{px+78}" y="{yy+26}" font-size="18" font-weight="700" fill="{INK}">{name}</text>')
    o.append(f'<text x="{px+78}" y="{yy+50}" font-size="15" fill="{MUTE}">{use}</text>')
o.append(f'<text x="{px}" y="400" font-size="22" font-weight="700" fill="{INK}">RULES</text>')
rules = ["Head = solid red circle, radius 1u (no face)",
         f"Lines: {STROKE}px at {R}px/u (≈0.42u), round ends",
         "Height ≈ 10.7u to cap top; torso 4u, legs 4.6u",
         "Cap: blue dome + button; brim faces forward",
         "Brim visible front / 3/4 / side; hidden from back",
         "No other colours, clothes, or accessories",
         "No outlines, gradients, or shading"]
for k,t in enumerate(rules):
    o.append(f'<text x="{px}" y="{436+k*30}" font-size="16" fill="{INK}">• {t}</text>')
# Poses
o.append(f'<line x1="60" x2="1540" y1="650" y2="650" stroke="{LINE}" stroke-width="2"/>')
o.append(f'<text x="60" y="700" font-size="22" font-weight="700" fill="{INK}">POSE LIBRARY</text>')
pb = 1010
for j,(p,lab) in enumerate([("walk","WALK"),("run","RUN"),("jump","JUMP"),("wave","WAVE"),("sit","SIT")]):
    cx = 200 + j*290
    o.append(f'<line x1="{cx-90}" x2="{cx+90}" y1="{pb}" y2="{pb}" stroke="{LINE}" stroke-width="2"/>')
    if p == "sit":
        o.append(f'<rect x="{cx-30}" y="{pb-62*1.0}" width="60" height="{62*1.0}" fill="#e7e3da"/>')
    o.append(draw_stickman(p, cx, pb, 1.0))
    o.append(f'<text x="{cx}" y="{pb+40}" font-size="16" font-weight="700" fill="{INK}" text-anchor="middle">{lab}</text>')
o.append('</svg>')
open("/home/user/stickman/character_sheet.svg","w").write("".join(o))
