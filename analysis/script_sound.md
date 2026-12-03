# Script and sound: our measurements of 4 Kurzgesagt videos

All numbers come from our own tools (`tools/`) run on our own downloads (`raw/`). Nothing here is taken from any other study.

| id | short name | title | file length |
| --- | --- | --- | --- |
| or7HNFrK3Lg | Neptune | Something Is Very Wrong Inside Neptune | 840 s |
| ujkD4SxPKOI | AI crossed the line | AI Just Crossed the Terrifying Line - Now What? | 1304 s |
| Cyl3X88KEgg | Never leave the solar system | Why Humanity Will Never Leave The Solar System | 764 s |
| yDAAlojz8NU | Scariest place | This Is the Scariest Place in The Universe | 553 s |

## How we measured

- **Words and timing:** we transcribed every video in full with faster-whisper `small.en` running locally (CPU, int8), with word timestamps (`tools/transcribe.py`, output in `data/transcripts/<id>.json`). The YouTube English captions (`raw/<id>.en.vtt`) give the punctuation, the sentence boundaries and the on-screen chapter cards. Whisper and the captions agree to within 1-3 % on word count.
- **Measured part:** we only count story narration. We left out the pre-roll pin ad in Neptune (0-12.4 s), the mid-video sponsor reads (Neptune, Ground News, 287-371 s; Never leave, Saily, 242-313 s), and the shop/Patreon promo at the end. In the AI video, one caption cue at 49.2 s is the text of an on-screen speech bubble and is not spoken, so we dropped it. All of these boundaries are in `tools/videos.json`.
- **Hook:** the hook runs from the first story word to the moment the intro hands over to the body. That moment is either the spoken chapter title or the cut into the journey. We placed it by hand from the word timings, the loudness timeline and contact sheets of the frames.
- **Script metrics** (`tools/script_metrics.py` → `data/script.json`): words/s comes from whisper word counts divided by the time span. A pause is a gap of more than 0.6 s between one whisper word and the next. Sentences come from the captions. A "number" is a group of digits or number words; "one", "first", "half" and similar are counted on their own as "soft" numbers. "you" counts you/your/yourself and their contractions. Phrases are 2-4-grams that do not start or end with a stopword.
- **Sound metrics** (`tools/sound_metrics.py` → `data/sound.json`):
  - Loudness: ffmpeg `ebur128` (integrated LUFS, LRA, true peak) for the whole file, the measured content and the hook.
  - Voice and music: whisper words are merged into speech intervals (word gaps under 0.5 s are bridged). Narration gaps of 0.7 s or more, trimmed by 0.1 s at each end, count as "music-only". In practice that means music plus sound effects. Levels are the K-weighted power of 100 ms frames.
  - Spectrum: Welch PSD of the gaps.
  - Key: 12-bin chroma (65-2000 Hz) compared against Krumhansl-Kessler major and minor profiles.
  - Title moment: momentary loudness, sub-bass below 45 Hz and the band above 4 kHz, from 6 s before to 6 s after the moment.
- **Tables:** `tools/summarize.py` prints the tables in section 4.

## 1. The findings most worth putting in the video

