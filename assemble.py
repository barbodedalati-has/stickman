"""Join every shot, in story order, into the full film."""
import os, sys, subprocess, importlib, importlib.util
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
ORDER = [
 ("ch1", "h1"), ("ch1x", "card1"), ("ch1x", "x1_tour"), ("ch1", "c1_01"), ("ch1", "c1_02"), ("ch1", "c1_03"), ("ch1x", "x1_redpeel"),
 ("ch1", "c1_04"), ("ch1x", "x1_bluetip"), ("ch1", "c1_05"), ("ch1x", "x1_climb"), ("ch1", "c1_06"),
 ("ch2", "card2"), ("ch2", "c2_01"), ("ch2", "c2_02"), ("ch2", "x2_green"), ("ch2", "x2_purple"), ("ch2", "c2_03"), ("ch2", "c2_04"),
 ("ch2", "x2_hole"), ("ch2", "c2_05"), ("ch2", "x2_walk"), ("ch2", "c2_06"), ("ch2", "c2_07"),
 ("ch3", "card3"), ("ch3", "x3_test"), ("ch3", "c3_01"), ("ch3", "c3_02"), ("ch3", "c3_03"), ("ch3", "c3_04"), ("ch3", "x3_march2"),
 ("ch3", "c3_05"), ("ch3", "x3_frozen"), ("ch3", "c3_06"), ("ch3", "x3_breathe"), ("ch3", "c3_07"),
 ("ch4", "card4"), ("ch4", "x4_pan"), ("ch4", "c4_01"), ("ch4", "c4_02"), ("ch4", "x4_orange"), ("ch4", "c4_03"), ("ch4", "c4_04"),
 ("ch4", "x4_purple_pose"), ("ch4", "c4_05"), ("ch4", "c4_06"), ("ch4", "x4_search"), ("ch4", "c4_07"),
 ("ch5", "card5"), ("ch5", "c5_01"), ("ch5", "x5_strain"), ("ch5", "c5_02"), ("ch5", "c5_03"), ("ch5", "c5_04"), ("ch5", "x5_ice_slip"),
 ("ch5", "c5_05"), ("ch5", "x5_purple_spin"), ("ch5", "x5_tower_pan"), ("ch5", "c5_06"),
 ("fin", "card6"), ("fin", "f_01"), ("fin", "f_02"), ("fin", "xf_climb2"), ("fin", "f_03"), ("fin", "f_04"), ("fin", "f_05"), ("fin", "f_06"),
 ("fin", "f_07"), ("fin", "xf_slowmo"), ("fin", "f_08"), ("fin", "f_09"), ("fin", "xf_rebuild"), ("fin", "f_10"), ("fin", "f_11"), ("fin", "f_end"),
 ("fin", "credits"),
]
def planned_seconds():
    tot = 0
    for ch, name in ORDER:
        if ch == "ch1":
            spec = importlib.util.spec_from_file_location("a1", os.path.join(ROOT, "ch1/animate_ch1.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        else: m = importlib.import_module(f"{ch}.shots")
        tot += {s[0]: s[1] for s in m.SHOTS}[name]
    return tot
if __name__ == "__main__":
    if sys.argv[1:] == ["--plan"]: print(f"{planned_seconds():.1f} s"); sys.exit()
    lst = "/tmp/claude-0/film_list.txt"
    with open(lst, "w") as f:
        for ch, name in ORDER: f.write(f"file '{os.path.join(ROOT, ch, 'out', name + '.mp4')}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                    "-tune", "animation", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "1",
                    os.path.join(ROOT, "film_nomusic.mp4")], check=True)
    # score: subtle music under everything, ducked under the narration
    import music
    music.build(ORDER, os.path.join(ROOT, "music.wav"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(ROOT, "film_nomusic.mp4"), "-i", os.path.join(ROOT, "music.wav"),
                    "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    os.path.join(ROOT, "parkour_the_last_block.mp4")], check=True)
    os.remove(os.path.join(ROOT, "film_nomusic.mp4"))
