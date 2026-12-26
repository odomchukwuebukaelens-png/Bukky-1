# Vox and Johnny Harris editing: what the 5 tutorials teach (study notes, 2026-12-26)

I watched and transcribed each tutorial from start to finish. For every finished sample in them,
I sampled frames at 3–4 fps and read them frame by frame.
Tutorial 2 is in French; I transcribed it with English translation.

| # | Tutorial | Length | What it is |
|---|---|---|---|
| t1 | How To Animate Like Johnny Harris (After Effects) | 22.5 min | Rebuilds a JH intro: a photo card, a map with a red route, a film strip |
| t2 | Claude edited an entire Vox documentary (FR) | 17.3 min | 6 Vox scenes, about 60 s; the "editor brain / design brain / animator brain" method |
| t3 | How I Make My Maps | 29.5 min | Map workflows (country fills, satellite, old paper maps, big labels) |
| t4 | Vox-style videos automatically with Claude | 11.5 min | 30-s "D.B. Cooper" sample; pacing advice |
| t5 | 100% free Vox-style animation | 7.7 min | 30-s sample; AI-image workflow (the look only; we do not use AI images) |

What we skip: the image and video generators these tutorials use (Higgsfield, Flow, Nano Banana, Kling).
The channel rule stands: real public-domain photos, film and documents only, plus drawn shapes and type.

## 1. How a Vox scene is built (t2's "animator brain", confirmed in t4/t5 samples)

Every scene has five layers:
1. **Text**: minimal; typed on or written on, and one key word gets a highlighter swipe.
2. **Main object**: a paper cutout (person, laptop, clock, document). It **slides or pops in from a frame edge**,
   sometimes unfolding from a crumpled paper ball.
3. **Background**: aged cream paper, faint dot grid, paper texture. It does not animate.
4. **Secondary objects**: torn paper scraps, a coffee-ring card, tape and small dots.
   They sit at the edges and move slightly or not at all.
5. **Camera**: always moving. It makes a slow push-in, or pans across the scene to the next one.

## 2. Timing measured from the samples

- A new element enters every **0.3–0.6 s**. Entries are staggered, never all at once.
- A scene holds **3–5 s**, then cuts or the camera carries on into the next scene.
- t4's 30-s sample has 18 beats, about 1.7 s each.
- An entry takes about **0.4–0.6 s**: a fast travel, a small overshoot, then the piece settles.
  Seen in t4: the Cooper photo from the right, banknotes from the bottom, the plane from the right,
  money from the left, mountains rising from the bottom.
- Numbers count or roll: 2026 → 2004. "47" stamps in, then gets a teal marker swipe.
- Graph lines draw on dot by dot, then the camera **zooms into the key point**
  (2007 circled in red pencil) and tilts.
- A map scene: the city outline fills in and the camera flies out to a world map.
  Red dots pop on, each with a small bounce.
- A transition scene: the circle closes around the whole scene and typed text runs round the ring.
- The quote close: typed word by word, the key word highlighted, and a hand cutout rising from the bottom edge.

## 3. Johnny Harris (t1, t3)

- **One graded look**: every photo gets a tritone: black and white with a warm tint, plus a levels contrast boost.
  Mixed sources then look like one set. Photo cards have rounded corners.
  Each card has a **typewriter-on name label** (mono font, all caps title, small subtitle), offset by a few frames.
- **Maps**: an old paper map is tilted in 3D (laid back at an angle). A **rough-edged red brush line**
  draws from A to B on a slow-ease curve. A red **X** draws on the moment the line lands.
  The line "boils": its edge jitter changes 6 times a second.
- Big bold place labels (RUSSIAN / FRENCH / BRITISH) slide in along the borders at an angle.
  Country fills pop in; on satellite maps, a region glows red.
- **Maps (t3, Johnny Harris's own workflow)**:
  - One huge high-resolution vector world map sits on a single "controller".
  - The camera zooms into the country being discussed (anchor over the country, scale up).
  - Every layer is parented to that controller, so fills, labels and routes ride with the move.
  - A highlighted country is a solid colour masked to the border, and it **wipes on left to right while the camera is still moving**.
  - The map is restyled clean: unwanted labels, roads and icons removed, muted land, a single accent colour.
  - A small marker label appears with the city name.
- **Motion match cuts**: the outgoing scene zooms toward a corner, and the incoming scene starts already
  moving in that same direction and scale, so the motion carries across the cut. Photos in a film strip slide left, one at a time.
- **Finish**: posterize time to 12 fps; a camera shake layer (posterized to 6 fps, small wiggle);
  slight chroma warp at the edges; film dust (black and white specks); and
  grain (overlay, low opacity).

## 4. Scripting and pacing advice from the tutorials

- Plan the visuals **from the script, sentence by sentence**. Each sentence gets one scene idea that shows what is said,
  and a feeling to leave with the viewer (t2's "editor brain").
- 15–20 min is the length the tutorials suggest for documentary niches (t4). Ours run longer, so re-hooks matter even more.
- Music sits well under the voice (about −10 dB). Tighten the gaps in the voiceover.

## 5. What I changed in our engine (tools/desk)

- `collage.Board`: every piece now **slides in from its nearest frame edge**, or from an explicit `enter` side.
  - Each slide takes 0.5 s, with a back-out ease of about 5 % overshoot and a slight tilt that settles.
  - Stamps still slam in.
  - Plans stagger pieces 0.3–0.6 s apart.
- `engine.entrance`: main shots (photos, documents, film frames) slide in from a **frame side**
  (`from`: left/right/top/bottom; otherwise they rotate through the sides) with the same overshoot ease,
  instead of the old random-direction glide.
- `engine.Camera`: after the camera lands, it keeps the slow creep and adds a **posterized handheld drift**
  (about 2 px at 6 fps). Held frames never sit dead still.
- Already in the engine and kept:
  - 12 fps on twos, grain, dust, edge CA and vignette;
  - halftone cutouts; red-pencil circles; highlighter swipes; typewriter strips; red string; stamps;
  - map routes; text match cuts.

## 6. Still to apply in the next video (Vrba & Wetzler)

- A beat every 3–5 s, with 2–4 staggered slide-ins per beat. Boards rather than single still photos.
- A count-up or count-down for every key number: dates, kilometres, days hidden in the woodpile, numbers deported from Hungary (each figure sourced first).
- Route maps with a boiling red brush line and an X on arrival: Auschwitz → Žilina, April 1944 (exact dates to be checked against sources).
- Motion carried across cuts: the board zooms to a corner and the next scene enters from that side.
- One graded look for all photos, with a typed name label on each person card.
