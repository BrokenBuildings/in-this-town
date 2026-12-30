"""Makes every sound effect and the tune from nothing (so nothing can be claimed), mixes them under the voice, and joins it to the picture.
  python sound.py          work/film.mp4 + work/cues.json + work/voice.wav  ->  the finished video
  python sound.py mix      only the sound, work/mix.wav
  python sound.py phone    also makes a full-HD copy under 30 MB, for sending to a phone
If there is a music.mp3 in this folder it plays that instead of its own tune."""
import json, re, subprocess, sys, wave
from pathlib import Path
import kit
if __name__ == "__main__": kit.ready()
import numpy as np
from kit import HERE, WORK
STORY = json.loads((HERE / "story.json").read_text(encoding="utf-8")); SR = 48000; rng = np.random.default_rng(7); TAU = 2 * np.pi
span = lambda s: np.arange(max(1, int(s * SR))) / SR
def env(n, a=.003, d=None): t = np.arange(n) / SR; e = np.minimum(1, t / a); return e * (np.exp(-t / d) if d else np.minimum(1, (n / SR - t) / .03).clip(0))
def tone(f, s, kind="sin", d=None, a=.004):
    t = span(s); f = np.broadcast_to(f, t.shape); p = TAU * np.cumsum(f) / SR; x = {"sin": np.sin(p), "tri": 2 / np.pi * np.arcsin(np.sin(p)), "sq": np.tanh(4 * np.sin(p)), "saw": sum(np.sin(p * k) / k for k in range(1, 9)) * .6}[kind]; return x * env(len(t), a, d)
def band(x, lo, hi): f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X, len(x))
noise = lambda s: rng.standard_normal(max(1, int(s * SR)))
def mixd(*p):
    n = max(int(at * SR) + len(x) for at, x in p); o = np.zeros(n)
    for at, x in p: i = int(at * SR); o[i:i + len(x)] += x
    return o
norm = lambda x, k=.8: x * k / max(1e-9, np.abs(x).max())
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def whoosh(len=.5, **_):
    n = noise(len); t = span(len)[:n.size] / len; shape = np.sin(np.pi * t ** .8) ** 2; return norm(sum(band(n, f, f * 2.2) * np.exp(-((t - c) / .22) ** 2) for f, c in ((250, .2), (700, .45), (1600, .6), (900, .85))) * shape)
