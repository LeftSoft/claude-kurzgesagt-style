# Visual style measurement - 4 Kurzgesagt videos

All numbers below come from our own tool, `tools/visual_metrics.py`, run frame by frame on the downloaded 1080p60 files. No outside study was used.

## What was measured

| id | title (upload) | segment 1 "opening" | segment 2 "middle" |
|---|---|---|---|
| or7HNFrK3Lg (Nep) | Something Is Very Wrong Inside Neptune (2026-12) | 0:12-1:12 (the first 11 s are a live-action sponsor spot, skipped) | 6:30-7:30 |
| ujkD4SxPKOI (AI) | AI Just Crossed the Terrifying Line - Now What? (2026-10) | 0:00-1:00 | 10:22-11:22 |
| Cyl3X88KEgg (Sol) | Why Humanity Will Never Leave The Solar System (2026-08) | 0:00-1:00 | 5:52-6:52 |
| yDAAlojz8NU (Uni) | This Is the Scariest Place in The Universe (2026-03) | 0:00-1:00 | 4:07-5:07 |

That is 8 minutes of footage. None of the videos has a black intro; they open cold on animation.

- **Pass A** (motion and edit): every frame at the native 60 fps, scaled to 480x270.
- **Pass B** (colour, surface, composition, text): 12 frames per second at 960x540, so 720 frames per segment.

Each video's value is the mean of its two segments. The **target band** for a metric is the min-max over the 4 videos. `data/visual_reference.json` also lists the min-max over the 8 segments (`segment_min` / `segment_max`) as a looser band.

**Uni is an outlier.** "Scariest Place in the Universe" is a nearly monochrome, grey-teal episode about the cosmic web. It widens many colour bands a lot: chromatic share, saturation, colourfulness and shape count. For a "typical Kurzgesagt" look, aim at the **median** and the three colourful videos, and treat Uni's end of the band as the "mood episode" extreme.

## How to use the tool on our film

```
py -3.11 tools/visual_metrics.py measure our_film.mp4 --segment 0:40:full --out data/visual_ours.json
py -3.11 tools/visual_metrics.py compare data/visual_ours.json --reference data/visual_reference.json
```

- `--auto-start` together with `--segment auto:60:opening` skips a black intro.
- `--segment mid:60:middle` measures the central 60 s.
- `sheet` makes a contact sheet.

All metrics are shares, speeds per second or relative sizes, so resolution and frame rate do not matter much. Render our film at 60 fps and at least 960x540. Otherwise `hold_frame_share` cannot be compared, because it counts near-identical consecutive frames.

## Method limits (read before trusting a number)

- **Cuts.** A cut is a one-frame spike in a combined palette-histogram + structure (NCC) difference. Spot checks of 6 detected cuts in Nep found all 6 real. Cuts inside fast zoom-throughs or white flashes can be missed. Dissolves and dips are not counted as cuts: they are counted under `soft_scene_changes_per_min` and `dips_to_black_per_min`.
- **Camera motion.** A similarity transform (scale + translation) is fitted with RANSAC to LK-tracked corners, then smoothed over 0.2 s. Kurzgesagt fakes depth with parallax layers, so "pan" vs "zoom" refers to the dominant layer only.
  - Tracking was valid on 84-94 % of frames.
  - Extreme zoom-throughs with motion blur (Uni, up to about 95 %/s) push the p90 zoom speed up.
  - Classification thresholds: static below 2 %/s zoom and below 2 % of the width per second pan.
- **Transitions.** "continuous_move" means the camera moves on both sides of the cut. "colour_match" means a palette distance below 0.30 across the cut. Neither proves a designed match cut.
- **Flat vs gradient.**
  - Regions are the areas between Canny edges (lightness + a* + b*), counting only those covering at least 0.2 % of the frame and eroded by 2 px.
  - A region counts as a **gradient** if the colour range of its 16x16-block medians is at least 3 Delta-E (just-noticeable is about 2.3), so small embedded objects cannot fake a gradient.
  - It counts as **textured** if the high-pass std is at least 1.2 L*.
  - YouTube's H.264 encoding removes film grain and adds a little banding. `noise_sigma_L` and `region_textured_share` therefore describe the *delivered* video and may understate any grain the artists added.
  - The overlays were checked by eye on 8 frames and looked right: dark navy backdrops correctly came out flat, vignettes and sky ramps came out as gradients.
