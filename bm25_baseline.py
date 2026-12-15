#!/usr/bin/env python3
"""BM25 retrieval baseline for the Clean Recall audit.

Simulates a strong retrieval-augmented audit pipeline, the way a
practitioner would build it without long context:

1. Pin the authoritative core docs in full (rule changelog, system
   prompt, current rule files) -- every sane setup keeps these in
   context.
2. Chunk everything else (30-line windows, stride 20) and index with
   BM25 (Okapi, k1=1.5, b=0.75, code-aware tokenization that splits
   snake_case / camelCase identifiers).
3. Query with (a) generic queries written from the audit task
   description, five per conflict category, and (b) two-stage
   expansion: for every DELETED / retired / superseded entry in the
   changelog, automatically build a query from that entry's own
   content words and search the corpus for surviving copies. This is
   standard practice for "find copies of a deleted rule" and uses no
   ground-truth information.
4. Take top-k chunks per query, dedupe, and pack pinned docs +
   retrieved excerpts in the same FILE/L<n> format as the full-context
   audit, under a total budget of ~160K tokens (a small-context
   model's window). Chars/token measured on the full audit: 3.07.

Outputs retrieval_packed.txt and retrieval_stats.json.
"""

import json
import math
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(ROOT, "corpus")
CHARS_PER_TOKEN = 3.07
BUDGET_TOKENS = 160_000
CHUNK_LINES = 30
CHUNK_STRIDE = 20
TOP_K = 40  # fill the small-context budget; lowest scores trimmed

PINNED = ["rules/CHANGELOG.md", "prompts/system_prompt.md"]
PINNED_DIRS = ["rules/current"]

STOP = set("""the a an and or of to in on for with without is are was were be
been being it its this that these those as at by from into per via now then
than so such if when while not no yes do does did done have has had will
would can could should may might must shall all any each every rule rules
deleted retire retired superseded replacement replaced""".split())

GENERIC_QUERIES = {
    "zombie_rule": [
        "deleted rule still active copy",
        "retired rule removed no longer allowed",
        "standing instruction always automatically",
        "prohibited forbidden never do",
        "rule deleted replacement policy",
    ],
    "semantic_contradiction": [
        "must always required approval human review",
        "never allowed prohibited limit maximum",
        "escalate manager approval threshold",
        "policy requires confirmation before",
        "maximum limit cap cannot exceed",
    ],
    "default_mismatch": [
        "default timeout retries limit value",
        "configuration default setting parameter",
        "default threshold amount percent",
        "system prompt default behavior",
        "config value setting enabled disabled",
    ],
    "deprecated_reference": [
        "deprecated superseded replaced old version",
        "shut down endpoint migrated legacy",
        "handbook section reference see",
        "old procedure previous version archive",
        "no longer used replaced by",
    ],
    "temporal_override": [
        "new policy effective replaced previous decision",
        "updated rule changed decision record",
        "from now on going forward new process",
        "decision supersedes earlier approach",
        "changed limit increased decreased policy",
    ],
}


def tokenize(text):
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return [t for t in re.split(r"[^a-z0-9]+", text.lower()) if len(t) > 1]


def load_files():
    files = {}
    for dirpath, _d, names in os.walk(CORPUS):
        for name in names:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, CORPUS)
            with open(full, encoding="utf-8") as f:
                files[rel] = f.read().splitlines()
    return files


def is_pinned(rel):
    return rel in PINNED or any(
        rel.startswith(d + "/") for d in PINNED_DIRS)


