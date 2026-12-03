"""Narration per line with ElevenLabs eleven_v4 + timestamps. Key from the ELEVENLABS_API_KEY environment variable."""
import base64, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from eleven import post
ROOT = Path(__file__).resolve().parent.parent
VOICE = "uju3wxzG5OhpWcoi3SMy"
LINES = [
 "You have never seen the Sun.",
 "Not really. Not the Sun as it is right now.",
 "The light hitting your eyes left it eight minutes and twenty seconds ago.",
 "The Moon you see is already one second old.",
 "The nearest star? Four years.",
 "And that faint smudge, the Andromeda galaxy, two and a half million years.",
 "Every time you look up, you are not looking out.",
 "You are looking back.",
 "So let's find out how far back we can see.",
 "You are always looking at the past.",
]
only = set(sys.argv[1:])
for i, text in enumerate(LINES, 1):
    if only and str(i) not in only: continue
    s, d = post(f"/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192",
                {"text": text, "model_id": "eleven_v4", "voice_settings": {"speed": 0.9, "stability": 0.55, "similarity_boost": 0.75}})
    if s != 200: sys.exit(f"L{i}: {s} {str(d)[:200]}")
    (ROOT / f"assets/voice/L{i:02d}.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
    al = d.get("normalized_alignment") or d["alignment"]
    words, cur, s0 = [], "", None
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: words.append({"w": cur, "s": round(s0, 3), "e": round(e0, 3)})
            cur, s0 = "", None; continue
        if s0 is None: s0 = a
        cur += c; e0 = b
    if cur: words.append({"w": cur, "s": round(s0, 3), "e": round(e0, 3)})
    (ROOT / f"assets/voice/L{i:02d}.json").write_text(json.dumps(words), encoding="utf-8")
    print(f"L{i:02d}: {len(words)} words, {words[0]['s']:.2f}-{words[-1]['e']:.2f}s, {len(words)/(words[-1]['e']-words[0]['s']):.2f} w/s")
