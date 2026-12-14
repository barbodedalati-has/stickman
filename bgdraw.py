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

def cursor_cloud(d, x, y, s, col):
    pts = [(0, 0), (0, 120), (30, 92), (52, 140), (72, 132), (50, 86), (92, 86)]
    d.polygon([((x + px*s)*SS, (y + py*s)*SS) for px, py in pts], fill=col)

def desktop():
    im = grad([(0, (96, 84, 168)), (0.55, (70, 150, 170)), (1, (150, 210, 190))]); d = ImageDraw.Draw(im)
    for layer, (col, base, amp) in enumerate((((80, 140, 150), 560, 70), ((110, 175, 160), 610, 50))):
        pts = [(0, H)] + [(x, base - amp*math.sin(x/260 + layer) - 20*math.sin(x/90)) for x in range(0, W+20, 20)] + [(W, H)]
        d.polygon([(px*SS, py*SS) for px, py in pts], fill=col)
    for x, y, s in ((150, 90, 0.9), (560, 60, 0.7), (980, 110, 1.1), (1240, 50, 0.6)): cursor_cloud(d, x, y, s, (240, 244, 255))
    return finish(im)

def cave():
    im = grad([(0, (28, 24, 30)), (0.6, (52, 44, 46)), (1, (70, 60, 58))]); d = ImageDraw.Draw(im)
    x = 0
    while x < W:
        w = rng.uniform(30, 80); h = rng.uniform(40, 170)
        d.polygon([(x*SS, 0), ((x + w)*SS, 0), ((x + w/2)*SS, h*SS)], fill=(40, 34, 38)); x += w*0.8
    for i in range(30):
        cx, cy, r = rng.uniform(0, W), rng.uniform(260, 700), rng.uniform(30, 120)
        d.ellipse(((cx-r)*SS, (cy-r*0.5)*SS, (cx+r)*SS, (cy+r*0.5)*SS), fill=(48 + rng.integers(0, 12), 42, 44))
    for i in range(25):   # glowing crystals
        cx, cy = rng.uniform(0, W), rng.uniform(150, 650); s2 = rng.uniform(4, 9)
        d.polygon([(cx*SS, (cy - s2*2)*SS), ((cx + s2)*SS, cy*SS), (cx*SS, (cy + s2*2)*SS), ((cx - s2)*SS, cy*SS)], fill=(140, 220, 200))
    return finish(im)

def grand():
    im = grad([(0, (120, 160, 230)), (0.6, (250, 200, 160)), (1, (255, 230, 190))]); d = ImageDraw.Draw(im)
    def castle(x, base, s, col):
        d.rectangle(((x-60*s)*SS, (base-90*s)*SS, (x+60*s)*SS, base*SS), fill=col)
        for tx in (-70, 0, 70):
            d.rectangle(((x+tx*s-18*s)*SS, (base-150*s)*SS, (x+tx*s+18*s)*SS, base*SS), fill=col)
            for k in range(3): d.rectangle(((x+tx*s-18*s+k*14*s)*SS, (base-162*s)*SS, (x+tx*s-10*s+k*14*s)*SS, (base-150*s)*SS), fill=col)
    for layer, (col, base, amp) in enumerate((((150, 140, 170), 470, 90), ((120, 120, 140), 540, 60))):
        pts = [(0, H)] + [(x, base - amp*abs(math.sin(x/300 + layer*2))) for x in range(0, W+20, 20)] + [(W, H)]
        d.polygon([(px*SS, py*SS) for px, py in pts], fill=col)
        castle(300 + layer*620, base - 30, 0.9 - layer*0.2, col); castle(1100 - layer*500, base - 50, 0.7, col)
    for i in range(14):   # village rooftops
        x = 80 + i*95; b = 600 + 10*math.sin(i)
        d.rectangle(((x-22)*SS, (b-26)*SS, (x+22)*SS, b*SS), fill=(160, 120, 90))
        d.polygon([((x-28)*SS, (b-26)*SS), (x*SS, (b-50)*SS), ((x+28)*SS, (b-26)*SS)], fill=(120, 80, 60))
    return finish(im)

