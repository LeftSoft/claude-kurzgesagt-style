# Style book: flat-vector space explainer (measured)

Every rule comes from our own measurements of 4 Kurzgesagt films:
- Neptune: or7HNFrK3Lg
- AI Crossed the Line: ujkD4SxPKOI
- Never Leave the Solar System: Cyl3X88KEgg
- Scariest Place in the Universe: yDAAlojz8NU

The data is in `data/` and the reports are in `analysis/`. A band is the min–max of the 4 videos; aim at the median. The look is ours: own characters, own shapes. We never draw the channel's birds, characters or logo.

## 1. Script
- Hook: 40–71 s in the reference. A 40 s film is one hook.
- First sentence: 2–8 words, present or future tense, often "you" + what you don't know. Example pattern: "You have never seen X."
- Inside the hook:
  - a negation list ("Not really. Not …")
  - a "but" turn
  - an invitation ("Let's …")
  - questions are allowed
- Hook read speed: 2.0–2.5 words/s, slower than the body. Body sentences: 13–16 words. A pause over 0.6 s about 8 times per minute.
- Numbers: 0–3 in the hook (the body has one every 14–43 s).
- "You": 0.5–1.9 times per minute in the body; it may open the film.
- One central phrase that comes back at the end.
- Never "subscribe" or "like" inside the film.

## 2. Sound
- Loudness: -15 to -16.5 LUFS integrated, LRA 2.3–3.4 LU, true peak about -3 dBTP. The hook is not louder than the rest.
- Music: 8–13 dB under the voice (median about 12). Dark: 55–73 % of the music's energy is below 250 Hz; spectral centroid 0.5–1.2 kHz. Keep the 250 Hz–2 kHz band free for the voice.
- Do not rely on ducking (not shown in the data). Place the music under the voice at a constant level.
- Title moment: the music and sound drop to near silence for 1–3 s, then the narrator reads the title, then a low swell or sub hit (+20 dB below 45 Hz).
- Sound effects live in the pauses (wind, hiss, soft whooshes).

## 3. Camera and edit
- The camera is static 41 % of the time (band 26–56 %), zooms 36 %, pans 14 %. Zooms in and out are balanced (56 % in).
- Typical push: 6 %/s scale. Zoom-throughs: 37–56 %/s. Pans: about 0.06 screen widths per second.
- Every move eases in and out: peak speed is 2.0× the average (band 1.4–2.4). No linear moves.
- Cuts: about 5.75/min, median shot 7.3 s. Soft scene changes (zoom-through, morph, dissolve): 6/min, as many as cuts. 33 % of cuts hide inside motion (the camera moves on both sides).
- Held frames: 34 % of 60 fps frames are near-identical to the previous one. Let the picture rest.

## 4. Colour
- Dark background in 86 % of frames. 75 % of pixels are very dark (mean lightness L≈19), but the colours that are there are saturated (mean saturation 0.73).
- Cool hues: blue 27 %, purple 16 %, teal 16 %, magenta 9 % of coloured pixels. Warm (red + orange + yellow) only about 12 %. Use warm as an accent or for a "heat/danger/sun" scene.
- Few colours: 4–6.5 colours with at least 5 % of the frame each, about 3 hue families per frame, about 33 colour bins cover 90 % of pixels.
- Contrast: L standard deviation about 18; p95–p5 about 54.

## 5. Surface
- No outlines: only 3.3 % of edge pixels are thin dark lines (band 2.0–4.0 %). Shapes are separated by colour. Thin LIGHT rim lines are more common (7.8 %): a lit edge on a planet, for example.
- "Flat" isn't flat: 83 % of smooth areas carry a gradient (band 75–92 %), with a typical amplitude of ΔE 15 (band 11–22). Only 34 % are straight linear ramps; the rest are radial or curved light pools and vignettes.
- No texture: textured area 0.2 %, noise σ 0.04 L. Clean vectors.
- Glow: 54 % of frames have at least one glowing object. About 1 in 6 bright objects glows. Halo half-radius is about 1.7 % of the screen width (about 33 px at 1080p).

## 6. Composition
- The subject is centred (x 0.50, y 0.51) and sits in the middle third 94 % of the time.
- 58 % negative space. 74 % of the detail sits in the busiest 20 % of the frame.
- About 6.5 objects and 35 shapes per frame.
- On-screen text in about 29 % of frames: short labels and numbers.

## Check
Render at 60 fps, 1920x1080, then run:
`py -3.11 tools/visual_metrics.py measure film.mp4 --start 0 --duration 40 --out data/visual_ours_vN.json`
`py -3.11 tools/visual_metrics.py compare data/visual_ours_vN.json --reference data/visual_reference.json`
Log every version in `film/VERSIONS.md`: what was outside the band, what we changed, and what we decided to keep on purpose.
