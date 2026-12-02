"""LOCKED narrator voice (v1): Kokoro 'af_heart', American English, speed 0.9.

Usage:  python3 narrate.py "Text to read." out.mp3
Setup:  pip install kokoro-onnx soundfile   (ffmpeg needed for .mp3 output)
Model files are downloaded on first run into ./.kokoro/ (not committed).
"""
import os, sys, subprocess, tempfile, urllib.request

VOICE, LANG, SPEED = "af_heart", "en-us", 0.9   # LOCKED — do not change
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.int8.onnx", "voices-v1.0.bin"]
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".kokoro")

def _models():
    os.makedirs(DIR, exist_ok=True)
    for f in FILES:
        p = os.path.join(DIR, f)
        if not os.path.exists(p):
            print(f"downloading {f} ...", file=sys.stderr)
            urllib.request.urlretrieve(BASE + f, p)
    return [os.path.join(DIR, f) for f in FILES]

# Words the voice misreads -> (wrong phonemes, right phonemes). Applied automatically.
FIXES = {"read the": ("ɹˈiːd ðɪ", "ɹˈɛd ðɪ")}  # past tense "read" (sounds like "red"), not "reed"

def narrate(text, out_path):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(*_models())
    ph = k.tokenizer.phonemize(text, LANG)
    for word, (bad, good) in FIXES.items():
        if word in text.lower(): ph = ph.replace(bad, good)
    audio, sr = k.create(ph, voice=VOICE, speed=SPEED, lang=LANG, is_phonemes=True)
    if out_path.endswith(".wav"):
        sf.write(out_path, audio, sr)
        return out_path
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        sf.write(tmp.name, audio, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-b:a", "128k", out_path], check=True)
    return out_path

if __name__ == "__main__":
    narrate(sys.argv[1], sys.argv[2])
