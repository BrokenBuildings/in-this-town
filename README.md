# In this town

Makes "In this town, everybody..." story shorts: vertical videos with blocky characters, a narrator, captions, sound effects and music.
You write the words, and it is all made on your own computer. No accounts, and nothing to pay for.

<img src="brand/cover.jpg" width="240" alt="Kevin, a talking blob of failed 3D print, asking: Dad?">

The first episode is here, ready to make: everyone in town prints with Canadian Filaments except one guy, who buys $3 filament in a parking lot.

## Set it up (once)

You need Windows and about 3 GB of free space. A computer with a graphics chip draws faster.

1. Install Python, FFmpeg and Git, then open a **new** terminal:
   ```powershell
   winget install Python.Python.3.12
   winget install Gyan.FFmpeg
   winget install Git.Git
   ```
2. Get this folder. On GitHub press **Fork** for your own copy, or **Code** for this one, then `git clone` the address it gives you.
3. In the folder, run:
   ```powershell
   python install.py
   ```
   It downloads about 900 MB: the voice, the speech timer and the 3D library.

## Make the video

```powershell
python voice.py
python render.py every
python render.py film
python sound.py phone
python check.py
```

| Step | What it does | Roughly |
|---|---|---|
| `voice.py` | Reads the story aloud and times every word | 2 minutes |
| `render.py every` | Draws three pictures of every shot. Look at them in `work` | 1 minute |
| `render.py film` | Draws the whole film | 5 to 10 minutes |
| `sound.py phone` | Adds effects and music, and writes the video and a smaller copy for your phone | 2 minutes |
| `check.py` | Checks every word can be heard and nothing is black or frozen | 1 minute |

**Music:** it plays its own simple tune. To use a track you have the rights to, save it here as `music.mp3`. It isn't shared through GitHub.

## Change it

The easy way is [Claude Code](https://claude.com/claude-code): open this folder in it and say what you want, such as
"make a new episode where grandma opens a rival filament shop". It reads `CLAUDE.md` here and knows how the kit works.

By hand:

| File | What's in it |
|---|---|
| `story.json` | The words, who says them, the voices, the pauses, and where the music stops |
| `web/film.js` | Every shot: who is in it, what they do, the camera, on-screen words and sound cues |
| `web/cast.js` | The people, their faces and moves, and Kevin |
| `web/world.js` | The street, garage, shop, parking lot, spools and props |
| `sound.py` | Every sound effect |
| `brand/` | The photos and logo that the spools and signs were drawn from |

- **New words:** `python voice.py listen` makes only the sound, so you can judge it before drawing anything.
- **One shot:** `python render.py patch NAME`, then `python sound.py phone`.

## Before posting

- The characters, places and sound effects are original. Nothing from Roblox is used, so don't call it official.
- Only use music you have the right to use.
- If a company pays for a video or gives anything for it, mark the post as a paid partnership.
- The dog scene may get a video age-limited on some apps.

## Made with

[Kokoro](https://github.com/hexgrad/kokoro) voices through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), [Three.js](https://threejs.org),
[faster-whisper](https://github.com/SYSTRAN/faster-whisper) and [FFmpeg](https://ffmpeg.org). Each has its own licence, and none of them are copied into this repo.
