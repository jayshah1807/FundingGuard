# Findings

## 1. Visitor prototype limit never resets (fixed in PR #21)

**Found:** while writing `fg-cross-tenant-read`, I read `PrototypeService.create()` to see how prototypes
are created and noticed the limit is `total < 100`, and `total` only ever goes up.

**Impact:** after 100 prototypes have *ever* been created, "Explore Prototype" returns 429 for everyone,
forever. The endpoint needs no login and allows 5 per minute, so someone could do this on purpose in
about 20 minutes. No data is exposed, but the public demo stops working.

**Severity:** medium (availability only, but on the public, internet-facing app).

**Fix:** [PR #21](https://github.com/jayshah1807/FundingGuard/pull/21): limit *active* prototypes to 100
(expired ones free their slot) and new prototypes to 300 per 24 hours, so storage stays bounded.

**Why I did not test it on the live site:** proving it would have used up the real limit and broken the
demo, which is the impact itself. I confirmed it in the code and with a test instead.

## 2. HSTS header may be missing on Render (to check)

Spring Security only sends `Strict-Transport-Security` when it thinks the request is HTTPS. Render ends
HTTPS before the app, so the app sees plain HTTP. `fg-security-headers` (`missing-hsts`) checks this on
every live scan.

**If confirmed:** add `server.forward-headers-strategy=framework` to `application-hosted.properties`.

**Status:** _update after the first live scan._
