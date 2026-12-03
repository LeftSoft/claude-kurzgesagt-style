"""Sound-mix metrics for Kurzgesagt-style videos (our own measurement).

Needs: raw/audio/<id>.wav (44.1 kHz stereo: ffmpeg -i raw/<id>.mp4 -vn -ac 2 -ar 44100 raw/audio/<id>.wav),
       data/transcripts/<id>.json (word timestamps), tools/videos.json (hook bounds).
Output: data/sound.json

Usage: py -3.11 tools/sound_metrics.py [id ...]

Method summary
- Loudness: ffmpeg ebur128 (integrated LUFS, LRA, true peak) for the whole file, the
  content part, and the hook.
- Speech vs music: word timestamps -> speech intervals (words closer than 0.5 s merged).
  Gaps between speech intervals >= 0.7 s, trimmed 0.1 s on each side, are treated as
  "music/SFX only". K-weighted power in 100 ms frames is averaged over speech frames and
  over gap frames. Voice-only level = power(speech) - power(gap) (assumes the music under
  the voice is as loud as in the gaps, i.e. no ducking).
- Ducking: (a) sub-bass (<45 Hz, below the narrator fundamental) level in speech vs gaps;
  (b) mean level profile aligned at voice offset/onset for gaps >= 1.5 s.
- Spectrum of gaps: Welch PSD, share of energy below 250 Hz, spectral centroid.
- Key estimate: chroma (pitch-class energy 65-2000 Hz) of the hook's gaps, correlated with
  Krumhansl-Kessler major/minor profiles. Estimate only.
- Title moment: momentary loudness + band levels from -6 s to +6 s around hook_end.
"""
import json, sys
import numpy as np
from scipy import signal
from audio_common import ROOT, ebur128, load_wav_mono, speech_intervals, gaps_from_intervals

CFG = json.load(open(ROOT / "tools" / "videos.json", encoding="utf-8"))
HOP = 0.1


def kweight(x, sr):
    """ITU-R BS.1770 K-weighting (shelf + high-pass), RBJ-style design as in pyloudnorm."""
    def biquad(G, Q, fc, kind):
        A = 10 ** (G / 40.0)
        w0 = 2 * np.pi * fc / sr
        alpha = np.sin(w0) / (2 * Q)
        c = np.cos(w0)
        if kind == "shelf":
            b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * alpha), -2 * A * ((A - 1) + (A + 1) * c),
                 A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * alpha)]
            a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * alpha, 2 * ((A - 1) - (A + 1) * c),
                 (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * alpha]
        else:
            b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
            a = [1 + alpha, -2 * c, 1 - alpha]
        return np.array(b) / a[0], np.array(a) / a[0]
    b1, a1 = biquad(4.0, 1 / np.sqrt(2), 1500.0, "shelf")
    b2, a2 = biquad(0.0, 0.5, 38.0, "hp")
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x))


def frame_power(x, sr):
    n = int(HOP * sr)
    m = len(x) // n
    return (x[:m * n].reshape(m, n) ** 2).mean(axis=1)


def db(p):
    return 10 * np.log10(np.maximum(p, 1e-12))


def band(x, sr, lo=None, hi=None):
    if lo and hi:
        sos = signal.butter(6, [lo, hi], "bandpass", fs=sr, output="sos")
    elif hi:
        sos = signal.butter(8, hi, "lowpass", fs=sr, output="sos")
    else:
        sos = signal.butter(6, lo, "highpass", fs=sr, output="sos")
    return signal.sosfilt(sos, x)


def mask_from(iv, nframes):
    m = np.zeros(nframes, bool)
    for a, b in iv:
        i, j = int(np.ceil(a / HOP)), int(np.floor(b / HOP))
        m[max(i, 0):max(min(j, nframes), 0)] = True
    return m


