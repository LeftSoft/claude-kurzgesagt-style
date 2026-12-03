# Kurzgesagt – In a Nutshell: channel measurement

Source: yt-dlp metadata for the channel's latest 60 uploads, fetched 2026-12-03.
Tool: `tools/channel_stats.py` (topic labels in `tools/topic_labels.py`). Every number below is in `data/channel.json`.
Views are a single snapshot. Older videos have had more time to collect views. Samples are small, so a pattern with fewer than 5 videos is an anecdote.

## 1. Basics
- Subscribers: **25.8M**.
- The 60 uploads span **2024-06-25 to 2026-12-01** (889 days, 29.2 months).
- **56 main films** and **4 non-main items**. Non-main means under 240 s or an announcement: "We Made A New Channel!" 2.27M, "We Made A New Journal" 0.34M, "This Game Took Us Two Years To Make" 0.72M, and the 213-second "You Will Only Like Half of This Video" 5.91M.
- Main films: median **7.11M** views, mean 8.40M, min 3.12M, max 24.6M. Median duration is **775 s (12.9 min)**. One outlier is the 63-minute "All Of Human History In One Hour".
- Non-main items: median 1.49M views.
- Pace: **1.92 main films per month**. The median gap is **14 days**, and the most common gap is 7 days (17 times). Films per year: 16 in 2024 (from late June), 24 in 2025, 16 in 2026. The longest pause was 62 days.
- **46 of 56 main films came out on a Tuesday.**
- A median film gets about 0.28 views per subscriber (7.11M / 25.8M). Median like rate is 3.2%, and the median is 1.4 comments per 1,000 views.

## 2. Topics (56 main films, one hand label each, reason stored in JSON)
| group | n | median views | min (floor) | max |
|---|---|---|---|---|
| body & health | 15 | 6.94M | 3.71M | 21.5M |
| space & physics | 12 | 9.33M | 4.61M | 11.8M |
| drugs | 6 | 8.34M | 4.73M | 14.7M |
| history & civilization | 5 | 6.18M | 3.83M | 14.9M |
| society & countries | 5 | 6.40M | 4.69M | 16.0M |
| nature & animals | 5 | 6.51M | 5.41M | 9.01M |
| technology & AI | 3 | 12.96M | 11.54M | 24.6M |
| mind & brain | 3 | 3.75M | 3.12M | 8.96M |
| other | 2 | 7.59M | 5.78M | 9.39M |

- **Most crowded group:** body & health, with 15 films (26.8% of main films). It also has a low floor: 3.71M, which is second-lowest.
- **Safest group (highest floor, n ≥ 3):** technology & AI. All 3 AI films beat 11.5M, but n=3. Among groups with at least 5 films, nature & animals has the highest floor (5.41M, n=5). Space & physics is the large group with the most dependable median (9.33M, n=12).
- **Weakest group:** mind & brain, with a median of 3.75M. It holds 2 of the channel's 5 lowest-viewed films (n=3).
- **Body & health, one person's story vs "how the body works":** the 2 films told through one person's cancer story ("This Woman Cured Her Cancer…" 21.5M and Philipp Dettmer's "How I Survived Late-Stage Cancer" 9.04M) have a median of **15.3M**. The other 13 have a median of **5.98M**. The story films rank #1 and #5 of 15. Only n=2 (Mann-Whitney p=0.11), so this is suggestive, not proven.

## 3. Titles (main films)
Median title length is 7 words and 40 characters (range 3–12 words). Longer titles do slightly better, but the correlation is weak and not significant (Spearman rho=0.15, p=0.28). Titles of 8+ words have a median of 8.87M (n=21). Titles of 1–3 words have a median of 6.06M (n=6), and none of those passed 7.2M.

| pattern | n with | median with | median without | ratio | p (MWU) |
|---|---|---|---|---|---|
| "you/your" | 13 | 6.18M | 8.83M | 0.70 | 0.027 |
| news-like "subject did X" (past tense / Just / Finally) | 7 | 9.78M | 6.94M | 1.41 | 0.09 |
| question mark | 9 | 6.80M | 7.14M | 0.95 | 0.74 |
| digit | 2 | 7.26M | 7.11M | 1.02 | — |
| ALL CAPS word | 3 | 7.20M | 7.09M | 1.01 | — |
| "X Is Insane/Weird/Over…" | 8 | 6.13M | 8.03M | 0.76 | 0.17 |
| word "Insane" anywhere | 5 | 4.81M | 7.14M | 0.67 | 0.68 |
| "we/our/us" | 7 | 9.39M | 7.09M | 1.32 | 0.85 |
| superlative (Most/Dumbest/Scariest…) | 5 | 8.83M | 7.09M | 1.25 | 0.98 |

**Newest 15 vs the rest.** The newest 15 run from 2026-03-10 to 2026-12-01, with a median age of 121 days and a median of 8.83M views. The other 41 have a median age of 590 days and a median of 6.80M views. The newer films are already ahead.
- **News-like statements** are the biggest win in the new period: 3 titles, median **21.5M**, vs 7.08M for the rest (p=0.004). Those 3 titles are "AI Just Crossed the Terrifying Line", "This Woman Cured Her Cancer…" and "We Finally Know More About Humanity's First Civilization". In the older period the same pattern only gives 1.14×.
- **"you/your" loses in both periods:** 0.42× in the newest 15 (n=3) and 0.91× in the rest (n=10).
- **ALL CAPS** worked twice in the older period (SOUTH KOREA IS OVER 16.0M, Alcohol is AMAZING 7.20M). "GERMANY IS OVER" in 2026 got 5.31M, but it drew the second-highest comment rate.
- **Questions, digits and ALL CAPS show no measurable effect.** Digits (n=2) and ALL CAPS (n=3) are too rare to judge.

## 4. Other findings
- **Age does not predict views.** Spearman age vs views: rho=0.19, p=0.17, n=56. Most views arrive early: Neptune had 4.98M in its first 2 days, and the AI film had 24.6M at 59 days. By upload year, the 2024 median is 9.44M, 2025 is 6.29M (the weakest year) and 2026 is 8.03M.
- **Longer films get somewhat more views:** rho=0.30, p=0.03.
- **Hits are spread out:** 14 of 56 films passed 10M, and the top 5 account for only 19.5% of main-film views. The floor is high: only 5 films are under 4M, and none is under 3.1M.
- **Comment magnets are a separate thing from view magnets.** The highest comment rates per 1,000 views are "You Need To Quit Weed." (6.3), "GERMANY IS OVER" (6.2), "Is The World Getting More Violent?" (5.5) and "SOUTH KOREA IS OVER" (4.7, 75k comments). Across all films, comment rate and views are slightly negatively related (rho=-0.25, p=0.07).
- **Sponsors:** 48 of 56 films have a third-party sponsor. The 8 films without one have a median of 10.5M vs 6.53M. This comparison is confounded: films without a sponsor are often "important" topics or promote the channel's own products.
- **Two re-uploads** are marked "(Updated Version)": Ozempic 7.22M and Exercise 5.98M.
- **The newest film's title differs between two pages.** On the watch page it is "Something Is Very Wrong Inside Neptune"; the channel listing shows "…Deeply Wrong…". This is consistent with a title A/B test or a rename, but a single snapshot cannot tell which.
