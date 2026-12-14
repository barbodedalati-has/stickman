"""STICK WARS - Hook + title."""
from stickwars.common import *
VO = {"h_01": "Six went in. Only one comes out. And the gate just closed."}
CAST6 = ["red", "blue", "green", "yellow", "purple", "black"]
XS = {"red": 230, "blue": 380, "green": 520, "yellow": 760, "purple": 900, "black": 1050}

def h_01(t):
    shut = easein(seg(t, 0.4, 1.3))
    ov = arena(t, gate_shut=shut)
    for i, who in enumerate(CAST6):
        x = XS[who]; wake = seg(t, 3.0 + i*0.25, 3.8 + i*0.25)
        if wake <= 0: ov += lying(x, AY, who, face_up=i % 2 == 0, tilt=2)
        elif wake < 1: ov += fighter(lerp_pose("kneel", "side", ease(wake)) if wake > 0.5 else "kneel", x, AY, who, ground=AY, flip=x > 640)
        else:
            look = 0.4*math.sin(t*1.7 + i)
            ov += fighter(lerp_pose(M.idle("side", t, seed=i), "stance", ease(seg(t, 7.5, 8.2))), x, AY, who, ground=AY, flip=(x > 640) != (look > 0.3))
    ov += dust(640, AY, t, 1.3, 2.0)
    shake = 12*math.exp(-(t - 1.3)*7)*math.sin(t*70) if t > 1.3 else 0
    return compose("arena_sky", ov, zoom=1.15 - 0.15*ease(seg(t, 1.5, 6.0)), cx=640 + shake, cy=360, fade=seg(t, 0, 0.4))

def h_02(t):
    a = ease(seg(t, 0.15, 0.35))
    ov = f'<rect width="{W}" height="{H}" fill="#0C0A10"/>' + speed_radial(640, 360, t, n=60, a=0.35*a)
    ov += f'<path d="M140,270 L1150,245 L1130,430 L170,455 Z" fill="#B3122E" opacity="{0.92*a:.2f}"/>'
    ov += svg_text(640, 345, "STICK WARS", 96, "#FFFFFF", opacity=a) + svg_text(640, 415, "THE POWER CLASH", 46, "#FFD65A", opacity=a)
    return compose(None, ov, black=True)

SHOTS = [
 ("h_01", 10.0, twos(h_01, impacts=[1.3], tilt=kick_tilt([1.3])), [(1.25, "sfx/stone_slam.wav", .9), (3.0, vo("s0", "h_01"), 1.0), (8.6, "sfx/bass_hit.wav", .8)]),
 ("h_02", 4.0, twos(h_02, impacts=[0.15]), [(0.15, "sfx/orch_hit.wav", .7), (0.15, "sfx/whoosh.wav", .4)]),
]