- **Glow.** Bright objects (L* > 70, top 3 % of the frame, 12 px to 2 % of the frame in size) count as glowing when the median lightness in rings 1-32 px around them falls off monotonically and softly, without a single step, and the rings are not busy with other detail. This is deliberately conservative: small glowing map-pin tips were partly missed. Treat the values as a lower bound.
- **Outlines.** A black-hat / top-hat (7 px) line test is applied on edge pixels. Text and thin decorative strokes also count, so a value near 3 % means "practically no outlines".
- **Objects and shapes** are proxies (connected components). They count visual pieces, not semantic objects.
- **Text** is detected with an MSER heuristic: 4 or more same-height blobs on one baseline. It found the labels and titles we spot-checked. It may also fire on rows of identical icons, and it misses single words of 3 letters or fewer. Treat it as approximate.
- **Coverage.** Each video has only 2 minutes measured, and the sample is only 4 videos. The bands are a guide, not a law.

## Headline findings

1. **Almost no outlines.** Only **3.3 %** of edge pixels sit on a thin dark line (band 2.0-4.0 %). Shapes are separated by colour and lightness alone. Thin *light* lines (rim highlights, glowing strokes) are about 2.4x as common, at **7.8 %**.
2. **"Flat" art is not flat.** Of the smooth, untextured areas, **83 %** (band 75-92 %) carry a real gradient of at least 3 Delta-E. Counted per shape, **68 %** of shapes are gradients.
   - The typical gradient spans **14.7 Delta-E**, clearly visible.
   - Only **34 %** of gradients are linear ramps; the rest are radial or curved (vignettes, light pools).
3. **Zero texture.** Textured area is **0.2 %** and pixel noise is **0.04 L*** (on the delivered video, after compression). The look is clean vector gradients, not grain.
4. **Night-time palette.** A median of **86 %** of frames sit on a dark background and **75 %** of pixels are darker than L* 25. Even so, mean saturation is **0.73**: dark grounds carrying saturated accents.
5. **Cool hues dominate.** Blue + purple + teal make up **53-89 %** of coloured pixels in every video. Warm hues (red + orange + yellow) are an accent at **3-14 %** in three of the four videos. Nep reaches 34 % only because its planet-interior sequence (6:30-7:30) flips to **64 %** red/orange/yellow. Warm is used as a "danger / heat" scene key, not as a general accent.
6. **Few colours carry each frame.** About **33** colour bins cover 90 % of the pixels, and k-means finds only **4-6.5** colours that each hold at least 5 % of the picture. A frame typically has **3-5 distinct hue families** (median 3.25).
7. **Glow everywhere.** **54 %** of frames (band 49-71 %) contain at least one object with a soft radial halo. The halo loses half its brightness at about **1.7 % of the screen width** (about 33 px at 1080p). Even with our conservative detector, about 1 in 6 bright objects glows.
8. **The camera almost never stops.** The camera is static only **41 %** of the time. It zooms **36 %** of the time and pans **14 %**.
   - Zooming in and out is nearly balanced (56 % in).
   - The typical push is slow, **6 % scale per second**.
   - Zoom-throughs reach **37-56 %/s** at the 90th percentile.
9. **Eased moves.** Camera zooms lasting at least 1 s have a peak/mean speed ratio of **2.0** (band 1.4-2.4). That is an ease-in-out profile (a linear move would be 1.0; sine ease-in-out is about 1.6).
10. **Long shots, few cuts.** There are **5.75 cuts per minute**, with a median shot of **7.3 s**.
    - The cosmic-web episode has just **1 cut per minute**: it travels by zooming and dissolving instead.
    - Scene changes *without* a cut (zoom-throughs, morphs, dissolves) happen **6 times per minute**, about as often as cuts.
