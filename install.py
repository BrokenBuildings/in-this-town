"""Sets up everything this folder needs, inside this folder. Run it once:  python install.py
It downloads about 900 MB: the voice (354 MB), the speech timer (about 480 MB), Three.js and some Python packages. Safe to run again: it skips what is already there.
  python install.py check     only says what is missing"""
import base64, hashlib, shutil, subprocess, sys, tarfile, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; ENV = HERE / ".venv/Scripts/python.exe"; V = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
# (where it goes, where it comes from, the fingerprint it must have)
FILES = [(".voice/kokoro-v1.0.onnx", V + "kokoro-v1.0.onnx", "sha256", "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5"),
         (".voice/voices-v1.0.bin", V + "voices-v1.0.bin", "sha256", "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"),
         (".tools/three.tgz", "https://registry.npmjs.org/three/-/three-0.188.0.tgz", "sha512", base64.b64decode("GaivmqgAanchd5Jcw3qV2BY6HwWjkJsYDIuG7MHFNAiVFqrJJjgUtZR+wfCNNIfoWb7pFGcI5nywzfeyvCamYg==").hex())]

def mark(p, kind):
    h = hashlib.new(kind)
    with open(p, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()

def fetch(where, url, kind, want):
    p = HERE / where; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and mark(p, kind) == want: return print("  already here:", where)
    part = p.with_name(p.name + ".part")
    with urllib.request.urlopen(url) as r, open(part, "wb") as f:
        size, got = int(r.headers.get("Content-Length") or 0), 0
        while b := r.read(1 << 20): f.write(b); got += len(b); print(f"\r  {where}: {got >> 20} of {size >> 20} MB", end="", flush=True)
    print()
    if mark(part, kind) != want: part.unlink(); sys.exit(f"{where} arrived damaged or changed, so it was thrown away. Try again.")
    part.replace(p)

def unpack():
    out = HERE / ".tools/three"
    if (out / "build/three.module.js").exists(): return print("  already here: .tools/three")
    fetch(*FILES[2]); tmp = HERE / ".tools/new"; shutil.rmtree(tmp, ignore_errors=True)
    with tarfile.open(HERE / ".tools/three.tgz") as t: t.extractall(tmp, [m for m in t.getmembers() if m.name.startswith(("package/build/", "package/examples/jsm/", "package/LICENSE"))], filter="data")
    (tmp / "package").replace(out); shutil.rmtree(tmp); (HERE / ".tools/three.tgz").unlink()

def computer():
    """The things this script can't install for you."""
    bad = []
    if sys.platform != "win32": bad.append("This kit is only made for Windows.")
    if not (3, 12) <= sys.version_info < (3, 14) or sys.maxsize < 2 ** 32: bad.append(f"Use 64-bit Python 3.12 or 3.13 (this is {sys.version.split()[0]}):  winget install Python.Python.3.12")
    if not any(Path(p, "Microsoft/Edge/Application/msedge.exe").exists() for p in (r"C:\Program Files (x86)", r"C:\Program Files")): bad.append("Microsoft Edge is missing:  winget install Microsoft.Edge")
    if not shutil.which("ffmpeg"): bad.append("FFmpeg is missing. Get it, then open a new terminal:  winget install Gyan.FFmpeg")
    elif "rubberband" not in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout: bad.append("This FFmpeg is a small build without 'rubberband'. Get the full one:  winget install Gyan.FFmpeg")
    return bad

if __name__ == "__main__":
    bad = computer(); print("\n".join("- " + b for b in bad) or "This computer has what it needs.")
    if "check" in sys.argv:
        for n, p in (("voice", ".voice/kokoro-v1.0.onnx"), ("voices", ".voice/voices-v1.0.bin"), ("Three.js", ".tools/three/build/three.module.js"), ("Python packages", ".venv/Scripts/python.exe")): print(f"  {n}: {'ready' if (HERE / p).exists() else 'missing'}")
        sys.exit(bool(bad))
    if bad: sys.exit("Fix the lines above, then run this again.")
    print("1. Three.js"); unpack()
    print("2. The voice"); [fetch(*f) for f in FILES[:2]]
    print("3. Python packages")
    if not ENV.exists(): subprocess.run([sys.executable, "-m", "venv", str(HERE / ".venv")], check=True)
    subprocess.run([str(ENV), "-m", "pip", "install", "--disable-pip-version-check", "-q", "--only-binary=:all:", "-r", str(HERE / "requirements.txt")], check=True)
    print("4. The speech timer"); subprocess.run([str(ENV), "-c", "from faster_whisper import WhisperModel; WhisperModel('small.en', device='cpu', compute_type='int8')"], check=True)
    print("\nReady. Try:  python voice.py")
