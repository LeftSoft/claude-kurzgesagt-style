"""Print markdown tables from data/script.json and data/sound.json (for analysis/script_sound.md)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = json.load(open(ROOT / "data" / "script.json", encoding="utf-8"))
A = json.load(open(ROOT / "data" / "sound.json", encoding="utf-8"))
ids = [k for k in json.load(open(ROOT / "tools" / "videos.json", encoding="utf-8")) if not k.startswith("_")]


def row(cells):
    return "| " + " | ".join(str(c) for c in cells) + " |"


def table(head, rows):
    print(row(head))
    print(row(["---"] * len(head)))
    for r in rows:
        print(row(r))
    print()


print("### Script: hook\n")
table(["video", "hook start-end (s)", "hook length (s)", "share of content", "words", "words/s", "sentences",
       "mean sent. words", "pauses>0.6s /min", "numbers", "you", "questions", "but", "negation words", "let's"],
      [[S[v]["short"], f'{S[v]["hook"]["start"]}-{S[v]["hook"]["end"]}', S[v]["hook"]["duration_s"],
        f'{100 * S[v]["hook_share_of_content"]:.1f}%', S[v]["hook"]["n_words_asr"], S[v]["hook"]["words_per_s"],
        S[v]["hook"]["n_sentences"], S[v]["hook"]["mean_sentence_words"], S[v]["hook"]["pauses_per_min"],
        S[v]["hook"]["numbers_spoken"], S[v]["hook"]["you_count"], S[v]["hook"]["questions"],
        S[v]["hook"]["but_count"], S[v]["hook"]["negation_words"], S[v]["hook"]["lets_invitations"]] for v in ids if v in S])

print("### Script: full measured part (sponsor reads, ads and end promos removed)\n")
table(["video", "measured (s)", "words", "words/s", "wpm", "sentences", "mean / median sent. words",
       "pauses>0.6s /min", "mean pause (s)", "one number every (s)", "you/your per min", "per 100 words",
       "questions", "but"],
      [[S[v]["short"], S[v]["full_measured"]["duration_s"], S[v]["full_measured"]["n_words_asr"],
        S[v]["full_measured"]["words_per_s"], S[v]["full_measured"]["words_per_min"], S[v]["full_measured"]["n_sentences"],
        f'{S[v]["full_measured"]["mean_sentence_words"]} / {S[v]["full_measured"]["median_sentence_words"]}',
        S[v]["full_measured"]["pauses_per_min"], S[v]["full_measured"]["mean_pause_s"],
        S[v]["full_measured"]["seconds_per_number"], S[v]["full_measured"]["you_per_min"],
        S[v]["full_measured"]["you_per_100_words"], S[v]["full_measured"]["questions"],
        S[v]["full_measured"]["but_count"]] for v in ids if v in S])

print("### Sound: loudness (ffmpeg ebur128)\n")
table(["video", "whole file I (LUFS)", "LRA (LU)", "true peak (dBFS)", "content I", "content LRA", "hook I", "hook LRA"],
      [[A[v]["short"], A[v]["loudness_whole_file"]["I_LUFS"], A[v]["loudness_whole_file"]["LRA_LU"],
        A[v]["loudness_whole_file"]["true_peak_dBFS"], A[v]["loudness_content"]["I_LUFS"],
        A[v]["loudness_content"]["LRA_LU"], A[v]["loudness_hook"]["I_LUFS"], A[v]["loudness_hook"]["LRA_LU"]]
       for v in ids if v in A])

print("### Sound: voice vs music bed (K-weighted power, 100 ms frames)\n")
table(["video", "part", "gaps used", "gap s", "speech level (dB)", "gap/music level (dB)", "speech - gap (dB)",
       "est. music under voice (dB)", "median frames speech/gap (dB)", "sub<45Hz speech-gap (dB)"],
      [[A[v]["short"], p, A[v][k]["n_gaps"], A[v][k]["gap_frames_s"], A[v][k]["speech_level_dB"],
        A[v][k]["gap_music_level_dB"], A[v][k]["speech_minus_gap_dB"], A[v][k]["music_under_voice_dB"],
        f'{A[v][k]["speech_median_frame_dB"]} / {A[v][k]["gap_median_frame_dB"]}', A[v][k]["sub45_speech_minus_gap_dB"]]
       for v in ids if v in A for p, k in (("content", "speech_vs_music_content"), ("hook", "speech_vs_music_hook"))])

print("### Sound: spectrum of music-only gaps\n")
table(["video", "part", "seconds", "energy < 250 Hz", "centroid (Hz)", "20-60", "60-250", "250-2k", "2k-6k", "6k-20k"],
      [[A[v]["short"], p, A[v][k]["seconds_used"], f'{100 * A[v][k]["share_below_250Hz"]:.0f}%', A[v][k]["centroid_Hz"]]
       + [f'{100 * x:.0f}%' for x in A[v][k]["band_shares"].values()]
       for v in ids if v in A for p, k in (("content gaps", "spectrum_gaps_content"), ("hook gaps", "spectrum_gaps_hook"), ("speech (ref.)", "spectrum_speech_content")) if A[v][k]])

print("### Sound: key estimate (chroma vs Krumhansl-Kessler; ESTIMATE)\n")
table(["video", "source", "seconds", "best", "r", "runner-up", "best major r", "best minor r"],
      [[A[v]["short"], p, A[v][k]["seconds_used"], f'{A[v][k]["top3"][0]["tonic"]} {A[v][k]["top3"][0]["mode"]}',
        A[v][k]["top3"][0]["r"], f'{A[v][k]["top3"][1]["tonic"]} {A[v][k]["top3"][1]["mode"]} ({A[v][k]["top3"][1]["r"]})',
        A[v][k]["best_major_r"], A[v][k]["best_minor_r"]]
       for v in ids if v in A for p, k in (("hook gaps", "key_estimate_hook_gaps"), ("hook incl. voice", "key_estimate_hook_all"), ("all content gaps", "key_estimate_content_gaps")) if A[v][k]])

print("### Sound: title moment\n")
table(["video", "t (s)", "last word before", "first word after", "median M -6..-3 s", "min M before (at)", "max M after (at)"],
      [[A[v]["short"], A[v]["title_moment"]["t"],
        f'{A[v]["title_moment"]["last_word_before"]["w"]} @{A[v]["title_moment"]["last_word_before"]["end"]}',
        f'{A[v]["title_moment"]["first_word_after"]["w"]} @{A[v]["title_moment"]["first_word_after"]["start"]}',
        A[v]["title_moment"]["median_M_-6_to_-3s"],
        f'{A[v]["title_moment"]["min_M_before"]} ({A[v]["title_moment"]["t_min_before"]:+})',
        f'{A[v]["title_moment"]["max_M_after"]} ({A[v]["title_moment"]["t_max_after"]:+})'] for v in ids if v in A])