11. **Cuts hide inside motion.** In **33 %** of cuts (band 0-45 %) the camera is moving on both sides of the cut, so the cut rides on a continuous move.
12. **Centered and framed.** The detail centre sits at **x = 0.50, y = 0.51**, inside the middle third in **94 %** of frames. Detail is concentrated: **74 %** of all edges fall in the busiest 20 % of the frame, and **58 %** of the frame is empty negative space.
13. **Held frames on purpose.** **34 %** of 60 fps frames are near-identical to the previous one. Typical motion is slow drift with frequent quarter-second holds (still for 0.25 s: **28 %** of the time).
14. **Text is a regular device.** About **29 %** of frames carry a line of text: labels like "Supercritical Hydrogen / Pressure ~250,000 bar", titles, and quote cards. The exception is the cosmic-web episode, at 9 %.

## All metrics and target bands

### Motion & edit

| metric | what it means | median | target band (min-max of 4 videos) | per video (Nep / AI / Sol / Uni) |
|---|---|---|---|---|
| `cuts_per_min` | Hard cuts (one-frame shot changes) per minute. | 5.75 | 1 - 6.5 | 6.5 / 6 / 5.5 / 1 |
| `avg_shot_len_s` | Average time between hard cuts, in seconds. | 9.16 | 8.33 - 30 | 8.33 / 8.57 / 9.75 / 30 |
| `median_shot_len_s` | Median time between hard cuts, in seconds. | 7.34 | 6.4 - 30 | 7.51 / 6.4 / 7.16 / 30 |
| `hold_frame_share` | Share of frames that are near-identical to the previous frame (mean grey change < 0.35/255). | 0.342 | 0.203 - 0.476 | 0.203 / 0.362 / 0.321 / 0.476 |
| `still_share_0p25s` | Share of time where nothing visibly moves for a quarter second. | 0.283 | 0.101 - 0.437 | 0.101 / 0.305 / 0.261 / 0.437 |
| `mean_frame_diff` | Average grey-level change between consecutive frames (0-255), a raw 'amount of motion'. | 1.16 | 0.83 - 1.51 | 1.28 / 0.83 / 1.51 / 1.04 |
| `camera_static_share` | Share of time the virtual camera is not moving (objects may still animate). | 0.41 | 0.262 - 0.565 | 0.387 / 0.432 / 0.565 / 0.262 |
| `camera_pan_share` | Share of time the whole picture slides sideways/up/down (pan, tilt or truck). | 0.14 | 0.101 - 0.338 | 0.338 / 0.166 / 0.115 / 0.101 |
| `camera_zoom_share` | Share of time the whole picture scales in or out (zoom/push). | 0.361 | 0.275 - 0.637 | 0.275 / 0.402 / 0.321 / 0.637 |
| `zoom_in_share_of_zoom` | Of the zooming time, the share that is zooming in rather than out. | 0.556 | 0.444 - 0.665 | 0.561 / 0.551 / 0.444 / 0.665 |
| `zoom_speed_median_pct_s` | Typical zoom speed: % scale change per second while zooming. | 5.97 | 5.41 - 8.94 | 5.41 / 6.3 / 5.63 / 8.94 |
| `zoom_speed_p90_pct_s` | Fast zoom speed (90th percentile), % scale per second. | 37 | 12.6 - 56.2 | 12.6 / 18 / 56.2 / 55.9 |
| `pan_speed_median_w_s` | Typical pan speed in screen-widths per second. | 0.0609 | 0.0438 - 0.186 | 0.0438 / 0.0662 / 0.0555 / 0.186 |
| `zoom_ease_peak_over_mean` | Peak speed / mean speed of zoom moves >= 1 s; 1.0 = linear, ~1.5-2 = ease-in-out. | 2.01 | 1.37 - 2.39 | 2.21 / 1.37 / 2.39 / 1.81 |
| `trans_continuous_move_share` | Share of cuts where the camera is moving on both sides of the cut (cut hidden inside a move). | 0.33 | 0 - 0.45 | 0.45 / 0.25 / 0.411 / 0 |
| `trans_colour_match_share` | Share of cuts where the colour palette stays the same across the cut (colour match cut). | 0 | 0 - 0.1 | 0.1 / 0 / 0 / 0 |
| `trans_hard_share` | Share of cuts that are plain hard cuts (static camera, palette changes). | 0.67 | 0.45 - 1 | 0.45 / 0.75 / 0.589 / 1 |
| `soft_scene_changes_per_min` | Times per minute the picture becomes a different image within 1 s WITHOUT a hard cut (zoom-throughs, morphs, dissolves). | 6 | 4.5 - 14 | 4.5 / 6 / 6 / 14 |
| `tracking_valid_share` | Quality flag: share of frames where global camera motion could be tracked. | 0.931 | 0.836 - 0.94 | 0.939 / 0.924 / 0.94 / 0.836 |
| `dips_to_black_per_min` | Fades/dips through (near) black per minute. | 0.25 | 0 - 3.5 | 0.5 / 0 / 0 / 3.5 |

