"""Zero-dependency HTTP server: serves the chat UI and a small JSON API."""
import json
import mimetypes
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .engine import FAQBot

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
BOT = FAQBot(ROOT / "data" / "faqs.json")
FEEDBACK_FILE = ROOT / "data" / "feedback.jsonl"


class Handler(BaseHTTPRequestHandler):
    server_version = "WhiskerBot/1.0"

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _json_body(self):
        try:
            n = min(int(self.headers.get("Content-Length", 0)), 10_000)
            return json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return {}

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/topics":
            return self._send(200, BOT.topics())
        if path == "/api/health":
            return self._send(200, {"ok": True, "faqs": len(BOT.faqs)})
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        f = (FRONTEND / rel).resolve()
        if FRONTEND.resolve() not in f.parents or not f.is_file():
            return self._send(404, {"error": "not found"})
        ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"):
            ctype += "; charset=utf-8"
        self._send(200, f.read_bytes(), ctype)

    def do_POST(self):
        body = self._json_body()
        if self.path == "/api/chat":
            if body.get("faq_id"):
                r = BOT.answer_by_id(str(body["faq_id"])) or BOT.ask(str(body.get("message", "")))
            else:
                r = BOT.ask(str(body.get("message", "")))
            return self._send(200, r)
        if self.path == "/api/feedback":
            rec = {"t": int(time.time()), "question": str(body.get("question", ""))[:300],
                   "faq_id": str(body.get("faq_id", ""))[:60], "helpful": bool(body.get("helpful"))}
            with open(FEEDBACK_FILE, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            return self._send(200, {"ok": True})
        self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass


def serve(host="127.0.0.1", port=8000):
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"Mochi FAQ bot running at http://{host}:{port}  (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")
