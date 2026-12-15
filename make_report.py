#!/usr/bin/env python3
"""Regenerate report.html from results/audit-full-context.json."""
import html, json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
full = json.load(open(os.path.join(ROOT, "results/audit-full-context.json")))
sev = {"critical": "#c0392b", "high": "#e67e22", "medium": "#b7950b", "low": "#2471a3"}
cards = []
for i, f in enumerate(full, 1):
    ev = "".join(
        f'<div><code>{html.escape(e["path"])}:{e["line"]}</code>'
        f'<blockquote>{html.escape(e["quote"])}</blockquote></div>'
        for e in f["evidence"])
    cards.append(
        f'<article><b style="color:{sev.get(f["severity"], "#555")}">'
        f'{html.escape(f["severity"])}</b> <code>{html.escape(f["type"])}</code> #{i}'
        f'<h3>{html.escape(f["summary"])}</h3>{ev}'
        f'<p>{html.escape(f["why_conflict"])}</p></article>')
out = ("<!DOCTYPE html><html lang=en><head><meta charset=utf-8>"
       "<title>Clean Recall audit report</title><style>"
       "body{font-family:system-ui;max-width:960px;margin:auto;padding:32px 20px}"
       "article{border:1px solid #dde3e8;border-radius:12px;padding:18px;margin:14px 0}"
       "blockquote{background:#f4f6f8;border-left:3px solid #c9d4dd;margin:6px 0 12px;"
       "padding:10px 14px;font-family:monospace;font-size:13px;overflow-wrap:anywhere}"
       "</style></head><body><h1>Clean Recall</h1>"
       "<p>20/20 planted conflicts, 0 false positives, 44/44 quotes exact "
       "(full context, 1,185,056 tokens) vs 18/20 retrieval baseline. "
       "Synthetic testbed; see README for honest caveats including the "
       "~272s disconnect record (5 attempts, 1 usable).</p>"
       + "".join(cards) + "</body></html>")
open(os.path.join(ROOT, "report.html"), "w").write(out)
print("wrote report.html", len(full), "findings")
