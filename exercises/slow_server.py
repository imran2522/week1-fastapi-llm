import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(float(self.path.rsplit("/", 1)[-1] or 0))
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Slow server on http://127.0.0.1:8001  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8001), Handler).serve_forever()