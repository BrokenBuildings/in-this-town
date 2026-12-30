"""Where everything lives. Used by voice.py, render.py and sound.py."""
import os, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE / "work"; WORK.mkdir(exist_ok=True)
ENV = HERE / ".venv/Scripts/python.exe"; NEXT = HERE.parent / "shopcut"          # only for the computer this was made on, where another project already has the same tools

def first(*paths): return next((p for p in paths if p.exists()), paths[0])
VOICE = first(HERE / ".voice/kokoro-v1.0.onnx", NEXT / ".voice/kokoro-v1.0.onnx").parent
THREE = first(HERE / ".tools/three/build/three.module.js", NEXT / ".tools/three/build/three.module.js").parent.parent
SPEAK = first(ENV, NEXT / ".voice/env/Scripts/python.exe")                          # the Python that has the voice in it
EDGE = first(*(Path(os.environ.get(k, d)) / "Microsoft/Edge/Application/msedge.exe" for k, d in (("ProgramFiles(x86)", r"C:\Program Files (x86)"), ("ProgramFiles", r"C:\Program Files"))))

def ready():
    """Stops with a plain message if something is missing, and carries on inside .venv if install.py made one."""
    lost = [n for n, ok in (("the voice", (VOICE / "kokoro-v1.0.onnx").exists() and SPEAK.exists()), ("Three.js", (THREE / "build/three.module.js").exists()), ("Microsoft Edge", EDGE.exists()), ("FFmpeg", shutil.which("ffmpeg"))) if not ok]
    if lost: sys.exit(f"Missing: {', '.join(lost)}. Run this first:  python install.py")
    if ENV.exists() and Path(sys.prefix).resolve() != ENV.parent.parent.resolve(): sys.exit(subprocess.run([str(ENV), *sys.argv]).returncode)
