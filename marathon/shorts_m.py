"""Vertical teaser shorts (1080x1920) for THE MARATHON, each ending on a cliffhanger, then 'Subscribe to see more'."""
import os, sys, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from marathon import assemble_m as A
FILM = os.path.join(ROOT, "the_marathon.mp4"); OUT = os.path.join(ROOT, "marathon", "shorts"); os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp(dir="/tmp/claude-0"); FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; VW, VH = 1080, 1920
SUB_VO = os.path.join(ROOT, "marathon", "audio", "shorts", "vo", "subscribe.wav")

SHORTS = [
 ("01_something_is_deleting_every_episode", "SOMETHING IS DELETING\nEVERY EPISODE", "9 minutes to save them all.",
  [("h_01", 0.0, 10.3), ("m1_09", 0.3, 8.0), ("m1_11", 0.0, 6.5)]),
 ("02_they_are_being_replaced", "THEY'RE BEING\nREPLACED", "The glitch isn't just deleting files anymore.",
  [("m2_03", 0.0, 5.0), ("m2_04", 0.5, 5.4), ("m2_11", 0.0, 8.0), ("m2_12", 0.0, 5.2)]),
 ("03_chased_by_themselves", "CHASED BY\nTHEMSELVES", "The duplicates copy every move.",
  [("m3_02", 0.0, 6.0), ("m3_02d", 0.0, 8.0), ("m3_04", 1.2, 7.5), ("m3_12", 0.0, 7.4)]),
 ("04_the_glitch_learned_to_build", "THE GLITCH\nLEARNED TO BUILD", "And it built something huge.",
  [("m4_04", 2.0, 10.0), ("m4_05b", 0.0, 7.0), ("m4_09", 0.5, 6.5), ("m4_11", 0.0, 7.4)]),
 ("05_one_file_left", "ONE FILE LEFT.\nNO IDEAS LEFT.", "So they make a new one.",
  [("mf_01", 0.0, 8.0), ("mf_03", 0.0, 7.0), ("mf_05", 0.0, 6.0), ("mf_06", 0.0, 1.0)]),
]

def shot_times():
    t = 0.0; out = {}
    for ch, n in A.order():
        d = A.dur(os.path.join(ROOT, "marathon", "out", ch, n + ".mp4")); out[n] = (t, d); t += d
    return out

def outlined(d, xy, text, size, fill, sw=8, maxw=VW - 90):
    f = ImageFont.truetype(FONT, size)
    while size > 20 and max(d.textlength(l, font=f) for l in text.split("\n")) + 2*sw > maxw:
        size -= 2; f = ImageFont.truetype(FONT, size)
    d.multiline_text(xy, text, font=f, fill=fill, anchor="mm", align="center", spacing=10, stroke_width=sw, stroke_fill=(11, 8, 20))

def overlay_png(hook, sub, path):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    outlined(d, (VW/2, 330), hook, 92, (255, 210, 63), sw=10); outlined(d, (VW/2, 545), sub, 44, (255, 255, 255), sw=6)
    outlined(d, (VW/2, 1640), "THE", 42, (255, 255, 255), sw=6); outlined(d, (VW/2, 1715), "MARATHON", 78, (255, 210, 63), sw=9)
    im.save(path)

def tbc_png(path):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 830, VW, 1090), fill=(0, 0, 0, 150)); outlined(d, (VW/2, 960), "TO BE CONTINUED...", 84, (255, 255, 255), sw=8); im.save(path)

