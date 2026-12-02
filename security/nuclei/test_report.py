"""Tests for report.py. Run with: python3 -m pytest security/nuclei

The results below are made-up examples in Nuclei's output format, not real scan results.
"""
from report import summarize, to_markdown

FAKE_RESULTS = [
    {"template-id": "fg-security-headers", "matcher-name": "missing-hsts", "host": "https://example.test",
     "matched-at": "https://example.test/", "info": {"name": "Missing header", "severity": "medium"}},
    # same finding reported twice -> should appear once
    {"template-id": "fg-security-headers", "matcher-name": "missing-hsts", "host": "https://example.test",
     "matched-at": "https://example.test/", "info": {"name": "Missing header", "severity": "medium"}},
    {"template-id": "CVE-2099-0001", "host": "https://example.test", "matched-at": "https://example.test/x",
     "info": {"name": "Example CVE", "severity": "high", "classification": {"cve-id": ["cve-2099-0001"]}}},
    {"template-id": "fg-unsigned-event-accepted", "host": "https://example.test",
     "matched-at": "https://example.test/api/integrations/simulator/events",
     "info": {"name": "Unsigned event accepted", "severity": "critical"}},
    {"template-id": "tech-detect", "matcher-name": "angular", "host": "https://example.test",
     "info": {"name": "Tech detection", "severity": "info"}},
]


def test_duplicates_removed():
    rows = summarize(FAKE_RESULTS, kev=set())
    assert len(rows) == 4


def test_kev_goes_first_then_severity():
    rows = summarize(FAKE_RESULTS, kev={"CVE-2099-0001"})
    assert rows[0]["template"] == "CVE-2099-0001"       # high, but in KEV
    assert rows[1]["severity"] == "critical"


def test_report_hides_info_results():
    report = to_markdown(summarize(FAKE_RESULTS, kev=set()))
    assert "tech-detect" not in report
    assert "1 info-level results" in report
    assert "missing-hsts" in report
