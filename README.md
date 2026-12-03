# Teach Claude the Kurzgesagt look (measured, free skill)

We measured four Kurzgesagt films frame by frame (script, sound and picture), turned the numbers into a style book
and a Claude Code skill, and then had Claude make its own 40-second film in that style, drawn entirely by code.

This is the free repo from the video **"I Taught Claude the Style of a 25.8M-Subscriber Channel"**.

> Not affiliated with or endorsed by Kurzgesagt – In a Nutshell. Kurzgesagt is named only to say which films were
> measured. This repo contains **no** Kurzgesagt frames, video, audio or transcripts: only our own numbers, code and film.

## What's inside
| Path | What it is |
|---|---|
| `skill/space-explainer-style/` | The Claude Code skill: `SKILL.md`, the style book, the measuring tool and the reference numbers |
| `STYLEBOOK.md` | Every rule with its measured band: script, sound, camera and edit, colour, surface, composition |
| `tools/` | Our measuring tools: channel stats, transcription, script and sound metrics, `visual_metrics.py` (68 metrics per frame) |
| `data/` | All the numbers: the channel's last 60 uploads, script and sound metrics, visual metrics for each film, the reference bands, and our film's scores for all 11 versions |
| `analysis/` | The reports in plain English: `channel.md`, `script_sound.md`, `visual.md` |
| `film/` | Our film "You Are Always Looking at the Past": script, the honest version log (`VERSIONS.md`), and the full HyperFrames source |
| `AGENTS.md` | Short guide for any other AI assistant |

## The four films we measured
- Neptune (`or7HNFrK3Lg`)
- AI Crossed the Line (`ujkD4SxPKOI`)
- Never Leave the Solar System (`Cyl3X88KEgg`)
- The Scariest Place in the Universe (`yDAAlojz8NU`)

## A few of the numbers
- Hooks run 40–71 s, open with a 2–8 word sentence, and read at about 2 words/s.
- Music sits 8–13 dB under the voice; before a spoken title the sound can drop by about 32 dB.
- Only about 3 % of edges are dark outlines; 83 % of "flat" areas are really soft gradients.
- 86 % of frames sit on a dark background; the camera is static only 41 % of the time and every move eases.
- Our film went from 31 to 55 of 68 metrics inside the reference band over 11 versions. What still misses, and why, is in `film/VERSIONS.md`.

## Use the skill
1. Copy `skill/space-explainer-style/` to `~/.claude/skills/space-explainer-style/`.
2. Install Python 3.10+ with `numpy scipy opencv-python scikit-learn Pillow`, and ffmpeg.
3. In Claude Code, say: *"Use the space explainer style skill and make a 40-second film about …"*.

Not using Claude Code? Paste this repo's link into any AI assistant and say "read AGENTS.md and guide me".

## Re-measure a film yourself
Download a video you are allowed to analyse, then:
```
python tools/visual_metrics.py measure video.mp4 --start 12 --duration 60 --out data/visual_mine.json
python tools/visual_metrics.py compare data/visual_mine.json --reference data/visual_reference.json
```
The script and sound tools are described at the end of `analysis/script_sound.md`.

## Rebuild our film
1. Install Node.js and run `npm run check` / `npm run render` inside `film/` (HyperFrames).
2. Audio is not in the repo. To regenerate it, set your own key as an environment variable (`ELEVENLABS_API_KEY`),
   then run `python film/tools/gen_voice.py`, `python film/tools/gen_audio.py` and `python film/tools/mix.py`.
   Word timings of our narration are in `film/assets/voice/*.json`.
3. The facts and sources for the film's numbers are in `film/SCRIPT.md`.

## Rules worth keeping
- Learn from a style, don't copy it: your own story, characters, colours and voice.
- Link every number in your film to a source.
- Never commit API keys. Use environment variables.

## License
MIT, see `LICENSE`.
