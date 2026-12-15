#!/usr/bin/env python3
"""Clean Recall: audit an agent's entire library in ONE long-context request.

Packs every file (path header + line numbers), prepends the audit prompt,
and sends the whole library to SubQ Savant in a single chat completion.
Findings must cite both sides of each conflict with verbatim quotes, so
every claim can be checked by script (see verify.py).

Reliability, measured not assumed: at ~1.185M prompt tokens, 5 full-context
attempts produced 2 responses and only 1 usable audit; the server dropped
connections at ~272s three times, while the successful run finished at
261s. This CLI therefore retries automatically (default 3 attempts,
exponential backoff) on disconnects, timeouts, HTTP 429 and 5xx. It does
not retry other 4xx errors. Note a dropped request may still have been
processed server-side; check your usage before raising --attempts.

Usage:
  export SUBQ_API_KEY=...            # never commit this
  python3 clean_recall.py pack corpus/ packed.txt
  python3 clean_recall.py audit corpus/ --out findings.json
  python3 clean_recall.py audit corpus/ --dry-run   # pack + stats, no API call
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

API_URL = os.environ.get("SUBQ_API_URL", "https://api.subq.ai/v1/chat/completions")
MODEL = os.environ.get("SUBQ_MODEL", "subq-savant-1.4")
ROOT = os.path.dirname(os.path.abspath(__file__))


def pack(corpus_dir):
    paths = []
    for dirpath, _d, filenames in os.walk(corpus_dir):
        for name in filenames:
            full = os.path.join(dirpath, name)
            paths.append((os.path.relpath(full, corpus_dir), full))
    paths.sort()
    chunks, total = [], 0
    for rel, full in paths:
        with open(full, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
        chunks.append(f"===== FILE: {rel} =====")
        chunks += [f"L{i}: {line}" for i, line in enumerate(lines, 1)]
        chunks.append("")
        total += len(lines)
    return "\n".join(chunks), len(paths), total


def call_savant(prompt, max_tokens, attempts, timeout):
    key = os.environ.get("SUBQ_API_KEY")
    if not key:
        sys.exit("SUBQ_API_KEY is not set (export it; never commit it).")
    body = json.dumps({"model": MODEL, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    last = None
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(API_URL, data=body, headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        started = time.time()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.load(resp)
            print(f"attempt {attempt}: ok in {time.time()-started:.0f}s "
                  f"usage={data.get('usage')}", file=sys.stderr)
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:500]
            print(f"attempt {attempt}: HTTP {e.code} after "
                  f"{time.time()-started:.0f}s: {detail}", file=sys.stderr)
            if e.code != 429 and e.code < 500:
                raise SystemExit(f"non-retryable HTTP {e.code}")
            last = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            # Includes the measured ~272s server-side disconnect.
            print(f"attempt {attempt}: connection failed after "
                  f"{time.time()-started:.0f}s: {e}", file=sys.stderr)
            last = e
        if attempt < attempts:
            wait = min(60, 5 * 2 ** (attempt - 1))
            print(f"retrying in {wait}s (attempt {attempt+1}/{attempts})",
                  file=sys.stderr)
            time.sleep(wait)
    raise SystemExit(f"all {attempts} attempts failed; last error: {last}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack"); p.add_argument("corpus"); p.add_argument("out")
    a = sub.add_parser("audit"); a.add_argument("corpus")
    a.add_argument("--out", default="findings.json")
    a.add_argument("--prompt", default=os.path.join(ROOT, "prompts", "audit_prompt.txt"))
    a.add_argument("--max-tokens", type=int, default=20000,
                   help="must cover reasoning (~13K measured) plus the JSON answer")
    a.add_argument("--attempts", type=int, default=3, help="automatic retries on disconnect/429/5xx")
    a.add_argument("--timeout", type=int, default=900)
    a.add_argument("--dry-run", action="store_true", help="pack and report stats; no API call, no cost")
    args = ap.parse_args()
    packed, nfiles, nlines = pack(args.corpus)
    print(f"files: {nfiles}  lines: {nlines}  packed chars: {len(packed)}",
          file=sys.stderr)
    if args.cmd == "pack":
        open(args.out, "w", encoding="utf-8").write(packed)
        print(f"wrote {args.out}", file=sys.stderr); return
    prompt = open(args.prompt, encoding="utf-8").read() + "\n" + packed
    if args.dry_run:
        print(f"dry run: prompt chars {len(prompt)} (~{len(prompt)/3.07:,.0f} tokens "
              f"at the measured 3.07 chars/token); no API call made.", file=sys.stderr)
        return
    content = call_savant(prompt, args.max_tokens, args.attempts, args.timeout)
    if not content:
        raise SystemExit("empty content: reasoning may have exhausted "
                         "--max-tokens; raise it and retry.")
    open(args.out, "w", encoding="utf-8").write(content)
    print(f"wrote {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
