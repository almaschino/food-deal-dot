"""Run a local dashboard with: python dashboard.py [database-path]."""

import json
import sys
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from food_deal import add_deal, connect, get_preferences, list_deals, set_business, set_preferences

HTML = Path(__file__).with_name("index.html").read_text(encoding="utf-8")


def handler(db_path):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, content_type="application/json"):
            data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            route = urlparse(self.path)
            if route.path == "/":
                return self.reply(200, HTML, "text/html")
            with closing(connect(db_path)) as db:
                if route.path == "/api/deals":
                    return self.reply(200, list_deals(db, parse_qs(route.query).get("expired") == ["1"]))
                if route.path == "/api/preferences":
                    return self.reply(200, get_preferences(db))
            self.reply(404, {"error": "Not found"})

        def do_POST(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length > 100000:
                    raise ValueError("Request too large")
                data = json.loads(self.rfile.read(length))
                with closing(connect(db_path)) as db:
                    if self.path == "/api/deals":
                        return self.reply(201, {"id": add_deal(db, data)})
                    if self.path == "/api/preferences":
                        set_preferences(db, data)
                        return self.reply(200, get_preferences(db))
                    if self.path == "/api/businesses":
                        set_business(db, data.get("name"), data.get("disposition"))
                        return self.reply(200, get_preferences(db))
                self.reply(404, {"error": "Not found"})
            except (ValueError, TypeError, KeyError) as exc:
                self.reply(400, {"error": str(exc)})

    return Handler


if __name__ == "__main__":
    db_path = sys.argv[1] if len(sys.argv) > 1 else "food-deals.sqlite3"
    server = ThreadingHTTPServer(("127.0.0.1", 8765), handler(db_path))
    print("Food Deal Bot dashboard: http://127.0.0.1:8765")
    server.serve_forever()
