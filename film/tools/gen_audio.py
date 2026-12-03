"""Music bed + sound effects with ElevenLabs. Key from the ELEVENLABS_API_KEY environment variable."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from eleven import post
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/audio"
SFX = {
  "whoosh_a": ("soft airy low whoosh, slow cinematic space zoom, smooth, no impact", 1.6),
  "whoosh_b": ("deep soft whoosh receding into distance, gentle air movement, space documentary", 2.0),
  "whoosh_c": ("very soft breathy swish, short, gentle", 0.8),
  "subhit": ("single deep sub bass boom, cinematic low impact, long soft tail, no high frequencies", 4.0),
  "swell": ("soft low reverse swell rising, dark ambient pad, slow build, no impact", 3.0),
  "wind": ("gentle evening wind on an open hill, soft and calm, distant", 8.0),
  "shimmer": ("faint soft high shimmer of starlight, gentle sparkle, quiet", 2.0),
}
only = set(sys.argv[1:])
for name, (txt, dur) in SFX.items():
    if only and name not in only: continue
    s, b = post("/v1/sound-generation?output_format=mp3_44100_192", {"text": txt, "duration_seconds": dur, "prompt_influence": 0.6}, raw=True)
    print(name, s, len(b) if s == 200 else b)
    if s == 200: (OUT / f"{name}.mp3").write_bytes(b)
if not only or "music" in only:
    s, b = post("/v1/music?output_format=mp3_44100_192", {"prompt": "Dark, sparse ambient score for a calm space documentary. Minor key, slow, around 60 BPM. A deep warm low drone underneath, with a soft felt piano playing slow minor notes in the middle register and an airy synth pad with gentle shimmer. No drums, no vocals. Mysterious, quiet, spacious, sits under narration.", "music_length_ms": 46000, "force_instrumental": True}, raw=True)
    print("music", s, len(b) if s == 200 else b)
    if s == 200: (OUT / "music.mp3").write_bytes(b)
