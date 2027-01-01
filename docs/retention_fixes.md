# Retention fixes (from the Mandl and Eichmann graphs, 1 Jan 2027)

## What the graphs show
| | at 0:30 | at ~2:00 | average view | end |
|---|---|---|---|---|
| Mandl, Last 33 Days (31:58) | 71% ("typical") | ~33% | 6:50 (21.4%) | ~5% |
| Eichmann, What He Told (28:28) | 65% ("below typical") | ~45% | 10:01 (35.2%) | ~25% |

- **The biggest loss is not the first 30 seconds. It is 0:30 to 2:00.** Mandl fell from 71% to 33% in those 90 seconds. That is where more than half the audience goes.
- After 2:00 both curves are fairly flat: people who get past the opening mostly stay. Eichmann's body holds better than Mandl's.
- **Mandl dip at ~25:25**: the narrator says "For most stories, this is where the ending would be." Viewers took the hint and left (about 18% → 10%).

## What was on screen in the 0:30–2:00 window
Checked against each video's timeline:

- **Mandl:**
  - 0:35 a recap question ("So what happened in those thirty-three days?").
  - 0:53 a disclaimer: "Her hanging was never filmed. You will not see it."
  - 1:12 the spoken channel pitch and subscribe request.
  - The story only starts at 1:26 ("Day one").
  - So, 50 seconds with no story.
- **Eichmann:**
  - 0:31 a title card.
  - 0:37 archive sound.
  - 0:56 an explainer on who he was.
  - 1:46 "The answers are in the interrogation…" (talk about the video itself).
  - 2:00 the spoken subscribe request.
- **Hess (first cut, not yet uploaded):**
  - 0:08 a title card inside the hook.
  - 0:34 "you are the judge" setup.
  - 0:48 the spoken subscribe request.
  - 1:01 "Exhibit one" detour.
  - The story started at 1:22.

The same pattern in all three: **after the hook, about a minute of housekeeping** (title card, recap question, who-is-this, disclaimers, spoken subscribe pitch) before anything happens. Each of those is an exit point.

## New rules (apply to every video from now on)
1. **Story by 0:30.** After the hook, the next sentence is a scene in motion: a date, a place, a person doing something. No recap question, no "in this video", no "the answers are in…", no disclaimers in the first 2 minutes.
2. **Subscribe call right after the hook becomes visual-only.** Logo, bell, pointer click and bell sound play as an overlay over the story film, with **no narration line and no pause**. This keeps your rule (a call right after the hook) without stopping the story. Supported by `tools/desk/post_cta.py` with numeric cues: `CTA = [(beat, 1.0, 3.0), ...]`.
3. **Late subscribe call is an open loop, not an ending signal.** Never "we are almost at the end" or "this is where the story would end". Instead: "Still to come: …, … If cases like this matter to you, subscribe and tap the bell."
4. **No title cards or dark text cards in the first 60 seconds.** Moving archive film only. The first frame is the face on the thumbnail.
5. **Shots change every 2–4 s in the first 30 s**, then the normal pace.
6. **No "ending" words before the real ending**: "finally", "in the end", "that was the end of…", "for most stories this is where…". Each chapter ends on a question or a new fact that opens the next one.
7. **Who-is-this comes inside the action** ("The pilot is alone. He is the Deputy Führer…"), never as a separate explainer block.
8. **Check before render:** read the first 2 minutes of the script aloud. Any sentence that does not move the story or raise a question gets cut or moved.

## About the 90% target
YouTube itself calls 71% at 0:30 "typical" for this kind of video. 90% at 0:30 is rare for long videos reached through browse and suggested traffic, because some viewers always click in and leave. These changes attack the real leak (0:30–2:00) and the sources of early exits. A realistic aim is 75–80% at 0:30 and **over 50% at 2:00** (Mandl had 33%). If the overall average view duration rises from 21–35% towards 40%, that matters more to YouTube than the 0:30 figure alone. I'll compare the Hess graph when you send it.

## Applied to the Hess video before upload
- Removed the title card from the hook (now moving film only).
- Removed the spoken subscribe request (beat 3) and the "Exhibit one" detour (beat 4). The flight story now starts at 0:48 instead of 1:22.
- The subscribe call is now visual-only, over the takeoff film at about 0:49.
- The 1 December ruling moved to where it happens in the story (after the 30 November hearing).
- The late call now reads "Still to come: the letter Hess wrote when doctors found he had cancer, and the question his son would ask for the rest of his life. If cases like this matter to you, subscribe and tap the bell."
- Added one sourced detail to the flight (radar station near Newcastle, "Raid 42", three Spitfires, from Wikipedia "Rudolf Hess").
- New length 29:36 (still 2:01 different from Höss).
