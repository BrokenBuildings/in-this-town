# How to work on this kit

Read `README.md` first. The person you are helping may not write code: use plain words, and do the running and checking yourself.

## Making a new episode
1. **Write the story in `story.json`.** Each line is `[name, who, text, pause after]`. Names are used everywhere, so keep them short and unique.
   Good shape: a rule everyone follows, one person left out, small escalating jokes, a clue hidden early in plain sight, a twist, and an ending that mirrors the opening. About 75 seconds.
2. **Get a yes on the sound first:** `python voice.py listen`, then send `voice for approval.mp3`. Drawing takes far longer than re-recording.
3. `python voice.py`. It prints any line it heard differently. A different spelling is fine; a different word means say it another way (`"said"` in `story.json`) or change the voice.
4. **Write `web/film.js`** by changing the current one. Every shot starts on a spoken word: `w("line", "word")`, or `L("line").start`.
   A word that appears twice in a line gives the first one. Rewrite `"quiet"` and `"tune"` in `story.json` to use the new line names.
5. **`python render.py every`, and look at every picture.** Things that have gone wrong before: captions over a face or a sign (they sit about 71% of the way down),
   a character cut off at the edge, someone else standing in for the main character, and two props that look alike.
6. `python render.py film`, `python sound.py phone`, `python check.py`, then look through the finished video itself.

## Rules that keep it working
- Every frame must depend only on its time, because parts of the film are drawn at the same time in separate windows. No `Math.random()` and nothing carried over from the last frame. Use `rng(seed)`.
- `reset()` in `film.js` puts everyone back before each shot. If a shot changes something new (a hat, a colour, a pose), undo it there.
- `S.sfx(time, "name", loudness)` plays any function in `sound.py` by its name.
- Long jobs: run `render.py film` in the background.

## Style
- The narrator is `am_adam` played at 1.4x. Hardly any slang, in the words or on screen: people found it too much.
- The Canadian Filaments spool is brown cardboard, so the $3 fake one is green. Keep them easy to tell apart.
- Spools, emblem and round sign follow the photos in `brand/`: `spool` and `badge` in `web/world.js`, `emblem` in `web/engine.js`.
- Don't post anything for the person. Don't use music without asking whether they have the rights to it.
