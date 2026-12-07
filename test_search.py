import json, threading, urllib.request
from http.server import ThreadingHTTPServer
from jobfeed.feed import load, search, fresher_feed, is_fresher

JOBS = load("data/jobs.json")

def test_search_city_alias_and_query():
    res = search(JOBS, city="bangalore", role_contains="ANALYST")
    assert res and all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in res)

def test_search_newest_first_and_fresher_only():
    res = search(JOBS)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)
    assert all(is_fresher(j) for j in res)
    assert len(search(JOBS, fresher_only=False)) > len(res)

def test_feed_keeps_fresher_post_that_shares_key_with_senior_post():
    senior = {"company": "A", "title": "Dev", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-01", "url": "u/1"}
    fresher = dict(senior, experience="Fresher", posted_on="2026-11-02", url="u/2")
    assert len(fresher_feed([senior, fresher])) == 1

def test_http_endpoint():
    from jobfeed.server import Handler
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{srv.server_port}/jobs?city=Pune&q=analyst"
        body = json.load(urllib.request.urlopen(url))
        assert body == search(JOBS, city="Pune", role_contains="analyst")
    finally:
        srv.shutdown()
