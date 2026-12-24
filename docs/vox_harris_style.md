# House style: Vox-style desk documents + Johnny Harris structure (Dec 2026)

This replaces the "desk world" Remotion look for new videos. Engine: `tools/desk/` (Python, numpy + OpenCV, rendered with ffmpeg),
1920×1080, 30 fps, animation on twos (12 poses a second).

## 1. The look (applies to every frame)
- **Desk:** warm cream, RGB (245, 238, 226), almost flat, never pure white. One faint, slightly wobbly white grid patch off to one side. Nothing else.
- **Documents are photocopies:** grey-white, punchy levels, tiny toner specks and dropouts, faint blotches, a 0.6 px soft blur.
  Black scanner borders are trimmed. Each page has a soft drop shadow plus a tight contact shadow.
- **Film and photos are prints on the same desk:** same shadows, same photocopy treatment for photos. Film plays inside a print-shaped window.
- **On twos:** every animated value is sampled at 12 fps and each pose is held for two frames.
- **Finish:** fine grain that changes every pose, the odd dust speck, a chromatic aberration of about 0.08%, a very light vignette. Nothing heavier.
- **Camera:** never shakes.
  - Moves within a document are speed ramps (about 0.9 s: slow, fast through the middle, slow landing).
  - Travel across the desk is a slower, flowing glide.
  - After every landing the camera keeps creeping in very slowly.
  - Motion blur only while the camera moves.
- **Entrances:** portrait pages drop in folded in thirds and unfold one panel at a time in 3D, creases staying visible.
  Landscape pages and prints slide in with a 4–9° tumble.

## 2. Techniques (pick per line, never as decoration)
1. **Document highlight:** red coloured-pencil circles that do not quite close, and underlines, with streaky grain along the
   stroke (heavy at the start, light at the end), multiplied into the paper. A yellow chisel highlighter at reading speed.
2. **Map spotlight:** hard cuts, no fades. On each cut one country stays in full colour, the rest fades toward cream,
   with a bold serif label. The first cut lands on the fastest point of the camera move.
3. **Text reveal:** the camera lands, all text fades to about 20% while the camera punches in about 9%, then soft
   left-to-right wipes with a wide feather bring back only the chosen phrase, one at a time.
4. **Focus pull:** quick move close to the subject, then focus racks in. The subject stays sharp, and the surroundings blur
   and dim more the further away they are.

## 3. Borrowed from papercut (MIT, github.com/basharmokdad/papercut), adapted to 16:9 long form
- One new thing on screen about every half second in the first minute. Nothing arrives together; nothing sits still.
- The words are part of the picture: the 2–4 words that carry a line appear as type on the desk when spoken, never more than two emphasised words.
- Never show the wrong object with the right caption. If no true picture exists, use a document, a number, a map or a typed line.
- Never invent a quote. Two independent sources for every date, name and number.
- A sound under every move: paper slide on entrances, a barely audible pencil on marks, one soft whoosh per camera move peaking on the fastest frame. Music at one steady level, no ducking.

## 4. Structure: Johnny Harris + our own retention graphs
- **Stakes first.** "It has to have stakes, meaning it has to matter" (Harris, YouTube Insider, Dec 2026).
- **A visible anchor for every abstract idea:** a place, a journey or a person (documentarytube on Harris).
- **Maps that move with the story,** cutting between modern and period maps (Study Breaks).
- **Primary documents on screen,** with the exact words read out highlighted.
- **Admit complexity:** "The hardest part is finding a way to be generous to the fact that this is complicated…"
- **Hook rules (from our graphs: Göring, Germany money, Ford):**
  1. Sentence one is the most surprising true fact that partly answers the title, ideally a paradox. A name in the title is never the "reveal".
  2. The title question by 0:20.
  3. One sentence of promise at most. No agenda, no "today we will", no "three objects", no "as always on this channel".
  4. Straight into the first piece of evidence after the hook. No restart from the beginning.
  5. A partial payoff or a new question at about 1:30, and then every 2–3 minutes. Hook, payoff, new hook.
- **Each video uses a different spine** (trial, dossier, two witnesses, journey, diary…) so scripts never read alike.

## 5. Visual rules
- **No repeated visuals.** No stretch of film is used twice, and no photo appears twice unless the line is a deliberate callback.
  The planner enforces this and refuses to build otherwise.
- **Every shot matches its line.** A named person only in a photo or film of that person. Generic "close enough" crowds only when the line is about a crowd.
- **Footage sources:** public domain, CC0 or US Government only (NARA, Library of Congress non-wire, Prelinger, Universal Newsreel via archive.org, FDR Library). Rights line quoted word for word in the description.
- **No graphic content:** executions, bodies and violence are narrated, never shown.

## 6. Workflow per video
1. Facts and sources → script (spine chosen, hook rules checked by reading the first 60 s aloud with the title).
2. Voice-over (Orus) → word timings (whisper with `VLANG=en`).
3. Find every target on each document with a labelled grid and zoomed crops; save a check image.
4. Shot plan (no repeats, every shot matched) → quick low-res preview → contact sheet of stills.
5. Full render → encode → QC (flash/flicker, black, loudness) → pre-upload check → send.