def endcard_png(path):
    th = Image.open(os.path.join(ROOT, "marathon_thumbnail.png")).convert("RGB")
    bg = th.resize((int(th.width*VH/th.height), VH)).filter(ImageFilter.GaussianBlur(28))
    im = bg.crop(((bg.width - VW)//2, 0, (bg.width - VW)//2 + VW, VH))
    im = Image.blend(im, Image.new("RGB", (VW, VH)), 0.5); d = ImageDraw.Draw(im)
    im.paste(th.resize((VW, int(VW*th.height/th.width))), (0, 640)); d = ImageDraw.Draw(im)
    outlined(d, (VW/2, 360), "SUBSCRIBE\nTO SEE MORE", 110, (255, 210, 63), sw=11)
    d.rounded_rectangle((VW/2 - 260, 1360, VW/2 + 260, 1480), radius=60, fill=(204, 31, 31))
    outlined(d, (VW/2, 1420), "SUBSCRIBE", 62, (255, 255, 255), sw=0)
    outlined(d, (VW/2, 1590), "Full video on the channel", 50, (255, 255, 255), sw=6)
    im.save(path)
    cap = Image.open(path).convert("RGBA"); d2 = ImageDraw.Draw(cap)
    outlined(d2, (VW/2, 1760), "Subscribe to see more.", 58, (255, 255, 255), sw=7); cap.convert("RGB").save(path.replace(".png", "_cap.png"))

def run(cmd): subprocess.run(cmd, check=True)

import importlib, re, textwrap, soundfile as sf
def vo_text(path):
    m = re.search(r"marathon/audio/(\w+)/vo/(\w+)\.wav", path)
    return importlib.import_module(f"marathon.{m.group(1)}").VO[m.group(2)]

def chunks(text, start, length):
    """Split a narration line into caption chunks (sentence by sentence, wrapped to 2 lines), timed by length."""
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    out = []
    for p in parts:   # very long sentences split at a comma
        if len(p) > 60 and "," in p:
            a, b = p.split(",", 1); out += [a + ",", b.strip()]
        else: out.append(p)
    fit = []
    for p in out:   # anything longer than two caption lines is split into balanced halves
        while len(textwrap.wrap(p, 26)) > 2:
            w = p.split(); h = len(w)//2; fit.append(" ".join(w[:h])); p = " ".join(w[h:])
        fit.append(p)
    out = fit
    total = sum(len(p) for p in out); t = start; res = []
    for p in out:
        d = length*len(p)/total; res.append((t, t + d, "\n".join(textwrap.wrap(p, 26)))); t += d
    return res

def captions(segs, times):
    caps = []; off = 0.0
    for shot, a, b in segs:
        s0, d = times[shot]; seg_len = (b if b is not None else d) - a
        ch = next(c for c, n in A.order() if n == shot)
        cues = {x[0]: x[3] for x in importlib.import_module(f"marathon.{ch}").SHOTS}[shot]
        for t0, f, g in cues:
            if "/vo/" not in f or g <= 0: continue
            L = sf.info(os.path.join(ROOT, f)).duration
            for cs, ce, txt in chunks(vo_text(f), t0 - a, L):
                cs2, ce2 = max(cs, 0), min(ce, seg_len)
                if ce2 - cs2 > 0.25: caps.append((off + cs2, off + ce2, txt))
        off += seg_len
    return caps

def caption_png(text, path, y=1370):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    outlined(d, (VW/2, y), text, 58, (255, 255, 255), sw=7)
    im.save(path)
ENC = ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1"]

def make(slug, hook, sub, segs, times):
    parts = []
    for k, (shot, a, b) in enumerate(segs):
        s0, d = times[shot]; dur = (b if b is not None else d) - a; p = os.path.join(TMP, f"{slug}_{k}.mp4"); parts.append(p)
        run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s0 + a:.3f}", "-t", f"{dur:.3f}", "-i", FILM, "-vf", "fade=in:st=0:d=0.15",
             "-af", f"afade=in:st=0:d=0.12,afade=out:st={max(0, dur - 0.15):.3f}:d=0.15"] + ENC + [p])
    lst = os.path.join(TMP, f"{slug}.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(TMP, f"{slug}_h.mp4"); run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    dur = A.dur(joined); ov = os.path.join(TMP, f"{slug}_ov.png"); overlay_png(hook, sub, ov); tbc = os.path.join(TMP, "tbc.png"); tbc_png(tbc)
    hold = 1.6; body = os.path.join(TMP, f"{slug}_v.mp4")
    caps = captions(segs, times); cap_in = []
    for k, (cs, ce, txt) in enumerate(caps):
        cp = os.path.join(TMP, f"{slug}_cap{k}.png"); caption_png(txt, cp); cap_in += ["-loop", "1", "-i", cp]
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={hold},split[a][b];"
          f"[a]scale={VW}:{VH}:force_original_aspect_ratio=increase,crop={VW}:{VH},boxblur=24:2,eq=brightness=-0.15[bg];"
          f"[b]scale={VW}:-2[fg];[bg][fg]overlay=0:(H-h)/2[v1];[v1][1:v]overlay=0:0[v2];[v2][2:v]overlay=0:0:enable='gte(t,{dur:.3f})'[c0]")
    for k, (cs, ce, txt) in enumerate(caps):
        fc += f";[c{k}][{3 + k}:v]overlay=0:0:enable='between(t,{cs:.2f},{ce:.2f})'[c{k + 1}]"
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined, "-loop", "1", "-i", ov, "-loop", "1", "-i", tbc] + cap_in + ["-filter_complex", fc,
         "-map", f"[c{len(caps)}]", "-map", "0:a", "-af", f"apad=pad_dur={hold}", "-t", f"{dur + hold:.3f}"] + ENC + [body])
    ec = os.path.join(TMP, "endcard.png"); endcard_png(ec); end = os.path.join(TMP, f"{slug}_end.mp4")
    sub_len = sf.info(SUB_VO).duration
    run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", "3.5", "-i", ec, "-loop", "1", "-t", "3.5", "-i", ec.replace(".png", "_cap.png"),
         "-i", os.path.join(ROOT, "sfx/bass_hit.wav"), "-i", SUB_VO,
         "-filter_complex", f"[0:v][1:v]overlay=0:0:enable='between(t,0.35,{0.35 + sub_len + 0.3:.2f})',fade=in:st=0:d=0.25,fade=out:st=3.2:d=0.3[v];"
                            "[2:a]volume=0.5[b];[3:a]adelay=350|350,volume=1.2[n];[b][n]amix=inputs=2:duration=longest:normalize=0,apad[a]",
         "-map", "[v]", "-map", "[a]", "-t", "3.5"] + ENC + [end])
    lst2 = os.path.join(TMP, f"{slug}_f.txt"); open(lst2, "w").write(f"file '{body}'\nfile '{end}'\n")
    final = os.path.join(OUT, f"{slug}.mp4"); run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst2, "-c", "copy", final])
    return final

if __name__ == "__main__":
    import engine
    engine.make_vo(os.path.join(ROOT, "marathon", "audio", "shorts"), {"subscribe": "Subscribe to see more."})
    times = shot_times(); only = sys.argv[1:]
    for slug, hook, sub, segs in SHORTS:
        if only and not any(o in slug for o in only): continue
        f = make(slug, hook, sub, segs, times); print(f"{os.path.basename(f)}  {A.dur(f):.1f}s")
