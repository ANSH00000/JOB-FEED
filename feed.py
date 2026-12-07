"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid", "ref", "source"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def canonical_url(url):
    """Lower-case scheme/host, drop utm_* and other tracking params, the fragment and a trailing slash."""
    if not url:
        return None
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def _norm(s):
    return " ".join((s or "").split()).casefold()

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring case and
    city aliases) posted on the same day, or the same URL once tracking params are removed."""
    seen, out = set(), []
    for j in jobs:
        keys = {("post", _norm(j.get("company")), _norm(j.get("title")),
                 normalize_city(j.get("city")), j.get("posted_on"))}
        url = canonical_url(j.get("url"))
        if url:
            keys.add(("url", url))
        if not keys & seen:
            out.append(j)
        seen |= keys
    return out

def fresher_feed(jobs):
    # Filter first, so a fresher post is never dropped as a "duplicate" of a senior one.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned posts, optionally filtered by city (aliases/case ignored) and a title substring,
    sorted newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        q = _norm(role_contains)
        pool = [j for j in pool if q in _norm(j.get("title"))]
    return sorted(pool, key=lambda j: j.get("posted_on") or "", reverse=True)
