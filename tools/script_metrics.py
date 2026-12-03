"""Narration-script metrics for Kurzgesagt-style videos (our own measurement).

Inputs per video id:
  raw/<id>.en.vtt              human captions (punctuation, sentence boundaries, title cards)
  data/transcripts/<id>.json   faster-whisper word timestamps (tools/transcribe.py)
  tools/videos.json            manual hook/content boundaries
Output: data/script.json

Usage: py -3.11 tools/script_metrics.py [id ...]
"""
import json, re, sys, html
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "tools" / "videos.json", encoding="utf-8"))

STOP = set("""a an the and or but so of to in on at by for with from as is are was were be been being it its it's
this that these those there here then than if when while we our us you your i me my he she they them their his her
what which who whom whose how why where do does did done not no can could will would should may might must just
very also all any some more most much many one ones into out up down over about after before through just even
only too like such own other same s t don't doesn't isn't aren't wasn't weren't can't won't it’s don’t we're
we’re you're you’re that's that’s let let's let’s get got have has had has""".split())

NUMWORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen
seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred hundreds thousand thousands
million millions billion billions trillion trillions quadrillion dozen dozens half quarter first second third
fourth fifth sixth seventh eighth ninth tenth twice""".split())
# "one" and ordinals are ambiguous ("one of the", "first let us"); counted separately as "soft" numbers.
SOFT_NUM = set("one first second half twice quarter".split())
YOU = set("you your yours yourself yourselves you're you’re you'll you’ll you've you’ve you'd you’d".split())
NEG = set("not no never nobody none nothing nowhere neither nor cannot".split())


def ts(s):
    h, m, rest = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


def parse_vtt(path):
    cues, lines = [], open(path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        if "-->" in lines[i]:
            a, b = [x.strip().split(" ")[0] for x in lines[i].split("-->")]
            txt = []
            i += 1
            while i < len(lines) and lines[i].strip():
                txt.append(lines[i])
                i += 1
            t = html.unescape(" ".join(txt)).replace("\xa0", " ")
            t = re.sub(r"\s+", " ", t).strip()
            cues.append({"start": ts(a), "end": ts(b), "text": t})
        i += 1
    return cues


def is_title_card(text):
    t = re.sub(r"\[.*?\]", "", text).strip()
    words = re.findall(r"[A-Za-z’']+", t)
    if not words:
        return False
    if len(words) == 1:
        return not re.search(r"[.!?…,]$", t) and words[0][0].isupper()
    bigw = [w for w in words if len(w) > 3]
    caps = sum(w[0].isupper() for w in bigw)
    big = len(bigw)
    return big >= 2 and caps / max(1, big) >= 0.99 and len(words) <= 10


def tokens(text):
    return re.findall(r"[A-Za-z]+(?:[’'][A-Za-z]+)?|\d[\d,.]*\d|\d", text)


def sentences_from_cues(cues):
    """Concatenate spoken cues and split into sentences; each sentence gets the start time of its cue."""
    buf, out = [], []  # buf: list of (char, time)
    for c in cues:
        for ch in c["text"] + " ":
            buf.append((ch, c["start"]))
    text = "".join(ch for ch, _ in buf)
    start = 0
    for m in re.finditer(r"[.!?…]+[\"”’]?(?=\s+[A-Z“\"0-9\[]|\s*$)", text):
        seg = text[start:m.end()].strip()
        if seg:
            off = start + (len(text[start:m.end()]) - len(text[start:m.end()].lstrip()))
            out.append({"t": buf[min(off, len(buf) - 1)][1], "text": seg})
        start = m.end()
    tail = text[start:].strip()
    if tail:
        out.append({"t": buf[start][1], "text": tail})
    return out


def count_numbers(text):
    toks = [t.lower() for t in tokens(text)]
    hard, soft, i = 0, 0, 0
    while i < len(toks):
        t = toks[i]
        isnum = bool(re.match(r"^\d", t)) or t in NUMWORDS
        if isnum:
            j = i
            while j + 1 < len(toks) and (re.match(r"^\d", toks[j + 1]) or toks[j + 1] in NUMWORDS or toks[j + 1] == "and" and j + 2 < len(toks) and toks[j + 2] in NUMWORDS):
                j += 1
            group = toks[i:j + 1]
            if len(group) == 1 and group[0] in SOFT_NUM:
                soft += 1
            else:
                hard += 1
            i = j + 1
        else:
            i += 1
    return hard, soft


def tense(s):
    w = [x.lower() for x in tokens(s)]
    if any(x in ("will", "won't", "won’t", "shall") for x in w) or "going to" in s.lower():
        return "future"
    if any(x in ("was", "were", "did", "had", "happened", "hacked", "placed") for x in w) or re.search(r"\b\w+ed\b", s) and not re.search(r"\b(is|are)\b", s):
        return "past"
    return "present"


def ngrams(toks, n):
    return [tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)]


def central_phrases(text):
    toks = [t.lower().replace("’", "'") for t in tokens(text)]
    res = {}
    for n in (2, 3, 4):
        c = Counter(g for g in ngrams(toks, n) if g[0] not in STOP and g[-1] not in STOP
                    and not any(re.match(r"^\d", x) for x in g))
        res[n] = [(" ".join(g), k) for g, k in c.most_common(6) if k >= 2]
    uni = Counter(t for t in toks if t not in STOP and len(t) > 3 and not t[0].isdigit())
    res[1] = uni.most_common(10)
    return res


def words_in(words, a, b):
    return [w for w in words if w["start"] >= a and w["start"] < b]


def pauses(ws, thr=0.6):
    g = [(ws[i]["end"], ws[i + 1]["start"] - ws[i]["end"]) for i in range(len(ws) - 1)]
    return [(round(t, 2), round(d, 2)) for t, d in g if d > thr]


def block_metrics(sents, ws, a, b, excl=()):
    text = " ".join(s["text"] for s in sents)
    toks = tokens(text)
    lt = [t.lower() for t in toks]
    dur = b - a - sum(min(e1, b) - max(e0, a) for e0, e1 in excl if e1 > a and e0 < b)
    p = [q for q in pauses(ws) if not any(q[0] < e1 and q[0] + q[1] > e0 for e0, e1 in excl)]
    hard, soft = count_numbers(text)
    nyou = sum(t in YOU for t in lt)
    slen = [len(tokens(s["text"])) for s in sents]
    spoken = sum(w["end"] - w["start"] for w in ws)
    return {
        "start": round(a, 2), "end": round(b, 2), "excluded": list(excl), "duration_s": round(dur, 2),
        "n_words_caption": len(toks), "n_words_asr": len(ws),
        "words_per_s": round(len(ws) / dur, 2),
        "words_per_min": round(60 * len(ws) / dur, 1),
        "n_sentences": len(sents),
        "mean_sentence_words": round(sum(slen) / max(1, len(slen)), 1),
        "median_sentence_words": sorted(slen)[len(slen) // 2] if slen else 0,
        "pauses_over_0.6s": len(p), "pauses_per_min": round(60 * len(p) / dur, 1),
        "mean_pause_s": round(sum(d for _, d in p) / max(1, len(p)), 2),
        "numbers_spoken": hard, "numbers_soft_one_first_half": soft,
        "seconds_per_number": round(dur / max(1, hard), 1),
        "you_count": nyou, "you_per_min": round(60 * nyou / dur, 2),
        "you_per_100_words": round(100 * nyou / max(1, len(toks)), 2),
        "questions": sum(s["text"].rstrip("”\"’").endswith("?") for s in sents),
        "but_count": sum(t == "but" for t in lt),
        "negation_words": sum(t in NEG or t.endswith("n't") or t.endswith("n’t") for t in lt),
        "lets_invitations": len(re.findall(r"\blet[’']?s\b|\blet us\b", text, re.I)),
    }


def analyse(vid):
    cfg = CFG[vid]
    cues = parse_vtt(ROOT / "raw" / f"{vid}.en.vtt")
    d = json.load(open(ROOT / "data" / "transcripts" / f"{vid}.json", encoding="utf-8"))
    excl = cfg.get("exclude") or []
    inex = lambda t: any(e0 <= t < e1 for e0, e1 in excl)
    words = [w for w in d["words"] if not inex(w["start"])]
    a = cfg["hook_start"]
    h = cfg["hook_end"]
    end = cfg["content_end"] or (words[-1]["end"] + 0.1)
    titles = [c for c in cues if is_title_card(c["text"]) and a - 0.5 <= c["start"]]
    spoken = [dict(c, text=re.sub(r"\[.*?\]\s*", "", c["text"])) for c in cues
              if not is_title_card(c["text"]) and c["start"] >= a - 0.5 and c["start"] < end and not inex(c["start"])
              and not any(abs(c["start"] - t) < 0.02 for t in cfg.get("caption_not_spoken", []))]
    sents = sentences_from_cues(spoken)
    hook_s = [s for s in sents if s["t"] < h]
    full_s = sents
    hook = block_metrics(hook_s, words_in(words, a, h), a, h)
    full = block_metrics(full_s, words_in(words, a, end), a, end, excl)
    hook_text = " ".join(s["text"] for s in hook_s)
    # structures in the hook, with the evidence sentences
    ev = {
        "negation_sentences": [s["text"] for s in hook_s if re.search(r"\b(not|no|never|nobody|none|nothing|no one)\b|n[’']t\b", s["text"], re.I)],
        "but_sentences": [s["text"] for s in hook_s if re.search(r"\bbut\b|\bexcept\b", s["text"], re.I)],
        "invitations": [s["text"] for s in hook_s if re.search(r"\blet[’']?s\b|\blet us\b|\bready\?", s["text"], re.I)],
        "questions": [s["text"] for s in hook_s if "?" in s["text"]],
    }
    first = hook_s[:3]
    full_text = " ".join(s["text"] for s in full_s)
    all_text = " ".join(c["text"] for c in cues)
    cta = {k: len(re.findall(p, all_text, re.I)) for k, p in {
        "subscribe": r"\bsubscrib", "like_the_video": r"\blike (this|the) video|hit (the )?like",
        "patreon_patron": r"\bpatreon|\bpatron", "shop_or_store": r"\bshop\b|\bstore\b|\bpin\b|\bcalendar\b|\bsouvenir",
        "share": r"\bshare (our|this|the) video", "watch_to_end": r"watch this video all the way"}.items()}
    return {
        "id": vid, "short": cfg["short"], "title": cfg["title"],
        "hook": hook, "full_measured": full,
        "hook_share_of_content": round(hook["duration_s"] / full["duration_s"], 3),
        "first_sentences": [{"t": round(s["t"], 2), "text": s["text"], "words": len(tokens(s["text"])),
                             "tense_heuristic": tense(s["text"]),
                             "addresses_you": any(t.lower() in YOU for t in tokens(s["text"]))} for s in first],
        "hook_structures": ev,
        "title_cards_in_captions": [{"t": c["start"], "text": c["text"]} for c in titles],
        "calls_to_action_whole_video_captions": cta,
        "central_phrases_full": central_phrases(full_text),
        "hook_text": hook_text,
    }


if __name__ == "__main__":
    ids = sys.argv[1:] or [k for k in CFG if not k.startswith("_")]
    out_p = ROOT / "data" / "script.json"
    res = json.load(open(out_p, encoding="utf-8")) if out_p.exists() else {}
    for v in ids:
        res[v] = analyse(v)
        print(json.dumps({k: res[v][k] for k in ("id", "hook", "first_sentences")}, ensure_ascii=False, indent=1))
    json.dump(res, open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
