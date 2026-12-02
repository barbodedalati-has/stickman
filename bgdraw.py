"""Code-drawn background plates (flat style matching the Nano Banana plates). Writes bg/<name>.png at 1376x768."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
W, H, SS = 1376, 768, 2
rng = np.random.default_rng(4)

def grad(stops):
    """Vertical gradient; stops = [(pos0..1, (r,g,b)), ...]."""
    y = np.linspace(0, 1, H*SS)[:, None]; out = np.zeros((H*SS, 1, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (y >= p0) & (y <= p1); u = np.clip((y-p0)/(p1-p0), 0, 1)
        for k in range(3): out[..., k] = np.where(m, c0[k] + (c1[k]-c0[k])*u, out[..., k])
    return Image.fromarray(np.repeat(out, W*SS, 1).astype(np.uint8))

def cloud(d, x, y, s, col):
    for dx, dy, r in ((0, 0, 1.0), (-0.9, 0.25, 0.7), (0.95, 0.2, 0.75), (-0.4, -0.35, 0.75), (0.45, -0.3, 0.7)):
        R = 46*s*r*SS; cx, cy = (x + dx*46*s)*SS, (y + dy*46*s)*SS
        d.ellipse((cx-R, cy-R, cx+R, cy+R), fill=col)
    d.rectangle(((x-80*s)*SS, (y)*SS, (x+85*s)*SS, (y+30*s)*SS), fill=col)

def finish(im): return im.resize((W, H), Image.LANCZOS)

def heat():
    im = grad([(0, (255, 150, 70)), (0.55, (255, 196, 110)), (1, (255, 226, 160))]); d = ImageDraw.Draw(im)
    R = 120*SS; cx, cy = 980*SS, 250*SS
    for k in range(6, 0, -1):
        r = R*(1+k*0.18); d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255, 205-k*6, 120-k*8))
    d.ellipse((cx-R, cy-R, cx+R, cy+R), fill=(255, 236, 170))
    for x, y, s in ((200, 150, 1.2), (560, 90, 0.9), (1200, 120, 1.0)): cloud(d, x, y, s, (255, 180, 120))
    pts = [(0, 620)] + [(x, 600 - 40*math.sin(x/170) - 20*math.sin(x/61)) for x in range(0, W+40, 40)] + [(W, H), (0, H)]
    d.polygon([(px*SS, py*SS) for px, py in pts], fill=(196, 92, 56))
    return finish(im)

def lava():
    im = grad([(0, (58, 22, 40)), (0.5, (150, 46, 40)), (0.8, (232, 96, 40)), (1, (255, 150, 60))]); d = ImageDraw.Draw(im)
    for x, y, s in ((180, 120, 1.3), (620, 70, 1.0), (1100, 140, 1.2)): cloud(d, x, y, s, (90, 34, 46))
    pts = [(0, 520), (140, 430), (260, 470), (420, 360), (560, 450), (700, 400), (860, 470), (980, 380),
           (1120, 440), (1260, 400), (1376, 460), (1376, 768), (0, 768)]
    d.polygon([(px*SS, py*SS) for px, py in pts], fill=(70, 26, 34))
    for i in range(60):
        x, y = rng.uniform(0, W), rng.uniform(0, 520); r = rng.uniform(1.5, 4)*SS
        d.ellipse((x*SS-r, y*SS-r, x*SS+r, y*SS+r), fill=(255, rng.integers(120, 200), 60))
    return finish(im)

def ice():
    im = grad([(0, (170, 210, 240)), (0.6, (214, 238, 250)), (1, (240, 250, 255))]); d = ImageDraw.Draw(im)
    for layer, (col, base, amp, step) in enumerate((((178, 206, 228), 470, 170, 230), ((206, 226, 242), 520, 120, 170))):
        pts = [(0, base)]; x = 0
        while x < W + step:
            pts += [(x + step/2, base - amp*rng.uniform(0.6, 1.0)), (x + step, base - amp*rng.uniform(0.0, 0.3))]; x += step
        pts += [(W, H), (0, H)]; d.polygon([(px*SS, py*SS) for px, py in pts], fill=col)
        for i in range(1, len(pts)-3, 2):  # snow caps
            px, py = pts[i]; d.polygon([((px-28)*SS, (py+34)*SS), (px*SS, py*SS), ((px+28)*SS, (py+34)*SS)], fill=(250, 253, 255))
    for x, y, s in ((220, 110, 1.1), (760, 70, 0.8), (1180, 130, 1.0)): cloud(d, x, y, s, (246, 251, 255))
    # the golden block, far away, glowing red
    cx, cy = 1180*SS, 300*SS
    for k in range(5, 0, -1):
        r = (10 + k*9)*SS; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255, 190 - k*18, 170 - k*20))
    d.rectangle((cx-9*SS, cy-9*SS, cx+9*SS, cy+9*SS), fill=(255, 196, 60))
    return finish(im)

if __name__ == "__main__":
    for n, f in (("heat", heat), ("lava", lava), ("ice", ice)): f().save(f"bg/{n}.png"); print(n)
