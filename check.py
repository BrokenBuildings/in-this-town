"""Checks the finished sound and picture:  python check.py
Listens to the mix to see whether every word can still be heard, and looks for black or frozen stretches in the film. Different spellings (94 for ninety-four) are fine."""
import difflib, json, re, subprocess, sys
import kit; kit.ready()
import numpy as np
from faster_whisper import WhisperModel
from kit import WORK
look = subprocess.Popen(["ffmpeg", "-hide_banner", "-nostats", "-i", str(WORK / "film.mp4"), "-vf", "scale=270:-2,blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0005:d=0.25", "-an", "-f", "null", "-"], stderr=subprocess.PIPE, text=True) if (WORK / "film.mp4").exists() else None
key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); said = [key(w["w"]) for w in json.loads((WORK / "words.json").read_text(encoding="utf-8"))["words"]]
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(WORK / "mix.wav"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
parts, _ = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4).transcribe(a, language="en", beam_size=1, condition_on_previous_text=False)
got = [key(w) for s in parts for w in s.text.split()]; m = difflib.SequenceMatcher(None, said, got, autojunk=False)
print(f"{sum(b.size for b in m.get_matching_blocks())} of {len(said)} words heard as written")
for op, i, j, k, l in m.get_opcodes():
    if op != "equal": print(" ", " ".join(said[i:j]) or "(nothing)", "->", " ".join(got[k:l]) or "(not heard)")
if look: bad = [x.split("] ", 1)[-1].strip() for x in look.communicate()[1].splitlines() if "black_start" in x or "freeze_" in x]; print("black or frozen: " + ("; ".join(bad) or "none"))
