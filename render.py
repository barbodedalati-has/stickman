"""Render a chapter: python3 render.py ch2 [shot ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, importlib
ch = sys.argv[1]; only = sys.argv[2:]
mod = importlib.import_module(f"{ch}.shots")
engine.make_vo(os.path.join(engine.ROOT, ch), mod.VO)
out = engine.render_chapter(f"{ch}.shots", os.path.join(engine.ROOT, ch, "out"), os.path.join(engine.ROOT, ch, f"{ch}.mp4"), only)
print("\n".join(out))
