# Channel kit — «Рахунок історії»

## Name

**Рахунок історії** (*Rakhunok Istorii*, "History's Bill" / "History's Account")

- *Рахунок* means both **a bill/invoice** and **an account/score**. That's exactly the channel's promise: every event is told through who paid, who got paid and what it cost.
- Checked on YouTube (Nov 2026): no channel with this name. "Ціна історії" is **taken**, so we avoid it.
- Suggested handle: `@rahunok_istorii` (fallback `@rahunokistorii`).
- Tagline: **«У кожної війни є свій рахунок.»** ("Every war has its bill.")
- Monogram: **РІ**
- Palette: charcoal `#0B0B0B`, off-white `#F1EDE4`, aged paper `#ECE2CA`, muted gold `#C9A254`, accent red `#A3141C`.
- Fonts (all support Cyrillic): Playfair Display / PT Serif for titles, PT Mono for typewriter labels.

## Profile picture prompt (paste into ChatGPT)

YouTube shows the profile picture as a **circle** (uploaded at 800×800, displayed down to 98×98). Keep everything inside the central circle.

```
Create a square 1:1 YouTube channel avatar (1024×1024).
Minimalist emblem on a deep charcoal, softly smoky background with a gentle vignette.
Centre: an antique brass/gold coin seen straight-on, engraved like a 1940s banknote seal, with fine guilloche lines around the rim.
In the middle of the coin, the Cyrillic monogram «РІ» in an elegant high-contrast serif typeface (Playfair Display style), embossed.
A thin deep-red (#A3141C) ribbon crosses the lower third of the coin diagonally.
Palette ONLY: charcoal black, muted gold (#C9A254), off-white, one accent red (#A3141C).
Subtle film grain, archival documentary mood, crisp edges, high contrast so it stays readable at 98×98 px.
Keep the whole emblem inside the central 70% circle — nothing important near the corners (it will be cropped to a circle).
No other text, no people, no flags, no symbols of any regime.
```

## Banner prompt (paste into ChatGPT)

YouTube banner rules (checked Nov 2026):
- Upload size **2560 × 1440 px**, max 6 MB.
- **Mobile safe area = 1546 × 423 px, centred.** On a 2560×1440 canvas that's x 507→2053 and y 508→932. Phones show only this band. TVs show the full image; desktop shows a wider strip.
- Keep text and logo **inside** the safe band, with about 60–80 px of margin from its edges. Don't right-align text near the band's edge.

```
Create a wide YouTube channel banner (16:9). Final size will be 2560×1440 px.

STRICT LAYOUT — MOBILE SAFE ZONE:
All text and the main graphic must sit inside a centred horizontal band that is 1546×423 px on the 2560×1440 canvas
(x from 507 to 2053, y from 508 to 932 — i.e. the middle ~60% of the width and the middle ~29% of the height).
Leave a comfortable margin inside that band. Everything outside the band is background only and may be cropped.

Background (full canvas): dark charcoal smoky texture with a soft vignette. Towards the far left and far right edges,
a faint sepia archival collage fading into darkness: old ledger pages with handwritten columns of numbers,
the silhouette of a 1940s steamship, a stack of gold bars, a vintage world map with a dashed route line across the Atlantic.
Low contrast, purely atmospheric. No recognisable real people, no flags, no swastikas or other regime symbols.

Inside the safe band, centred:
1) The channel name «РАХУНОК ІСТОРІЇ» in large off-white elegant serif capitals (Playfair Display / PT Serif style), wide letter-spacing.
2) A thin muted-gold (#C9A254) horizontal rule under it.
3) Below that, a deep-red (#A3141C) rectangular label with white serif capitals: «У КОЖНОЇ ВІЙНИ Є СВІЙ РАХУНОК».

Palette: charcoal black, off-white, aged-paper beige, muted gold #C9A254, one accent red #A3141C.
Film grain, cinematic archival-documentary style.
Spell the Ukrainian text EXACTLY as written above (Cyrillic letters Р, І, Ї, Є must be correct).
```

**Note:** ChatGPT usually returns 1536×1024 or 1792×1024, not 2560×1440, and sometimes misspells Cyrillic.
Send me the image it makes. I'll resize it to exactly 2560×1440 and, if the lettering is off, replace it with
correctly typeset text placed precisely inside the safe zone. This uses no credits.

