# NOTES
- **Broke 1:** `min_years` took the *last* number, so "0-2 yrs" read as 2 and "1-3 years" as 3. Freshers dropped out. Now it takes `min()`.
- **Broke 2:** `normalize_city` looked up aliases case-sensitively ("bangalore" hit, "Bangalore" missed). Now it lower-cases the key and collapses whitespace.
- **Broke 3:** `dedupe` keyed on the raw company/title/city, so "DATA ANALYST"/"pune" and `?utm_source=feed` copies survived. Now: same post = same company+title+normalized city (case-folded) on the same `posted_on`, **or** the same URL with utm_*/tracking params removed.
- **Hidden bug:** `fresher_feed` deduped *before* filtering, and 56 key groups hold distinct posts (different dates/experience). A fresher post could vanish behind a senior one. Now it filters first, and `posted_on` is part of the key so different posts aren't merged.
- **Added:** `search(jobs, city=None, role_contains=None, fresher_only=True)`. City matching handles aliases and ignores case, the title search ignores case, and results are newest first. `GET /jobs?city=Pune&q=analyst` uses the stdlib only (`python -m jobfeed.server`, `PORT` env). Also `fresher_only=false` and `/health`.
- **Tests:** `tests/test_feed.py` is untouched. Added `tests/test_search.py` (search, ordering, fresher-vs-senior regression, live HTTP). 7/7 pass. The feed now has 206 fresher posts.
- **Threw away:** a framework (Flask/FastAPI) since there's nothing to install. Also didn't "fix" odd data such as "Senior Software Engineer" marked Fresher, because the experience field is trusted as given. ALL-CAPS titles only appear on duplicates, so they disappear once duplicates are removed.
- **Not done:** deployment. It's a single-file server, so `python -m jobfeed.server` runs as-is on Render/Railway/Fly.
