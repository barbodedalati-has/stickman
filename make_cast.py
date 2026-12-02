import sys; sys.path.insert(0, "/home/user/stickman")
from stickman import draw_stickman, draw_pig, CAST
W,H=1600,640; o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#faf8f3"/>',
 '<text x="60" y="70" font-size="36" font-weight="700" fill="#1d1d1f">PARKOUR: THE LAST BLOCK — CAST</text>',
 '<text x="60" y="102" font-size="17" fill="#6b6b70">Same locked build for everyone · one solid colour each · only Red wears the cap</text>']
base=470
for i,(n,c) in enumerate(CAST.items()):
    cx=150+i*210
    o.append(f'<line x1="{cx-80}" x2="{cx+80}" y1="{base}" y2="{base}" stroke="#d9d6cf" stroke-width="2"/>')
    o.append(draw_stickman("3q",cx,base,1.0,who=n))
    o.append(f'<text x="{cx}" y="{base+38}" font-size="18" font-weight="700" fill="#1d1d1f" text-anchor="middle">{n.upper()}</text>')
    o.append(f'<text x="{cx}" y="{base+62}" font-size="14" fill="#6b6b70" text-anchor="middle">{c}</text>')
cx=1430
o.append(f'<line x1="{cx-80}" x2="{cx+80}" y1="{base}" y2="{base}" stroke="#d9d6cf" stroke-width="2"/>')
o.append(draw_pig(cx-10,base,1.6))
o.append(f'<text x="{cx}" y="{base+38}" font-size="18" font-weight="700" fill="#1d1d1f" text-anchor="middle">THE PIG</text>')
o.append(f'<text x="{cx}" y="{base+62}" font-size="14" fill="#6b6b70" text-anchor="middle">#F4A3B5</text></svg>')
open("/home/user/stickman/cast_sheet.svg","w").write("".join(o))
