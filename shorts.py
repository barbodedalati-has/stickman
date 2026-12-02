"""Vertical teaser shorts (1080x1920) cut from the finished film, each ending on a cliffhanger + end card."""
import os, sys, subprocess, importlib, importlib.util, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import assemble
FILM = os.path.join(ROOT, "parkour_the_last_block.mp4")
OUT = os.path.join(ROOT, "shorts"); os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp(dir="/tmp/claude-0")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VW, VH = 1080, 1920

def shot_times():
    t = 0.0; out = {}
    for ch, name in assemble.ORDER:
        p = os.path.join(ROOT, ch, "out", name + ".mp4")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
        out[name] = (t, d); t += d
    return out

# each segment: (shot, start offset within shot, end offset within shot or None for whole)
SHORTS = [
 ("01_the_block_is_breaking", "THE FINISH BLOCK\nIS BREAKING", "They have 9 minutes.\nThe course isn't even built yet.",
  [("h1", 0.0, 8.2), ("c1_01", 0.4, 10.5), ("c1_02", 0.0, 4.0), ("c1_05", 0.0, 8.0), ("c1_06", 0.0, 2.2)]),
 ("02_red_had_one_job", "RED HAD\nONE JOB", "Speed is not a personality.",
  [("c1_03", 0.0, 5.5), ("x1_redpeel", 2.6, 6.0), ("c2_04", 0.0, 8.4)]),
 ("03_one_wrong_note", "ONE WRONG NOTE\nAND IT'S OVER", "Every step on this bridge plays a note.",
  [("c3_01", 0.3, 7.6), ("c3_03", 0.4, 3.8), ("c3_04", 1.5, 6.2), ("c3_05", 0.0, 2.2)]),
 ("04_the_floor_is_lava", "THE FLOOR IS LAVA.\nLITERALLY.", "The slabs sink in two seconds.",
  [("c4_01", 0.4, 6.4), ("c4_03", 1.3, 7.3), ("c4_04", 0.6, 5.6), ("c4_06", 1.6, 6.0), ("c4_07", 0.0, 3.4)]),
 ("05_one_gap_left", "ONE GAP LEFT.\nNOTHING TO BUILD WITH.", "Except each other.",
  [("f_04", 0.8, 5.5), ("f_05", 0.4, 6.0), ("f_06", 0.0, 5.3), ("f_07", 0.0, 4.4)]),
]

def outlined(d, xy, text, size, fill, sw=8, anchor="mm", spacing=10, maxw=VW - 90):
    f = ImageFont.truetype(FONT, size)
    while size > 20 and max(d.textlength(line, font=f) for line in text.split("\n")) + 2*sw > maxw:   # shrink to fit
        size -= 2; f = ImageFont.truetype(FONT, size)
    d.multiline_text(xy, text, font=f, fill=fill, anchor=anchor, align="center", spacing=spacing, stroke_width=sw, stroke_fill=(20, 14, 6))

def overlay_png(hook, sub, path):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    outlined(d, (VW/2, 330), hook, 92, (255, 214, 63), sw=10)
    outlined(d, (VW/2, 545), sub, 44, (255, 255, 255), sw=6)
    outlined(d, (VW/2, 1440), "PARKOUR:", 46, (255, 255, 255), sw=6)
    outlined(d, (VW/2, 1520), "THE LAST BLOCK", 76, (255, 214, 63), sw=9)
    im.save(path)

def tbc_png(path):
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 830, VW, 1090), fill=(0, 0, 0, 150))
    outlined(d, (VW/2, 960), "TO BE CONTINUED...", 84, (255, 255, 255), sw=8)
    im.save(path)

def endcard_png(path):
    im = Image.new("RGB", (VW, VH), (10, 10, 14)); d = ImageDraw.Draw(im)
    th = Image.open(os.path.join(ROOT, "thumbnail.png")).convert("RGB")
    bg = th.resize((int(th.width*VH/th.height), VH)).filter(ImageFilter.GaussianBlur(28))
    im.paste(bg.crop(((bg.width - VW)//2, 0, (bg.width - VW)//2 + VW, VH)), (0, 0))
    im = Image.blend(im, Image.new("RGB", (VW, VH), (0, 0, 0)), 0.45); d = ImageDraw.Draw(im)
    im.paste(th.resize((VW, int(VW*th.height/th.width))), (0, 660))
    outlined(d, (VW/2, 400), "WHAT HAPPENS\nNEXT?", 110, (255, 214, 63), sw=11)
    outlined(d, (VW/2, 1440), "Watch the full video", 64, (255, 255, 255), sw=7)
    outlined(d, (VW/2, 1540), "on the channel", 52, (255, 255, 255), sw=6)
    im.save(path)

def run(cmd): subprocess.run(cmd, check=True)

def make(slug, hook, sub, segs, times):
    # 1) cut the segments out of the finished film (with music) and join them
    parts = []
    for k, (shot, a, b) in enumerate(segs):
        s0, d = times[shot]; start = s0 + a; dur = (b if b is not None else d) - a
        p = os.path.join(TMP, f"{slug}_{k}.mp4"); parts.append(p)
        run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", FILM,
             "-vf", "fade=in:st=0:d=0.15", "-af", f"afade=in:st=0:d=0.12,afade=out:st={max(0, dur-0.15):.3f}:d=0.15",
             "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1", p])
    lst = os.path.join(TMP, f"{slug}.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(TMP, f"{slug}_h.mp4")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", joined], capture_output=True, text=True).stdout)
    # 2) vertical layout: blurred fill behind, the 16:9 picture in the middle, hook text on top,
    #    then freeze the cliffhanger frame under "TO BE CONTINUED..."
    ov = os.path.join(TMP, f"{slug}_ov.png"); overlay_png(hook, sub, ov)
    tbc = os.path.join(TMP, "tbc.png"); tbc_png(tbc)
    hold = 1.6; body = os.path.join(TMP, f"{slug}_v.mp4")
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={hold},split[a][b];"
          f"[a]scale={VW}:{VH}:force_original_aspect_ratio=increase,crop={VW}:{VH},boxblur=24:2,eq=brightness=-0.12[bg];"
          f"[b]scale={VW}:-2[fg];[bg][fg]overlay=0:(H-h)/2[v1];"
          f"[v1][1:v]overlay=0:0[v2];[v2][2:v]overlay=0:0:enable='gte(t,{dur:.3f})'[v]")
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined, "-loop", "1", "-i", ov, "-loop", "1", "-i", tbc,
         "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-af", f"apad=pad_dur={hold}",
         "-t", f"{dur + hold:.3f}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1", body])
    # 3) end card with a bass hit
    ec = os.path.join(TMP, "endcard.png"); endcard_png(ec); end = os.path.join(TMP, f"{slug}_end.mp4")
    run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", "3.0", "-i", ec, "-i", os.path.join(ROOT, "sfx/bass_hit.wav"),
         "-vf", "fade=in:st=0:d=0.25,fade=out:st=2.7:d=0.3", "-af", "volume=0.7,apad", "-t", "3.0",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1", end])
    lst2 = os.path.join(TMP, f"{slug}_f.txt"); open(lst2, "w").write(f"file '{body}'\nfile '{end}'\n")
    final = os.path.join(OUT, f"{slug}.mp4")
    run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst2, "-c", "copy", final])
    return final

if __name__ == "__main__":
    times = shot_times(); only = sys.argv[1:]
    for slug, hook, sub, segs in SHORTS:
        if only and not any(o in slug for o in only): continue
        f = make(slug, hook, sub, segs, times)
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
        print(f"{os.path.basename(f)}  {d:.1f}s")
