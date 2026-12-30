"""Draws the film with Three.js inside Microsoft Edge, on this computer. Nothing is sent anywhere.
  python render.py look [SECONDS...]     a sheet of pictures, work/look.png (no times: one from the middle of every shot)
  python render.py shots NAME...         the same, but three pictures from each named shot
  python render.py every                 three pictures of every shot, work/every0.png and on. Look at all of them before drawing the film
  python render.py film [PIECES]         the whole film, silent, work/film.mp4. It is drawn in PIECES parts at once (default 2)
  python render.py patch NAME...         draws only these shots again and puts them into work/film.mp4
  python render.py cues                  only the sound list and shot list, work/cues.json"""
import http.server, json, math, subprocess, sys, tempfile, threading, time
from pathlib import Path
import kit
if __name__ == "__main__": kit.ready()
from kit import HERE, WORK, THREE, EDGE
W, H, FPS = 1080, 1920, 30
KINDS = {".js": "text/javascript", ".html": "text/html", ".png": "image/png"}

def draw(frames, take, size=(W, H)):
    told, over, last = {}, threading.Event(), [time.time()]; d = json.loads((WORK / "words.json").read_text(encoding="utf-8"))
    job = json.dumps({"w": size[0], "h": size[1], "fps": FPS, "total": d["total"], "words": d["words"], "lines": d["lines"], "env30": json.loads((WORK / "mouth.json").read_text()), "frames": list(frames)}).encode()
    class Desk(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(self, *a): pass
        def reply(self, body=b"", kind="text/plain", code=200):
            self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            p = self.path.split("?")[0]
            if p == "/job": return self.reply(job, "application/json")
            for start, where in (("/three/", THREE), ("/web/", HERE / "web")):
                if p.startswith(start):
                    f = (where / p[len(start):]).resolve()
                    if f.is_relative_to(where.resolve()) and f.is_file(): return self.reply(f.read_bytes(), KINDS.get(f.suffix, "application/octet-stream"))
            self.reply((HERE / "web/film.html").read_bytes(), "text/html") if p == "/" else self.reply(code=404)
        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0)); last[0] = time.time()
            if self.path.startswith("/frame/"): take(int(self.path[7:]), body)
            elif self.path == "/ready": told.update(json.loads(body))
            elif self.path == "/failed": told["failed"] = body.decode("utf-8", "replace")[:1500]; over.set()
            elif self.path == "/done": over.set()
            self.reply()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Desk); server.handle_error = lambda *a: None; threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        p = subprocess.Popen([str(EDGE), "--headless=new", "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--no-first-run", "--disable-extensions", f"--user-data-dir={tmp}", f"http://127.0.0.1:{server.server_port}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            while not over.wait(.3):
                if time.time() - last[0] > 90: told["failed"] = "Edge stopped answering."; break
        finally:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); p.wait(); server.shutdown(); server.server_close(); time.sleep(.3)
    if told.get("failed"): sys.exit("The drawing stopped: " + told["failed"])
    return told

def cues():
    told = draw([], None, (270, 480)); (WORK / "cues.json").write_text(json.dumps(told, indent=0)); return told

def sheet(times, out="look.png", size=(432, 768), wide=6):
    got, t0 = {}, time.time(); fr = [round(t * FPS) for t in times]; told = draw(fr, got.__setitem__, size)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{size[0]}x{size[1]}", "-r", "1", "-i", "-", "-vf", f"vflip,tile={min(wide, len(fr))}x{math.ceil(len(fr) / wide)}:padding=6", "-frames:v", "1", "-update", "1", str(WORK / out)], input=b"".join(got[i] for i in fr), check=True)
    print(f"{WORK / out}: {len(fr)} pictures in {time.time() - t0:.0f} s on {told['gpu']}")

def piece(n, a, b):
    f = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(WORK / f"piece{n}.mp4")], stdin=subprocess.PIPE); seen, t0 = [a], time.time()
    def take(i, px):
        if i != seen[0]: raise ValueError("out of order")
        f.stdin.write(px); seen[0] += 1
        if (seen[0] - a) % 200 == 0: print(f"  part {n}: {seen[0] - a}/{b - a}, {(time.time() - t0) / (seen[0] - a):.3f} s each", flush=True)
    draw(range(a, b), take); f.stdin.close(); f.wait()
    if seen[0] != b: sys.exit(f"part {n} didn't finish")