Sources for the safe-zone figures:
[havecamerawilltravel](https://havecamerawilltravel.com/youtube-banner-size/),
[async.com](https://async.com/blog/youtube-banner-size/),
[dev.to/pixotter](https://dev.to/pixotter/youtube-banner-size-exact-dimensions-and-safe-zone-guide-for-2026-5epb),
[clipchamp](https://clipchamp.com/en/blog/youtube-banner-size-dimensions-format-tips).

## Production rules (from the channel owner)

- Every video: real archive footage first, throughout (not only the opening).
- Video length 24–32 min, and two consecutive videos never have the same length
  (e.g. 25 → 26+ → 24 → 25 → 26 → 27). Log each delivered length below.

### Delivered lengths
- Голокост (Рахунок Голокосту): 25:01
- Сент-Луїс: 25:02
- Швейцарія: 26:21
- Люксембург 1952: 24:31 (next video must not be 24 min)
- Освенцим 1944 (8 км від крематоріїв): 27:58 (next video must not be 27 min)
- Куди зникло золото Гітлера? (серія «Золото Рейху» #1): 29:42 (next video must not be 29 min)
- Банк Англії віддав Гітлеру золото Чехословаччини (серія «Золото Рейху» #2): 27:20 (next video must not be 27 min)
- Золотий потяг (серія «Золото Рейху» #3): 28:23 (next video must not be 28 min)

## Full-screen visuals (from «Золото Рейху» #3 onward)
- Footage, photos, text cards (ledger/doc/cards/title/say) and maps fill the whole 16:9 frame.
- build_timeline writes `"fullscreen": true` by default (FULLSCREEN=0 restores the old framed/card look).
- Portrait-shaped photos are shown full height over a blurred, darkened fill of the same image.

## English channel: The Debt of War (from Dec 2026)
- Name chosen by the owner: **The Debt of War** (handle @DebtOfWar was free on 10 Dec 2026).
- Same style and rules as the Ukrainian channel; narration, on-screen text and upload copy in English.
- Pipeline: `VLANG=en` for build_timeline (English card labels, "DW" corner logo) and gtts_align (English speech alignment).
- First run: remakes of the Jewish series #1–#5 (Holocaust plunder, St. Louis, Swiss banks, Luxembourg 1952, Auschwitz 1944).
- From 10 Dec 2026 (owner's rules): **start each next video straight away, without waiting for confirmation**;
  target length **30–35 min**; successive videos must differ in length (different whole minutes).
- English delivered lengths:
  - Jewish #1 Holocaust plunder (EN): 26:07 (rendered before the 30–35 min rule; next must not be 26 min)
  - Jewish #2 St. Louis (EN): 30:38 (next must not be 30 min)
  - Jewish #3 Swiss banks (EN): 32:21 (next must not be 32 min)
  - Jewish #4 Luxembourg 1952 (EN): 31:28 (next must not be 31 min)
  - Jewish #5 Auschwitz 1944 (EN): 33:19 (English Jewish series #1–#5 complete)
  - Jewish #6 Schindler (EN): 32:42 (next must not be 32 min)
  - Jewish #7 Inflation (EN): 31:11 (next must not be 31 min)
  - Jewish #10 Ford (EN): 30:10 (next must not be 30 min)
  - Hitler (EN, special 50–55 min): 52:10
  - Switzerland (EN, special 50–55 min): 51:14
  - Pearl Harbor (EN, special 50–55 min): 54:02 (81% archive film)
  - Sweden (EN, 25–30 min): 27:35 (93% archive film)
  - Italy (EN, 25–30 min): 25:02 (91% archive film)
  - Netherlands (EN, 25–30 min): 27:28 (97% archive film)
  - Russia nukes (EN, 25–30 min): 25:14 (87% archive film)
  - Italy occupation (EN, 25–30 min): 27:09 (94% archive film)
  - America–Ottoman (EN, 25–30 min): 28:01 (81% archive film)

## Next titles, in this order (owner, 17 Dec 2026)
Each 26–32 min; successive lengths must differ by at least 1.5 min. Start each one as soon as the previous video's render has started.
1. Real Reason the United States Hasn't Invaded Iran
2. Real Reason China Hasn't Invaded Taiwan
3. Real Reason North Korea Hasn't Invaded South Korea
4. Why No World Power Can Ever Use Their Nuclear Weapons Again
5. Why Canada Never Became Part Of the United States
6. The Real Reason NATO Rejected Russia's Membership

## Jewish series #6–#15 (EN, from 12 Dec 2026)
Chosen after a YouTube view-count scan (most-viewed formats: "Why did X hate the Jews", famous names — Schindler,
Winton, Anne Frank, Ford, Rothschild, Eichmann/Mengele — and big numbers). Each one is told through the bill / the money.
6. How Much Did Oskar Schindler Pay to Save 1,200 Jews? The Real Price of the List
7. Why Did Hitler Blame the Jews for Germany's Money? The Hyperinflation Lie of 1923
8. The £50 Price of a Child: How Nicholas Winton Saved 669 Children From the Nazis
9. Who Betrayed Anne Frank? The 7.50 Guilder Bounty on Every Hidden Jew
10. Why Did Henry Ford Pay to Spread Hatred of the Jews? The Portrait on Hitler's Wall
11. The Biggest Ransom in History: What Hitler Took From the Rothschilds
12. 1 Million Jews for 10,000 Trucks: Why the Allies Refused Eichmann's Offer
13. The $135 Million Painting the Nazis Stole: The True Story of the Woman in Gold
14. The Companies That Profited From Auschwitz — And Why America Set Their Owners Free
15. Who Paid for the Nazis' Escape? The Ratlines, Eichmann and the Hunt in Argentina

## Retention lessons (from the first video's audience-retention chart, Dec 2026)
Apply to every script from Pearl Harbor onward:
- Open cold on the story's sharpest moment. No channel pitch or "subscribe" talk in the opening.
- Say the title question clearly within the first 30–45 s, so viewers know they clicked the right video.
- No "Act I / Act II" cards or other static full-screen text cards. Every second shows moving footage, photos or a map.
- Tell the story through people (names, faces, choices), not through decrees and lists of laws.
- Keep technical detail light. Explain each big idea through a real person's story and a simple, everyday metaphor
  that any viewer can relate to (owner's reminder, 16 Dec 2026). Few numbers; no weapon specs or doctrine jargon.
- Don't give away "the answer" early. Hold the payoff and open a new question at each chapter end.
- Keep shots changing about every 5–6 s, with no long stretches on a single still.

## B-roll rules (owner's correction after the Switzerland video, Dec 2026)
- Real archive VIDEO is the default. Photos are only a fallback when no film of the subject exists. Aim for ≥70% of screen time as film, and 100% film for the first 3 minutes.
- Every shot must show what the narration is saying at that moment. No generic filler.
- When the narration names a person, show that person: newsreel of them, or failing that their photo.
- No repeats: each film time range is used once per video.
- Shots are chosen by hand from a logged shot list of the downloaded films, never auto-filled. Check a frame from every beat against the narration before rendering.
