# 3) Second safe scenario (allowlist discipline)

**Goal:** Add `example-form` scenario; ensure non-allowlisted domains are blocked.

**Steps**
- Confirm `policy/policy.yaml` allowlist for `file://` (and your demo host).
- Add CLI branch `--name example-form`: open → fill → submit → extract_text.
- Run headful and inspect `audit.jsonl`.

**Accept:** Successful run; policy errors on non-allowlisted domains.
