"""Channel-level measurement of a YouTube channel from yt-dlp metadata.

Usage:
    py -3.11 tools/channel_stats.py [--root .]

Reads   raw/meta/*.info.json, raw/channel_videos.json, tools/topic_labels.py
Writes  data/channel.json   (every number in analysis/channel.md comes from here)

Rules (stated so they are auditable):
  * non-main ("other formats"): duration < 240 s, or title matches an
    announcement pattern ("We Made A New ...", "This Game Took Us ...").
  * age_days = (fetch epoch - upload date) in days; views are a snapshot
    at fetch time, so older videos have had more time to accumulate.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import statistics as st
import sys

from scipy import stats as sps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topic_labels import LABELS, TOPICS  # noqa: E402

ANNOUNCE_RE = re.compile(r"^(We Made A New|This Game Took Us)", re.I)
SHORT_SECONDS = 240
NEWEST_N = 15

SPONSOR_RE = re.compile(
    r"(sponsor|brilliant\.org|ground\.news|odoo\.com|nordvpn|kiwico|incogni|"
    r"deleteme|rocketmoney|givewell|80000hours|myheritage|saily|planetwild|imprintapp)",
    re.I,
)
ACRONYMS = {"AI", "A.I.", "US", "UK", "DNA"}

# ---------- title feature detectors (each returns bool) ----------

def f_you(t):
    return bool(re.search(r"\b(you|your|you're|yourself)\b", t, re.I))


def f_digit(t):
    return bool(re.search(r"\d", t))


def f_number_word(t):
    return f_digit(t) or bool(re.search(
        r"\b(one|two|three|billion|million|single|half|first)\b", t, re.I))


def f_question(t):
    return "?" in t


def f_allcaps(t):
    words = re.findall(r"[A-Za-z.']+", t)
    return any(len(w) >= 2 and w.isupper() and w.strip(".") not in ACRONYMS
               and w not in ACRONYMS for w in words)


def f_is_adjective(t):
    # "X Is Insane", "Trees Are So Weird", "Dying Is Complicated", "Alcohol is AMAZING"
    return bool(re.search(
        r"\b(is|are)\s+(so\s+)?(insane|weird|weirder|amazing|complicated|over)\b", t, re.I))


def f_insane_word(t):
    return bool(re.search(r"\binsane\b", t, re.I))


QUESTION_START = re.compile(r"^(why|how|what|can|is|are|do|does|when|where|who)\b", re.I)
PAST_VERB = re.compile(
    r"\b(\w+ed|fell|found|broke|made|took|won|lost|crossed|cured)\b", re.I)
PAST_EXCLUDE = {"puzzled", "stored", "stressed", "updated", "need", "weed", "complicated", "explained"}


def f_news_statement(t):
    """Declarative 'subject did something' headline (past tense, or 'Just'/'Finally')."""
    if re.search(r"\b(just|finally)\b", t, re.I):
        return True
    if QUESTION_START.match(t) or "?" in t:
        return False
    verbs = [w for w in PAST_VERB.findall(t) if w.lower() not in PAST_EXCLUDE]
    return bool(verbs)


def f_we(t):
    return bool(re.search(r"\b(we|our|us)\b", t, re.I))


def f_superlative(t):
    return bool(re.search(r"\b(most|\w+est)\b", t, re.I) and
                re.search(r"\b(most|dumbest|scariest|oldest|deadliest|worst|best|biggest)\b", t, re.I))


FEATURES = {
    "you_your": f_you,
    "digit": f_digit,
    "number_incl_words": f_number_word,
    "question_mark": f_question,
    "all_caps_word": f_allcaps,
    "x_is_adjective": f_is_adjective,
    "word_insane": f_insane_word,
    "news_statement": f_news_statement,
    "we_our_us": f_we,
    "superlative": f_superlative,
}

# ---------- helpers ----------

def med(xs):
    return float(st.median(xs)) if xs else None


def summary(vs):
    if not vs:
        return {"n": 0}
    return {"n": len(vs), "median_views": med(vs), "mean_views": round(st.mean(vs)),
            "min_views": min(vs), "max_views": max(vs)}


def spearman(a, b):
    if len(a) < 4:
        return None
    r, p = sps.spearmanr(a, b)
    return {"rho": round(float(r), 3), "p": round(float(p), 4), "n": len(a)}


def mwu(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    u, p = sps.mannwhitneyu(a, b, alternative="two-sided")
    return {"U": float(u), "p_two_sided": round(float(p), 4)}


def load(root):
    vids = []
    for f in glob.glob(os.path.join(root, "raw", "meta", "*.info.json")):
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        vids.append(d)
    with open(os.path.join(root, "raw", "channel_videos.json"), encoding="utf-8") as fh:
        listing = json.load(fh)
    return vids, listing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    args = ap.parse_args()
    root = args.root

    raw, listing = load(root)
    list_titles = {e["id"]: e.get("title") for e in listing.get("entries", [])}
    fetch_epoch = max(d["epoch"] for d in raw)
    fetch_date = dt.datetime.fromtimestamp(fetch_epoch, dt.timezone.utc).date()

    videos = []
    for d in raw:
        up = dt.datetime.strptime(d["upload_date"], "%Y%m%d").date()
        t = d["title"]
        dur = d["duration"]
        is_main = dur >= SHORT_SECONDS and not ANNOUNCE_RE.search(t)
        age = (fetch_date - up).days
        v = {
            "id": d["id"],
            "title": t,
            "listing_title": list_titles.get(d["id"]),
            "upload_date": up.isoformat(),
            "weekday": up.strftime("%A"),
            "age_days": age,
            "duration_s": dur,
            "views": d["view_count"],
            "likes": d.get("like_count"),
            "comments": d.get("comment_count"),
            "views_per_day": round(d["view_count"] / max(age, 1)),
            "like_rate_pct": round(100 * d["like_count"] / d["view_count"], 2) if d.get("like_count") else None,
            "comment_rate_per_1k": round(1000 * d["comment_count"] / d["view_count"], 2) if d.get("comment_count") else None,
            "kind": "main" if is_main else "short_or_announcement",
            "has_sponsor": bool(SPONSOR_RE.search(d.get("description") or "")),
            "is_reupload": "(Updated Version)" in t,
            "title_words": len(t.split()),
            "title_chars": len(t),
            "title_features": {k: fn(t) for k, fn in FEATURES.items()},
        }
        if is_main:
            if d["id"] not in LABELS:
                raise SystemExit(f"no topic label for main film {d['id']} {t!r}")
            topic, story, reason = LABELS[d["id"]]
            v.update(topic=topic, topic_name=TOPICS[topic], one_person_story=story, topic_reason=reason)
        videos.append(v)

    videos.sort(key=lambda v: v["upload_date"], reverse=True)
    for i, v in enumerate(videos):
        v["recency_rank_all"] = i + 1
    main_v = [v for v in videos if v["kind"] == "main"]
    for i, v in enumerate(main_v):
        v["recency_rank_main"] = i + 1
        v["newest15"] = i < NEWEST_N
    other_v = [v for v in videos if v["kind"] != "main"]

    out = {"meta": {
        "fetch_date_utc": fetch_date.isoformat(),
        "n_videos": len(videos),
        "rules": {
            "non_main": f"duration < {SHORT_SECONDS}s or title matches {ANNOUNCE_RE.pattern}",
            "newest_n": NEWEST_N,
            "age_days": "fetch_date - upload_date",
            "topics": "hand labels in tools/topic_labels.py (title + description)",
        },
    }}

    # ---------- 1. basics ----------
    dates = sorted(dt.date.fromisoformat(v["upload_date"]) for v in videos)
    mdates = sorted(dt.date.fromisoformat(v["upload_date"]) for v in main_v)
    gaps_all = [(b - a).days for a, b in zip(dates, dates[1:])]
    gaps_main = [(b - a).days for a, b in zip(mdates, mdates[1:])]
    span_days = (dates[-1] - dates[0]).days
    per_year, per_quarter = {}, {}
    for v in main_v:
        y = v["upload_date"][:4]
        q = f"{y}-Q{(int(v['upload_date'][5:7]) - 1) // 3 + 1}"
        per_year[y] = per_year.get(y, 0) + 1
        per_quarter[q] = per_quarter.get(q, 0) + 1
    wd = {}
    for v in main_v:
        wd[v["weekday"]] = wd.get(v["weekday"], 0) + 1
    out["basics"] = {
        "subscribers": raw[0].get("channel_follower_count"),
        "first_upload": dates[0].isoformat(),
        "last_upload": dates[-1].isoformat(),
        "span_days": span_days,
        "span_months": round(span_days / 30.44, 1),
        "all": {"n": len(videos), **summary([v["views"] for v in videos]),
                "median_duration_s": med([v["duration_s"] for v in videos]),
                "median_gap_days": med(gaps_all)},
        "main": {"n": len(main_v), **summary([v["views"] for v in main_v]),
                 "median_duration_s": med([v["duration_s"] for v in main_v]),
                 "median_duration_excl_1h_movie_s": med([v["duration_s"] for v in main_v if v["duration_s"] < 3000]),
                 "median_gap_days": med(gaps_main),
                 "gap_days_distribution": {str(g): gaps_main.count(g) for g in sorted(set(gaps_main))},
                 "main_films_per_month": round(len(main_v) / (span_days / 30.44), 2),
                 "uploads_per_year": per_year,
                 "uploads_per_quarter": dict(sorted(per_quarter.items())),
                 "weekday": wd,
                 "median_like_rate_pct": med([v["like_rate_pct"] for v in main_v]),
                 "median_comments_per_1k_views": med([v["comment_rate_per_1k"] for v in main_v])},
        "shorts_and_announcements": {
            "n": len(other_v), **summary([v["views"] for v in other_v]),
            "items": [{k: v[k] for k in ("id", "title", "upload_date", "duration_s", "views")} for v in other_v]},
        "subscriber_to_median_view_ratio_main": round(med([v["views"] for v in main_v]) / raw[0]["channel_follower_count"], 3),
    }

    # ---------- 2. topics ----------
    tg = {}
    for v in main_v:
        tg.setdefault(v["topic"], []).append(v)
    topics = {}
    for k, vs in tg.items():
        views = [v["views"] for v in vs]
        topics[k] = {"name": TOPICS[k], **summary(views),
                     "median_views_per_day": med([v["views_per_day"] for v in vs]),
                     "median_age_days": med([v["age_days"] for v in vs]),
                     "n_in_newest15": sum(v["newest15"] for v in vs),
                     "films": sorted([(v["title"], v["views"]) for v in vs], key=lambda x: -x[1])}
    topics = dict(sorted(topics.items(), key=lambda kv: -kv[1]["n"]))
    eligible = {k: t for k, t in topics.items() if t["n"] >= 3 and k != "other"}
    safest = max(eligible, key=lambda k: eligible[k]["min_views"])
    crowded = max(topics, key=lambda k: topics[k]["n"])
    bh = tg["body_health"]
    story = [v["views"] for v in bh if v["one_person_story"]]
    mech = [v["views"] for v in bh if not v["one_person_story"]]
    out["topics"] = {
        "groups": topics,
        "safest_group_by_floor_min_n3": {"topic": safest, "min_views": eligible[safest]["min_views"],
                                         "ranking_by_floor": sorted(((k, t["min_views"], t["n"]) for k, t in eligible.items()),
                                                                    key=lambda x: -x[1])},
        "most_crowded_group": {"topic": crowded, "n": topics[crowded]["n"],
                               "share_of_main_pct": round(100 * topics[crowded]["n"] / len(main_v), 1)},
        "body_health_story_vs_mechanism": {
            "one_person_story": {**summary(story), "titles": [v["title"] for v in bh if v["one_person_story"]]},
            "how_the_body_works": summary(mech),
            "story_films_rank_within_body_health": sorted(
                [sorted([x["views"] for x in bh], reverse=True).index(v["views"]) + 1 for v in bh if v["one_person_story"]]),
            "mannwhitney": mwu(story, mech),
            "caution": "n=2 story films; descriptive only",
        },
    }

    # ---------- 3. titles ----------
    def pattern_table(vs):
        res = {}
        for k in FEATURES:
            yes = [v["views"] for v in vs if v["title_features"][k]]
            no = [v["views"] for v in vs if not v["title_features"][k]]
            res[k] = {"n_yes": len(yes), "n_no": len(no),
                      "median_yes": med(yes), "median_no": med(no),
                      "ratio_yes_over_no": round(med(yes) / med(no), 2) if yes and no else None,
                      "mannwhitney": mwu(yes, no),
                      "titles_yes": [v["title"] for v in vs if v["title_features"][k]]}
        return res

    new15 = [v for v in main_v if v["newest15"]]
    rest = [v for v in main_v if not v["newest15"]]
    tl = {
        "all_main": pattern_table(main_v),
        "newest15": pattern_table(new15),
        "rest": pattern_table(rest),
        "length": {
            "median_words": med([v["title_words"] for v in main_v]),
            "median_chars": med([v["title_chars"] for v in main_v]),
            "range_words": [min(v["title_words"] for v in main_v), max(v["title_words"] for v in main_v)],
            "range_chars": [min(v["title_chars"] for v in main_v), max(v["title_chars"] for v in main_v)],
            "spearman_words_vs_views": spearman([v["title_words"] for v in main_v], [v["views"] for v in main_v]),
            "spearman_chars_vs_views": spearman([v["title_chars"] for v in main_v], [v["views"] for v in main_v]),
            "by_word_bucket": {},
        },
        "caution": "Views are a snapshot; newest15 films (last ~7 months) have had less time. "
                   "Compare patterns within each period, and treat n_yes < 5 as anecdote.",
    }
    for lo, hi, lab in [(1, 3, "1-3"), (4, 5, "4-5"), (6, 7, "6-7"), (8, 99, "8+")]:
        vs = [v["views"] for v in main_v if lo <= v["title_words"] <= hi]
        tl["length"]["by_word_bucket"][lab] = summary(vs)
    out["titles"] = tl
    out["periods"] = {
        "newest15": {**summary([v["views"] for v in new15]), "from": new15[-1]["upload_date"], "to": new15[0]["upload_date"],
                     "median_age_days": med([v["age_days"] for v in new15])},
        "rest": {**summary([v["views"] for v in rest]), "from": rest[-1]["upload_date"], "to": rest[0]["upload_date"],
                 "median_age_days": med([v["age_days"] for v in rest])},
    }

    # ---------- 4. extras ----------
    ages = [v["age_days"] for v in main_v]
    views = [v["views"] for v in main_v]
    top = sorted(main_v, key=lambda v: -v["views"])
    by_year = {}
    for v in main_v:
        by_year.setdefault(v["upload_date"][:4], []).append(v["views"])
    young = [v for v in main_v if v["age_days"] <= 60]
    sp = [v["views"] for v in main_v if v["has_sponsor"]]
    nsp = [v["views"] for v in main_v if not v["has_sponsor"]]
    out["extras"] = {
        "spearman_age_vs_views": spearman(ages, views),
        "spearman_duration_vs_views": spearman([v["duration_s"] for v in main_v], views),
        "spearman_views_vs_comment_rate": spearman(views, [v["comment_rate_per_1k"] for v in main_v]),
        "median_views_by_upload_year": {y: summary(vs) for y, vs in sorted(by_year.items())},
        "top5": [{k: v[k] for k in ("title", "views", "upload_date", "age_days", "topic")} for v in top[:5]],
        "bottom5": [{k: v[k] for k in ("title", "views", "upload_date", "age_days", "topic")} for v in top[-5:]],
        "top5_share_of_main_views_pct": round(100 * sum(v["views"] for v in top[:5]) / sum(views), 1),
        "films_over_10M": sum(v > 10_000_000 for v in views),
        "films_under_4M": sum(v < 4_000_000 for v in views),
        "films_under_60_days_old": [{k: v[k] for k in ("title", "views", "age_days", "views_per_day")} for v in young],
        "highest_comment_rate": [{k: v[k] for k in ("title", "comment_rate_per_1k", "comments", "topic")}
                                 for v in sorted(main_v, key=lambda v: -v["comment_rate_per_1k"])[:5]],
        "highest_like_rate": [{k: v[k] for k in ("title", "like_rate_pct", "topic")}
                              for v in sorted(main_v, key=lambda v: -v["like_rate_pct"])[:5]],
        "sponsor": {"n_with": len(sp), "n_without": len(nsp), "median_with": med(sp), "median_without": med(nsp)},
        "reuploads": [{k: v[k] for k in ("title", "views")} for v in main_v if v["is_reupload"]],
        "title_differs_from_channel_listing": [{"id": v["id"], "watch_page_title": v["title"], "listing_title": v["listing_title"]}
                                               for v in videos if v["listing_title"] and v["listing_title"] != v["title"]],
        "longest_gap_days_main": max(gaps_main),
    }
    out["videos"] = videos

    os.makedirs(os.path.join(root, "data"), exist_ok=True)
    p = os.path.join(root, "data", "channel.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print("wrote", p)


if __name__ == "__main__":
    main()
