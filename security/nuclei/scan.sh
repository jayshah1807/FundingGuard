#!/usr/bin/env bash
# Usage:
#   ./scan.sh          scan the live site (skips templates tagged "local")
#   ./scan.sh local    scan the local preview at 127.0.0.1:8088 with all templates
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results

if [ "${1:-}" = "local" ]; then
  TARGET="http://127.0.0.1:8088"
  EXCLUDE=""
else
  TARGET="https://fundingguard.onrender.com"
  EXCLUDE="-etags local"   # never create prototypes on the live demo
fi

echo "Target: $TARGET"

# 1. check my templates are valid
nuclei -validate -t templates/

# 2. my FundingGuard templates
nuclei -u "$TARGET" -t templates/ $EXCLUDE -jsonl -o results/custom.jsonl -silent || true

# 3. community templates (misconfigurations, exposed files, TLS), slow rate, nothing intrusive
nuclei -u "$TARGET" -tags misconfig,exposure,ssl -etags dos,fuzz,intrusive,bruteforce \
  -rl 5 -jsonl -o results/community.jsonl -silent || true

cat results/custom.jsonl results/community.jsonl > results/all.jsonl 2>/dev/null || true

# 4. turn the results into a readable report
python3 report.py results/all.jsonl > results/report.md
echo "Report written to results/report.md"
