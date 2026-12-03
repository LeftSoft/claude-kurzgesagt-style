"""Mix voice + music + SFX to the style book. Writes assets/audio/mix.wav (+ stems in build/)."""
import json, subprocess, sys
import numpy as np, pyloudnorm as pyln, soundfile as sf
from scipy import signal
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets/audio"; V = ROOT / "assets/voice"; B = ROOT / "build"; B.mkdir(exist_ok=True)
SR = 48000; DUR = 40.0; N = int(SR * DUR)
CFG = json.loads((ROOT / "tools/mix_cfg.json").read_text())
meter = pyln.Meter(SR)

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def place(track, clip, t, gain_db=0.0):
    i = int(round(t * SR)); g = 10 ** (gain_db / 20)
    n = min(len(clip), N - i)
    if n > 0: track[i:i + n] += clip[:n] * g
def lufs(x):
    try: return meter.integrated_loudness(x)
    except Exception: return -99.0
def env(points):
    """piecewise-linear gain in dB from [(t, db), ...]"""
    ts = np.arange(N) / SR
    t, d = zip(*points)
    return 10 ** (np.interp(ts, t, d) / 20)

# ---- voice ----
voice = np.zeros((N, 2), np.float32)
for i, t0 in enumerate(CFG["line_starts"], 1):
    c = load(V / f"L{i:02d}.mp3")
    c *= 10 ** ((-20.0 - lufs(c)) / 20)          # every line at the same loudness
    place(voice, c, t0)

# ---- music: dark, mostly < 250 Hz ----
mus = load(A / "music.mp3")[int(CFG["music_offset"] * SR):][:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
def peaking(x, f0, gdb, q):
    A_ = 10 ** (gdb / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A_, -2 * np.cos(w), 1 - al * A_]; a = [1 + al / A_, -2 * np.cos(w), 1 - al / A_]
    return signal.lfilter(b, a, x, axis=0).astype(np.float32)
for f0, gdb, q in CFG["music_eq"]:
    mus = peaking(mus, f0, gdb, q)
f, P = signal.welch(mus[:, 0] + mus[:, 1], SR, nperseg=8192)
print(f"music energy <250 Hz: {P[f < 250].sum() / P.sum():.0%}")
# constant bed level: N dB under the voice
v_l = lufs(voice); m_l = lufs(mus[: int(33 * SR)])
mus *= 10 ** ((v_l - CFG["music_under_db"] - m_l) / 20)
mus *= env(CFG["music_env"])[:, None]

# ---- sfx ----
sfx = np.zeros((N, 2), np.float32)
for name, t, db in CFG["sfx"]:
    c = load(A / f"{name}.mp3"); c *= 10 ** ((v_l - 12 - lufs(c)) / 20)
    place(sfx, c, t, db)

mix = voice + mus + sfx
# ---- loudness + true peak ----
mix *= 10 ** ((CFG["target_lufs"] - lufs(mix)) / 20)
def true_peak(x):
    up = signal.resample_poly(x, 4, 1, axis=0); return 20 * np.log10(np.abs(up).max() + 1e-12)
tp_lim = CFG["tp_limit"]
for it in range(6):
    tp = true_peak(mix)
    if tp <= tp_lim: break
    # gentle lookahead limiter: gain envelope from oversampled peaks
    up = np.abs(signal.resample_poly(mix, 4, 1, axis=0)).max(axis=1)
    pk = up.reshape(-1, 4).max(axis=1)[:len(mix)]
    thr = 10 ** ((tp_lim - 0.3) / 20)
    g = np.minimum(1.0, thr / np.maximum(pk, 1e-9))
    w = int(0.005 * SR); g = -signal.convolve(-g, np.ones(1), mode="same")
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), 2 * w + 1)
    mix *= g[:, None]
    mix *= 10 ** ((CFG["target_lufs"] - lufs(mix)) / 20)
print(f"mix: {lufs(mix):.2f} LUFS, TP {true_peak(mix):.2f} dBTP")
sf.write(A / "mix.wav", mix, SR, subtype="PCM_24")
k = 10 ** ((CFG["target_lufs"] - lufs(voice + mus + sfx)) / 20)
sf.write(B / "stem_voice.wav", voice, SR, subtype="FLOAT"); sf.write(B / "stem_music.wav", mus, SR, subtype="FLOAT"); sf.write(B / "stem_sfx.wav", sfx, SR, subtype="FLOAT")