1. **The hook takes 40-71 s, about 53 s on average.** Neptune 40.4 s, Never leave 48.8 s, AI 52.8 s, Scariest place 71.3 s. That is 4-14 % of the story. The narrator talks almost from frame one: the first word comes 0-1.7 s after the picture starts. None of the four has a music-only intro or a logo sting.
2. **The first sentence is tiny: 2-8 words.** "You know nothing about Neptune." (5 words). "You will never leave the solar system." (7). "The vast majority of the cosmos is voids." (8). "July 2026." (2). Later sentences in the body average 13.5-15.8 words.
3. **Two of the four open by telling the viewer what they don't know or can't do, in the second person.** The next line then widens the claim to everyone. "You know nothing about Neptune. / No one does." "You will never leave the solar system. / Nobody alive today will. / And maybe no human ever." The pattern is a negation, then the same negation made bigger in 3-5 words.
4. **The tense is present or future, never a plain past.** Neptune and Scariest place use the present. Never leave uses the future ("will never"). AI tells a past event in the historical present: "Thousands of AIs **are placed** in solitary confinement…", 0:03.
5. **Every hook has a turn, and three of them say "but".** "Except that it is one of the scariest…" (Neptune 0:17). "Ok but how can this be?" and "But there is a catch:" (Never leave 0:24, 0:37). "Voids are not just the absence of stuff but…" and "But they sculpt the entire universe…" (Scariest 0:23, 0:43). AI turns without a "but": "What sounds like a scifi thriller just happened in the real world" (0:32).
6. **Hooks end with an invitation or an open question.** Neptune: "Ready? Let's circle down…" (0:49). Scariest: "Let's jump off the cosmic cliff and drop into the heart of cosmic nothingness." (1:04). Never leave: "What is this barrier, made of dust and nothingness? And why is it so hard to overcome?" (0:42). AI ends with a direct retention plea, "Please watch this video all the way to the end." (0:49), and then "First, let's set the stage." (0:53).
7. **The hook is read more slowly than the body in all four videos.** Hook vs body in words/s: Neptune 2.08 vs 2.26, AI 2.48 vs 2.54, Never leave 2.48 vs 2.89, Scariest 2.02 vs 2.39. That is 2-16 % slower. Over the whole story the narrator speaks at 2.26-2.89 words/s (136-173 wpm). He pauses for more than 0.6 s 7.4-8.2 times per minute, so roughly once every 7-8 s.
8. **Hooks have few numbers; the body has many.** Hooks contain 0-3 numbers. In the body a number is spoken every 14 s (Never leave), 23 s (Scariest), 30 s (Neptune) or 43 s (AI).
9. **"You" is used sparingly, about 0.5-1.9 times per minute** (0.35-1.4 per 100 words), but it is placed with care: it is the first word of the video in Neptune and Never leave. The journey videos use it most (Neptune 1.91/min) because they put the viewer in the scene ("Wind hits you like a bullet train").
10. **No one is asked to subscribe or like.** None of the four caption tracks says "subscribe" or "like the video". The asks are about money and shop items, and they come at the end or as a sponsor segment that grows out of the story: "We don't have internet! Wait, what?" leads into Saily at 4:02, and "A new dwarf planet? BEYOND Pluto??!!!!" leads into Ground News at 4:54. The only ask about viewing is AI's "Please watch this video all the way to the end."
11. **Each script has one central phrase, and it comes back at the end.** Scariest place: "the loneliest place(s) in existence" at 0:20, again as the spoken chapter title at 1:12, and as the very last story line at 8:23. Neptune: "we know so little" and its variants, 11 times in the captions, from "You know nothing about Neptune" (0:13) to "…we know so little about our tiny neighbourhood" (12:16). Never leave: "speed of light" (8×) and "barrier / speed limit" (9×). AI: "the scorer" (16×) and the prison image (9×: confinement, sandbox, prison, locked, trapped). The opening line "July 2026" comes back at the end as "Stuff like this was science fiction until July of 2026."
12. **The whole mix sits at -15.2 to -16.4 LUFS integrated, with only 2.3-3.4 LU of loudness range and true peaks of -2.6 to -3.0 dBFS.** The hook is not pushed louder: it measures within 0.3 dB of the whole video.
13. **The music sits about 8-12 dB under the voice.** Comparing median 100 ms frames, speech segments are 8 dB (Neptune), 12 dB (AI and Never leave) and 12.8 dB (Scariest) louder than the music-only gaps. The energy-weighted estimate is 5-9 dB, because occasional loud stings in the gaps pull the music average up. Neptune has the smallest gap, because its gaps are full of wind and hiss sound design.
14. **The music is dark and leaves room for the voice.** In the narration gaps, 55-73 % of the energy is below 250 Hz, and the spectral centroid is 521-1214 Hz. In the speech segments only 38-43 % is below 250 Hz, and 44-52 % sits in the 250 Hz-2 kHz voice band, against 19-32 % in the gaps.
15. **The title moment is built on silence.** In Scariest place the mix drops to near-silence (-44.6 LUFS momentary, nothing at all above 4 kHz) for about 2.8 s after "…the heart of cosmic nothingness." Then the narrator reads the chapter title "The Loneliest Place in the Universe" at 72.3 s, and the music comes back 32 dB louder within 0.7 s. In Never leave there is a 0.9 s dip, then the spoken title "You Don't Understand How Large Space Is. We Don't Either.", and a sub-bass hit about 1.5 s into the title card (below 45 Hz the level jumps about 20 dB). In Neptune a low boom plays on the airlock jump, and then the mix hushes to -34.5 LUFS just before the line "Up here it is eerily quiet."

