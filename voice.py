"""Reads story.json aloud. Every line is its own clip, so its time is exact; the words inside it are timed by speech-to-text.
  python voice.py      writes work/voice.wav and work/words.json
  python voice.py listen    only the sound, to judge first: voice for approval.mp3
  python voice.py time      times the words again without recording"""
import json, re, subprocess, sys, wave
from pathlib import Path
import kit
if __name__ == "__main__" and "--inside" not in sys.argv: kit.ready()
import numpy as np
from kit import HERE, WORK, VOICE, SPEAK
RATE = 24000; LEAD = .12

def inside():
    from kokoro_onnx import Kokoro
    s = json.loads((HERE / "story.json").read_text(encoding="utf-8")); k = Kokoro(str(VOICE / "kokoro-v1.0.onnx"), str(VOICE / "voices-v1.0.bin")); clips = []
    for name, who, text, gap in s["lines"]:
        v = s["voices"][who]; say = re.sub(r"[A-Za-z'-]+", lambda m: s["said"].get(m[0].lower(), m[0]), text); x, _ = k.create(say, voice=v["voice"], speed=v["speed"], lang="en-us"); x = np.asarray(x, np.float32).reshape(-1)
        loud = np.flatnonzero(np.abs(x) > .012); x = x[max(0, loud[0] - 500):loud[-1] + 1400]
        if v.get("rate", 1) != 1:                # faster and higher together, like speeding up a tape: the sound these stories are known for
            x = np.interp(np.arange(0, len(x) - 1, v["rate"]), np.arange(len(x)), x).astype(np.float32)
        if v.get("pitch", 1) != 1:                      # higher or lower without changing how long it takes
            r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", f"rubberband=pitch={v['pitch']}", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True); x = np.frombuffer(r.stdout, np.float32).copy()
        n = 150; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); x *= 10 ** (-20 / 20) / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); clips.append(x)
    np.savez(WORK / "clips.npz", *clips)

def listen():
    """Only the sound, for judging the words and voices: voice for approval.mp3. Quick, because no words are timed.  python voice.py listen"""
    subprocess.run([str(SPEAK), str(Path(__file__).resolve()), "--inside"], check=True, cwd=WORK); s = json.loads((HERE / "story.json").read_text(encoding="utf-8")); f = np.load(WORK / "clips.npz")
    x = np.concatenate([np.zeros(int(LEAD * RATE), np.float32)] + [p for k, l in zip(f.files, s["lines"]) for p in (f[k], np.zeros(int(l[3] * RATE), np.float32))]); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=6:release=120,loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-b:a", "160k", str(HERE / "voice for approval.mp3")], input=x.astype("<f4").tobytes(), check=True); print(f"{len(x) / RATE:.1f} seconds")

def main():
    if "time" not in sys.argv: subprocess.run([str(SPEAK), str(Path(__file__).resolve()), "--inside"], check=True, cwd=WORK)       # "time" keeps the take that was approved
    from faster_whisper import WhisperModel
    s = json.loads((HERE / "story.json").read_text(encoding="utf-8")); f = np.load(WORK / "clips.npz"); clips = [f[k] for k in f.files]; model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=6)
    at, out, words, lines = LEAD, [np.zeros(int(LEAD * RATE), np.float32)], [], []
    # Listen to all the lines in one go, each at its own natural speed, then hand every heard word to the line it falls in
    K = [s["voices"][l[1]].get("rate", 1) for l in s["lines"]]; parts, begins, n = [], [], 0
    for x, k in zip(clips, K): y = np.interp(np.arange(int(len(x) * k * 16000 / RATE)) * RATE / 16000 / k, np.arange(len(x)), x).astype(np.float32); begins.append(n / 16000); parts += [y, np.zeros(8000, np.float32)]; n += len(y) + 8000
    segs, _ = model.transcribe(np.concatenate(parts), word_timestamps=True, language="en", beam_size=1, condition_on_previous_text=False, initial_prompt="Brayden, Kevin, Canadian Filaments, spaghetti."); all_ = [(w.word.strip(), w.start, w.end) for g in segs for w in g.words]; ends = begins[1:] + [n / 16000]
    found = [[(w, max(0, a - b0) / k, max(0, b - b0) / k) for w, a, b in all_ if b0 - .25 <= (a + b) / 2 < b1 - .25] for b0, b1, k in zip(begins, ends, K)]
    for (name, who, text, gap), x, got in zip(s["lines"], clips, found):
        long = len(x) / RATE; said = text.split(); heard = " ".join(g[0] for g in got)
        key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
        if [key(g[0]) for g in got] != [key(w) for w in said]: print(f"  {name}: heard '{heard}'")
        import difflib; t = [None] * len(said)
        for op, a, b, c, d in difflib.SequenceMatcher(None, [key(g[0]) for g in got], [key(w) for w in said], autojunk=False).get_opcodes():
            if b > a:
                p, q = got[a][1], got[b - 1][2]; size = sum(len(w) + 1 for w in said[c:d]); u = p
                for i in range(c, d): e = u + (q - p) * (len(said[i]) + 1) / size; t[i] = [u, e]; u = e
        for i in range(len(t)):
            if t[i] is None: p = t[i - 1][1] if i else 0; t[i] = [p, p + .15]
        for w, (p, q) in zip(said, t): words.append({"w": w, "start": round(at + max(0, p), 3), "end": round(at + min(long, max(q, p + .05)), 3), "line": name, "who": who})
        lines.append({"name": name, "who": who, "start": round(at, 3), "end": round(at + long, 3), "text": text}); out += [x, np.zeros(int(gap * RATE), np.float32)]; at += long + gap
    x = np.clip(np.concatenate(out), -1, 1); (WORK / "slow.json").write_text(json.dumps({"words": words, "lines": lines})); np.save(WORK / "slow.npy", x); tighten()

def tighten():
    """Speeds the finished reading up a little (story.json "tempo") without changing the pitch or listening again.  python voice.py tempo"""
    k = json.loads((HERE / "story.json").read_text(encoding="utf-8")).get("tempo", 1); d = json.loads((WORK / "slow.json").read_text()); words, lines = d["words"], d["lines"]; x = np.load(WORK / "slow.npy")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={k}", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
    for w in words + lines: w["start"], w["end"] = round(w["start"] / k, 3), round(w["end"] / k, 3)
    with wave.open(str(WORK / "voice.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((x * 32767).astype("<i2").tobytes())
    total = len(x) / RATE; (WORK / "words.json").write_text(json.dumps({"total": round(total, 3), "words": words, "lines": lines}, indent=0), encoding="utf-8")
    env = [float(np.sqrt(np.mean(x[i:i + 800] ** 2))) for i in range(0, len(x), 800)]; (WORK / "mouth.json").write_text(json.dumps([round(min(1, e * 6), 3) for e in env]))
    print(f"{total:.1f} s, {len(words)} words"); [print(f'{l["start"]:6.2f}-{l["end"]:6.2f} {l["name"]:8} {l["text"]}') for l in lines]

if __name__ == "__main__": inside() if "--inside" in sys.argv else listen() if "listen" in sys.argv else tighten() if "tempo" in sys.argv else main()