def meadow():
    """Season One: a sunny meadow with soft round trees (The Marathon)."""
    im = grad([(0, (255, 214, 150)), (0.5, (255, 236, 200)), (1, (220, 240, 210))]); d = ImageDraw.Draw(im)
    cx, cy = 1050*SS, 170*SS
    for k in range(8):
        a = k*math.pi/4 + 0.2
        d.polygon([(cx, cy), (cx + 900*SS*math.cos(a - 0.08), cy + 900*SS*math.sin(a - 0.08)), (cx + 900*SS*math.cos(a + 0.08), cy + 900*SS*math.sin(a + 0.08))], fill=(255, 226, 170))
    d.ellipse((cx - 70*SS, cy - 70*SS, cx + 70*SS, cy + 70*SS), fill=(255, 246, 214))
    for layer, (col, base, amp) in enumerate((((170, 214, 140), 470, 60), ((140, 196, 120), 530, 45))):
        pts = [(0, H)] + [(x, base - amp*math.sin(x/230 + layer*1.7)) for x in range(0, W+20, 20)] + [(W, H)]
        d.polygon([(px*SS, py*SS) for px, py in pts], fill=col)
        for k in range(9):   # round trees
            tx = 60 + k*160 + layer*70; ty = base - amp*math.sin(tx/230 + layer*1.7)
            d.rectangle(((tx - 5)*SS, (ty - 40)*SS, (tx + 5)*SS, ty*SS), fill=(120, 90, 60))
            r = 30 - layer*6; d.ellipse(((tx - r)*SS, (ty - 40 - 2*r)*SS, (tx + r)*SS, (ty - 40)*SS), fill=(96 + layer*20, 170, 96))
    return finish(im)

def nether():
    """Season Two: a crimson cavern with hanging basalt columns and drifting embers (The Marathon)."""
    im = grad([(0, (40, 8, 30)), (0.55, (96, 18, 60)), (1, (150, 40, 110))]); d = ImageDraw.Draw(im)
    for k in range(14):   # hanging basalt columns
        x = 40 + k*100 + rng.uniform(-20, 20); w = rng.uniform(40, 80); h = rng.uniform(120, 300)
        d.polygon([(x*SS, 0), ((x + w)*SS, 0), ((x + w*0.75)*SS, h*SS), ((x + w*0.25)*SS, (h - 20)*SS)], fill=(30, 10, 28))
    for k in range(6):    # far rock pillars
        x = 120 + k*230; h = rng.uniform(200, 340)
        d.rectangle(((x - 30)*SS, (H - h)*SS, (x + 30)*SS, H*SS), fill=(58, 16, 46))
        d.polygon([((x - 30)*SS, (H - h)*SS), (x*SS, (H - h - 30)*SS), ((x + 30)*SS, (H - h)*SS)], fill=(58, 16, 46))
    for i in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, 600); r = rng.uniform(1.5, 3.5)*SS
        d.ellipse((x*SS - r, y*SS - r, x*SS + r, y*SS + r), fill=(255, 140, 220))
    return finish(im)

def arena_sky():
    """Stick Wars: a dramatic dusk sky with floating rocks far below the arena."""
    im = grad([(0, (40, 30, 80)), (0.45, (150, 70, 110)), (0.75, (245, 150, 90)), (1, (255, 200, 130))]); d = ImageDraw.Draw(im)
    for x, y, s in ((180, 140, 1.4), (620, 90, 1.0), (1080, 160, 1.3)): cloud(d, x, y, s, (190, 110, 140))
    for k in range(9):   # distant floating rocks
        x = 60 + k*160 + rng.uniform(-30, 30); y = rng.uniform(420, 640); w = rng.uniform(40, 110)
        d.polygon([((x - w)*SS, y*SS), ((x + w)*SS, y*SS), ((x + w*0.3)*SS, (y + w*0.9)*SS), ((x - w*0.4)*SS, (y + w*0.7)*SS)], fill=(110, 70, 100))
        d.rectangle(((x - w)*SS, (y - 8)*SS, (x + w)*SS, y*SS), fill=(140, 110, 100))
    return finish(im)

def field():
    """Stick Wars finale: a grassy field under a clear sky."""
    im = grad([(0, (120, 190, 245)), (0.6, (190, 225, 250)), (1, (230, 245, 250))]); d = ImageDraw.Draw(im)
    for x, y, s in ((220, 120, 1.1), (760, 80, 0.9), (1150, 140, 1.0)): cloud(d, x, y, s, (255, 255, 255))
    for layer, (col, base, amp) in enumerate((((120, 190, 110), 500, 40), ((95, 170, 90), 560, 30))):
        pts = [(0, H)] + [(x, base - amp*math.sin(x/300 + layer)) for x in range(0, W + 20, 20)] + [(W, H)]
        d.polygon([(px*SS, py*SS) for px, py in pts], fill=col)
    for i in range(160):   # grass tufts
        x, y = rng.uniform(0, W), rng.uniform(560, H)
        d.line(((x*SS, y*SS), ((x + rng.uniform(-4, 4))*SS, (y - rng.uniform(8, 16))*SS)), fill=(70, 140, 70), width=2*SS)
    return finish(im)

if __name__ == "__main__":
    import sys
    allbg = {"heat": heat, "lava": lava, "ice": ice, "desktop": desktop, "cave": cave, "grand": grand, "meadow": meadow, "nether": nether, "arena_sky": arena_sky, "field": field}
    for n in (sys.argv[1:] or allbg): allbg[n]().save(f"bg/{n}.png"); print(n)
