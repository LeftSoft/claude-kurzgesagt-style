---
name: space-explainer-style
description: Make a short animated science explainer in a measured flat-vector "space documentary" style (dark saturated palette, no outlines, soft gradients, glowing objects, always-moving eased camera, slow hook with a spoken title), then measure the render against reference numbers and iterate. Use when someone asks for an explainer, a hook, a space or science short in this style, or wants to check how close a render is to the style.
---

# Space explainer style

Every rule here comes from measurements of four films by a large science-animation channel (see `STYLEBOOK.md`).
The numbers describe the *look*. The story, characters, colours and shapes must be your own: never draw another
channel's characters, mascots or logo, and never copy their script.

## Files
- `STYLEBOOK.md`: the rules, with bands (min–max of the 4 reference films) and medians.
- `tools/visual_metrics.py`: measures 68 visual metrics on any video. Needs Python 3.10+, numpy, scipy, opencv-python, scikit-learn, Pillow and ffmpeg on PATH.
- `data/visual_reference.json`: the reference median and band for every metric.

## Workflow
1. **Topic and hook.** Ask for the topic if none is given. Write the script first (STYLEBOOK §1):
   - first sentence 2–8 words, often "you" + something the viewer does not know;
   - a list of negations, a "but" turn, an invitation ("Let's …");
   - 0–3 numbers in a hook, one central phrase that returns at the end;
   - about 2.0–2.5 words/s; never "subscribe" inside the film.
   Put every factual number with a source at the top of the script.
2. **Shot plan.** One continuous camera: each scene's last frame flows into the next. Plan a shot about every 7 s, and
   as many soft changes (zoom-through, morph, dissolve) as hard cuts. Every move eases in and out.
3. **Build.** Any engine that renders HTML/canvas/SVG to video works; the example film in this repo uses HyperFrames
   with one canvas-2D drawing library. Make every frame a pure function of time and seed all randomness.
   Draw with colour only (no dark outlines), give flat areas a soft radial gradient, let a few bright objects glow,
   keep warm colours for heat, danger or a sun.
4. **Sound.** Voice with word timestamps so animation beats land on words. Music constant, 8–13 dB under the voice,
   dark (most energy below 250 Hz). Before the spoken title: 1–3 s of near silence, then the title, then a low swell.
   Mix to about -15.5 LUFS, true peak about -3 dBTP.
5. **Measure.** Render at 60 fps, at least 960x540, then:
   ```
   python tools/visual_metrics.py measure film.mp4 --start 0 --duration 40 --out visual_ours_v1.json
   python tools/visual_metrics.py compare visual_ours_v1.json --reference data/visual_reference.json
   ```
6. **Iterate and log.** Fix the biggest real misses, re-render, re-measure. Keep a `VERSIONS.md`: what was outside the
   band, what you changed, and what you kept on purpose. Show frames to a fresh reviewer who has not seen the code;
   when the eye and the number disagree, the film wins.

## Traps we hit (read before iterating)
- **A slow camera push counts as a held frame.** On smooth vector art the per-frame change is tiny. Add ambient
  motion (drifting particles, a foreground parallax layer) instead of speeding the camera up.
- **Soft skin or letter gradients count as glow.** A radial gradient on a face looks like a glowing blob to the
  detector. Use flat two-tone shading for characters.
- **The encoder moves about 10 metrics.** The reference was measured on compressed web delivery. Noise, halo radius
  and gradient shares change with the encode quality; compare like with like before chasing them.
- **Fixing one metric moves its neighbour.** Shares have denominators: removing a few edges, or lifting the
  background brightness, can swing a different metric past its band. Change one thing per version.
- **`speed` is ignored by some TTS models.** Set the pace with pauses and line placement.
- **A dark background in every frame and a centred subject are fine to keep.** Note deliberate deviations in the log.

## Done means
- The film plays cleanly by eye, sources are listed for every number, and `VERSIONS.md` honestly lists what is still
  outside the band and why.
