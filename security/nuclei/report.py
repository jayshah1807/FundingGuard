"""Turn Nuclei JSONL output into a markdown report.

- removes duplicate results
- sorts by severity
- marks CVEs that are in the CISA Known Exploited Vulnerabilities (KEV) list,
  because those should be fixed first even if the severity is not "critical"

Usage: python3 report.py results/all.jsonl > results/report.md
"""
import json
import sys
import urllib.request

KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def load_results(path):
    results = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                results.append(json.loads(line))
    return results


def load_kev():
    """Return the set of CVE ids in CISA KEV, or an empty set if the download fails."""
    try:
        with urllib.request.urlopen(KEV_URL, timeout=30) as r:
            data = json.load(r)
        return {v["cveID"] for v in data["vulnerabilities"]}
    except Exception as e:
        print(f"warning: could not download KEV list ({e})", file=sys.stderr)
        return set()


def summarize(results, kev):
    seen = set()
    rows = []
    for r in results:
        info = r.get("info", {})
        key = (r.get("template-id"), r.get("matcher-name", ""), r.get("host"))
        if key in seen:
            continue
        seen.add(key)

        cves = (info.get("classification") or {}).get("cve-id") or []
        cves = [c.upper() for c in cves]
        rows.append({
            "severity": info.get("severity", "unknown"),
            "name": info.get("name", r.get("template-id")),
            "check": r.get("matcher-name", ""),
            "url": r.get("matched-at", r.get("host", "")),
            "template": r.get("template-id"),
            "in_kev": any(c in kev for c in cves),
        })

    # KEV first, then by severity
    rows.sort(key=lambda x: (not x["in_kev"], SEVERITY_ORDER.get(x["severity"], 5)))
    return rows


def to_markdown(rows):
    lines = ["# Nuclei scan report", ""]
    counts = {}
    for row in rows:
        counts[row["severity"]] = counts.get(row["severity"], 0) + 1
    lines.append("Findings: " + ", ".join(f"{s} {counts[s]}" for s in sorted(counts, key=lambda s: SEVERITY_ORDER.get(s, 5))))
    lines.append("")

    to_fix = [r for r in rows if r["severity"] != "info"]
    if not to_fix:
        lines.append("No findings above info level.")
    else:
        lines.append("| Severity | Finding | Where | KEV |")
        lines.append("|---|---|---|---|")
        for r in to_fix:
            name = f"{r['name']} ({r['check']})" if r["check"] else r["name"]
            lines.append(f"| {r['severity']} | {name} | {r['url']} | {'yes' if r['in_kev'] else ''} |")

    info_count = len(rows) - len(to_fix)
    if info_count:
        lines += ["", f"{info_count} info-level results (technology detection etc.) not listed."]
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 report.py results.jsonl")
    print(to_markdown(summarize(load_results(sys.argv[1]), load_kev())))
