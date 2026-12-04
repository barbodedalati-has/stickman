"""Assemble THE MARATHON: every shot in story order + a subtle score ducked under the narration."""
import os, sys, subprocess, importlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import numpy as np, soundfile as sf
import music
CHS = ["m0", "m1", "m2", "m3", "m4", "mf"]
REORDER = {"m3": ["card3", "m3_01", "m3_02", "m3_02d", "m3_04", "m3_05", "m3_06", "m3_07", "m3_08", "m3_10", "m3_11", "m3_12"]}
STYLE = {"h_01": "drone", "h_02": "drone"}
for n in ["card1", "m1_01", "m1_02", "m1_03", "m1_04", "m1_05", "m1_06", "m1_07", "m1_08"]: STYLE[n] = "song"       # nostalgic piano
for n in ["m1_09", "m1_10", "m1_11"]: STYLE[n] = "tense"
for n in ["card2", "m2_01", "m2_02", "m2_03", "m2_04", "m2_05", "m2_06", "m2_07", "m2_08", "m2_09", "m2_10"]: STYLE[n] = "wood"  # driving percussion
STYLE.update({"m2_11": "tense", "m2_12": "tense"})
for n in REORDER["m3"]: STYLE[n] = "brass"                                                                        # pounding low brass
STYLE.update({"m3_06": "none", "m3_07": "none", "m3_11": "none", "m3_12": "tense"})                               # the music drops when Orange stands still
for n in ["card4", "m4_01", "m4_02", "m4_03"]: STYLE[n] = "heroic"
for n in ["m4_04", "m4_05", "m4_05b", "m4_06", "m4_07", "m4_08", "m4_09", "m4_10"]: STYLE[n] = "finale"
STYLE["m4_11"] = "none"                                                                                            # total silence
STYLE.update({"card5": "none", "mf_01": "none", "mf_02": "none", "mf_03": "none", "mf_04": "swell", "mf_05": "none", "mf_06": "none",
              "mf_07": "swell", "mf_08": "triumph", "mf_09": "warm", "mf_10": "none", "mf_end": "warm", "subscribe": "warm", "credits": "warm"})

def order():
    out = []
    for ch in CHS:
        mod = importlib.import_module(f"marathon.{ch}")
        names = REORDER.get(ch, [s[0] for s in mod.SHOTS])
        out += [(ch, n) for n in names]
    return out

def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)

def plan_seconds():
    tot = 0
    for ch, n in order():
        tot += {s[0]: s[1] for s in importlib.import_module(f"marathon.{ch}").SHOTS}[n]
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
        cues = {s[0]: s[3] for s in importlib.import_module(f"marathon.{ch}").SHOTS}[n]
        for t0, f, gain in cues:
            if "/vo/" in f:
                L = sf.info(os.path.join(ROOT, f)).duration
                a, b = int((t + t0 - 0.15)*music.SR), int((t + t0 + L + 0.25)*music.SR); g[max(0, a):min(len(g), b)] = duck
        t += d
    g = music.lp_fast(g, 1/(0.25*music.SR))
    sf.write(path, (mus/(np.abs(mus).max() + 1e-9)*level*g).astype(np.float32), music.SR)

if __name__ == "__main__":
    if sys.argv[1:] == ["--plan"]: print(f"{plan_seconds():.1f} s"); sys.exit()
    od = order(); files = [os.path.join(ROOT, "marathon", "out", ch, n + ".mp4") for ch, n in od]; durs = [dur(f) for f in files]
    lst = "/tmp/claude-0/marathon_list.txt"; open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    nomus = os.path.join(ROOT, "marathon", "film_nomusic.mp4"); final = os.path.join(ROOT, "the_marathon.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                    "-tune", "animation", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "1", nomus], check=True)
    wav = os.path.join(ROOT, "marathon", "music.wav"); build_score(od, durs, wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", nomus, "-i", wav, "-filter_complex",
                    "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", final], check=True)
    os.remove(nomus); print(final, f"{dur(final):.1f}s")
