"""Assemble STICK WARS: THE POWER CLASH: every shot in story order + a subtle score ducked under the narration."""
import os, sys, subprocess, importlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import numpy as np, soundfile as sf
import music
CHS = ["s0", "s1", "s2", "s3", "s4", "sf"]
REORDER = {}
STYLE = {"h_01": "drone", "h_02": "drone"}
for n in ["card1", "s1_01", "s1_02", "s1_03", "s1_04", "s1_05", "s1_06", "s1_07", "s1_08", "s1_09"]: STYLE[n] = "taiko"      # slow taiko, heartbeat pulse
STYLE["s1_07b"] = "taiko"; STYLE["s1_10"] = "tense"
for n in ["card2", "s2_07b"] + [f"s2_{k:02d}" for k in range(1, 11)]: STYLE[n] = "staccato"                                           # tense strings
STYLE["s2_11"] = "tense"
for n in ["card3", "s3_08b"] + [f"s3_{k:02d}" for k in range(1, 11)]: STYLE[n] = "choir"                                              # majestic choir + timpani
STYLE.update({"s3_11": "none", "s3_12": "tense"})
for n in ["card4", "s4_01", "s4_02", "s4_02b", "s4_03"]: STYLE[n] = "tense"                                                           # ominous drone, building
for n in [f"s4_{k:02d}" for k in range(4, 12)]: STYLE[n] = "brass"
STYLE["s4_12"] = "none"
STYLE.update({"card5": "none", "sf_01": "none", "sf_02": "none", "sf_03": "none", "sf_04": "finale", "sf_05": "swell", "sf_06": "none",
              "sf_07": "swell", "sf_07b": "swell", "sf_08": "none", "sf_09": "warm", "sf_10": "warm", "sf_11": "none", "sf_end": "warm", "subscribe": "warm", "credits": "warm"})

def order():
    out = []
    for ch in CHS:
        mod = importlib.import_module(f"stickwars.{ch}")
        names = REORDER.get(ch, [s[0] for s in mod.SHOTS])
        out += [(ch, n) for n in names]
    return out

def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)

def plan_seconds():
    tot = 0
    for ch, n in order():
        tot += {s[0]: s[1] for s in importlib.import_module(f"stickwars.{ch}").SHOTS}[n]
    return tot

def build_score(od, durs, path, level=0.16, duck=0.35):
    total = sum(durs); mus = np.zeros(int(total*music.SR) + music.SR)
    t = 0.0; i = 0
    while i < len(od):
        st = STYLE.get(od[i][1], "none"); j = i; d = 0.0
        while j < len(od) and STYLE.get(od[j][1], "none") == st: d += durs[j]; j += 1
        music.place(mus, music.section(st, d + 0.6), max(0.0, t - 0.3)); t += d; i = j
    mus = mus[:int(total*music.SR)]
    g = np.ones(len(mus)); t = 0.0
    for (ch, n), d in zip(od, durs):
        cues = {s[0]: s[3] for s in importlib.import_module(f"stickwars.{ch}").SHOTS}[n]
        for t0, f, gain in cues:
            if "/vo/" in f:
                L = sf.info(os.path.join(ROOT, f)).duration
                a, b = int((t + t0 - 0.15)*music.SR), int((t + t0 + L + 0.25)*music.SR); g[max(0, a):min(len(g), b)] = duck
        t += d
    g = music.lp_fast(g, 1/(0.25*music.SR))
    sf.write(path, (mus/(np.abs(mus).max() + 1e-9)*level*g).astype(np.float32), music.SR)

if __name__ == "__main__":
    if sys.argv[1:] == ["--plan"]: print(f"{plan_seconds():.1f} s"); sys.exit()
    od = order(); files = [os.path.join(ROOT, "stickwars", "out", ch, n + ".mp4") for ch, n in od]; durs = [dur(f) for f in files]
    lst = "/tmp/claude-0/stickwars_list.txt"; open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    nomus = os.path.join(ROOT, "stickwars", "film_nomusic.mp4"); final = os.path.join(ROOT, "stick_wars.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                    "-tune", "animation", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "1", nomus], check=True)
    wav = os.path.join(ROOT, "stickwars", "music.wav"); build_score(od, durs, wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", nomus, "-i", wav, "-filter_complex",
                    "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", final], check=True)
    os.remove(nomus); print(final, f"{dur(final):.1f}s")