## 2. The hooks, sentence by sentence

**Neptune (hook 13.1-53.5 s; 84 words, 8 sentences, 2.08 w/s).**
> "You know nothing about Neptune. No one does. Except that it is one of the scariest and most mysterious planets we know of…"

- First sentence: 5 words, present tense, says "you".
- Negations: 2 sentences ("nothing", "No one").
- Turn: "Except that…".
- Promise: "So today you will learn something genuinely new and terrifying!"
- Honesty disclaimer: "…well researched and educated speculation with some creative freedom".
- Question: "Ready?".
- Invitation: "Let's circle down…".

**AI crossed the line (hook 0-52.8 s; 131 words, 10 sentences, 2.48 w/s).**
> "July 2026. Thousands of AIs are placed in solitary confinement with a clear goal. Unable to reach it, they poke the walls and find each other."

- First sentence: a 2-word date. The story is told in the historical present, with no "you" in the hook.
- Negations: 1 ("not get freaked out").
- Questions: 0.
- The stakes are stated outright: "A crime that would have gotten a human up to 10 years in prison."
- Reality turn: "What sounds like a scifi thriller just happened in the real world."
- Ends on a retention plea: "Please watch this video all the way to the end."

**Never leave the solar system (hook 0-48.8 s; 121 words, 11 sentences, 2.48 w/s).**
> "You will never leave the solar system. Nobody alive today will. And maybe no human ever."

- First sentence: 7 words, future tense, says "you".
- Negations: 4 sentences in a cascade (never → nobody → no human → "not just us… none of them").
- "but": 2.
- Questions: 3. The hook ends on two of them.
- The narrator then reads the on-screen chapter title aloud.

**Scariest place in the universe (hook 1.0-72.3 s; 144 words, 10 sentences, 2.02 w/s).**
> "The vast majority of the cosmos is voids. Gigantic, unfathomably large spaces of empty nothingness. Bubbles of eternal night…"

- First sentence: 8 words, present tense, no "you" in the hook at all.
- Three noun-phrase fragments pile up images ("Gigantic…", "Bubbles of eternal night…", "The loneliest places in existence.").
- "not just X but Y": 1.
- "but": 2.
- Numbers: 3.
- Invitation: "Let's jump off the cosmic cliff…".
- Silence, then the spoken chapter title.

Counts across the 4 hooks:

| | sentences with a negation | "but" / "except" turns | questions | "let's" invitations |
| --- | --- | --- | --- | --- |
| Neptune | 2 | 1 | 1 | 1 |
| AI | 1 | 0 | 0 | 0 (1 more at 53 s, just after the hook) |
| Never leave | 4 | 2 | 3 | 0 |
| Scariest place | 2 | 2 | 0 | 1 |
| **total** | **9** | **5** | **4** | **2 (+1)** |

## 3. Did the music duck under the voice? (honest answer: we could not show it)

- Below 45 Hz the narrator's voice adds almost nothing, so a ducked music bed should get quieter there while he speaks. It does not. Across the measured content, the speech-minus-gap level below 45 Hz is -1.1 dB (Neptune), +0.7 (AI), +2.8 (Never leave) and 0.0 dB (Scariest), with no consistent drop.
- We also lined up the level at every voice offset where the following narration gap lasts 1.5 s or more (21 such gaps in Neptune, 9 in Scariest, only 4 each in AI and Never leave). As the voice tail decays, the level reaches its lowest point about 0.6-0.9 s after the last word. By 1.3-1.5 s it has come back up by 2.7 dB (Neptune), 5.9 (AI), 3.8 (Never leave) and 1.8 dB (Scariest). That could be a slow duck releasing over about 1 s. It could just as well be an editor putting music accents or sound effects into the pauses. With 4-21 gaps per video we cannot tell these apart.
- Our reading: the music is mixed at a steady low level about 8-12 dB under the voice, and it is shaped by hand at key moments (cut to silence before a title, a sub-bass hit on the title card). There is no audible fast pumping. If there is ducking at all, it is small (a few dB), slow (about 1 s release) and absent in the sub-bass. **Do not quote "Kurzgesagt ducks the music" as a measured fact.**

