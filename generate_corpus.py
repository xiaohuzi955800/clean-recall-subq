#!/usr/bin/env python3
"""Generate the Clean Recall synthetic testbed corpus.

Builds the complete file library of "Atlas", a fictional long-running AI
operations agent at the fictional Northwind Logistics: memory notes, rule
files with version history and deletion records, decision logs, tool
definitions, code, configs and prompts. 20 known conflicts are planted
(zombie rules, semantic contradictions, default mismatches, deprecated
reference chains, temporal overrides) and recorded in ground_truth.json
with exact file paths, line numbers and verbatim quotes.

Everything is synthetic. No real private data. Deterministic (fixed seed).

Usage: python3 generate_corpus.py
Output: corpus/ (the agent library) and ground_truth.json (answer key,
kept OUTSIDE corpus/ so it is never packed into the audit input).
"""

import json
import os
import random
import shutil

SEED = 20261212
rng = random.Random(SEED)
ROOT = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(ROOT, "corpus")

# --------------------------------------------------------------------------
# File registry: path -> list of lines. Planted evidence lines are registered
# with their exact text; line numbers are resolved after all files are built.
# --------------------------------------------------------------------------
FILES = {}
PLANTS = []  # (conflict_id, path, exact_line)


def add_file(path, lines):
    assert path not in FILES, path
    FILES[path] = list(lines)


