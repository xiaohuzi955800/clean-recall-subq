#!/usr/bin/env python3
"""Verify an audit run against the corpus and the planted ground truth.

For every finding the model reported:
- check each evidence quote really exists in the cited file (exact line,
  within +/-3 lines, or anywhere in that file / corpus);
- match the finding to a planted conflict when it cites a ground-truth
  evidence location (same path, line within +/-5) or names the rule id.

Reports: planted conflicts found / missed, unmatched findings (potential
false positives), and quote-verification pass rate.

Usage: python3 verify.py [audit_raw_file]   (default audit-run1-raw.txt)
Writes verify-report.json next to this script.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(ROOT, "corpus")


def norm(text):
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def load_corpus():
    files = {}
    for dirpath, _d, filenames in os.walk(CORPUS):
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, CORPUS)
            with open(full, encoding="utf-8") as f:
                files[rel] = f.read().splitlines()
    return files


def parse_findings(raw):
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    start, end = raw.find("["), raw.rfind("]")
    if start < 0 or end < 0:
        raise ValueError("no JSON array found in audit output")
    return json.loads(raw[start:end + 1])


def check_quote(files, path, line, quote):
    """Return 'exact', 'near', 'in_file', 'in_corpus' or 'missing'."""
    q = norm(quote)
    if not q:
        return "missing"
    lines = files.get(path)
    if lines is not None and isinstance(line, int) and 1 <= line <= len(lines):
        if norm(lines[line - 1]) == q or q in norm(lines[line - 1]):
            return "exact"
        lo, hi = max(0, line - 4), min(len(lines), line + 3)
        if any(q in norm(t) for t in lines[lo:hi]):
            return "near"
    if lines is not None and any(q in norm(t) for t in lines):
        return "in_file"
    for other in files.values():
        if any(q in norm(t) for t in other):
            return "in_corpus"
    return "missing"


def main():
    raw_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        ROOT, "audit-run1-raw.txt")
    with open(raw_path, encoding="utf-8") as f:
        findings = parse_findings(f.read())
    with open(os.path.join(ROOT, "ground_truth.json"),
              encoding="utf-8") as f:
        gt = json.load(f)["conflicts"]
    files = load_corpus()

    # rule ids mentioned in ground-truth quotes, for summary matching
    for c in gt:
        ids = set()
        for ev in c["evidence"]:
            ids.update(re.findall(r"RULE-\d+", ev["quote"]))
        c["_rule_ids"] = ids

    quote_stats = {"exact": 0, "near": 0, "in_file": 0, "in_corpus": 0,
                   "missing": 0}
    matched_gt = {}      # gt id -> finding index
    unmatched = []
    for idx, finding in enumerate(findings):
        evidence = finding.get("evidence") or []
        for ev in evidence:
            status = check_quote(files, ev.get("path", ""),
                                 ev.get("line"), ev.get("quote", ""))
            quote_stats[status] += 1
            ev["_quote_status"] = status
        text = norm(finding.get("summary", "")) + " " + norm(
            finding.get("why_conflict", ""))
        # Pass 1: exact path+line. Pass 2: path+line within +/-5 (several
        # planted lines share CHANGELOG.md / system_prompt.md a few lines
        # apart, so exact matches must win). Pass 3: rule id + path overlap.
        hit = None
        for tolerance in (0, 5):
            for c in gt:
                if any(ev.get("path") == gev["path"]
                       and isinstance(ev.get("line"), int)
                       and abs(ev["line"] - gev["line"]) <= tolerance
                       for ev in evidence for gev in c["evidence"]):
                    hit = c["id"]
                    break
            if hit:
                break
        if not hit:
            for c in gt:
                gt_paths = {e["path"] for e in c["evidence"]}
                if (any(rid.lower() in text for rid in c["_rule_ids"])
                        and any(ev.get("path") in gt_paths
                                for ev in evidence)):
                    hit = c["id"]
                    break
        if hit and hit not in matched_gt:
            matched_gt[hit] = idx
        elif hit:
            finding["_duplicate_of"] = hit
        else:
            unmatched.append(idx)

    missed = [c["id"] for c in gt if c["id"] not in matched_gt]
    total_quotes = sum(quote_stats.values())
    verified = total_quotes - quote_stats["missing"]
    report = {
        "findings_reported": len(findings),
        "planted_total": len(gt),
        "planted_found": len(matched_gt),
        "planted_missed": missed,
        "matched": {k: v for k, v in sorted(matched_gt.items())},
        "unmatched_findings": unmatched,
        "quote_stats": quote_stats,
        "quote_pass_rate": round(verified / total_quotes, 4)
        if total_quotes else None,
    }
    with open(os.path.join(ROOT, "verify-report.json"), "w",
              encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    print("\n--- unmatched findings (potential false positives) ---")
    for idx in unmatched:
        fnd = findings[idx]
        print(f"[{idx}] {fnd.get('type')} / {fnd.get('severity')}: "
              f"{fnd.get('summary')}")
    print("\n--- missed planted conflicts ---")
    for c in gt:
        if c["id"] in missed:
            print(f"{c['id']} {c['type']}: {c['summary']}")


if __name__ == "__main__":
    main()