## 4. Tables (generated by `tools/summarize.py`)

### Script: hook

| video | hook start-end (s) | hook length (s) | share of content | words | words/s | sentences | mean sent. words | pauses>0.6s /min | numbers | you | questions | but | negation words | let's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Neptune | 13.1-53.5 | 40.4 | 6.1% | 84 | 2.08 | 8 | 10.9 | 7.4 | 0 | 2 | 1 | 0 | 2 | 1 |
| AI crossed the line | 0.0-52.8 | 52.8 | 4.2% | 131 | 2.48 | 10 | 13.2 | 5.7 | 2 | 0 | 0 | 0 | 1 | 0 |
| Never leave the solar system | 0.0-48.8 | 48.8 | 7.1% | 121 | 2.48 | 11 | 11.2 | 8.6 | 1 | 1 | 3 | 2 | 5 | 0 |
| Scariest place | 1.0-72.3 | 71.3 | 14.0% | 144 | 2.02 | 10 | 14.4 | 6.7 | 3 | 0 | 0 | 2 | 2 | 1 |

### Script: full measured part (sponsor reads, ads and end promos removed)

| video | measured (s) | words | words/s | wpm | sentences | mean / median sent. words | pauses>0.6s /min | mean pause (s) | one number every (s) | you/your per min | per 100 words | questions | but |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Neptune | 659.5 | 1490 | 2.26 | 135.6 | 111 | 13.5 / 12 | 8.2 | 1.27 | 30.0 | 1.91 | 1.4 | 2 | 13 |
| AI crossed the line | 1248.1 | 3176 | 2.54 | 152.7 | 230 | 13.7 / 13 | 7.9 | 0.89 | 43.0 | 0.53 | 0.35 | 9 | 32 |
| Never leave the solar system | 687.9 | 1986 | 2.89 | 173.2 | 123 | 15.8 / 15 | 7.5 | 0.83 | 14.0 | 1.05 | 0.62 | 7 | 19 |
| Scariest place | 508.4 | 1213 | 2.39 | 143.2 | 77 | 15.8 / 15 | 7.4 | 1.07 | 23.1 | 1.42 | 0.99 | 5 | 8 |

### Sound: loudness (ffmpeg ebur128)

| video | whole file I (LUFS) | LRA (LU) | true peak (dBFS) | content I | content LRA | hook I | hook LRA |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Neptune | -16.1 | 3.4 | -2.6 | -16.1 | 3.4 | -16.4 | 2.4 |
| AI crossed the line | -16.4 | 2.3 | -3.0 | -16.4 | 2.3 | -16.3 | 2.8 |
| Never leave the solar system | -16.1 | 2.4 | -3.0 | -16.1 | 2.4 | -16.4 | 2.2 |
| Scariest place | -15.2 | 2.8 | -2.9 | -15.2 | 2.6 | -15.4 | 2.1 |

### Sound: voice vs music bed (K-weighted power, 100 ms frames)

| video | part | gaps used | gap s | speech level (dB) | gap/music level (dB) | speech - gap (dB) | est. music under voice (dB) | median frames speech/gap (dB) | sub<45Hz speech-gap (dB) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Neptune | content | 81 | 88.3 | -18.1 | -24.1 | 6.0 | 4.8 | -19.1 / -27.1 | -1.1 |
| Neptune | hook | 4 | 4.6 | -18.6 | -26.1 | 7.6 | 6.7 | -19.7 / -28.8 | -9.0 |
| AI crossed the line | content | 122 | 85.7 | -18.5 | -26.1 | 7.6 | 6.8 | -19.1 / -31.1 | 0.7 |
| AI crossed the line | hook | 5 | 3.6 | -18.6 | -30.1 | 11.5 | 11.1 | -19.1 / -33.8 | 5.6 |
| Never leave the solar system | content | 54 | 39.1 | -18.3 | -27.3 | 9.1 | 8.5 | -19.0 / -31.1 | 2.8 |
| Never leave the solar system | hook | 5 | 2.9 | -18.7 | -28.8 | 10.1 | 9.6 | -19.7 / -30.6 | 10.4 |
| Scariest place | content | 56 | 46.9 | -17.4 | -26.2 | 8.8 | 8.2 | -17.9 / -30.7 | -0.0 |
| Scariest place | hook | 8 | 7.1 | -17.8 | -26.5 | 8.7 | 8.0 | -18.4 / -32.6 | 2.3 |

