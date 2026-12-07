"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first. Standard library only.

Run:  python -m jobfeed.server          (PORT env var, default 8000)
Extra params: fresher_only=false to include experienced posts.
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
JOBS = load(str(DATA))

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.rstrip("/") == "/health":
            return self._send(200, {"ok": True})
        if url.path.rstrip("/") != "/jobs":
            return self._send(404, {"error": "not found; try GET /jobs?city=Pune&q=analyst"})
        p = {k: v[-1] for k, v in parse_qs(url.query).items()}
        fresher_only = p.get("fresher_only", "true").lower() not in ("false", "0", "no")
        self._send(200, search(JOBS, city=p.get("city"), role_contains=p.get("q"), fresher_only=fresher_only))

def main():
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://0.0.0.0:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    main()