### Colour

| metric | what it means | median | target band (min-max of 4 videos) | per video (Nep / AI / Sol / Uni) |
|---|---|---|---|---|
| `hue_red_share` | Share of coloured pixels that are red (345-15 deg). | 0.0611 | 0.0137 - 0.109 | 0.109 / 0.0803 / 0.042 / 0.0137 |
| `hue_orange_share` | Share of coloured pixels that are orange (15-45 deg). | 0.043 | 0.0098 - 0.203 | 0.203 / 0.0438 / 0.0422 / 0.0098 |
| `hue_yellow_share` | Share of coloured pixels that are yellow (45-70 deg). | 0.011 | 0.0063 - 0.028 | 0.028 / 0.0105 / 0.0114 / 0.0063 |
| `hue_green_share` | Share of coloured pixels that are green (70-150 deg). | 0.0144 | 0.0001 - 0.0554 | 0.0221 / 0.0554 / 0.0066 / 0.0001 |
| `hue_teal_share` | Share of coloured pixels that are teal/cyan (150-195 deg). | 0.157 | 0.0689 - 0.773 | 0.148 / 0.167 / 0.0689 / 0.773 |
| `hue_blue_share` | Share of coloured pixels that are blue (195-250 deg). | 0.266 | 0.0857 - 0.581 | 0.28 / 0.253 / 0.581 / 0.0857 |
| `hue_purple_share` | Share of coloured pixels that are purple/violet (250-290 deg). | 0.162 | 0.0273 - 0.253 | 0.104 / 0.253 / 0.218 / 0.0273 |
| `hue_magenta_share` | Share of coloured pixels that are magenta/pink (290-345 deg). | 0.0947 | 0.0292 - 0.138 | 0.106 / 0.138 / 0.0292 / 0.0838 |
| `chromatic_pixel_share` | Share of pixels that are clearly coloured (saturation > 0.25 and value > 0.2). | 0.506 | 0.0337 - 0.795 | 0.795 / 0.484 / 0.528 / 0.0337 |
| `saturation_mean` | Average HSV saturation of all pixels (0-1). | 0.734 | 0.305 - 0.819 | 0.788 / 0.68 / 0.819 / 0.305 |
| `saturation_frame_p10` | Saturation of the least saturated 10% of frames. | 0.508 | 0.1 - 0.618 | 0.618 / 0.504 / 0.512 / 0.1 |
| `saturation_frame_p90` | Saturation of the most saturated 10% of frames. | 0.871 | 0.515 - 0.935 | 0.904 / 0.838 / 0.935 / 0.515 |
| `value_mean` | Average HSV brightness (value, 0-1). | 0.333 | 0.11 - 0.632 | 0.632 / 0.254 / 0.411 / 0.11 |
| `lightness_mean_L` | Average perceptual lightness (CIE L*, 0-100). | 19.1 | 9.79 - 43 | 43 / 15.1 / 23.1 / 9.79 |
| `dark_pixel_share` | Share of pixels darker than L* 25. | 0.748 | 0.305 - 0.88 | 0.305 / 0.808 / 0.688 / 0.88 |
| `dark_background_frame_share` | Share of frames whose border (the background) is dark (median L* < 30). | 0.86 | 0.406 - 0.999 | 0.406 / 0.999 / 0.761 / 0.958 |
| `contrast_L_std` | Lightness contrast: standard deviation of L* inside a frame. | 18.2 | 11.9 - 21.2 | 20.1 / 16.3 / 21.2 / 11.9 |
| `contrast_L_p95_p5` | Lightness range: L* of the brightest 5% minus the darkest 5%. | 53.9 | 29.4 - 64 | 62 / 45.9 / 64 / 29.4 |
| `distinct_hues_per_frame` | How many 30-degree hue families each cover >= 3% of a frame's coloured pixels. | 3.25 | 0.5 - 5 | 3.5 / 5 / 3 / 0.5 |
| `colorfulness` | Hasler-Suesstrunk colourfulness score (0 = grey, ~100+ = very colourful). | 66.1 | 8.27 - 111 | 111 / 59.1 / 73.1 / 8.27 |
| `colors_for_90pct_pixels` | How many colours (4-bit per channel bins) are needed to cover 90% of the pixels. | 33 | 5.5 - 62 | 62 / 29 / 37 / 5.5 |
| `palette_colors_ge5pct` | Of an 8-colour k-means palette, how many colours cover at least 5% of the picture. | 5.25 | 4 - 6.5 | 6.5 / 4.5 / 6 / 4 |

