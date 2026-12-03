"""Measure a rendered film's sound the way the reference was measured.
usage: py -3.11 tools/measure_audio.py film.mp4 [out.json]"""
import json, re, subprocess, sys
import numpy as np, pyloudnorm as pyln
from scipy import signal
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SR = 48000
src = sys.argv[1]
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = r[r.rfind("Summary:"):]
I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1)); LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).copy()
# K-weighting (pyloudnorm filters) then 100 ms frame power
meter = pyln.Meter(SR)
k = x.copy()
for f in meter._filters.values(): k = f.apply_filter(k[:, None])[:, 0] if k.ndim == 1 else f.apply_filter(k)
hop = SR // 10; nf = len(k) // hop
lev = np.array([10 * np.log10(np.mean(k[i * hop:(i + 1) * hop] ** 2) + 1e-12) - 0.691 for i in range(nf)])
cfg = json.loads((ROOT / "tools/mix_cfg.json").read_text())
speech = []
for i, t0 in enumerate(cfg["line_starts"], 1):
    w = json.loads((ROOT / f"assets/voice/L{i:02d}.json").read_text())
    for a in w: speech.append((t0 + a["s"], t0 + a["e"]))
# merge words with gaps < 0.5 s
speech.sort(); merged = [list(speech[0])]
for a, b in speech[1:]:
    if a - merged[-1][1] < 0.5: merged[-1][1] = max(merged[-1][1], b)
    else: merged.append([a, b])
tt = (np.arange(nf) + 0.5) / 10
is_sp = np.zeros(nf, bool)
for a, b in merged: is_sp |= (tt >= a) & (tt <= b)
gaps = []; prev = 0.0
for a, b in merged + [[len(x) / SR, 0]]:
    if a - prev >= 0.7: gaps.append((prev + 0.1, a - 0.1))
    prev = b
is_gap = np.zeros(nf, bool)
for a, b in gaps: is_gap |= (tt >= a) & (tt <= b)
# title silence window is "near-silence", not music: report separately, exclude from the bed estimate
title_t = cfg["line_starts"][-1]
silent_win = (tt > title_t - 2.6) & (tt < title_t)
bed = is_gap & ~silent_win
sp_med, gap_med = np.median(lev[is_sp]), np.median(lev[bed])
# spectrum of the bed gaps
seg = np.concatenate([x[int(a * SR):int(b * SR)] for a, b in gaps if not (a > title_t - 2.7 and b <= title_t + 0.05)])
f, P = signal.welch(seg, SR, nperseg=8192)
below = P[f < 250].sum() / P.sum(); cen = (f * P).sum() / P.sum()
bands = {f"{a}-{b}": round(float(P[(f >= a) & (f < b)].sum() / P.sum()), 3) for a, b in [(20, 60), (60, 250), (250, 2000), (2000, 6000), (6000, 20000)]}
# title moment: momentary (400 ms) loudness and sub < 45 Hz
def mom(t):
    s = x[int((t - 0.4) * SR):int(t * SR)]
    try: return meter.integrated_loudness(np.repeat(s[:, None], 1, 1)) if False else 10 * np.log10(np.mean(k[int((t - 0.4) * SR):int(t * SR)] ** 2) + 1e-12) - 0.691
    except Exception: return -99
sos = signal.butter(4, 45, "low", fs=SR, output="sos"); sub = signal.sosfilt(sos, x)
def sublev(a, b): return 10 * np.log10(np.mean(sub[int(a * SR):int(b * SR)] ** 2) + 1e-12)
pre = [mom(t) for t in np.arange(title_t - 2.4, title_t, 0.1)]
out = {"file": src, "integrated_lufs": I, "lra_lu": LRA, "true_peak_dbtp": TP,
       "speech_median_db": round(float(sp_med), 1), "bed_gap_median_db": round(float(gap_med), 1),
       "music_under_voice_db": round(float(sp_med - gap_med), 1), "gap_seconds": round(float(bed.sum() / 10), 1),
       "gap_energy_below_250hz": round(float(below), 3), "gap_centroid_hz": round(float(cen)), "gap_bands": bands,
       "pre_title_min_momentary": round(float(min(pre)), 1), "pre_title_median_momentary": round(float(np.median(pre)), 1),
       "title_sub45_jump_db": round(float(sublev(title_t + 0.3, title_t + 1.6) - sublev(title_t - 2.0, title_t - 0.2)), 1)}
print(json.dumps(out, indent=1))
if len(sys.argv) > 2: Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
# ---- stem-based view (exact, because we have the stems) + script pace
import soundfile as sf
B = ROOT / "build"
if (B / "stem_voice.wav").exists():
    v, _ = sf.read(B / "stem_voice.wav"); m, _ = sf.read(B / "stem_music.wav")
    lv = meter.integrated_loudness(v); lm = meter.integrated_loudness(m[: int(33 * SR)])
    mm = m.mean(axis=1); f, P = signal.welch(mm, SR, nperseg=8192)
    words = []
    for i, t0 in enumerate(cfg["line_starts"], 1):
        for a in json.loads((ROOT / f"assets/voice/L{i:02d}.json").read_text()): words.append((t0 + a["s"], t0 + a["e"]))
    words.sort(); gaps = [b[0] - a[1] for a, b in zip(words, words[1:])]
    extra = {"stem_music_under_voice_lufs_db": round(lv - lm, 1), "stem_music_below_250hz": round(float(P[f < 250].sum() / P.sum()), 3),
             "stem_music_centroid_hz": round(float((f * P).sum() / P.sum())),
             "words": len(words), "words_per_s": round(len(words) / (words[-1][1] - words[0][0]), 2),
             "pauses_over_0p6s": int(sum(g > 0.6 for g in gaps)), "pauses_per_min": round(sum(g > 0.6 for g in gaps) / ((words[-1][1] - words[0][0]) / 60), 1)}
    print(json.dumps(extra, indent=1))
    if len(sys.argv) > 2:
        out.update(extra); Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