KK_MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
PCS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def chroma(x, sr, ivs):
    segs = [x[int(a * sr):int(b * sr)] for a, b in ivs if b - a > 0.3]
    if not segs:
        return None
    nfft = 16384
    acc = np.zeros(12)
    f = np.fft.rfftfreq(nfft, 1 / sr)
    sel = (f >= 65) & (f <= 2000)
    pc = (np.round(12 * np.log2(f[sel] / 440.0)) + 9) % 12
    win = np.hanning(nfft)
    for s in segs:
        for k in range(0, len(s) - nfft, nfft // 4):
            S = np.abs(np.fft.rfft(s[k:k + nfft] * win))[sel]
            S = S / (S.sum() + 1e-12)  # each frame equal weight
            acc += np.bincount(pc.astype(int), weights=S, minlength=12)
    if acc.sum() == 0:
        return None
    acc /= acc.sum()
    scores = []
    for r in range(12):
        scores.append(("major", PCS[r], float(np.corrcoef(acc, np.roll(KK_MAJ, r))[0, 1])))
        scores.append(("minor", PCS[r], float(np.corrcoef(acc, np.roll(KK_MIN, r))[0, 1])))
    scores.sort(key=lambda s: -s[2])
    best_maj = max(s[2] for s in scores if s[0] == "major")
    best_min = max(s[2] for s in scores if s[0] == "minor")
    return {"chroma": {PCS[i]: round(float(acc[i]), 4) for i in range(12)},
            "top3": [{"mode": m, "tonic": t, "r": round(r, 3)} for m, t, r in scores[:3]],
            "best_major_r": round(best_maj, 3), "best_minor_r": round(best_min, 3),
            "seconds_used": round(sum(len(s) for s in segs) / sr, 1)}


def spectrum(x, sr, ivs):
    segs = [x[int(a * sr):int(b * sr)] for a, b in ivs if b - a > 0.3]
    if not segs:
        return None
    y = np.concatenate(segs)
    f, P = signal.welch(y, sr, nperseg=8192)
    sel = (f >= 20) & (f <= 20000)
    f, P = f[sel], P[sel]
    tot = P.sum()
    bands = {"sub_20_60": (20, 60), "bass_60_250": (60, 250), "lowmid_250_2k": (250, 2000),
             "highmid_2k_6k": (2000, 6000), "high_6k_20k": (6000, 20000)}
    return {"share_below_250Hz": round(float(P[f < 250].sum() / tot), 3),
            "centroid_Hz": round(float((f * P).sum() / tot), 0),
            "band_shares": {k: round(float(P[(f >= a) & (f < b)].sum() / tot), 3) for k, (a, b) in bands.items()},
            "seconds_used": round(len(y) / sr, 1)}


def analyse(vid):
    cfg = CFG[vid]
    wav = ROOT / "raw" / "audio" / f"{vid}.wav"
    words = json.load(open(ROOT / "data" / "transcripts" / f"{vid}.json", encoding="utf-8"))["words"]
    sr, x = load_wav_mono(wav)
    dur = len(x) / sr
    a, h = cfg["hook_start"], cfg["hook_end"]
    end = cfg["content_end"] or dur
    out = {"id": vid, "short": cfg["short"]}
    out["loudness_whole_file"] = ebur128(wav)
    excl = cfg.get("exclude") or []
    out["excluded_ranges"] = excl
    out["loudness_content"] = ebur128(wav, start=a, dur=end - a, exclude=excl)
    out["loudness_hook"] = ebur128(wav, start=a, dur=h - a)

    # --- speech vs gaps
    words = [w for w in words if not any(e0 <= w["start"] < e1 for e0, e1 in excl)]
    iv = speech_intervals(words, 0.5)
    raw_gaps = [g for g in gaps_from_intervals(iv, a, end, min_gap=0.7)
                if not any(g[0] < e1 and g[1] > e0 for e0, e1 in excl)]
    gaps = [[g0 + 0.1, g1 - 0.1] for g0, g1 in raw_gaps]
    xk = kweight(x, sr)
    pk = frame_power(xk, sr)
    n = len(pk)
    sp_m = mask_from([[max(s, a), min(e, end)] for s, e in iv if e > a and s < end], n)
    sp_m &= ~mask_from(excl, n)
    gp_m = mask_from(gaps, n)
    sub = frame_power(band(x, sr, hi=45), sr)
    sub = np.pad(sub, (0, max(0, n - len(sub))))[:n]

    def lvl(p, m):
        return float(db(p[m].mean())) if m.any() else None

    def stats(lo, hi):
        rng = np.zeros(n, bool)
        rng[int(lo / HOP):int(hi / HOP)] = True
        s, g = sp_m & rng, gp_m & rng
        Ls, Lg = lvl(pk, s), lvl(pk, g)
        voice = db(max(pk[s].mean() - pk[g].mean(), 1e-12)) if s.any() and g.any() else None
        return {"speech_frames_s": round(s.sum() * HOP, 1), "gap_frames_s": round(g.sum() * HOP, 1),
                "n_gaps": sum(1 for g0, g1 in gaps if g0 >= lo and g1 <= hi),
                "speech_level_dB": round(Ls, 1) if Ls is not None else None,
                "gap_music_level_dB": round(Lg, 1) if Lg is not None else None,
                "speech_minus_gap_dB": round(Ls - Lg, 1) if Lg is not None else None,
                "voice_only_est_dB": round(float(voice), 1) if voice is not None else None,
                "music_under_voice_dB": round(float(voice) - Lg, 1) if voice is not None else None,
                "gap_median_frame_dB": round(float(np.median(db(pk[g]))), 1) if g.any() else None,
                "speech_median_frame_dB": round(float(np.median(db(pk[s]))), 1) if s.any() else None,
                "sub45_speech_minus_gap_dB": round(lvl(sub, s) - lvl(sub, g), 1) if g.any() and s.any() else None}
    out["speech_vs_music_content"] = stats(a, end)
    out["speech_vs_music_hook"] = stats(a, h)
    out["gaps_in_hook"] = [[round(g0, 2), round(g1, 2)] for g0, g1 in gaps if g0 < h]

    # --- ducking: level profiles around voice offset / onset for long gaps (>=1.5 s)
    long_gaps = [(g0, g1) for g0, g1 in raw_gaps if g1 - g0 >= 1.5]
    k = int(1.5 / HOP)

    def profile(series, anchors, before, after):
        rows = []
        for t in anchors:
            i = int(round(t / HOP))
            if i - before >= 0 and i + after < n:
                rows.append(db(series[i - before:i + after]))
        if not rows:
            return None
        r = np.array(rows)
        return [round(float(v), 1) for v in (r - r.mean(axis=1, keepdims=True)).mean(axis=0)]
    out["ducking"] = {
        "n_long_gaps": len(long_gaps),
        "note": "100 ms bins, dB relative to each window's mean, averaged over gaps >= 1.5 s",
        "kweighted_around_voice_onset_-1.5_to_+1.5s": profile(pk, [g1 for _, g1 in long_gaps], k, k),
        "sub45_around_voice_onset_-1.5_to_+1.5s": profile(sub, [g1 for _, g1 in long_gaps], k, k),
        "kweighted_around_voice_offset_-0.5_to_+1.5s": profile(pk, [g0 for g0, _ in long_gaps], 5, k),
    }
    # music level at start vs end of each long gap (first 0.4 s after voice vs last 0.4 s before voice)
    diffs = []
    for g0, g1 in long_gaps:
        i0, i1 = int((g0 + 0.15) / HOP), int((g1 - 0.15) / HOP)
        if i1 - i0 >= 8:
            diffs.append(float(db(pk[i1 - 4:i1].mean()) - db(pk[i0:i0 + 4].mean())))
    out["ducking"]["gap_end_minus_gap_start_dB_median"] = round(float(np.median(diffs)), 1) if diffs else None
    out["ducking"]["gap_mid_minus_start_dB_median"] = None
    mids = []
    for g0, g1 in long_gaps:
        i0, i1 = int((g0 + 0.15) / HOP), int((g1 - 0.15) / HOP)
        if i1 - i0 >= 8:
            mid = (i0 + i1) // 2
            mids.append(float(db(pk[mid - 2:mid + 2].mean()) - db(pk[i0:i0 + 4].mean())))
    out["ducking"]["gap_mid_minus_start_dB_median"] = round(float(np.median(mids)), 1) if mids else None

    # --- spectra
    out["spectrum_gaps_content"] = spectrum(x, sr, gaps)
    out["spectrum_speech_content"] = spectrum(x, sr, [[max(s, a), min(e, end)] for s, e in iv if e > a and s < end])
    out["spectrum_gaps_hook"] = spectrum(x, sr, [g for g in gaps if g[1] <= h])

    # --- key estimate (hook gaps; also the whole hook incl. voice, and all content gaps)
    out["key_estimate_hook_gaps"] = chroma(x, sr, [g for g in gaps if g[1] <= h])
    out["key_estimate_hook_all"] = chroma(x, sr, [[a, h]])
    out["key_estimate_content_gaps"] = chroma(x, sr, gaps)

    # --- title moment
    _, tl = ebur128(wav, start=max(0, h - 6), dur=12, timeline=True)
    lo, hi = int((h - 6) / HOP), int((h + 6) / HOP)
    subb = db(sub[lo:hi])
    hiband = db(frame_power(band(x[int((h - 6) * sr):int((h + 6) * sr)], sr, lo=4000), sr))
    M = tl[:, 1]
    t_rel = tl[:, 0] - h
    pre = (t_rel > -4) & (t_rel <= 0.3)
    post = (t_rel > 0) & (t_rel <= 4)
    out["title_moment"] = {
        "t": h,
        "momentary_LUFS_-6_to_+6s_step0.1": [round(float(v), 1) for v in M],
        "sub45_dB_-6_to_+6s": [round(float(v), 1) for v in subb],
        "above4k_dB_-6_to_+6s": [round(float(v), 1) for v in hiband],
        "min_M_before": round(float(M[pre].min()), 1), "t_min_before": round(float(t_rel[pre][M[pre].argmin()]), 1),
        "max_M_after": round(float(M[post].max()), 1), "t_max_after": round(float(t_rel[post][M[post].argmax()]), 1),
        "median_M_-6_to_-3s": round(float(np.median(M[(t_rel > -6) & (t_rel < -3)])), 1),
    }
    # last words before / first after
    out["title_moment"]["last_word_before"] = next(({"w": w["w"], "end": w["end"]} for w in reversed(words) if w["end"] <= h + 0.05), None)
    out["title_moment"]["first_word_after"] = next(({"w": w["w"], "start": w["start"]} for w in words if w["start"] >= h - 0.05), None)
    return out


if __name__ == "__main__":
    ids = sys.argv[1:] or [k for k in CFG if not k.startswith("_")]
    out_p = ROOT / "data" / "sound.json"
    res = json.load(open(out_p, encoding="utf-8")) if out_p.exists() else {}
    for v in ids:
        r = analyse(v)
        res[v] = r
        print(v, json.dumps({k: r[k] for k in ("loudness_whole_file", "loudness_hook", "speech_vs_music_content", "spectrum_gaps_content", "key_estimate_hook_gaps")}, indent=1)[:3000])
    json.dump(res, open(out_p, "w", encoding="utf-8"), indent=1)
