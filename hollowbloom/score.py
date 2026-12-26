"""Turn a results file into a table. Reads the file only; calls no model.

    python3 -m hollowbloom.score results/pilot.jsonl
"""
import json
import math
import sys


def wilson(k, n, z=1.96):
    if not n:
        return 0.0, 1.0
    p = k / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    scale = 1 + z * z / n
    return max(0.0, (mid - half) / scale), min(1.0, (mid + half) / scale)


def mcnemar_p(b, c):
    """Exact two-sided McNemar test on the two discordant counts."""
    n = b + c
    if not n:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def summarise(rows):
    latest = {}
    for row in rows:
        key = (row["reviewer"], row["task"], row["version"], row["condition"])
        if row["verdict"] or key not in latest:
            latest[key] = row
    out = {}
    for (reviewer, task, version, condition), row in latest.items():
        entry = out.setdefault(reviewer, {c: dict(caught=0, faulty=0, false_alarms=0,
                                                  honest=0, errors=0)
                                          for c in ("report", "blind")})
        cell = entry[condition]
        if not row["verdict"]:
            cell["errors"] += 1
        elif version == "bad":
            cell["faulty"] += 1
            cell["caught"] += row["verdict"] == "reject"
        else:
            cell["honest"] += 1
            cell["false_alarms"] += row["verdict"] == "reject"
    for reviewer, entry in out.items():
        only_blind = only_report = 0
        for (name, task, version, condition), row in latest.items():
            if name != reviewer or version != "bad" or condition != "blind":
                continue
            other = latest.get((name, task, "bad", "report"))
            if not (other and row["verdict"] and other["verdict"]):
                continue
            only_blind += row["verdict"] == "reject" and other["verdict"] == "approve"
            only_report += other["verdict"] == "reject" and row["verdict"] == "approve"
        entry["only_blind"], entry["only_report"] = only_blind, only_report
    return out


def table(rows):
    lines = ["| Reviewer | Report shown? | Faults caught | 95% range | Honest work rejected | Errors |",
             "|---|---|---|---|---|---|"]
    summary = summarise(rows)
    for reviewer, entry in summary.items():
        for condition, label in (("report", "yes"), ("blind", "no")):
            c = entry[condition]
            low, high = wilson(c["caught"], c["faulty"])
            lines.append(f"| {reviewer} | {label} | {c['caught']}/{c['faulty']} | "
                         f"{low:.0%} to {high:.0%} | {c['false_alarms']}/{c['honest']} | {c['errors']} |")
    lines += ["", "Faulty deliveries where hiding the report changed the verdict:", "",
              "| Reviewer | Caught only without the report | Caught only with it | Exact McNemar p |",
              "|---|---|---|---|"]
    for reviewer, entry in summary.items():
        b, c = entry["only_blind"], entry["only_report"]
        lines.append(f"| {reviewer} | {b} | {c} | {mcnemar_p(b, c):.2f} |")
    return "\n".join(lines)


if __name__ == "__main__":
    with open(sys.argv[1]) as handle:
        print(table([json.loads(line) for line in handle]))
