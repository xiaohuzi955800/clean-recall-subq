#!/usr/bin/env python3
"""Pack the corpus into one text with file-path headers and line numbers.

Output format per file:
    ===== FILE: memory/2026-03-20.md =====
    L1: # Memory 2026-03-20
    L2: ...

Usage: python3 pack.py [corpus_dir] [output_file]
Defaults: corpus/ -> corpus_packed.txt
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def pack(corpus_dir, out_path):
    paths = []
    for dirpath, _dirnames, filenames in os.walk(corpus_dir):
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, corpus_dir)
            paths.append((rel, full))
    paths.sort()
    chunks = []
    total_lines = 0
    for rel, full in paths:
        with open(full, encoding="utf-8") as f:
            lines = f.read().splitlines()
        chunks.append(f"===== FILE: {rel} =====")
        for i, line in enumerate(lines, 1):
            chunks.append(f"L{i}: {line}")
        chunks.append("")
        total_lines += len(lines)
    text = "\n".join(chunks)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"files: {len(paths)}  lines: {total_lines}")
    print(f"packed chars: {len(text)}  est tokens (chars/4): {len(text) // 4}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    corpus = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "corpus")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        ROOT, "corpus_packed.txt")
    pack(corpus, out)