if __name__ == "__main__":
    cmd, rest = (sys.argv[1:2] or ["?"])[0], sys.argv[2:]
    if cmd == "cues": print(len(cues()["sounds"]), "sounds")
    elif cmd == "look": sheet([float(x) for x in rest] or [(a + b) / 2 for _, a, b in cues()["shots"]])
    elif cmd == "shots": s = {n: (a, b) for n, a, b in cues()["shots"]}; sheet([a + (b - a) * k for n in rest for a, b in [s[n]] for k in (.04, .5, .94)])
    elif cmd == "every":
        from concurrent.futures import ThreadPoolExecutor
        s = cues()["shots"]; parts = [s[i:i + 15] for i in range(0, len(s), 15)]; [p.unlink() for p in WORK.glob("every*.png")]
        with ThreadPoolExecutor(3) as e: list(e.map(lambda q: sheet([min(a + (b - a) * k, b - .04) for _, a, b in q[1] for k in (.12, .55, .96)], f"every{q[0]}.png", (270, 480), 9), enumerate(parts)))
        [print(f"every{i}.png:", ", ".join(n for n, *_ in p)) for i, p in enumerate(parts)]
    elif cmd == "piece": piece(*map(int, rest))
    elif cmd == "patch":                        # python render.py patch SHOT...: draws only these shots again and puts them into film.mp4
        shots = [(n, round(a * FPS + .4999), round(b * FPS + .4999)) for n, a, b in cues()["shots"] if n in rest]; total = math.ceil(json.loads((WORK / "words.json").read_text(encoding="utf-8"))["total"] * FPS); parts, last, files = [], 0, []
        for i, (n, a, b) in enumerate(shots): piece(f"_{i}", a, min(b, total)); parts += [(0, last, a)] * (a > last) + [(i + 1, 0, min(b, total) - a)]; last = min(b, total); files += ["-i", str(WORK / f"piece_{i}.mp4")]
        parts += [(0, last, total)] * (last < total); uses = sum(p[0] == 0 for p in parts); g = f"[0:v]split={uses}" + "".join(f"[s{i}]" for i in range(uses)) + ";"; k = 0
        for j, (src, a, b) in enumerate(parts): g += (f"[s{k}]" if src == 0 else f"[{src}:v]") + f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[p{j}];"; k += src == 0
        g += "".join(f"[p{j}]" for j in range(len(parts))) + f"concat=n={len(parts)}[v]"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(WORK / "film.mp4"), *files, "-filter_complex", g, "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(WORK / "patched.mp4")], check=True); (WORK / "patched.mp4").replace(WORK / "film.mp4"); print("patched", [s[0] for s in shots])
    elif cmd == "film":
        n = int((rest or [2])[0]); total = math.ceil(json.loads((WORK / "words.json").read_text(encoding="utf-8"))["total"] * FPS); cut = [round(total * i / n) for i in range(n + 1)]; t0 = time.time(); cues()
        ps = [subprocess.Popen([sys.executable, __file__, "piece", str(i), str(cut[i]), str(cut[i + 1])]) for i in range(n)]
        if any([p.wait() for p in ps]): sys.exit("a part failed")
        (WORK / "pieces.txt").write_text("".join(f"file 'piece{i}.mp4'\n" for i in range(n))); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", str(WORK / "pieces.txt"), "-c", "copy", str(WORK / "film.mp4")], check=True); print(f"film.mp4: {total} pictures in {(time.time() - t0) / 60:.1f} minutes")
    else: print(__doc__)
