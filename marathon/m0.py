"""THE MARATHON - Hook + title."""
from marathon.common import *
VO = {"h_01": "Something is deleting every episode. The cast has nine minutes to replay them all before the archive is gone for good."}

FILES = [(380 + c*104, 405 + r*88) for r in range(2) for c in range(6)]
def h_01(t):
    ov = taskbar()
    hit = max([math.exp(-(t - (0.6 + k*0.62))*8) for k in range(len(FILES)) if t > 0.6 + k*0.62] + [0])
    ov += folder(640, 250, 1.7, "ALL EPISODES", glow=0.4 + 0.4*hit)
    for k, (x, y) in enumerate(FILES):
        tv = 0.6 + k*0.62
        if t < tv: ov += file_icon(x, y, 0.85)
        elif t < tv + 0.25:   # glitching out
            ov += file_icon(x + 8*math.sin(t*90), y, 0.85, "dim", alpha=1 - (t - tv)/0.25)
    ov += glitch_bars(t, 1.2*hit)
    ov += f'<rect width="{W}" height="{H}" fill="#C0102A" opacity="{0.12*(0.5 + 0.5*math.sin(t*6))*seg(t, 1.0, 1.4):.2f}"/>'   # alarm pulse
    return compose("desktop", ov, zoom=1.0 + 0.08*seg(t, 0, 11), cx=640, cy=330, fade=seg(t, 0, 0.3))

def h_02(t):
    a = ease(seg(t, 0.1, 0.5))
    ov = svg_text(W/2, H/2 + 25, "THE MARATHON", 92, opacity=a) + glitch_bars(t, 0.8*math.exp(-t*2.5) + 0.3*(t > 2.9))
    return compose(None, ov, black=True)

SHOTS = [
 ("h_01", 11.5, h_01, [(0.2, "sfx/glitch.wav", .5), (1.0, "sfx/alarm.wav", .35), (2.2, vo("m0", "h_01"), 1.0), (4.0, "sfx/glitch.wav", .3),
                       (7.4, "sfx/glitch.wav", .3), (10.3, "sfx/bass_hit.wav", .8)]),
 ("h_02", 3.5, h_02, [(0.0, "sfx/glitch.wav", .35)]),
]
