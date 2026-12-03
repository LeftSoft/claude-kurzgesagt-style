"""Shared helpers: ffmpeg EBU R128 measurement, wav loading, transcript loading."""
import json, re, subprocess
import numpy as np
from scipy.io import wavfile

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]


def ebur128(path, start=None, dur=None, timeline=False, exclude=None):
    """Run ffmpeg ebur128. Returns dict(I, LRA, LRA_low, LRA_high, TP) and optional
    timeline array of (t, M, S) at 100 ms steps (t relative to file start)."""
    cmd = ["ffmpeg", "-nostats", "-hide_banner", "-v", "verbose" if timeline else "info"]
    if start is not None:
        cmd += ["-ss", str(start)]
    if dur is not None:
        cmd += ["-t", str(dur)]
    pre = ""
    if exclude:  # drop excluded ranges (times relative to the trimmed input)
        cond = "+".join(f"between(t,{a - (start or 0)},{b - (start or 0)})" for a, b in exclude)
        pre = f"aselect='not({cond})',asetpts=N/SR/TB,"
    cmd += ["-i", str(path), "-af",
            pre + "ebur128=peak=true" + (":framelog=verbose" if timeline else ""), "-f", "null", "-"]
    txt = subprocess.run(cmd, capture_output=True, text=True, errors="replace").stderr
    summ = txt[txt.rfind("Summary:"):]
    g = lambda pat: float(re.search(pat, summ).group(1))
    res = {"I_LUFS": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA_LU": g(r"LRA:\s+(-?[\d.]+) LU"),
           "LRA_low": g(r"LRA low:\s+(-?[\d.]+)"), "LRA_high": g(r"LRA high:\s+(-?[\d.]+)"),
           "true_peak_dBFS": g(r"Peak:\s+(-?[\d.]+)")}
    if timeline:
        rows = re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)\s+S:\s*(-?[\d.]+)", txt)
        tl = np.array(rows, dtype=float)
        if start:
            tl[:, 0] += float(start)
        return res, tl
    return res


def load_wav_mono(path):
    sr, x = wavfile.read(path)
    x = x.astype(np.float32) / 32768.0
    if x.ndim == 2:
        x = x.mean(axis=1)
    return sr, x


def load_words(vid):
    d = json.load(open(ROOT / "data" / "transcripts" / f"{vid}.json", encoding="utf-8"))
    return d["words"], d


def speech_intervals(words, merge_gap=0.5):
    """Merge word spans into speech intervals; gaps < merge_gap are bridged."""
    iv = []
    for w in words:
        s, e = w["start"], w["end"]
        if iv and s - iv[-1][1] < merge_gap:
            iv[-1][1] = max(iv[-1][1], e)
        else:
            iv.append([s, e])
    return iv


def gaps_from_intervals(iv, t0, t1, min_gap=0.5):
    out, prev = [], t0
    for s, e in iv:
        if s > t1:
            break
        if s - prev >= min_gap and s > t0:
            out.append([max(prev, t0), min(s, t1)])
        prev = max(prev, e)
    if t1 - prev >= min_gap:
        out.append([prev, t1])
    return out
