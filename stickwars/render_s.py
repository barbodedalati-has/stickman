"""Render a Stick Wars chapter: python3 stickwars/render_m.py m1 [shot ...]"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import engine, importlib
ch = sys.argv[1]; only = sys.argv[2:]
mod = importlib.import_module(f"stickwars.{ch}")
engine.make_vo(os.path.join(ROOT, "stickwars", "audio", ch), mod.VO)
out = engine.render_chapter(f"stickwars.{ch}", os.path.join(ROOT, "stickwars", "out", ch), os.path.join(ROOT, "stickwars", "out", f"{ch}.mp4"), only)
print("\n".join(out))
