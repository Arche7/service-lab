"""Local training API. Does not book appointments or store requests."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from urllib.parse import urlsplit
from booking import Decision, check, connect


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        # Deliberately omit URL parameters and request bodies from logs.
        pass

    def reply(self, result):
        data = json.dumps({"reason": result.reason}).encode()
        self.send_response(result.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        print(f"method={self.command} status={result.status} reason={result.reason}", flush=True)

    def do_GET(self):
        if urlsplit(self.path).path == "/health":
            return self.reply(Decision(200, "ok"))
        self.reply(Decision(404, "route"))

    def do_POST(self):
        if urlsplit(self.path).path != "/check":
            return self.reply(Decision(404, "route"))
        if self.headers.get_content_type() != "application/json":
            return self.reply(Decision(415, "media"))
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2048:
                raise ValueError
            body = json.loads(self.rfile.read(length))
        except (ValueError, RecursionError):
            return self.reply(Decision(400, "json"))
        self.reply(check(self.server.db, body))


def make_server(host="127.0.0.1", port=8080):
    server = HTTPServer((host, port), Handler)
    server.db = connect(same_thread=False)  # HTTPServer processes requests serially.
    return server


if __name__ == "__main__":
    with make_server(os.getenv("HOST", "127.0.0.1")) as server:
        server.serve_forever()