### Surface

| metric | what it means | median | target band (min-max of 4 videos) | per video (Nep / AI / Sol / Uni) |
|---|---|---|---|---|
| `outline_dark_share_of_edges` | Share of edge pixels that sit on a thin dark line (an outline) rather than a plain colour boundary. | 0.0328 | 0.0201 - 0.0401 | 0.0401 / 0.0324 / 0.0332 / 0.0201 |
| `outline_light_share_of_edges` | Share of edge pixels on a thin bright line (rim light, highlight strokes, text). | 0.0781 | 0.0641 - 0.138 | 0.0641 / 0.0863 / 0.07 / 0.138 |
| `soft_ramp_pixel_share` | Share of non-edge pixels with a gentle, continuous slope in lightness (gradients, glows). | 0.169 | 0.111 - 0.211 | 0.203 / 0.135 / 0.111 / 0.211 |
| `sharp_edge_pixel_share` | Share of pixels with a very steep lightness step (crisp vector edges). | 0.0278 | 0.0213 - 0.0379 | 0.0268 / 0.0288 / 0.0379 / 0.0213 |
| `region_flat_share` | Share of area (of large edge-bounded regions) that is truly one flat colour. | 0.173 | 0.0823 - 0.255 | 0.0823 / 0.112 / 0.233 / 0.255 |
| `region_gradient_share` | Share of area (of large regions) filled with a smooth gradient. | 0.824 | 0.745 - 0.915 | 0.915 / 0.886 / 0.762 / 0.745 |
| `region_textured_share` | Share of area (of large regions) with grain/texture/noise. | 0.0019 | 0.0003 - 0.0046 | 0.0025 / 0.0014 / 0.0046 / 0.0003 |
| `flat_looking_regions_that_are_gradients` | Of the smooth (untextured) regions, the area share that is actually a gradient (>= 3 Delta-E low-frequency colour change). | 0.827 | 0.745 - 0.917 | 0.917 / 0.888 / 0.766 / 0.745 |
| `gradient_share_of_untextured_shapes_by_count` | Same, counted per region instead of by area (small shapes weigh as much as the background). | 0.676 | 0.463 - 0.713 | 0.661 / 0.713 / 0.463 / 0.691 |
| `gradient_amplitude_deltaE_median` | Typical strength of those gradients: colour change from one side of the region to the other (Delta-E). | 14.7 | 10.9 - 22.3 | 17.8 / 22.3 / 10.9 / 11.5 |
| `gradient_linear_share` | Share of gradients well explained by a straight linear ramp (the rest are radial/curved). | 0.339 | 0.228 - 0.408 | 0.372 / 0.408 / 0.228 / 0.306 |
| `noise_sigma_L` | Estimated pixel noise/grain in L* units (Immerkaer method) on non-edge pixels. | 0.039 | 0.0245 - 0.0718 | 0.0718 / 0.0341 / 0.0245 / 0.0439 |
| `glow_frame_share` | Share of frames with at least one glowing object (bright object with a soft radial falloff). | 0.538 | 0.491 - 0.708 | 0.542 / 0.491 / 0.534 / 0.708 |
| `glow_objects_per_frame` | Average number of glowing objects per frame. | 1.59 | 1.08 - 4.89 | 1.62 / 1.56 / 1.08 / 4.89 |
| `glow_share_of_bright_objects` | Of all bright objects, the share that carries a soft glow halo. | 0.168 | 0.0876 - 0.461 | 0.128 / 0.208 / 0.0876 / 0.461 |
| `glow_halfradius_w` | Typical glow size: distance at which the halo has lost half its brightness, in screen widths. | 0.0174 | 0.013 - 0.0192 | 0.0192 / 0.0156 / 0.0192 / 0.013 |