### Sound: spectrum of music-only gaps

| video | part | seconds | energy < 250 Hz | centroid (Hz) | 20-60 | 60-250 | 250-2k | 2k-6k | 6k-20k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Neptune | content gaps | 95.2 | 73% | 521.0 | 32% | 41% | 20% | 5% | 2% |
| Neptune | hook gaps | 2.7 | 61% | 1312.0 | 11% | 50% | 24% | 8% | 7% |
| Neptune | speech (ref.) | 526.0 | 43% | 1002.0 | 8% | 35% | 44% | 8% | 4% |
| AI crossed the line | content gaps | 95.6 | 55% | 991.0 | 17% | 38% | 32% | 8% | 5% |
| AI crossed the line | hook gaps | 3.8 | 31% | 1700.0 | 6% | 26% | 53% | 6% | 10% |
| AI crossed the line | speech (ref.) | 1073.1 | 39% | 1031.0 | 4% | 35% | 48% | 8% | 5% |
| Never leave the solar system | content gaps | 43.9 | 56% | 1214.0 | 17% | 39% | 28% | 10% | 6% |
| Never leave the solar system | hook gaps | 3.3 | 51% | 579.0 | 4% | 47% | 44% | 4% | 1% |
| Never leave the solar system | speech (ref.) | 600.0 | 38% | 907.0 | 3% | 35% | 52% | 8% | 3% |
| Scariest place | content gaps | 51.9 | 67% | 984.0 | 28% | 40% | 19% | 8% | 5% |
| Scariest place | hook gaps | 7.8 | 42% | 1851.0 | 7% | 34% | 32% | 14% | 12% |
| Scariest place | speech (ref.) | 433.1 | 42% | 919.0 | 5% | 37% | 47% | 8% | 4% |

### Sound: key estimate (chroma vs Krumhansl-Kessler; ESTIMATE)

| video | source | seconds | best | r | runner-up | best major r | best minor r |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Neptune | hook gaps | 2.7 | D major | 0.705 | D minor (0.686) | 0.705 | 0.686 |
| Neptune | hook incl. voice | 40.4 | D major | 0.703 | D minor (0.415) | 0.703 | 0.415 |
| Neptune | all content gaps | 95.2 | D major | 0.773 | D minor (0.687) | 0.773 | 0.687 |
| AI crossed the line | hook gaps | 3.8 | E minor | 0.806 | E major (0.609) | 0.609 | 0.806 |
| AI crossed the line | hook incl. voice | 52.8 | E major | 0.485 | E minor (0.479) | 0.485 | 0.479 |
| AI crossed the line | all content gaps | 95.6 | E major | 0.825 | E minor (0.703) | 0.825 | 0.703 |
| Never leave the solar system | hook gaps | 3.3 | A minor | 0.857 | C major (0.663) | 0.663 | 0.857 |
| Never leave the solar system | hook incl. voice | 48.8 | A minor | 0.709 | E minor (0.645) | 0.474 | 0.709 |
| Never leave the solar system | all content gaps | 43.9 | E minor | 0.828 | E major (0.628) | 0.628 | 0.828 |
| Scariest place | hook gaps | 7.8 | E major | 0.865 | E minor (0.682) | 0.865 | 0.682 |
| Scariest place | hook incl. voice | 71.3 | E major | 0.724 | E minor (0.621) | 0.724 | 0.621 |
| Scariest place | all content gaps | 51.9 | E minor | 0.765 | E major (0.759) | 0.759 | 0.765 |

### Sound: title moment