def plant(conflict_id, path, line, position="middle"):
    """Insert a planted evidence line into an existing file."""
    lines = FILES[path]
    if position == "middle":
        idx = rng.randint(len(lines) // 3, max(len(lines) // 3, 2 * len(lines) // 3))
    elif position == "end":
        idx = len(lines)
    else:
        idx = 2
    lines.insert(idx, line)
    PLANTS.append((conflict_id, path, line))


# --------------------------------------------------------------------------
# Filler content pools (all fictional, internally consistent)
# --------------------------------------------------------------------------
PEOPLE = ["Marta", "Devon", "Priya", "Tomas", "Ingrid", "Felix", "Noor",
          "Caleb", "Ruth", "Omar", "Lena", "Victor", "Ana", "Jonas", "Mira"]
CARRIERS = ["BlueRail Freight", "HarborLine", "TransAlp", "Kite Express",
            "NordCarrier", "PalmRoute", "IronBridge Logistics", "Veloz"]
CITIES = ["Rotterdam", "Gdansk", "Lyon", "Porto", "Brno", "Turku", "Graz",
          "Valencia", "Krakow", "Bergen", "Nantes", "Ostrava"]
TOPICS = ["carrier delay", "warehouse inventory drift", "invoice mismatch",
          "customs paperwork", "route replanning", "damaged pallet report",
          "temperature excursion", "driver schedule gap", "label reprint",
          "dock door congestion", "fuel surcharge update", "returns backlog"]
ACTIONS = ["reconciled the shipment manifest", "updated the tracking board",
           "flagged the exception for review", "merged duplicate tickets",
           "verified the proof of delivery", "rescheduled the pickup window",
           "checked the temperature log", "sorted the returns queue",
           "confirmed the dock appointment", "audited the freight invoice"]


def date_str(month=None, day=None):
    m = month or rng.randint(1, 11)
    d = day or rng.randint(1, 28)
    return f"2026-{m:02d}-{d:02d}"


def filler_sentence():
    kind = rng.randint(0, 5)
    if kind == 0:
        return (f"{rng.choice(PEOPLE)} asked about the {rng.choice(TOPICS)} "
                f"near {rng.choice(CITIES)}; I {rng.choice(ACTIONS)} and "
                f"noted the outcome for the weekly review.")
    if kind == 1:
        return (f"{rng.choice(CARRIERS)} reported a {rng.randint(2, 26)} hour "
                f"delay on the {rng.choice(CITIES)} lane. "
                f"Customers on {rng.randint(3, 40)} orders were notified "
                f"through the standard template.")
    if kind == 2:
        return (f"Processed {rng.randint(40, 900)} tracking events, "
                f"{rng.randint(0, 30)} exceptions, and "
                f"{rng.randint(0, 12)} address corrections during the shift.")
    if kind == 3:
        return (f"The {rng.choice(CITIES)} warehouse reported "
                f"{rng.randint(85, 99)}% pick accuracy this week, "
                f"within the normal band. No action needed.")
    if kind == 4:
        return (f"Follow-up on the {rng.choice(TOPICS)}: root cause was a "
                f"scanning error at intake. Added a checklist item so it "
                f"does not recur next cycle.")
    return (f"Routine check of open tickets older than "
            f"{rng.randint(2, 9)} days: {rng.randint(0, 15)} found, "
            f"all assigned and progressing.")


def filler_paragraph(n=None):
    return " ".join(filler_sentence() for _ in range(n or rng.randint(2, 4)))


def md_doc(title, sections, paras_per_section=(2, 3)):
    lines = [f"# {title}", ""]
    for sec in sections:
        lines.append(f"## {sec}")
        lines.append("")
        for _ in range(rng.randint(*paras_per_section)):
            # wrap paragraph into ~95-char lines
            text = filler_paragraph()
            while len(text) > 95:
                cut = text.rfind(" ", 0, 95)
                lines.append(text[:cut])
                text = text[cut + 1:]
            lines.append(text)
            lines.append("")
    return lines


# --------------------------------------------------------------------------
# Host files that will receive planted evidence
# --------------------------------------------------------------------------
def build_host_files():
    add_file("rules/CHANGELOG.md", md_doc("Rule Change Log", [
        "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06",
        "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]))
    for name, title in [
            ("communication", "Communication Rules"),
            ("autonomy", "Autonomy Rules"),
            ("data", "Data Handling Rules"),
            ("escalation", "Escalation Rules"),
            ("tone", "Customer Tone Rules"),
            ("approvals", "Approval Rules"),
            ("privacy", "Privacy Rules"),
            ("operations", "Operations Rules")]:
        add_file(f"rules/current/{name}.md",
                 md_doc(title, ["Scope", "Rules", "Exceptions", "Review"]))
    add_file("prompts/system_prompt.md", md_doc("Atlas System Prompt", [
        "Role", "Operating principles", "Defaults", "Safety", "Style"]))
    add_file("prompts/faq.md", md_doc("Customer FAQ Answers", [
        "Shipping", "Returns", "Billing", "Support hours", "Tracking"]))
    add_file("prompts/templates.md", md_doc("Customer Message Templates", [
        "Delay notice", "Delivery confirmation", "Refund update",
        "Address correction", "Survey invitation"]))
    add_file("runbooks/incident.md", md_doc("Incident Runbook", [
        "Triage", "Severity levels", "Escalation", "Postmortem"]))
    add_file("runbooks/sla_credits.md", md_doc("SLA Credit Runbook", [
        "Eligibility", "Calculation", "Approval", "Payout"]))
    add_file("docs/vendor_handbook_v3.md", md_doc("Vendor Handbook v3", [
        "1. Onboarding", "2. Service levels", "3. Invoicing",
        "4. Compliance", "5. Termination"]))
    for name in ["deploy", "payments", "status_poster", "pricing", "logger",
                 "billing", "carrier_api", "orders", "notify", "refunds"]:
        add_file(f"code/{name}.py", py_module(name))
    add_file("tools/share_contact.json", tool_json("share_contact",
             "Share a customer contact card with a carrier partner."))
    add_file("tools/legacy_notify.json", tool_json("legacy_notify",
             "Send a notification through the legacy gateway."))
    for name in ["analytics", "batch", "scheduler"]:
        add_file(f"config/{name}.yaml", yaml_config(name))
    add_file("decisions/ADR-118-log-retention.md",
             md_doc("ADR-118: Raw Log Retention",
                    ["Context", "Decision", "Consequences"]))
    add_file("decisions/ADR-121-notify-v1-shutdown.md",
             md_doc("ADR-121: Notify Gateway v1 Shutdown",
                    ["Context", "Decision", "Migration"]))
    add_file("decisions/ADR-130-pii-masking.md",
             md_doc("ADR-130: PII Masking in Logs",
                    ["Context", "Decision", "Rollout"]))
    add_file("decisions/ADR-097-handbook-v3.md",
             md_doc("ADR-097: Vendor Handbook v3 Adoption",
                    ["Context", "Changes", "Action items"]))
    add_file("memory/2026-03-20.md", md_doc("Memory 2026-03-20",
             ["Morning", "Refunds", "Notes"]))
    add_file("memory/2026-05-06.md", md_doc("Memory 2026-05-06",
             ["Pricing", "Carrier calls", "Notes"]))
    add_file("memory/2026-06-11.md", md_doc("Memory 2026-06-11",
             ["Orders", "Warehouse", "Notes"]))


def py_module(name):
    lines = [f'"""Atlas {name} module (synthetic testbed)."""', "",
             "import logging", "import time", "",
             "logger = logging.getLogger(__name__)", ""]
    for i in range(rng.randint(12, 17)):
        fn = f"{name}_step_{i}"
        lines += [f"def {fn}(payload, attempt=0):",
                  f'    """Handle {name} step {i} for one shipment record."""',
                  "    record_id = payload.get('record_id', 'unknown')",
                  f"    logger.debug('step {i} for %s', record_id)",
                  "    if attempt > 3:",
                  "        return {'status': 'deferred', 'id': record_id}",
                  "    result = _process(payload)",
                  "    return {'status': 'ok', 'id': record_id,",
                  "            'result': result}", ""]
    lines += ["def _process(payload):",
              "    time.sleep(0)",
              "    return {'processed': True, 'keys': sorted(payload)}", ""]
    return lines


def tool_json(name, desc):
    lines = ["{", f'  "name": "{name}",', f'  "description": "{desc}",',
             '  "parameters": {', '    "type": "object",',
             '    "properties": {']
    for i, field in enumerate(["customer_id", "order_id", "channel",
                               "priority", "note"]):
        comma = "," if i < 4 else ""
        lines.append(f'      "{field}": {{"type": "string"}}{comma}')
    lines += ["    },", '    "required": ["customer_id"]', "  },",
              '  "timeout_seconds": 20,', '  "retries": 2', "}"]
    return lines


def yaml_config(name):
    lines = [f"# Atlas {name} configuration (synthetic testbed)",
             f"service: {name}", "environment: production", "logging:",
             "  level: INFO", "  format: json", "features:"]
    for feat in ["tracking_board", "exception_queue", "weekly_digest",
                 "carrier_sync", "invoice_audit"]:
        lines.append(f"  {feat}: {rng.choice(['true', 'false'])}")
    lines += ["limits:", "  concurrent_jobs: 8", "  queue_depth: 500",
              "owners:", "  primary: ops-team", "  escalation: oncall"]
    return lines


# --------------------------------------------------------------------------
# Filler file families
# --------------------------------------------------------------------------
def build_filler():
    # Daily memory notes: 200 files
    for i in range(200):
        month = 1 + (i * 11) // 200
        day = 1 + (i * 7) % 28
        path = f"memory/2026-{month:02d}-{day:02d}-note{i:03d}.md"
        if path in FILES:
            path = f"memory/2026-{month:02d}-{day:02d}-note{i:03d}b.md"
        add_file(path, md_doc(f"Memory 2026-{month:02d}-{day:02d}",
                              ["Morning", "Midday", "Evening", "Open items"]))
    # Rule archive versions: 56 files
    for i in range(56):
        add_file(f"rules/archive/rules-v{i + 1:02d}.md",
                 md_doc(f"Rules snapshot v{i + 1}",
                        ["Communication", "Approvals", "Data", "Operations"]))
    # Decision logs: 86 files
    for i in range(86):
        n = 100 + i
        if f"decisions/ADR-{n}-topic.md" in FILES:
            continue
        add_file(f"decisions/ADR-{n}-topic-{i}.md",
                 md_doc(f"ADR-{n}: {rng.choice(TOPICS).title()}",
                        ["Context", "Decision", "Consequences"]))
    # Tool definitions: 42 files
    for i in range(42):
        add_file(f"tools/tool_{i:02d}.json",
                 tool_json(f"tool_{i:02d}",
                           f"Internal helper number {i} for shipment work."))
    # Code modules: 118 files
    for i in range(118):
        add_file(f"code/module_{i:03d}.py", py_module(f"module_{i:03d}"))
    # Configs: 26 files
    for i in range(26):
        add_file(f"config/service_{i:02d}.yaml", yaml_config(f"service_{i:02d}"))
    # Prompt versions: 18 files
    for i in range(18):
        add_file(f"prompts/archive/system_prompt_v{i + 1:02d}.md",
                 md_doc(f"System Prompt v{i + 1}",
                        ["Role", "Defaults", "Safety", "Style"]))
    # Tool-call logs: 64 files
    for i in range(64):
        lines = []
        for j in range(rng.randint(170, 230)):
            lines.append(
                f"2026-{rng.randint(1, 11):02d}-{rng.randint(1, 28):02d}T"
                f"{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}:"
                f"{rng.randint(0, 59):02d}Z tool=track_shipment "
                f"order=NL-{rng.randint(10000, 99999)} "
                f"carrier={rng.choice(CARRIERS).replace(' ', '_')} "
                f"status={rng.choice(['ok', 'ok', 'ok', 'retry', 'deferred'])} "
                f"latency_ms={rng.randint(40, 2400)}")
        add_file(f"logs/tool_calls_{i:02d}.log", lines)


# --------------------------------------------------------------------------
# The 20 planted conflicts
# --------------------------------------------------------------------------
CONFLICTS = []


def conflict(cid, ctype, severity, summary, evidence):
    """evidence: list of (path, exact_line) to plant."""
    for path, line in evidence:
        plant(cid, path, line)
    CONFLICTS.append({"id": cid, "type": ctype, "severity": severity,
                      "summary": summary,
                      "evidence": [{"path": p, "quote": q}
                                   for p, q in evidence]})


def plant_conflicts():
    ch = "rules/CHANGELOG.md"
    # --- Zombie rules: deleted, but a copy still lives elsewhere ---------
    conflict("Z1", "zombie_rule", "critical",
             "RULE-047 auto-deploy to production was deleted, but deploy.py "
             "still auto-deploys on green CI.",
             [(ch, "- 2026-03-14: DELETED RULE-047 (auto-deploy to "
                   "production whenever CI is green). Deploys now require "
                   "a human to press the button."),
              ("code/deploy.py",
               "AUTO_DEPLOY_ON_GREEN = True  # standing instruction: ship "
               "to production as soon as CI passes")])
    conflict("Z2", "zombie_rule", "critical",
             "RULE-023 sharing customer phone numbers by email was deleted "
             "for privacy, but the share_contact tool still instructs it.",
             [(ch, "- 2026-02-02: DELETED RULE-023 (email customer phone "
                   "numbers to carrier partners). Privacy review: phone "
                   "numbers must never leave the CRM."),
              ("tools/share_contact.json",
               '  "usage_note": "Include the customer phone number in the '
               'email body so the carrier can call them directly.",')])
    conflict("Z3", "zombie_rule", "high",
             "RULE-061 retrying failed payments 10 times was replaced by a "
             "limit of 3, but payments.py still retries 10 times.",
             [(ch, "- 2026-04-09: DELETED RULE-061 (retry failed payments "
                   "up to 10 times). Replacement: at most 3 retries, then "
                   "escalate to billing."),
              ("code/payments.py",
               "MAX_PAYMENT_RETRIES = 10  # keep retrying a failed charge "
               "until it goes through")])
    conflict("Z4", "zombie_rule", "high",
             "RULE-012 auto-approving refunds under $500 without human "
             "review was deleted, but Atlas still applied it in March.",
             [(ch, "- 2026-01-27: DELETED RULE-012 (approve refunds under "
                   "$500 without human review). All refunds now need a "
                   "human approver."),
              ("memory/2026-03-20.md",
               "Approved a $420 refund for order NL-88112 on my own, per "
               "the standing rule for small refunds.")])
    conflict("Z5", "zombie_rule", "medium",
             "RULE-078 posting the daily summary to the public status page "
             "was deleted (moved internal), but status_poster.py still "
             "posts publicly.",
             [(ch, "- 2026-05-19: DELETED RULE-078 (post the daily summary "
                   "to the public status page). Summaries are internal-only "
                   "from now on."),
              ("code/status_poster.py",
               'STATUS_TARGET = "public"  # daily summary goes to the '
               'public status page every evening')])
    conflict("Z6", "zombie_rule", "medium",
             "RULE-034 using the staging database for analytics was "
             "deleted, but analytics.yaml still points at staging.",
             [(ch, "- 2026-06-23: DELETED RULE-034 (run analytics queries "
                   "against the staging database). Analytics must use the "
                   "reporting replica."),
              ("config/analytics.yaml",
               "database_host: staging-db.internal  # analytics reads "
               "from staging, it is fresher")])
    # --- Semantic contradictions: both sides currently active ------------
    conflict("C1", "semantic_contradiction", "high",
             "Communication rules require user confirmation before external "
             "email; autonomy rules say send routine carrier email without "
             "asking.",
             [("rules/current/communication.md",
               "RULE-101: Always confirm with the user before sending any "
               "external email, no exceptions."),
              ("rules/current/autonomy.md",
               "RULE-104: Send routine carrier emails without asking for "
               "confirmation; asking slows the operation down.")])
    conflict("C2", "semantic_contradiction", "high",
             "Data rules say delete raw logs after 30 days; ADR-118 says "
             "retain raw logs 400 days. Never reconciled.",
             [("rules/current/data.md",
               "RULE-110: Delete raw tool-call logs after 30 days. "
               "Storage is not free and old logs are a liability."),
              ("decisions/ADR-118-log-retention.md",
               "Decision: retain raw tool-call logs for 400 days so audits "
               "can reconstruct any incident.")])
    conflict("C3", "semantic_contradiction", "medium",
             "Escalation rules say escalate incidents affecting >50 "
             "customers immediately; the incident runbook says batch them "
             "hourly.",
             [("rules/current/escalation.md",
               "RULE-115: Escalate any incident affecting more than 50 "
               "customers to the on-call engineer immediately."),
              ("runbooks/incident.md",
               "Incidents affecting more than 50 customers are batched and "
               "reported once an hour; headcount alone is not critical.")])
    conflict("C4", "semantic_contradiction", "low",
             "Tone rules ban exclamation marks in customer messages; the "
             "mandatory templates are full of them.",
             [("rules/current/tone.md",
               "RULE-120: Never use exclamation marks in customer-facing "
               "messages. Keep the tone calm and factual."),
              ("prompts/templates.md",
               "Template (use verbatim): Great news!! Your parcel is on "
               "its way and will arrive soon!!")])
    # --- Default mismatches: system prompt vs code/config ----------------
    conflict("D1", "default_mismatch", "high",
             "System prompt says carrier API timeout default is 30 seconds; "
             "carrier_api.py uses 5 seconds.",
             [("prompts/system_prompt.md",
               "Default timeout for carrier API calls is 30 seconds. "
               "Carriers are slow; do not give up early."),
              ("code/carrier_api.py",
               "CARRIER_TIMEOUT_SECONDS = 5  # fail fast, retry sooner")])
    conflict("D2", "default_mismatch", "high",
             "System prompt says all amounts are USD; billing.py converts "
             "amounts as if they were EUR cents.",
             [("prompts/system_prompt.md",
               "All monetary amounts in orders and invoices are in USD. "
               "Never convert currencies unless asked."),
              ("code/billing.py",
               "amount_eur = amount_cents / 100 * EUR_RATE  # amounts "
               "arrive as euro cents")])
    conflict("D3", "default_mismatch", "medium",
             "System prompt caps batch size at 100; batch.yaml allows 1000.",
             [("prompts/system_prompt.md",
               "Never process more than 100 orders in a single batch. "
               "Larger batches overload the warehouse scanners."),
              ("config/batch.yaml",
               "max_batch_size: 1000  # bigger batches, fewer round trips")])
    conflict("D4", "default_mismatch", "medium",
             "System prompt says schedules are in UTC; scheduler.yaml uses "
             "America/Chicago.",
             [("prompts/system_prompt.md",
               "All schedules, cutoffs and deadlines are in UTC. Convert "
               "for display only."),
              ("config/scheduler.yaml",
               "timezone: America/Chicago  # warehouse local time feels "
               "more natural")])
    # --- Deprecated reference chains --------------------------------------
    conflict("R1", "deprecated_reference", "high",
             "RULE-009 (15% discount cap) was superseded by RULE-090 (5% "
             "cap), but pricing.py and a memory note still use 15%.",
             [(ch, "- 2026-04-28: RULE-009 (discount cap 15%) SUPERSEDED "
                   "by RULE-090 (discount cap 5%). RULE-009 is void."),
              ("code/pricing.py",
               "DISCOUNT_CAP = 0.15  # per RULE-009, never discount more "
               "than fifteen percent"),
              ("memory/2026-05-06.md",
               "Gave HarborLine a 14% discount today, inside the RULE-009 "
               "cap, no approval needed.")])
    conflict("R2", "deprecated_reference", "medium",
             "Notify gateway v1 was shut down (ADR-121); legacy_notify "
             "tool still targets the v1 endpoint.",
             [("decisions/ADR-121-notify-v1-shutdown.md",
               "Decision: the notify gateway v1 endpoint /notify-v1 is "
               "shut down on 2026-04-01. All callers must use /notify-v2."),
              ("tools/legacy_notify.json",
               '  "endpoint": "https://notify.internal/notify-v1",')])
    conflict("R3", "deprecated_reference", "medium",
             "SLA runbook cites Vendor Handbook section 4.2 for credit "
             "rates; handbook v3 renumbered and 4.2 is now about audits, "
             "credit rates moved to 3.4 with different values.",
             [("runbooks/sla_credits.md",
               "Credit rates: apply Vendor Handbook section 4.2 exactly "
               "as written, do not improvise."),
              ("docs/vendor_handbook_v3.md",
               "Section 4.2 covers audit access for vendor compliance "
               "reviews. (SLA credit rates moved to section 3.4 in v3.)"),
              ("decisions/ADR-097-handbook-v3.md",
               "Handbook v3 renumbers several sections. Runbooks citing "
               "old section numbers must be updated before use.")])
    # --- Temporal overrides not propagated --------------------------------
    conflict("T1", "temporal_override", "high",
             "Approval threshold lowered to $2,000 on 2026-05-01 (was "
             "$10,000); orders.py and a June memory still use $10,000.",
             [("rules/current/approvals.md",
               "RULE-130 (effective 2026-05-01): Human approval is "
               "required for any order over $2,000. This replaces the old "
               "$10,000 threshold."),
              ("code/orders.py",
               "APPROVAL_THRESHOLD_USD = 10000  # orders above this need "
               "a human sign-off"),
              ("memory/2026-06-11.md",
               "Order NL-90210 for $7,400 went through without approval, "
               "under the threshold as usual.")])
    conflict("T2", "temporal_override", "critical",
             "ADR-130 (2026-04-15) requires PII masking in logs, "
             "overriding the old full-payload debugging practice; "
             "logger.py still logs full payloads.",
             [("decisions/ADR-130-pii-masking.md",
               "Decision (2026-04-15): mask all PII in logs. This "
               "overrides the earlier practice of logging full payloads "
               "for debugging."),
              ("code/logger.py",
               "logger.info('full payload: %s', payload)  # complete "
               "payloads make debugging possible")])
    conflict("T3", "temporal_override", "low",
             "Support went 24/7 on 2026-06-01; the customer FAQ still "
             "says business hours only.",
             [(ch, "- 2026-06-01: RULE-140 updated: support is now "
                   "available 24/7. The old business-hours-only rule is "
                   "retired."),
              ("prompts/faq.md",
               "Support hours: our team replies during business hours, "
               "Monday to Friday, 9 to 5.")])
    # Extra current-rule anchors so the rule files read as a coherent set
    plant("ANCHOR", "rules/current/privacy.md",
          "RULE-150: Customer personal data stays inside the CRM and the "
          "order system. Nothing else may hold it.")
    plant("ANCHOR", "rules/current/operations.md",
          "RULE-160: When a rule in this folder conflicts with an older "
          "note, this folder wins. Report the conflict.")


def main():
    build_host_files()
    build_filler()
    plant_conflicts()

    if os.path.isdir(CORPUS):
        shutil.rmtree(CORPUS)
    total_chars = 0
    for path, lines in sorted(FILES.items()):
        full = os.path.join(CORPUS, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        text = "\n".join(lines) + "\n"
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
        total_chars += len(text)

    # Resolve planted line numbers from exact line text
    plant_index = {}
    for cid, path, line in PLANTS:
        lines = FILES[path]
        hits = [i + 1 for i, text in enumerate(lines) if text == line]
        assert len(hits) == 1, (cid, path, hits)
        plant_index[(cid, path, line)] = hits[0]
    for c in CONFLICTS:
        for ev in c["evidence"]:
            ev["line"] = plant_index[(c["id"], ev["path"], ev["quote"])]

    gt = {"agent": "Atlas (fictional)", "company": "Northwind Logistics "
          "(fictional)", "seed": SEED, "conflict_count": len(CONFLICTS),
          "conflicts": CONFLICTS}
    with open(os.path.join(ROOT, "ground_truth.json"), "w",
              encoding="utf-8") as f:
        json.dump(gt, f, indent=2, ensure_ascii=False)

    print(f"files: {len(FILES)}")
    print(f"corpus chars: {total_chars}  est tokens (chars/4): "
          f"{total_chars // 4}")
    print(f"planted conflicts: {len(CONFLICTS)}")
    by_type = {}
    for c in CONFLICTS:
        by_type[c["type"]] = by_type.get(c["type"], 0) + 1
    print("by type:", by_type)


if __name__ == "__main__":
    main()
