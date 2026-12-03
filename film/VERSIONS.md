# VERSIONS: "You Are Always Looking at the Past" (40 s)

This is the honest log of how the film went from a first pass to the delivered cut. It is the source for the "what went wrong" chapter.

- **Project:** `film/` in this repo (HyperFrames 0.9.85)
- **Every render:** `versions/film_vN.mp4` (local, not in the repo)
- **Final:** `out/film_final.mp4` (= v11; not in the repo, render it from `film/`)
- **Measurements:** `data/visual_ours_vN.json` in this repo. Per-version compare output, audio numbers, render logs and source snapshots stayed in the local build folder.

## How it was built

- **One drawing library.** `assets/js/world.js` holds every element: the character, the hills, the Sun, Earth, Moon, nebulae, galaxies and labels. It is canvas 2D with no outlines; shapes are separated by colour.
- **Four HyperFrames scenes:**
  - `hill` (0-6.6 s): dusk
  - `space` (6.6-24.6 s): Sun → Earth → Moon → Proxima → Andromeda, joined by zoom-throughs
  - `night` (24.6-40 s): the light rays, a tilt into the sky, then the silence
  - `title` (36.45-40 s): DOM text in Poppins
- **The timeline is the clock.** Each scene is a paused GSAP timeline that tweens one state object. `onUpdate` calls `draw(state, tl.time())`, so every frame is a pure function of time. Ambient motion (drifting stars, nebulae and motes, the Sun's flares, swaying grass) is computed from `t` as well, and randomness comes from a seeded PRNG.
- **Nothing was drawn in parallel.** One agent (me) wrote all of the scenes. Fresh subagents were used only as outside reviewers: after v1 and after v8, each looked at 25 frames without knowing the code.
- **Voice.** ElevenLabs `eleven_v4` with voice `uju3wxzG5OhpWcoi3SMy`, one call per line through `/with-timestamps` (`tools/gen_voice.py`).
  - The voice is the clock. The lines are placed at fixed starts (`tools/mix_cfg.json`), and the animation beats are keyed to the word timestamps. For example, the 8:20 counter lands on "seconds", and the Moon's light packet travels for exactly 1.3 s.
  - `voice_settings.speed = 0.9` had **no effect** with eleven_v4: the timings came back identical to the millisecond. The pace was therefore set with pauses.
  - Result: 87 words, **2.26 words/s** from the first word to the last, and 5 pauses over 0.6 s (7.8 per minute).
- **Music and sound.**
  - Music: ElevenLabs `/v1/music`, a dark ambient bed.
  - Effects: `/v1/sound-generation`, 7 clips: 2 whooshes, a swish, a sub hit, a swell, wind and a shimmer.
  - Mix: numpy/scipy in `tools/mix.py`. The bed sits at a constant level with no ducking, a pyloudnorm two-stage normalisation brings the mix to -15.5 LUFS, and a true-peak limiter is applied after 4× oversampling.
  - Measurement: `tools/measure_audio.py`.
- **Render.** `hyperframes render --fps 60`, 1920×1080, 2400 frames, 16 cores with an RTX 4060. Every version took **77-83 s** to render (v1 78 s, v11 80 s). The engine fell back from fast capture to screenshot capture on every frame because of the `filter: blur` on the title words, and render time still stayed under 1.5 min. Measuring took about 70 s per version.
- **Bitrate grew with the art.** The mp4 grew from 10.1 MB (v1) to 27.1 MB (v11) at the same quality setting. That is a crude but honest measure of how much detail was added.

## Scoreboard (68 metrics, band = min-max of the 4 reference videos)

| version | in band | the big change |
|---|---|---|
| v1 | 31 | first pass |
| v2 | 36 | v1 reviewer fixes, slower zooms, no dashed lines |
| v3 | 34 | lifted the backgrounds, added detail (**went down**) |
| v4 | 50 | darker near-neutral backgrounds, teal/magenta nebulae, more detail, rim lights |
| v5 | 50 | face no longer "glows", more drift, gradient nebulae |
| v6 | 51 | ambient drift ×2, parallax stars |
| v7 | 53 | floating motes, foreground grass, red accents |
| v8 | 56 | flat moon, flat deep-field background |
| v8 re-encoded at CRF 28 ("YouTube-like") | 51 | same film, only the encode changed |
| v9 | 48 | v8 reviewer fixes (**went down by 8**) |
| v10 | 49 | partial revert |
| **v11 (final)** | **55** | reviewer fixes kept, the metric-damaging part redone |

---

## v1: 31/68 in band

**What was on screen.**
- Hill at dusk: the Sun was hidden behind the hill (about a 30 px sliver).
- The light packet was a grey cigar that the reviewer said "reads as a flying saucer", and it vanished before reaching Earth.
- The Earth's continents (two green ovals) read as "a face or a cell".
- The galaxies were made of bead chains ("a caterpillar or necklace").
- The cone of sight came OUT of the eye like a flashlight. That is the opposite of the line "you are not looking out".
- The Milky Way was a rainbow-striped band, and the 33-36 s stretch was near-black and empty.
- Reviewer P0s: t=7.5-10.5 s (packet), t=19.5-23 s (galaxies), t=13.8 s ("1.3 s" label overlapping Earth), t=15.5 s ("oxima Centauri" clipped at the left edge).

**Outside the band (37).** The biggest misses:
- `hold_frame_share` 0.79 (band 0.20-0.48)
- `mean_frame_diff` 0.28 (0.83-1.51)
- `zoom_speed_p90` 77 %/s (max 56)
- `pan_speed_median` 0.44 w/s (max 0.19): the tilt into the sky was 2700 px in 2.8 s
- `hue_blue_share` 0.76 (max 0.58); `teal` 0.02 (min 0.07)
- `edge_density` 0.0067 (min 0.020)
- `negative_space` 0.88 (max 0.65)
- `object_count` 2 (min 4.5)
- `contrast_L_std` 10.9 (min 11.95)
- `outline_dark_share` 0.052 (max 0.040)
- `noise_sigma_L` 0.084 (max 0.072)
- `text_frame_share` 0.40 (max 0.33)
- `subject_y` 0.59 (max 0.53)

**What we learned.** The film was far too empty and far too still. Kurzgesagt frames carry about 5× more edges than ours did.

## v2: 36/68

**Changes.**
- Fixed all of the reviewer's P0s:
  - The light packet became a comet head with a tail, and Earth flashes on arrival.
  - Earth got real continents.
  - The galaxies were rebuilt as soft arm discs, with "You are here" added.
  - The light now streams DOWN into the eye.
  - The Sun is visible and the telescope was added.
  - The labels are clamped inside the frame.
- Zoom-throughs were slowed. The Earth zoom went from 1.9 s ×3.4 to 2.6 s ×1.96.
- The tilt was shortened.
- Dashed light paths became solid lines.

**Result.**
- `zoom_speed_p90` 77 → 38 ✓ and `pan_speed` 0.44 → 0.045 ✓.
- `outline_dark` 0.052 → **0.016, now too LOW**.
- `chromatic_pixel_share` jumped to **0.93** (max 0.80).

**What went wrong.** I lightened the space background to #1a1550 so it would look less black. The metric counts a pixel as "coloured" once HSV value is above 0.2, so the whole sky became a blue object: blue was 74 % of all coloured pixels, while teal was 0.4 % and magenta 0.4 %. That held even though a teal nebula was clearly visible.

## v3: 34/68 (went down)

**Changes.** Darker violet backgrounds, stepped flat "nebula" blobs, trees, rocks, flowers, clouds and slow camera drifts in every hold.

**What was on screen.** The first nebulae were rows of overlapping circles that read as **beads or bubbles** (t=8.8 s). They were redrawn as single smooth blobs.

**Result.**
- `zoom_in_share` went HIGH at 0.73: every "drift" I added was a slow push-in.
- `purple` went HIGH at 0.29.
- `hold_frame_share` stayed at **0.73** even though the camera was now moving most of the time (see story 1).

## v4: 50/68 (the big jump)

**Changes.**
- Backgrounds were made near-neutral and dark, with V below 0.2, so they no longer count as "coloured".
- Nebulae were recoloured into teal and magenta families.
- The Sun got a yellow core (`#ffd23a`) and Earth's continents became green.
- Mars was added, along with an asteroid belt, 2× more and larger stars, and 60 far galaxies.
- Thin light rim crescents were drawn on the planets and on the hill crest.
- Some drifts were turned into pull-outs to rebalance the zoom direction.
- Labels were moved up to the upper third.

**Result.**
- Fixed: blue 0.76 → 0.51, teal → 0.11, magenta, yellow, green, contrast, edge density nearly, negative space 0.84 → 0.64, `outline_light`.
- Still out: hold 0.67, glow 0.77, text 0.35.

## v5: 50/68

**What went wrong (story 2).** Debugging `glow_frame_share` showed that the detector counted **our character's face and hand as glowing objects**. The face was a radial skin gradient (peach in the middle, darker at the edge). That is exactly the "bright blob with a soft monotonic falloff" the glow test looks for. This kept glow at 0.83 for the whole night scene, which has no glowing objects at all. A flat two-tone face fixed it (overlay: `film/evidence/evidence_v4_face_counted_as_glow.jpg`).

**Changes.**
- Flat two-tone face.
- Ambient drift from `t`.
- Gradient fills inside the nebula steps.

**Result.**
- `glow` 0.77 → 0.70 ✓, `text` 0.35 → 0.32 ✓, soft ramps ✓.
- The new gradient fills overshot: `gradient_share_by_count` went from 0.43 (too low) to 0.86 (too high), and `region_flat` dropped to 0.008. One knob moved two metrics in opposite directions.

## v6: 51/68 and v7: 53/68

**Changes.**
- v6: ambient drift ×2 (nebula parallax at 60 px/s, star layers moving faster the bigger they are) and a faster Sun flare spin.
- v7: 70 flat floating motes in screen space, foreground grass on a 1.6× parallax plane, red flowers and scarf, and a stronger hill push.

**Result.**
- Hold 0.66 → 0.56 and mean frame diff 0.46 → 0.51.
- `tracking_valid_share` flipped from too LOW (0.80) to too HIGH (0.97): the motes give the optical-flow tracker corners everywhere (story 4).

## v8: 56/68 (best score)

**Changes.**
- The night Moon became flat (it was being detected as a glow).
- More red dwarfs and red asteroids.
- A flat background for the deep-field shot.
- Measured a "YouTube-like" CRF 28 re-encode of the same file: **51/68** (story 3).

**Second fresh review** (`build/frames_v8`).
- **P0s:**
  - t=31.5-35 s: no subject after "let's find out".
  - t=19.5 s: Proxima and the galaxies crossfaded at equal opacity, so nothing read.
  - t=33-39.5 s: the ending nebula read "as a sausage or a brush smear".
  - The "1.3 s" and "4.2 years" labels do not match "one second" and "four years" in the narration.
- **P1s:**
  - The telescope pointed away from his gaze.
  - Red dwarfs with rings looked like "map pins or error markers".
  - Half-cropped Mars at the edge.
  - Nothing happens when the light reaches Earth.
  - A teal nebula leaked into the corner of the look-up shot.
  - Title Case.

## v9: 48/68 (the fixes broke 8 metrics)

**Changes.**
- The ending nebula was replaced with a feathered radial-gradient one, as the reviewer asked.
- Crossfades became one-layer-at-a-time.
- The telescope now points where he looks.
- Red dwarfs are plain dots, Mars is inside the frame, Earth gets an expanding ring when the light lands, and the title is in sentence case.

**Result: 56 → 48.**
- The soft nebula removed the edges from the last 7 s: edge density per second dropped from 23 to 5.
- `edge_density`, `region_flat`, `negative_space`, `detail_top20` and `outline_light` (a denominator effect) all left the band.
- **The title started to "glow"**: white letters over a smooth gradient pass the glow test, 4-5 "glowing objects" per frame at 37-39 s. Glow went 0.71 → 0.785.

## v10: 49/68

Reverted the Milky Way band to stepped flat layers, kept a soft far nebula and moved it to the upper right. This fixed glow and flat area, but `subject_y` went to 0.558: all of the detail was now in the lower half of the ending.

## v11 (final): 55/68

**Changes.** The far nebula is stepped again and placed in the top third, which balances the detail centre. The red dwarfs were made a little bigger, with a highlight. Every semantic fix from the v8 review is kept.

**Still outside the band (13), with the reasons:**

| metric | ours | band | kept on purpose? |
|---|---|---|---|
| `hold_frame_share` | 0.57 | 0.20-0.48 | Partly. The title (3.5 s) and the 2.5 s pre-title silence are held on purpose (15 % of frames). The rest is our slow, calm moves on smooth vector art, which fall under the 0.35-grey threshold (story 1). |
| `still_share_0p25s` | 0.51 | 0.10-0.44 | Same cause. |
| `mean_frame_diff` | 0.50 | 0.83-1.51 | Same cause. Kurzgesagt really does move more: we checked the reference for duplicate (animated-on-30) frames and found none. |
| `tracking_valid_share` | 0.97 | 0.84-0.94 | Kept. The floating motes make us "too trackable". This is a quality flag, not a style. |
| `hue_red_share` | 0.010 | 0.014-0.11 | Kept. Warm is reserved for the Sun; red appears only on Mars, Proxima, red dwarfs, the scarf and flowers. |
| `saturation_frame_p10` | 0.69 | max 0.62 | Kept. The film is night-sky only and has no desaturated scene. |
| `dark_background_frame_share` | 1.00 | max 0.9986 | Kept: every frame is a dark sky. The band misses us by one frame in 700. |
| `subject_center_third_share` | 1.00 | max 0.9986 | Kept: we never put the subject off-centre. |
| `sharp_edge_pixel_share` | 0.014 | 0.021-0.038 | Not fixed. Canvas anti-aliasing, plus Chrome's gradient dither, plus fewer crisp shapes than the reference. |
| `region_textured_share` | 0 | 0.0003-0.0046 | Kept: the style book says no grain. The reference's 0.2 % is compression residue. |
| `glow_frame_share` | 0.72 | max 0.71 | Kept. The overshoot is about 0.5 s of frames (one star in the night scene at 25-26 and 32-33 s). |
| `object_count_per_frame` | 4 | 4.5-8.5 | Not fixed. Our objects merge into one connected foreground: the stars plus nebula touch. |
| `detail_top20_block_share` | 0.79 | max 0.77 | Close; the subject is deliberately concentrated. |

**Other deliberate deviations.**
- **4 numbers in a 40 s hook.** The reference has 0-3. The whole film is about these numbers (the script notes this).
- **Labels say "1.3 s" and "4.2 years" while the voice says "one second" and "four years".** Both reviewers flagged this. We kept it: the voice rounds for rhythm, the label gives the textbook value, and the description cites the sources.
- **The dusk sky is purple-magenta.** The reviewer read it as "warm". The style book counts magenta (290-345°) as a cool hue, and the metric agreed: warm share stayed in band.

## Sound: every version, measured on the rendered mp4

| | v1 | v2-v8 | v9-v11 (final) | reference |
|---|---|---|---|---|
| integrated loudness | -15.5 LUFS | -15.5 | **-15.5** | -15.2 to -16.4 |
| true peak | -2.7 dBTP | -2.7 | **-2.8** | -2.6 to -3.0 |
| LRA | 3.4 LU | 3.3 | **3.4** | 2.3-3.4 |
| music under voice (stems, LUFS) | 12 dB | 12 (v2), then 11 | **11.0 dB** | 8-12.8 (gap method) |
| music under voice (reference's gap method) | 14.1 dB | 13.8-14.7 | 14.3 dB | 8-12.8 |
| music energy below 250 Hz (stem) | 98 % → EQ'd 75 % | 61 % | **55.5 %** | 55-73 % |
| music centroid (stem) | about 150 Hz (raw generation) | 373 Hz | 393 Hz | 521-1214 Hz |
| pre-title minimum momentary loudness | **-72.8** (digital silence) | -51 | **-47** | -44.6 (Scariest) |
| sub < 45 Hz jump at the title | 62 dB | 43 | 40 dB | about +20 dB |

- **Music too dark.** Both ElevenLabs music generations came back with 95 % of their energy below 250 Hz (centroid 133-150 Hz), even though the second prompt asked for "felt piano in the middle register". We fixed it with EQ: -14 dB at 90 Hz and +6 dB at 1.2 kHz. The centroid stays at about 390 Hz, darker than the reference. We kept that on purpose because the voice owns 250 Hz-2 kHz.
- **v1's "near-silence" was digital silence** at -72.8 LUFS, which made the sub-hit jump 62 dB. From v2 the music drops by 14-18 dB instead of muting, giving -47 LUFS. That is close to Scariest's -44.6.

---

## The five most interesting "what went wrong" stories

1. **A slow camera push counts as a "held frame".**
   - `hold_frame_share` counts frames whose mean grey change is under 0.35/255. On smooth flat-vector art, a slow eased push changes far less than that per frame at 60 fps.
   - The hill shot (0-6 s) pushes in by 50 % the whole time and still scored **100 % "held"** in every one of its seconds (diff 0.01-0.24).
   - Doubling the ambient drift moved hold share only from 0.70 to 0.66. Floating motes plus a parallax foreground brought it to 0.56.
   - We checked the reference for frame duplication: Sol and AI have 0 % isolated duplicate frames, so they really move about 3× more per frame (mean diff 1.57 and 1.31 against our 0.50).

2. **The metric thought our character's face was glowing.**
   - With a radial skin gradient, the face (and the hand) passed the glow detector's "bright blob with soft monotonic falloff" test. Glow frame share sat at 0.77-0.83 because of a face.
   - Making the face flat two-tone (`#d98763` and `#eea47c`) dropped it to 0.70.
   - The same trap came back in v9: white title letters over a soft gradient nebula registered as 4-5 glowing objects per frame.

3. **The encoder moves 10 metrics.**
   - Our master (`looks`, CRF 16) measured `noise_sigma_L` 0.071-0.084, against a band maximum of 0.072. A lossless PNG of the same frame measured 0.054. Re-encoding that frame at CRF 16 / 28 / 40 gave 0.074 / 0.050 / 0.041.
   - So the "grain" is Chrome's gradient dither preserved by a high-quality encode. The reference was measured on YouTube's compressed delivery.
   - When the whole v8 film was re-encoded at CRF 28, noise fell to the median (0.038) ✓. But glow half-radius shrank from in-band to 0.0104 (compression crushes soft halos), and flat-region and linear-gradient share left the band. The total fell from **56 to 51**.
   - The lesson: measure the master and a delivery-like encode, and know which metrics are codec-sensitive.

4. **Fixing one metric breaks its neighbour, and denominators lie.**
   - `outline_dark_share` started HIGH (0.052) although the film had no outlines. With so few edges in the frame, the dark gaps in our dashed light paths and the counters of the letters were most of the "dark lines" (overlay in `film/evidence/evidence_v1_dark_outline_pixels.jpg`). Removing the dashes sent it to 0.016, now too LOW.
   - Background lightness did the same: lifting the background from V 0.16 to 0.31 sent `chromatic_pixel_share` from 0.61 to 0.93 and made "blue" 74 % of all colour.
   - In v7 the motes fixed hold share but pushed `tracking_valid_share` from too low to too high (0.97).

5. **The human review cost 8 metrics, and we did it anyway.**
   - The second fresh reviewer's P0s were real: an equal-opacity crossfade at 19.5 s, a "sausage" nebula behind the title, and a telescope pointing away from the gaze.
   - Fixing them literally (a soft feathered nebula) took v8's 56/68 to **48/68**: edges in the last 7 s fell from 23 to 5 per mille, and the title letters began to "glow".
   - We did not revert to v8. We redid only the part that hurt the numbers (stepped band, nebula in the top third) and kept every fix: **55/68** with a better film.
   - One more surprise: the ElevenLabs `speed: 0.9` setting was silently ignored by eleven_v4 (identical timestamps), so the pace had to be made with pauses.
