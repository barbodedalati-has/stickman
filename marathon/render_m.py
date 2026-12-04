"""Render a Marathon chapter: python3 marathon/render_m.py m1 [shot ...]"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import engine, importlib
ch = sys.argv[1]; only = sys.argv[2:]
mod = importlib.import_module(f"marathon.{ch}")
engine.make_vo(os.path.join(ROOT, "marathon", "audio", ch), mod.VO)
out = engine.render_chapter(f"marathon.{ch}", os.path.join(ROOT, "marathon", "out", ch), os.path.join(ROOT, "marathon", "out", f"{ch}.mp4"), only)
print("\n".join(out))
