# 30-second demo script (screen recording or slides)

Record at 16:9. Voiceover or captions, one idea per beat. Use
`report.html` in a browser plus a terminal; frames in this folder are
fallback stills / X post images.

| Time | Visual | Caption / voiceover |
|---|---|---|
| 0-4s | Title frame `demo-1-title.png` | "You deleted the rule. Did your agent?" |
| 4-10s | Terminal: `python3 clean_recall.py audit corpus/ --dry-run` showing 647 files | "Clean Recall packs an agent's whole library — memory, rules, code, configs — 647 files." |
| 10-17s | Scroll `report.html` stats + first critical card (RULE-047 zombie deploy) | "Synthetic testbed: one 1.19M-token Savant request found 20 of 20 planted conflicts, 0 false positives — in 1 usable run of 5 attempts." |
| 17-24s | Stats frame `demo-3-comparison.png` (20/20 vs 18/20, C3/T2 recall misses) | "A BM25 retrieval baseline found 18. The 2 it missed: one half of the conflict never entered its window." |
| 24-30s | Caveats frame `demo-4-honest.png` + repo URL | "Synthetic testbed, reliability measured honestly — 5 attempts, 1 usable, so the CLI retries automatically. Link below." |

## X post draft (lin to post, 12-15)

Clean Recall: you deleted the rule — did your agent?

Synthetic test: a fictional agent's library, 647 files, 20 planted
conflicts. Full context (1.19M prompt tokens, one SubQ Savant request):
20/20 found, 0 false positives, 44/44 quotes verified verbatim — but
only 1 of 5 attempts was usable (server drops ~272s; CLI auto-retries).

BM25 retrieval baseline (123K prompt tokens): 18/20, 0 false positives.
Its 2 misses were recall failures — one side never entered the window.
Recall advantage on this benchmark, not proven general superiority.

Repo: <REPO_URL>
@subquadratic #BuiltWithSavant #contest