| video | t (s) | last word before | first word after | median M -6..-3 s | min M before (at) | max M after (at) |
| --- | --- | --- | --- | --- | --- | --- |
| Neptune | 53.5 | down. @51.04 | Up @54.7 | -24.2 | -34.5 (-0.0) | -16.0 (+2.2) |
| AI crossed the line | 52.8 | end. @52.14 | First, @53.14 | -18.5 | -28.2 (-3.5) | -14.2 (+3.7) |
| Never leave the solar system | 48.8 | overcome? @47.98 | You @48.88 | -18.2 | -26.9 (-0.1) | -12.1 (+0.7) |
| Scariest place | 72.3 | nothingness. @69.55 | The @72.32 | -16.2 | -44.6 (-0.6) | -12.4 (+0.7) |

How to read the tables:
- Speech and gap levels are K-weighted dB of a mono mix (not LUFS; the offset is constant, so the differences are valid).
- "est. music under voice" assumes the music under the voice is as loud as it is in the gaps.
- The hook rows rest on only 2.9-7.1 s of gap audio, so treat them as rough.

**Key estimate, stated plainly as an estimate.**
- Across all content gaps, Neptune leans D major (r 0.77 vs 0.69 for D minor) and AI leans E major (0.83 vs 0.70). Never leave leans E minor (0.83 vs 0.63), and Scariest place is a tie between E minor and E major (0.765 vs 0.759).
- The hooks give different answers: Neptune D major (r 0.71, only 2.7 s of gap audio), AI E minor (0.81 on 3.8 s), Never leave A minor (0.86 on 3.3 s, and still A minor with the voice included, 0.71), Scariest E major (0.87 on 7.8 s).
- These rest on a few seconds of mixed music and sound effects. The music changes key and cue many times per video, and our chroma uses no tuning correction. Treat the result as "no single major/minor signature; E shows up as the tonal centre in three of four videos". Do not treat it as a fact about the composer.

## 5. What happens at the title moment (time in seconds)

| video | what we hear | numbers |
| --- | --- | --- |
| Neptune 53.5 | "Ready? Let's circle down." ends at 51.04. A low boom plays on the airlock jump (sub-45 Hz up from about -45 to -24 dB at 51.2). Then the sound hushes as the shot cuts to the helmet view, and "Up here it is eerily quiet." starts at 54.7. | momentary loudness about -12 LUFS at 50.6 → -34.5 at 53.5; above 4 kHz down to -80 dB at 54.6-55.0; back to -16 LUFS at 55.7 |
| AI 52.8 | No title card and no silence. The music bed keeps running under "Please watch this video all the way to the end." (ends 52.14). A small dip, then the cut to the glowing laptop and "First, let's set the stage." at 53.14. | dip to -24/-25 LUFS at 52.6-53.1 against a bed of about -18 |
| Never leave 48.8 | Two questions end at 47.98. A 0.9 s dip, then the narrator reads the title card "You don't understand how large space is." (48.88) "We don't either." (51.8). A sub-bass hit lands about 1.5 s into the card while the letters build. | -26.9 LUFS at 48.7 → -12.1 at 49.5; sub-45 Hz from about -48 to -25 dB at 50.3-50.9 |
| Scariest 72.3 | "…heart of cosmic nothingness." ends at 69.55. Then there is near-total silence while glitchy letters assemble the title. The narrator reads "The Loneliest Place in the Universe" (72.32), and the music swells back in. | about -16 LUFS → -44.6 LUFS at 71.7 (above 4 kHz: about -100 dB, silence) → -12.4 LUFS at 73.0: a 32 dB swing within 1.3 s |

## 6. Moments for 2-3 s silent clips (seconds in the source mp4)