def boom(**_): t = span(1.1); return norm(np.sin(TAU * np.cumsum(38 + 90 * np.exp(-t * 16)) / SR) * np.exp(-t * 4) + .25 * band(noise(1.1), 40, 500) * np.exp(-t * 14))
def thud(**_): t = span(.45); return norm(np.sin(TAU * np.cumsum(55 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 9) + .3 * band(noise(.45), 80, 900) * np.exp(-t * 30))
def impact(**_): return norm(mixd((0, boom()), (0, .5 * band(noise(.5), 300, 6000) * np.exp(-span(.5) * 12))))
def pop(**_): return norm(tone(np.geomspace(320, 1100, int(.09 * SR)), .09, d=.05), .7)
def ding(**_): return norm(sum(a * tone(f, 1.0, d=d) for f, a, d in ((1318.5, 1, .35), (2637, .5, .22), (3951, .25, .12))), .6)
def shine(**_): return norm(mixd(*[(i * .055, tone(hz(m), .7, d=.22) * (.6 + .05 * i)) for i, m in enumerate((76, 80, 83, 88, 92, 95))]), .55)
def choir(**_):
    x = 0; t = span(1.7)
    for m in (60, 64, 67, 72, 76): x = x + sum(tone(hz(m) * (1 + d) * (1 + .003 * np.sin(TAU * 5.2 * t + m)), 1.7, "saw", a=.12) for d in (-.004, .003))
    x = band(x, 250, 1500) + .5 * band(x, 2300, 3400); return norm(x * np.minimum(1, (1.7 - t) / .8), .6)
def kaching(**_): return norm(mixd((0, .5 * band(noise(.05), 2000, 9000) * env(int(.05 * SR), .001, .015)), (.07, sum(tone(f, .9, d=.25) for f in (2093, 2637, 3520))), (.15, sum(tone(f, .9, d=.3) for f in (2349, 3136, 4186)))), .65)
def tick(**_): return norm(tone(2400, .05, "tri", d=.012), .6)
def quack(note=0, **_):
    s = .17; t = span(s); f = (330 + 40 * note) * (1 + .35 * np.exp(-t * 25) - .15 * t / s); x = tone(f, s, "saw"); return norm(band(x, 700, 1600) + .5 * band(x, 2200, 3200), .7)
def squeak(n=0, **_):
    """A rubber dog toy: a quick squeeze up, a little wheeze back down."""
    def chirp(s, a, b, k): t = span(s) / s; f = a + (b - a) * np.sin(np.pi * np.minimum(1, t * 1.15) / 1.6) ; x = tone(f * (1 + .02 * np.sin(TAU * 60 * t * s)), s, "sq"); return k * band(x, 900, 6500) * np.minimum(1, t / .08) * np.minimum(1, (1 - t) / .25)
    u = (1, 1.12, .95, 1.2)[n % 4]; return norm(mixd((0, chirp(.085, 950 * u, 2100 * u, 1)), (.095, chirp(.075, 1500 * u, 800 * u, .5))), .6)
def scratch(**_):
    s = .38; t = span(s); f = 500 + 1500 * np.abs(np.sin(TAU * 3.3 * t + .3)) * np.exp(-t * 2); return norm((band(noise(s), 900, 5000) * .8 + tone(f, s, "saw") * .7) * np.abs(np.sin(TAU * 3.3 * t + .3)) * np.exp(-t * 3))
def rain(len=1, **_): return norm(band(noise(len), 1500, 8000) * env(int(len * SR), .1), .5)
def engine(len=1.5, **_):
    t = span(len); f = np.interp(t / len, [0, .35, .4, .75, .8, 1], [70, 165, 95, 210, 120, 180]); x = tone(f, len, "saw") * (1 + .5 * np.sin(TAU * np.cumsum(f / 2) / SR)); return norm(np.tanh(1.6 * band(x, 60, 1800)) * np.sin(np.pi * np.clip(t / len, .04, .96)) ** .5)
def skid(**_): s = .45; t = span(s); return norm(tone(1250 + 120 * np.sin(TAU * 31 * t) - 300 * t, s, "saw") * np.exp(-t * 4) * .6 + band(noise(s), 1500, 5000) * np.exp(-t * 6) * .5, .6)
def horn(**_): return norm(mixd(*[(a, tone(hz(m), .14, "sq") + tone(hz(m + 4), .14, "sq")) for a, m in ((0, 67), (.17, 67), (.34, 72))]), .5)
def clack(**_): return norm(mixd((0, band(noise(.04), 1200, 7000) * env(int(.04 * SR), .001, .01)), (0, tone(420, .1, "tri", d=.03)), (.035, .6 * band(noise(.03), 2500, 9000) * env(int(.03 * SR), .001, .007))))
def stamp(**_): return norm(mixd((0, thud()), (0, .6 * clack())))
def beep(**_): return norm(mixd((0, tone(1046, .09, "sq")), (.12, tone(1568, .14, "sq"))), .4)
def error(**_): return norm(mixd((0, tone(196, .17, "sq")), (.2, tone(147, .36, "sq"))), .5)
def servo(len=1, up=0, **_):
    t = span(len); notes = np.array([440, 587, 494, 659, 523, 740, 587, 494]); f = notes[(t / .085).astype(int) % 8] * (1 + .7 * up * t / len); return norm(band(tone(np.convolve(f, np.ones(400) / 400, "same") + 1, len, "sq"), 300, 3000) * (.7 + .3 * np.sign(np.sin(TAU * 11.7 * t))), .5)
def riser(len=.5, **_): t = span(len); return norm((tone(200 * 2 ** (2.2 * t / len), len, "saw") + band(noise(len), 800, 7000)) * (t / len) ** 2, .6)
def splat(note=0, **_):
    s = .5; t = span(s); return norm(mixd((0, band(noise(s), 150, 1400) * np.exp(-t * 13) * 1.2), (0, tone((230 - 30 * note) * np.exp(-t * 5) + 50, s, d=.12)), (.06, .5 * band(noise(.3), 600, 2600) * np.abs(np.sin(TAU * 17 * span(.3))) * np.exp(-span(.3) * 12))))
def ratchet(**_): return norm(mixd(*[(i * .025, band(noise(.012), 1800, 7000) * env(int(.012 * SR), .001, .004)) for i in range(4)]), .6)
def hair(len=.8, **_): return norm((band(noise(len), 500, 4500) + .5 * tone(210, len, "saw")) * env(int(len * SR), .08), .5)
def creak(**_): s = .5; t = span(s); return norm(band(tone(160 + 130 * t / s + 25 * np.sin(TAU * 7 * t), s, "saw"), 400, 2600) * np.sin(np.pi * t / s), .5)
def heart(**_): return norm(mixd((0, thud()), (.2, .7 * thud())))
def bruh(**_): s = .55; t = span(s); x = tone(118 * (1 - .28 * t / s) * (1 + .02 * np.sin(TAU * 23 * t)), s, "saw"); return norm((band(x, 90, 750) + .4 * band(x, 1000, 1500)) * np.exp(-((t - .17) / .23) ** 2))
def crunch(**_): return norm(band(noise(.09), 1500, 9000) * (rng.random(int(.09 * SR)) > .6) * np.exp(-span(.09) * 25), .6)
def scream(**_): s = .9; t = span(s); x = tone(620 + 180 * np.minimum(1, t * 6) + 30 * np.sin(TAU * 8 * t) - 160 * t, s, "saw"); return norm((band(x, 700, 1500) + .6 * band(x, 2400, 3600)) * env(len(t), .04), .6)
def power(len=1, **_): return norm(tone(np.geomspace(620, 45, int(len * SR)), len, "saw") * np.linspace(1, .5, int(len * SR)), .6)
def steps(len=1, **_): return norm(mixd(*[(i * .21, thud()[:9000] * np.linspace(1, 0, 9000)) for i in range(max(1, int(len / .21)))]), .5)
def voices(len, lo, hi, busy):
    o = np.zeros(int((len + .5) * SR))
    for _ in range(busy):
        s = rng.uniform(.15, .4); t = span(s); f0 = rng.uniform(lo, hi); x = tone(f0 * (1 + .1 * np.sin(TAU * rng.uniform(2, 5) * t)), s, "saw"); F = rng.uniform(450, 900); x = (band(x, F, F * 1.7) + .4 * band(x, F * 2.6, F * 3.6)) * np.sin(np.pi * t / s); i = int(rng.uniform(0, max(.05, len - .2)) * SR); o[i:i + x.size] += x / max(1e-6, np.abs(x).max())
    return o[:int(len * SR)] * env(int(len * SR), .06)
def murmur(len=1, **_): return norm(voices(len, 110, 240, 60), .6)
def crowd(len=1.5, **_): t = span(len); return norm(voices(len, 260, 620, 130) + 2.2 * band(noise(len), 900, 4000) * np.exp(-t * 1.4) * np.minimum(1, t / .1), .8)
def crickets(len=3, **_): t = span(len); return norm(tone(4300, len) * (np.sin(TAU * 24 * t) > 0) * (np.sin(TAU * 1.6 * t) > .1) * env(int(len * SR), .2), .4)
def drum(len=1, **_): t = span(len); return norm(mixd(*[(i * .045, band(noise(.05), 200, 5000) * env(int(.05 * SR), .001, .018) * (.35 + .65 * i * .045 / len)) for i in range(int(len / .045))]), .7)

def at_(x, L, cues, total):
    """A moment written in story.json: "mayor.start-0.1", "cook.end+0.05", "scratch.first", "scratch.last", "film.start" or "film.end"."""
    m = re.fullmatch(r"(\w+)\.(start|end|first|last)([+-][\d.]+)?", x)
    if not m: sys.exit(f"story.json: can't read the moment {x!r}")
    n, k, d = m[1], m[2], float(m[3] or 0); hits = [t for t, s, *_ in cues if s == n]
    if n == "film": return (0 if k == "start" else total) + d
    if k in ("first", "last"): return (hits[0 if k == "first" else -1] if hits else 0) + d
    if n not in L: sys.exit(f"story.json: {x!r} names a line that isn't in the story")
    return L[n][k] + d

def tune(total, L):
    """A bouncy little loop that changes with the story: happy, dodgy, broken, silent when it hurts, then huge."""
    BPM = 124; q = 60 / BPM; out = np.zeros(int((total + 1.5) * SR)); T = lambda n: L[n]["start"]
    def put(at, x, k):
        i = int(at * SR)
        if 0 <= i < out.size: x = x[:out.size - i]; out[i:i + x.size] += x * k
    kick = norm(np.sin(TAU * np.cumsum(48 + 120 * np.exp(-span(.22) * 32)) / SR) * np.exp(-span(.22) * 14)); hat = norm(band(noise(.05), 7000, 15000) * env(int(.05 * SR), .001, .014)); clap = norm(band(noise(.16), 900, 5000) * env(int(.16 * SR), .001, .04)); pl = {}
    pluck = lambda m, s=.3: pl.setdefault((m, s), norm(tone(hz(m), s, "tri", d=.11) + .35 * tone(hz(m + 12), s, d=.05))); bass = lambda m: pl.setdefault((m, "b"), norm(tone(hz(m), q * .8, "tri", d=.2) + .3 * tone(hz(m), q * .8, "sq", d=.1)))
    part = [(at_(a, L, [], total), at_(b, L, [], total), m) for a, b, m in STORY["tune"]]
    good, bad = [(60, 64, 67), (67, 71, 74), (69, 72, 76), (65, 69, 72)], [(57, 60, 64), (56, 59, 64), (57, 60, 64), (53, 57, 60)]; mel = [0, 1, 2, 1, 3, 2, 1, 2]
    for a, b, mood in part:
        ch = bad if mood in ("dodgy", "broken") else good; n = 0
        while a + n * q / 2 < b - .02:
            at = a + n * q / 2; c = ch[(n // 8) % 4]; notes = (*c, c[0] + 12); up = 12 if mood in ("happy", "huge") else 0; root = c[0] - 24
            if mood == "broken": put(at, pluck(notes[mel[n % 8]] + (n % 3 == 0)), .30); put(at, kick, .5 if n % 2 == 0 else 0); put(at, hat, .15)
            elif mood == "dodgy": put(at, pluck(notes[mel[n % 8]] - 12), .26 if n % 2 == 0 else .12); put(at, bass(root + 12), .38 if n % 4 == 0 else 0); put(at, hat, .10 if n % 2 else 0)
            elif mood == "hope":
                if n % 8 == 0: put(at, norm(sum(tone(hz(m), q * 4.2, "tri", a=.15) for m in c)), .30)
                put(at, pluck(notes[mel[n % 8]] + 12), .16)
            else:
                k = 1.15 if mood == "huge" else 1; put(at, pluck(notes[mel[n % 8]] + up), .26 * k); put(at, bass(root + 12), .42 * k if n % 4 in (0, 3) else 0); put(at, kick, .62 * k if n % 4 == 0 else 0); put(at, clap, .24 * k if n % 4 == 2 else 0); put(at, hat, .12 if n % 2 else .05)
                if mood == "huge" and n % 8 == 0: put(at, norm(sum(tone(hz(m), q * 4, "saw", a=.02) for m in c)), .13)
            n += 1
        i, j = int(b * SR), int((b + .5) * SR); out[i:j] *= np.linspace(1, 0, max(1, min(j, out.size) - i))[:max(0, min(j, out.size) - i)] ** 3
    return out[:int(total * SR)]

def song(total, L, cues):
    """music.mp3, if there is one, plays from its start instead of the made-up tune. It drops out on the punchlines, then comes back in."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "music.mp3"), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, "<f4").reshape(-1, 2).astype(float); N = int(total * SR); x = np.tile(x, (N // len(x) + 1, 1))[:N].copy(); x /= np.sqrt(np.mean(x ** 2)); g = np.ones(N)
    for a, b in STORY["quiet"]: a, b = at_(a, L, cues, total), at_(b, L, cues, total); g[int(a * SR):int(b * SR)] = 0; print(f"  music out {a:.1f} to {b:.1f} s")
    k = np.ones(1200) / 1200; return x * np.convolve(g, k, "same")[:, None]

def main():
    d = json.loads((WORK / "words.json").read_text(encoding="utf-8")); cues = json.loads((WORK / "cues.json").read_text())["sounds"]; total = d["total"]; N = int(total * SR); w = wave.open(str(WORK / "voice.wav")); v = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; v = np.interp(np.arange(N) / SR, np.arange(v.size) / w.getframerate(), v)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=1.6,equalizer=f=3500:t=q:w=1.2:g=2", "-f", "f32le", "-"], input=v.astype("<f4").tobytes(), capture_output=True, check=True).stdout; v = np.resize(np.frombuffer(r, "<f4"), N).astype(float); v *= .16 / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2))
    fx = np.zeros((N + 3 * SR, 2)); talk = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); duck = 1 - .5 * np.clip(talk / .06, 0, 1)
    for t, name, db, o in cues:
        x = globals()[name](**o) * 10 ** (db / 20) * .55; i = int(max(0, t) * SR); pan = .25 * np.sin(t * 3); x = x[:len(fx) - i]; fx[i:i + x.size, 0] += x * (1 - max(0, pan)); fx[i:i + x.size, 1] += x * (1 + min(0, pan))
    L = {l["name"]: l for l in d["lines"]}
    if (HERE / "music.mp3").exists(): wide = song(total, L, cues) * (.066 * (1 - .42 * np.clip(talk / .06, 0, 1)))[:, None]
    else: m = tune(total, L); m *= .052 / np.sqrt(np.mean(m[np.abs(m) > .001] ** 2)); wide = np.stack([m, np.roll(m, 380)], 1) * duck[:, None]
    fxd = fx[:N] * (1 - .28 * np.clip(talk / .06, 0, 1))[:, None]; y = v[:, None] + fxd + wide
    rms = lambda q: 20 * np.log10(np.sqrt(np.mean(q ** 2)) + 1e-9); on = talk > .02; print(f"while someone talks: voice {rms(v[on]):.1f} dB, effects {rms(fxd[on]):.1f}, tune {rms(wide[on]):.1f}")
    out = HERE / (STORY["file"] + ".mp4"); end = f"afade=t=out:st={total - .15:.2f}:d=0.15"
    lufs = -13.0; gain = 0
    for _ in range(3):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=0,{end},ebur128=peak=true:framelog=quiet", "-f", "wav", "-y", str(WORK / "mix.wav")], input=y.astype("<f4").tobytes(), capture_output=True, check=True).stderr.decode(); got = float(r.split("I:")[-1].split("LUFS")[0]); peak = r.split("Peak:")[-1].split("dBFS")[0].strip(); gain += lufs - got
    print(f"loudness {got:.1f} LUFS, peak {peak} dBFS")
    if "mix" in sys.argv: return
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(WORK / "film.mp4"), "-i", str(WORK / "mix.wav"), "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)], check=True); print(out)
    if "phone" in sys.argv: p = out.with_name(out.stem + " (phone copy).mp4"); k = min(2800, int(27 * 8192 / total) - 160); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-c:v", "libx264", "-preset", "faster", "-crf", "21", "-maxrate", f"{k}k", "-bufsize", f"{2 * k}k", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(p)], check=True); print(p)
if __name__ == "__main__": main()
