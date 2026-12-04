# Map-animation YouTube channel: rules and pipeline

Read this whole file before doing anything. Then read `STYLE_GUIDE.md` (visual rules).
The most recent finished episode, `ep04-soviet-union/`, is the template to copy for new work.

## 1. Channel rules from the owner (never break these)
- **Audience:** US and Europe. Topics: history, geopolitics, finance. Long videos of about 20–27 min, plus a vertical Short (about 1:20) cut from the intro.
- **No Africa-focused content.** No episode about African countries and no targeting of African audiences. Mentioning Africa inside a bigger story is fine (for example, how Britain or the Ottomans entered Africa). The map keeps Africa masked (`HIDE_IDS` in the scenes file).
- **ai33 credits are for voiceover only.** Never use the ai33 API (api.ai33.pro) for images, music or anything else. Before any TTS run, check that only the missing segments will be generated: `tts.py` skips existing audio.
- **Music:** free, copyright-safe tracks only. Use Kevin MacLeod (incompetech.com, CC BY 4.0), which is already in `ep03-russian-empire/music/`, and credit it. Never generate music.
- **Icons:** the owner makes icon sheets in ChatGPT (5×4 grids, transparent background) from prompts you write (see `ep04-soviet-union/ICON_PROMPTS_EP04.md`). Reuse the existing icons first; ask for new sheets only for what is missing.
- **Voice:** `elevenlabs_J9gbaR3XWZq9razzBxca` (Grant), speed 0.96, set in `script.json`.
- **Delivery:** compress the long video to about **200 MB** (two-pass x265, see step 9). Send the files to the owner, plus an `UPLOAD.md` containing the title, description with chapters, credits, tags, Short title/description, pinned comment and a ChatGPT thumbnail prompt.
- Never put AI model names in commits or files.

## 2. Setup in a fresh session
```bash
bash tools/setup.sh
```
Large files are not in git (mp4, narration.wav, tiles, node_modules, sfx mp3s); the setup script restores the ones needed.
Work on the branch the owner names (current work: `claude/bold-newton-i43xms`).

## 3. Episode folder layout (copy from ep04)
New episode `epNN-name/`: copy `engine2.html`, `fx2.js`, `toons.json` and `tools/` from ep04. Symlink `node_modules`, `tiles`, `tiles_s2` and `music` to `../ep03-russian-empire/…`. Copy `icons/` from ep04 (180 icons) and add the new ones.

## 4. Pipeline, step by step
All commands run inside the episode folder.

1. **Script.** Write `script_src.txt`, then `script.json`: `{title, voice, speed, segments:[{id:"s01", text}]}`. Use about 40 segments of 25–40 s each, about 3,000–3,800 words in total. Segment s01 is the hook (it becomes the Short); the last segment points to the next episode.
2. **Voiceover:** `python3 -I tools/tts.py script.json`, which writes `audio/sNN.mp3/json`. If the run crashes, list recent jobs at `GET https://api.ai33.pro/v3/tasks?limit=N` and recover finished audio instead of paying again.
3. **Timeline:** `python3 -I tools/timeline.py script.json`, which writes `timeline.json` (word timings) and `narration.wav`.
4. **Music:** edit `CUES` in `tools/music.py` to match the chapter moods, then run `python3 -I tools/music.py`, which writes `build/music_ducked.wav`.
5. **Scenes:** write `scenesN.js` (`window.buildScenes`). Each segment is a list of items timed to words: `'word'`, `'word#2'` (the second time the word is spoken in that segment), `'word+0.5'`, `'start'`, `'end+0.5'`. Cameras are `[anchor, lon, lat, scale, dur]`; city close-ups need a scale of about 20000–80000, and the satellite blends in above 2400. Use `SPREAD` to separate crowded icons in close-ups. Check the anchors with `node tools/chk.js` until it prints **ALL OK**. **Rule: every noun the narrator says appears on the map at the moment it is spoken** (see STYLE_GUIDE.md).
6. **Previews:** `W=1920 H=1080 ENGINE=engine2.html SCENES=scenesN.js node tools/render.js preview 12 40 95 …`, which writes `previews/`. Look at the frames and fix overlap, zoom and empty frames. Do the same at `W=1080 H=1920` for the Short.
7. **SFX:** `python3 -I tools/sfxlib.py` (palette in `build/sfx/`), then `ENGINE=engine2.html SCENES=scenesN.js node tools/render.js info` (writes `build/info.json` with cues), then `python3 -I tools/sfx2.py`, which writes `build/sfx.wav`. Sound rules are in `engine2.html`; gains are in `sfx2.py`.
8. **Render** (about 1.5–2 h; run it detached, in the background):
   `ENGINE=engine2.html SCENES=scenesN.js bash tools/render_all.sh 1920 1080 0 <duration> EPNN_MASTER.mp4 4`
   Short: `… render_all.sh 1080 1920 0 <end of s01/s02> EPNN_SHORT_9x16.mp4 4`
   Check the result: duration matches `timeline.json`, loudness is about −14 LUFS (`ffmpeg -i f.mp4 -af ebur128 -f null -`), and a contact sheet (`fps=1/58,tile=6x4`) looks right.
9. **Compress** to about 200 MB: set `VB = 200*8*1024*1024/D/1000*0.98 - 128` kbps, then run two-pass `libx265 -preset slow -b:v ${VB}k -x265-params aq-mode=3:psy-rd=1.5`, `-tag:v hvc1 -c:a aac -b:a 128k -movflags +faststart`.
10. **Deliver:** send the 200 MB mp4, the Short, `CREDITS.txt` and `UPLOAD.md`; commit and push (mp4 files are gitignored). Delete `build/chunks_*` afterwards, because disk space is limited.

## 5. Lessons learned (avoid repeating these)
- An anchor word that appears earlier in the segment fires too early. Use `word#2`.
- City close-ups that are zoomed out too far pile icons on top of each other. Raise the camera scale and use `SPREAD`.
- ChatGPT icon sheets already have transparency; keep their alpha. Do not remove a "white background" from them. Cut the icons by shape centroid, not a hard grid (`tools/cut_icons4.py`).
- In portrait the engine shrinks the camera scale automatically (×0.92, or ×0.7 above 4000), so check vertical previews.
- Historical borders are approximate; say so in the description.