### Composition

| metric | what it means | median | target band (min-max of 4 videos) | per video (Nep / AI / Sol / Uni) |
|---|---|---|---|---|
| `edge_density` | Share of pixels that are edges (lightness or colour boundaries): amount of detail. | 0.0379 | 0.02 - 0.0454 | 0.0412 / 0.0347 / 0.0454 / 0.02 |
| `shape_count_per_frame` | Number of separate edge-bounded shapes larger than 0.05% of the frame. | 34.6 | 2.5 - 38 | 38 / 33.8 / 35.5 / 2.5 |
| `object_count_per_frame` | Number of separate foreground objects (blobs not belonging to the background) larger than 0.1% of the frame. | 6.5 | 4.5 - 8.5 | 4.5 / 8.5 / 5 / 8 |
| `negative_space_share` | Share of the frame (24 px blocks at 960 px width) with no edges at all - empty space. | 0.577 | 0.484 - 0.649 | 0.539 / 0.615 / 0.484 / 0.649 |
| `background_region_share` | Share of the frame taken by the single largest edge-free region (the background). | 0.63 | 0.566 - 0.917 | 0.62 / 0.641 / 0.566 / 0.917 |
| `subject_x_median` | Horizontal centre of visual detail (0 = left, 1 = right). | 0.503 | 0.496 - 0.526 | 0.526 / 0.505 / 0.496 / 0.501 |
| `subject_y_median` | Vertical centre of visual detail (0 = top, 1 = bottom). | 0.508 | 0.5 - 0.526 | 0.526 / 0.5 / 0.508 / 0.507 |
| `subject_center_third_share` | Share of frames whose detail centre lies in the middle third horizontally. | 0.94 | 0.81 - 0.999 | 0.81 / 0.999 / 0.979 / 0.901 |
| `detail_top20_block_share` | Share of all edges that sit in the busiest 20% of the frame: how concentrated the detail is. | 0.743 | 0.702 - 0.772 | 0.743 / 0.772 / 0.702 / 0.743 |

### Text

| metric | what it means | median | target band (min-max of 4 videos) | per video (Nep / AI / Sol / Uni) |
|---|---|---|---|---|
| `text_frame_share` | Share of frames with at least one detected line of on-screen text (heuristic). | 0.292 | 0.0889 - 0.325 | 0.289 / 0.294 / 0.325 / 0.0889 |

## Per-shot palettes

Every shot has a 6-colour k-means palette (hex + share), and every segment has an 8-colour palette. They are stored in `data/visual_<id>.json` under `segments[].shot_palettes` and `segments[].segment_palette`. Examples of segment palettes, darkest-to-dominant order as stored:

- Nep opening: `#050712 #78dae0 #151650 #3d32ba #2c6292 #39818a #69d76f #e9b53e`
- Nep middle (planet interior): `#f1840b #e23f16 #b5203f #390b3d #f9cb51 #761caf #b4bdb0 #c76cab`
- AI opening: `#18103c #150f1a #390c59 #15422b #77243e #e9a123 #d0250f #b7d2ca`
- Sol opening: `#0f0838 #271167 #101925 #542dd4 #7bbbde #536bdb #e05870 #e7b93a`
- Uni opening: `#000001 #040e10 #111c1d #202c2d #3b4848 #6b7677 #b9c3c4 #50267b`

## Private contact sheets

`analysis/sheets/sheet_<id>.jpg` holds 12 frames per video: 6 from the opening and 6 from the middle segment, timestamps burned in. They are for internal reference only and must not be published.
