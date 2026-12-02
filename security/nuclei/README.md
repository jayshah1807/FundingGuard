# Nuclei scanning for FundingGuard

I use [Nuclei](https://github.com/projectdiscovery/nuclei) to check FundingGuard for vulnerabilities:
the community templates for common misconfigurations, plus four templates I wrote myself based on
FundingGuard's [threat model](../../docs/THREAT-MODEL.md).

## My templates

| Template | What it checks | Runs on |
|---|---|---|
| `fg-unauthenticated-api` | API endpoints return 401 without a login | live + local |
| `fg-unsigned-event-accepted` | the HMAC-signed event endpoint rejects requests with no signature | live + local |
| `fg-security-headers` | HSTS, CSP `frame-ancestors`, `X-Content-Type-Options` are present | live + local |
| `fg-cross-tenant-read` | one visitor workspace cannot read another's payout (IDOR) | **local only** |

`fg-cross-tenant-read` creates visitor prototypes, and the live demo only allows a limited number of
those, so it is tagged `local` and skipped on the live site. While working this out I found that the
limit never reset. See [FINDINGS.md](FINDINGS.md).

## How to run

Install Nuclei (`brew install nuclei` on macOS), then from this folder:

```sh
./scan.sh          # live site, skips "local" templates
./scan.sh local    # local preview (run `npm run preview` in the repo root first)
```

The scan validates my templates, runs them, runs community templates tagged
`misconfig,exposure,ssl` at 5 requests per second (no `dos`, `fuzz`, `intrusive` or `bruteforce`),
and writes `results/report.md`.

`report.py` removes duplicate results, hides info-level noise, and sorts findings by severity, with any
CVE on the [CISA KEV list](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) moved to the
top because those are being exploited in the wild.

To test the report script: `python3 -m pytest security/nuclei` from the repo root.

## Checking that the templates work

On an unmodified FundingGuard my templates should find nothing. To prove they can actually catch a
problem, break a control on a local branch, run `./scan.sh local`, check the template fires, then revert:

| Break this | Template that should fire |
|---|---|
| remove `and p.tenant_id=?` (and its argument) from the query in `WorkflowService.payout` | `fg-cross-tenant-read` |

If a template does not behave as expected, run it alone with `-debug` to see every request and response:

```sh
nuclei -u http://127.0.0.1:8088 -t templates/fg-cross-tenant-read.yaml -debug
```

## Scheduled scan

[`.github/workflows/nuclei-scan.yml`](../../.github/workflows/nuclei-scan.yml) runs the live scan every
Monday and saves the report as a workflow artifact.