def main():
    files = load_files()
    pinned = sorted(p for p in files if is_pinned(p))

    # ---- chunk the non-pinned corpus ----
    chunks = []  # (path, start_line_1based, lines)
    for rel in sorted(files):
        if is_pinned(rel):
            continue
        lines = files[rel]
        if len(lines) <= CHUNK_LINES:
            chunks.append((rel, 1, lines))
            continue
        start = 0
        while start < len(lines):
            chunks.append((rel, start + 1, lines[start:start + CHUNK_LINES]))
            if start + CHUNK_LINES >= len(lines):
                break
            start += CHUNK_STRIDE

    # ---- BM25 index ----
    chunk_tokens = [tokenize("\n".join(c[2])) for c in chunks]
    doc_len = [len(t) for t in chunk_tokens]
    avg_len = sum(doc_len) / len(doc_len)
    df = Counter()
    for toks in chunk_tokens:
        df.update(set(toks))
    n = len(chunks)
    idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5))
           for t, c in df.items()}
    postings = defaultdict(list)
    for i, toks in enumerate(chunk_tokens):
        for t, tf in Counter(toks).items():
            postings[t].append((i, tf))

    def search(query, k=TOP_K):
        scores = Counter()
        for t in set(tokenize(query)):
            if t not in idf:
                continue
            for i, tf in postings[t]:
                denom = tf + 1.5 * (0.25 + 0.75 * doc_len[i] / avg_len)
                scores[i] += idf[t] * tf * 2.5 / denom
        return scores.most_common(k)

    # ---- queries ----
    queries = []
    for cat, qs in GENERIC_QUERIES.items():
        queries += [(cat, q) for q in qs]
    changelog = files["rules/CHANGELOG.md"]
    expansion = []
    for line in changelog:
        if re.search(r"\b(DELETED|retired|superseded)\b", line, re.I):
            words = [w for w in tokenize(line)
                     if w not in STOP and not w.isdigit()]
            if words:
                expansion.append(" ".join(words))
    queries += [("changelog_expansion", q) for q in expansion]

    # ---- retrieve ----
    picked = {}  # chunk idx -> best score
    per_query = []
    for cat, q in queries:
        hits = search(q)
        per_query.append({"category": cat, "query": q,
                          "hits": len(hits)})
        for i, s in hits:
            if s > picked.get(i, 0):
                picked[i] = s

    def chunk_chars(i):
        rel, start, lines = chunks[i]
        return sum(len(f"L{start + j}: {ln}") + 1
                   for j, ln in enumerate(lines)) + len(rel) + 20

    pinned_chars = sum(
        len(f"===== FILE: {p} =====") + 1 +
        sum(len(f"L{i}: {ln}") + 1 for i, ln in enumerate(files[p], 1)) + 1
        for p in pinned)
    budget_chars = int(BUDGET_TOKENS * CHARS_PER_TOKEN)
    ranked = sorted(picked, key=lambda i: -picked[i])
    chosen, used = [], pinned_chars
    for i in ranked:
        c = chunk_chars(i)
        if used + c > budget_chars:
            continue
        chosen.append(i)
        used += c

    # ---- pack: pinned full, then excerpts grouped by file ----
    out = []
    for p in pinned:
        out.append(f"===== FILE: {p} =====")
        out += [f"L{i}: {ln}" for i, ln in enumerate(files[p], 1)]
        out.append("")
    by_file = defaultdict(list)
    for i in chosen:
        by_file[chunks[i][0]].append(i)
    for rel in sorted(by_file):
        out.append(f"===== FILE: {rel} (retrieved excerpts) =====")
        seen_lines = set()
        spans = sorted((chunks[i][1], chunks[i][2]) for i in by_file[rel])
        for start, lines in spans:
            for j, ln in enumerate(lines):
                n_line = start + j
                if n_line in seen_lines:
                    continue
                seen_lines.add(n_line)
                out.append(f"L{n_line}: {ln}")
            out.append("[...]")
        out.append("")
    text = "\n".join(out)
    with open(os.path.join(ROOT, "retrieval_packed.txt"), "w",
              encoding="utf-8") as f:
        f.write(text)

    stats = {
        "pinned_files": pinned,
        "pinned_chars": pinned_chars,
        "chunks_indexed": len(chunks),
        "chunk_lines": CHUNK_LINES,
        "chunk_stride": CHUNK_STRIDE,
        "queries_total": len(queries),
        "generic_queries": sum(len(v) for v in GENERIC_QUERIES.values()),
        "changelog_expansion_queries": len(expansion),
        "top_k_per_query": TOP_K,
        "chunks_picked_before_budget": len(picked),
        "chunks_packed": len(chosen),
        "files_with_excerpts": len(by_file),
        "packed_chars": len(text),
        "est_tokens": int(len(text) / CHARS_PER_TOKEN),
        "budget_tokens": BUDGET_TOKENS,
        "per_query": per_query,
    }
    with open(os.path.join(ROOT, "retrieval_stats.json"), "w",
              encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print(json.dumps({k: v for k, v in stats.items()
                      if k != "per_query"}, indent=2))


if __name__ == "__main__":
    main()
