"""Subtle procedural score for PARKOUR: THE LAST BLOCK, laid against the assembled timeline.

Builds music.wav (48 kHz mono) section by section from the script's music cues, ducks it under
every narration line, and is mixed under the film's dialogue/SFX track by assemble.py.
"""
import os, sys, subprocess, json, importlib, importlib.util
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
SR = 48000
rng = np.random.default_rng(21)

def t_(d): return np.arange(int(d*SR))/SR
def env(n, a, r):
    e = np.ones(n); A = min(n, int(a*SR)); R = min(n, int(r*SR))
    if A: e[:A] = np.linspace(0, 1, A)
    if R: e[-R:] *= np.linspace(1, 0, R)
    return e
def lp(x, k):
    y = np.empty_like(x); a = 0.0
    for i, v in enumerate(x): a += k*(v-a); y[i] = a
    return y
def lp_fast(x, k, passes=1):
    """Moving-average lowpass (window ~1/k samples) via cumulative sums: fast on long signals."""
    n = max(1, int(1/k))
    for _ in range(passes):
        c = np.cumsum(np.concatenate([np.zeros(1), x])); y = (c[n:] - c[:-n])/n
        pad = len(x) - len(y); x = np.concatenate([np.full(pad//2, y[0]), y, np.full(pad - pad//2, y[-1])])
    return x
def hz(m): return 440.0*2**((m-69)/12)

# ---------------------------------------------------------------- instruments
def pad(notes, d, bright=0.3):
    tt = t_(d); x = np.zeros(len(tt))
    for m in notes:
        f = hz(m)
        for det in (-0.12, 0.0, 0.13):
            x += np.sin(2*np.pi*f*(1+det/100)*tt + rng.uniform(0, 6))
        x += bright*0.5*np.sin(2*np.pi*2*f*tt)
    return x/len(notes)/3*env(len(tt), min(0.6, d/3), min(0.8, d/3))
def bass(m, d):
    tt = t_(d); f = hz(m)
    return (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt))*env(len(tt), 0.02, d*0.5)
def pluck(m, d=0.8, decay=5.0):
    tt = t_(d); f = hz(m)
    return (np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*2*f*tt)*np.exp(-tt*8))*np.exp(-tt*decay)
def tick(d=0.05):
    tt = t_(d); n = rng.standard_normal(len(tt)); return (n - lp_fast(n, 0.3))*np.exp(-tt*120)
def wood(m=79, d=0.12):
    tt = t_(d); return np.sin(2*np.pi*hz(m)*tt)*np.exp(-tt*45)
def tom(m=40, d=0.5):
    tt = t_(d); f = hz(m)*(1 + 0.6*np.exp(-tt*18)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*7)
def snare(d=0.18):
    tt = t_(d); n = rng.standard_normal(len(tt)); return ((n - lp_fast(n, 0.2))*0.7 + 0.3*np.sin(2*np.pi*190*tt))*np.exp(-tt*22)
def brass(notes, d):
    tt = t_(d); x = np.zeros(len(tt))
    for m in notes:
        f = hz(m); x += 2*((f*tt) % 1) - 1
    x = lp_fast(x/len(notes), 0.04, 2)
    return x*env(len(tt), 0.08, 0.3)

def place(buf, sig, at, gain=1.0):
    i = int(at*SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += sig[:j-i]*gain

# ---------------------------------------------------------------- section styles
AM = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]     # Am F C G
DM = [(50, [50, 53, 57]), (46, [46, 50, 53]), (48, [48, 52, 55]), (45, [45, 49, 52])]     # Dm Bb C A
CM = [(48, [48, 52, 55, 59]), (45, [45, 48, 52, 55]), (53, [53, 57, 60, 64]), (55, [55, 59, 62, 65])]  # Cmaj7 Am7 Fmaj7 G7

def section(style, d):
    buf = np.zeros(int(d*SR) + SR)
    if style == "none": return buf[:int(d*SR)]
    bpm = {"taiko": 84, "staccato": 132, "choir": 70, "drone": 60, "tick": 104, "wood": 118, "song": 96, "brass": 126, "heroic": 112, "ice": 100,
           "tense": 70, "finale": 116, "swell": 72, "triumph": 108, "warm": 84}[style]
    beat = 60/bpm; bar = 4*beat; prog = {"taiko": DM, "staccato": DM, "choir": CM, "brass": DM, "heroic": DM, "tense": DM, "warm": CM, "triumph": CM, "ice": CM, "song": CM}.get(style, AM)
    nbars = int(d/bar) + 1
    for b in range(nbars):
        t0 = b*bar; root, chord = prog[b % 4]
        if style in ("drone", "tense"):
            place(buf, pad([root-12, root-5], bar*1.05, 0.1), t0, 0.5)
            continue
        place(buf, pad([c for c in chord], bar*1.05, 0.25 if style != "warm" else 0.1), t0, 0.32 if style != "swell" else 0.45 + 0.4*b/max(1, nbars))
        if style not in ("swell",): place(buf, bass(root-12, bar*0.9), t0, 0.35)
        for k in range(4):
            tb = t0 + k*beat
            if style == "tick":
                place(buf, tick(), tb, 0.25); place(buf, tick(), tb + beat/2, 0.12)
            elif style == "wood":
                place(buf, wood(79 if k % 2 == 0 else 74), tb, 0.30); place(buf, wood(84), tb + beat*0.75, 0.15)
            elif style == "song":
                place(buf, pluck(chord[k % len(chord)] + 12, 0.9), tb, 0.22)
                if k == 3: place(buf, pluck(chord[0] + 24, 0.7), tb + beat/2, 0.12)
            elif style == "taiko":
                place(buf, tom(36, 0.7), tb, 0.55 if k in (0, 2) else 0.25)
                if k == 3: place(buf, tom(41, 0.4), tb + beat/2, 0.3)
            elif style == "staccato":
                for e in range(2): place(buf, pluck(chord[(k*2 + e) % len(chord)], 0.18, 18), tb + e*beat/2, 0.28)
                if k % 2 == 0: place(buf, tick(), tb, 0.12)
            elif style == "choir":
                if k == 0: place(buf, pad([c + 12 for c in chord], bar*1.05, 0.05), tb, 0.25)
                if k in (0, 2): place(buf, tom(33, 1.0), tb, 0.3)
            elif style == "brass":
                place(buf, tom(38 if k % 2 == 0 else 43), tb, 0.45)
                if k == 0: place(buf, brass([root - 12, root - 5], bar*0.9), tb, 0.35)
            elif style == "heroic":
                for r in range(4): place(buf, snare(), tb + r*beat/4, 0.10 + 0.05*(r == 0))
                if k == 0: place(buf, brass([root, root + 7], bar*0.8), tb, 0.25)
            elif style == "ice":
                place(buf, pluck(chord[(k*2) % len(chord)] + 24, 0.6, 7), tb, 0.16)
            elif style == "finale":
                place(buf, tom(40), tb, 0.30); place(buf, tick(), tb + beat/2, 0.15)
                place(buf, pluck(chord[k % len(chord)] + 12, 0.7), tb, 0.15)
                if k == 0: place(buf, brass([root - 12, root], bar*0.9), tb, 0.22)
            elif style == "triumph":
                place(buf, pluck(chord[k % len(chord)] + 12, 1.0, 3.5), tb, 0.22); place(buf, tom(43), tb, 0.18 if k % 2 == 0 else 0)
            elif style == "warm":
                place(buf, pluck(chord[k % len(chord)] + 12, 1.2, 2.5), tb, 0.15)
    out = buf[:int(d*SR)]
    f = min(len(out)//2, int(0.6*SR)); out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    return out

# shot -> style (sections are runs of shots sharing a style)
STYLE = {"h1": "drone"}
for n in ["card1", "x1_tour", "c1_01", "c1_02", "c1_03", "x1_redpeel", "c1_04", "x1_bluetip", "c1_05", "x1_climb", "c1_06"]: STYLE[n] = "tick"
for n in ["card2", "c2_01", "c2_02", "x2_green", "x2_purple", "c2_03", "c2_04", "x2_hole", "c2_05", "x2_walk", "c2_06", "c2_07"]: STYLE[n] = "wood"
for n in ["card3", "x3_test", "c3_01", "c3_02", "c3_03", "c3_04", "x3_march2", "c3_05", "x3_frozen", "c3_06", "x3_breathe"]: STYLE[n] = "song"
STYLE.update({"c3_04": "none", "x3_march2": "none", "c3_05": "none", "x3_frozen": "none", "c3_06": "tense", "c3_07": "none"})   # the bridge makes its own music; then silence
for n in ["card4", "x4_pan", "c4_01", "c4_02", "x4_orange", "c4_03", "c4_04", "x4_purple_pose", "c4_05"]: STYLE[n] = "brass"
STYLE.update({"c4_06": "none", "x4_search": "none", "c4_07": "none"})                    # music cuts when the pig is missing
for n in ["card5", "c5_01", "x5_strain", "c5_02"]: STYLE[n] = "heroic"
STYLE.update({"c5_03": "warm", "c5_04": "ice", "x5_ice_slip": "ice", "c5_05": "ice", "x5_purple_spin": "ice", "x5_tower_pan": "tense", "c5_06": "tense"})
for n in ["card6", "f_01", "f_02", "xf_climb2", "f_03", "f_04"]: STYLE[n] = "finale"
STYLE.update({"f_05": "none", "f_06": "none", "f_07": "swell", "xf_slowmo": "swell", "f_08": "swell", "f_09": "triumph", "xf_rebuild": "triumph",
              "f_10": "warm", "f_11": "none", "f_end": "warm", "credits": "warm"})

def shot_durations(order):
    out = []
    for ch, name in order:
        p = os.path.join(ROOT, ch, "out", name + ".mp4")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                 capture_output=True, text=True).stdout.strip())
        out.append(d)
    return out