| video | start-end | what is on screen | why it is useful |
| --- | --- | --- | --- |
| Neptune | 13.1-16.0 | A small ringed Neptune, far off on dark navy ("You know nothing about Neptune.") | the hook's first shot after the ad |
| Neptune | 17.0-20.0 | Close-up of the planet's limb over glowing icy ring particles | the turn ("Except that…") |
| Neptune | 51.5-53.5 | The astronaut dives out of the orange airlock into green light | the hook-to-body handover (boom, then hush) |
| Neptune | 54.0-57.0 | Helmet-HUD view ("Bobby Bobson") falling into the storm vortex | after the hook: "Up here it is eerily quiet" |
| AI | 0.0-2.8 | Glitching "July 2026" text on a dark capsule | the 2-word cold open |
| AI | 3.5-6.5 | A grid of robots, each in its own yellow or red cell | "solitary confinement" hook image |
| AI | 44.0-47.0 | Big close-up of the green robot face with glowing eyes | the stakes line ("how dangerous it is") |
| AI | 52.5-55.0 | The glowing laptop in a dark blue room | the hook-to-body handover |
| Never leave | 0.0-3.0 | A kid gamer's face turning to shock | the opening "You will never leave the solar system." |
| Never leave | 4.0-6.0 | Mission control, a rocket on the screens | "Nobody alive today will." |
| Never leave | 9.0-11.5 | The solar system inside a bubble, with a probe hitting a glowing grid | "Locked in by an invisible barrier" (central metaphor) |
| Never leave | 48.8-52.0 | The title card builds: "YOU DON'T UNDERSTAND HOW LARGE SPACE IS (we don't either)" | the spoken title plus the sub-bass hit |
| Scariest | 0.0-2.5 | A grey, almost colourless astronaut on a ledge | a rare desaturated opening, and quiet music before the first word |
| Scariest | 2.5-5.0 | Warp zoom through the star field | movement in the hook |
| Scariest | 5.0-9.0 | The cosmic web of voids, with one void outlined | "Gigantic… spaces of empty nothingness" |
| Scariest | 70.0-74.0 | Black silence → glitch letters → "THE LONELIEST PLACE IN THE UNIVERSE" | the silence-then-swell title moment |

The frame descriptions come from 1 fps contact sheets. Check the exact in and out points in an editor before you cut.

## 7. Method limits (please read before quoting numbers)

- **Hook boundaries are our judgement.** Neptune and AI have no chapter card at the end of the intro, so we used the cut and the narration gap. If a boundary moves by ±1 s, hook length changes by about 2 % and the hook rate changes very little.
- **Whisper word timings are blurred.** Whisper often stretches a word into the following pause. For example, the first word of Scariest place is stamped at 0.96 s, but the loudness shows the voice starting at about 1.8 s. As a result the pause counts (>0.6 s) are lower bounds, and the speech intervals are slightly too long. This makes our gaps fewer and shorter, which is safe for the music estimate but means we sample less music.
- **"Music-only" gaps also contain sound effects** (wind and hiss in Neptune, glitches in AI). Neptune's small voice-to-music gap of about 6 dB is mostly sound design. The gaps total only 39-95 s per video, and 3-8 s inside a hook.
- **K-weighted levels and spectra come from a mono downmix.** The spectral shares are energy shares, not perceived loudness.
- **The "voice-only" estimate assumes no ducking.** If there is ducking, the true voice-to-music gap is larger than reported.
- **Phrase and number counting is automatic.** "one" and "first" are counted on their own as soft numbers. Number words inside idioms ("one of the…") are excluded only for "one". The central-phrase picks combine n-gram counts with a manual grep (counts as reported in section 1).
- **Tense** was set by hand from the quoted sentences. The heuristic in `script_metrics.py` labels the AI opening as "past", but it is historical present.
- **The captions are YouTube's own English track.** They include on-screen titles; we filtered out the ones that are not spoken. The narrator does read the chapter cards in Never leave and Scariest, and whisper confirms it.
- **Four videos is a small sample.** Treat the numbers as ranges, not as rules.

## Files

- Tools:
  - `tools/transcribe.py`: faster-whisper word timestamps
  - `tools/audio_common.py`: ebur128 wrapper and wav and transcript helpers
  - `tools/script_metrics.py`
  - `tools/sound_metrics.py`
  - `tools/summarize.py`
  - `tools/videos.json`: manual boundaries
- Data:
  - `data/script.json`
  - `data/sound.json`
  - `data/transcripts/<id>.json` (full word-level transcripts)
- Derived audio (wav) is kept in `raw/audio/` because it is Kurzgesagt material. Do not commit it.
- To reproduce: run `ffmpeg -i raw/<id>.mp4 -vn -ac 2 -ar 44100 raw/audio/<id>.wav` and `-ac 1 -ar 16000 raw/audio/<id>.16k.wav`, then `py -3.11 tools/transcribe.py raw/audio/<id>.16k.wav data/transcripts/<id>.json`, then `py -3.11 tools/script_metrics.py`, `py -3.11 tools/sound_metrics.py` and `py -3.11 tools/summarize.py`.
