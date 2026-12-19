#!/usr/bin/env python3
"""
Run the app on your own computer, with no AWS account.

    python tools/local_demo.py          then open http://localhost:8000

WHAT IS REAL: the safety filter, the emergency check, the nuskhe library, the card
building and the whole web page. This is the same backend/lambda_function.py that
runs on Lambda.

WHAT IS FAKE: the Bedrock call. There is no AWS here, so a simple keyword matcher
stands in for the AI when picking which nuskhe fit. On real AWS, Nova Lite does this
and understands the question far better.

The voice-note tab needs real AWS (Transcribe and S3) and will say so.

This is a development tool. It is not part of the deployed architecture.
"""
import json
import os
import sys
import types
from http.server import BaseHTTPRequestHandler, HTTPServer

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get("PORT", "8000"))

# --- stub boto3 so the Lambda code imports without AWS -----------------------
_b = types.ModuleType("boto3")
_b.client = lambda *a, **k: None
_b.resource = lambda *a, **k: None
sys.modules["boto3"] = _b
_bc = types.ModuleType("botocore")
_cfg = types.ModuleType("botocore.config")


class _Config:
    def __init__(self, *a, **k):
        pass


_cfg.Config = _Config
_bc.config = _cfg
sys.modules["botocore"] = _bc
sys.modules["botocore.config"] = _cfg

sys.path.insert(0, os.path.join(ROOT, "backend"))
import lambda_function as app  # noqa: E402


# --- stand in for Bedrock ----------------------------------------------------
def fake_model(system_text, user_text, max_tokens=700):
    """Score each nuskha by how many of its keywords appear in the question."""
    catalog = json.loads(system_text[system_text.index("CATALOG:") + 8:])
    words = user_text.lower()
    scored = []
    for item in catalog:
        hits = sum(1 for k in item.get("helps_with", []) if k.lower() in words)
        if hits:
            scored.append((hits, item["id"]))
    scored.sort(reverse=True)
    ids = [i for _, i in scored[:4]]
    reply = ("Beta, yeh lo - ghar ka nuskha. Aaram karo aur garam rakho."
             if ids else "Beta, Dadi ko samajh nahi aaya. Thoda aur batao.")
    return json.dumps({"reply": reply, "ids": ids})


app.call_model = fake_model

NEEDS_AWS = {"upload_url", "start_transcribe", "check_transcribe", "save_card"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
            page = f.read()
        # point the page at this server instead of a Lambda Function URL
        page = page.replace('const API_URL = "";', 'const API_URL = "/api";')
        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api":
            self.send_error(404)
            return
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8")
        action = json.loads(raw or "{}").get("action", "")
        if action in NEEDS_AWS:
            result = {"statusCode": 400, "body": json.dumps(
                {"error": "This part needs real AWS (Transcribe, S3, DynamoDB). "
                          "Deploy it to try the voice notes."})}
        else:
            print("  ask: %s" % json.loads(raw or "{}").get("text", "")[:60])
            result = app.lambda_handler({"body": raw}, None)
        body = result["body"].encode("utf-8")
        self.send_response(result["statusCode"])
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Dadi Ke Nuskhe - local demo (no AWS)")
    print("%d nuskhe loaded" % len(app.BASE_LIBRARY))
    print("\n   open http://localhost:%d\n" % PORT)
    print("The AI matching is a keyword stand-in. Everything else is the real code.")
    print("Press Ctrl+C to stop.\n")
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
