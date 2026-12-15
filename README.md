# Clean Recall — you deleted the rule. Did your agent?

Long-running agents accumulate memory notes, rule files, decision records,
code, configs, prompts and runbooks. Rules get deleted in a changelog — but
copies survive in code, tool definitions and old notes, still steering
behavior. **Clean Recall audits the agent's entire library in one
long-context request** (SubQ Savant) and reports every place the materials
contradict each other or a dead rule is still alive, with verbatim evidence
quotes from both sides of each conflict.

Conflict types: `zombie_rule` (deleted but still live),
`semantic_contradiction`, `default_mismatch`, `deprecated_reference`,
`temporal_override`.

## Does it need long context? We measured.

Some conflicts are invisible unless both sides are in the window at the
same time. To test that honestly, we built a BM25 retrieval
baseline (one configuration, described in full below) and ran both on the same testbed: a **synthetic** agent
library of 647 files (memory, rules with a deletion changelog, decision
records, code, configs, prompts, runbooks, logs) for a fictional agent,
with 20 planted conflicts across the five types. Ground truth is known,
and every finding is checked by script: evidence quotes must match the
cited file and line verbatim (`verify.py`).

**Full-context audit.** The entire library (1,185,056 prompt tokens) goes
into one Savant request (`subq-savant-1.4`).
Result, on this synthetic testbed and in the 1 usable run out of 5
full-context attempts (see reliability caveat below): **20/20 planted
conflicts found, 0 false positives, 44/44 evidence quotes exact**
(44 quotes, not 44 conflicts) (`results/audit-full-context.json`,
`results/verify-report-run3.json`).

**Retrieval baseline.** One BM25 retrieval configuration
(`bm25_baseline.py`); this compares against that configuration only,
not against retrieval methods in general:

- Authoritative core documents pinned in full: rule changelog, system
  prompt, all current rule files.
- Everything else chunked (30-line windows, stride 20), BM25-indexed
  (Okapi k1=1.5, b=0.75, code-aware tokenization).
- 25 generic queries from the audit task (five per category) plus
  two-stage expansion: for every DELETED / retired / superseded changelog
  entry, a query built automatically from that entry's own words.
- Top-40 chunks per query, deduplicated, ~160K-token budget (123,344
  prompt tokens actual), same audit prompt and output format.

Result: **18/20 found, 0 false positives, 40/40 quotes exact**
(`results/audit-retrieval-baseline.json`).

The two misses are the interesting part — in both, retrieval delivered
one side of the conflict and never surfaced the other. They are
**retrieval recall failures**, diagnosed line by line:

- **C3**: the escalation rule (pinned) says incidents affecting more than
  50 customers escalate immediately; the incident runbook says they are
  batched hourly. `runbooks/incident.md:24` was never retrieved.
- **T2**: a decision record requires PII masking in logs, overriding the
  old full-payload practice; the logger still logs full payloads.
  `code/logger.py:103` was never retrieved.

Retrieval covered 40 of 43 ground-truth evidence lines; the missing
lines are exactly the misses. A conflict whose other half is not in the
window cannot be reported, however good the model is. Keyword search
finds what you already know to ask about; the surviving copy of a deleted
rule, or the runbook that quietly disagrees, often shares no distinctive
vocabulary with the query.

## Honest caveats

- **Synthetic testbed.** All 647 files are generated
  (`generate_corpus.py`, fixed seed); no real memory or private data is
  used anywhere. Planted conflicts carry rule IDs and explicit deletion
  records, which helps both methods. Real libraries are messier, and
  20/20 here (synthetic, 1 usable run of 5 attempts) is not a promise
  about yours; real-world generalization is unverified.
- **The BM25 baseline found 18/20 on about a tenth of the tokens**
  (123,344 vs 1,185,056 prompt/input tokens, ~9.6x fewer; token counts
  are prompt tokens for the single audit request, excluding retries).
  What full context bought here is the last two: recall completeness on
  this benchmark — not proven superiority over retrieval in general, and
  not an efficiency win. An
  auditor that silently misses 10% of conflicts, with no signal about
  which ones, is a different product from one that reads everything.
- **Request reliability is the real risk, and we measured it.** Five
  full-context attempts at ~1.185M prompt tokens: one returned with
  reasoning exhausting the output budget (193s, empty content), three
  were dropped by the server at ~272s (272s, 272s, 273s), and one
  completed in 261s — just under the drop boundary — producing the
  usable audit above. That is **5 attempts, 1 usable result**; stability
  of findings across repeats is therefore unmeasured. The CLI ships with
  **automatic retry** (default 3 attempts, exponential backoff on
  disconnects / timeouts / HTTP 429 / 5xx) so a dropped request is
  retried instead of silently lost; note a dropped request may still
  have been processed server-side, so check usage before raising
  `--attempts`. Full attempt history: `results/comparison.json`.
- `max_tokens` must cover reasoning (~13K tokens measured) plus the JSON
  answer; the CLI defaults to 20000.

## Run it

```bash
export SUBQ_API_KEY=...          # your SubQ key; never commit it
python3 clean_recall.py audit corpus/ --dry-run   # pack + stats, no API call
python3 clean_recall.py audit corpus/ --out findings.json
python3 verify.py findings.json  # score against the planted ground truth
python3 bm25_baseline.py         # rebuild the retrieval baseline input
python3 generate_corpus.py       # regenerate the synthetic corpus (fixed seed)
```

Point `clean_recall.py audit` at any directory of agent files to audit a
real library the same way; `verify.py` is specific to this testbed's
ground truth.

## Layout

- `clean_recall.py` — pack + one-request Savant audit, automatic retry
- `prompts/audit_prompt.txt` — the audit prompt (evidence rules, output schema)
- `corpus/` — the synthetic 647-file agent library (fictional "Atlas")
- `ground_truth.json` — the 20 planted conflicts (answer key, never packed)
- `results/` — full-context and retrieval findings, verification reports,
  `comparison.json` with the complete attempt history
- `report.html` — self-contained visual report of the findings
- `verify.py`, `bm25_baseline.py`, `pack.py`, `generate_corpus.py`

Built with SubQ Savant for the Contextmaxxing competition
(Best Agent Workflow). #BuiltWithSavant