def vo_spans(order, durs):
    """Absolute (start, end) of every narration line in the film."""
    spans = []; t = 0.0
    for (ch, name), d in zip(order, durs):
        if ch == "ch1":
            spec = importlib.util.spec_from_file_location("a1", os.path.join(ROOT, "ch1/animate_ch1.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        else: m = importlib.import_module(f"{ch}.shots")
        cues = {s[0]: s[3] for s in m.SHOTS}[name]
        for t0, f, g in cues:
            if "/vo/" in f and g > 0:
                info = sf.info(os.path.join(ROOT, f)); spans.append((t + t0, t + t0 + info.duration))
        t += d
    return spans

def build(order, out_path, level=0.16, duck=0.35):
    durs = shot_durations(order); total = sum(durs)
    music = np.zeros(int(total*SR) + SR)
    # group consecutive shots with the same style into one continuous section
    t = 0.0; i = 0
    while i < len(order):
        st = STYLE.get(order[i][1], "none"); j = i; d = 0.0
        while j < len(order) and STYLE.get(order[j][1], "none") == st: d += durs[j]; j += 1
        sec = section(st, d + 0.6)   # small overlap for crossfades
        place(music, sec, max(0.0, t - 0.3))
        t += d; i = j
    music = music[:int(total*SR)]
    # duck under narration (smooth 0.25 s ramps)
    g = np.ones(len(music))
    for a, b in vo_spans(order, durs):
        i0, i1 = int((a - 0.15)*SR), int((b + 0.25)*SR); g[max(0, i0):min(len(g), i1)] = duck
    g = lp_fast(g, 1/(0.25*SR))
    music = music/(np.abs(music).max() + 1e-9)*level*g
    sf.write(out_path, music.astype(np.float32), SR)
    return total

if __name__ == "__main__":
    import assemble
    print(build(assemble.ORDER, os.path.join(ROOT, "music.wav")))
