"""Word-level transcription with faster-whisper (local, CPU).

Audio: ffmpeg -i raw/<id>.mp4 -vn -ac 1 -ar 16000 raw/audio/<id>.16k.wav
Usage: py -3.11 tools/transcribe.py <audio.wav> <out.json> [--model small.en] [--max-seconds N]
Output: {"model":..., "duration":..., "segments":[{start,end,text}], "words":[{w,start,end,p}]}
"""
import argparse, json, time
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("audio")
ap.add_argument("out")
ap.add_argument("--model", default="small.en")
ap.add_argument("--max-seconds", type=float, default=None)
a = ap.parse_args()

t0 = time.time()
m = WhisperModel(a.model, device="cpu", compute_type="int8")
kw = {}
if a.max_seconds:
    kw["clip_timestamps"] = [0, a.max_seconds]
segs, info = m.transcribe(a.audio, language="en", word_timestamps=True,
                          vad_filter=False, condition_on_previous_text=True, beam_size=5, **kw)
out = {"model": a.model, "duration": info.duration, "segments": [], "words": []}
for s in segs:
    out["segments"].append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()})
    for w in s.words or []:
        out["words"].append({"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                             "p": round(w.probability, 3)})
out["elapsed_s"] = round(time.time() - t0, 1)
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(a.out, len(out["words"]), "words", out["elapsed_s"], "s")
