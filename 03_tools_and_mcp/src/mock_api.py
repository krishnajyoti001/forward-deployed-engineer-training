"""A stand-in for the customer's booking system: a tiny local web API with synthetic data."""

import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

DATA = Path(__file__).resolve().parent.parent / "data" / "bookings.json"


@contextmanager
def booking_api():
    """Serve the API on a free local port. Yields (base_url, refund_requests)."""
    data = json.loads(DATA.read_text(encoding="utf-8"))
    refund_requests: list[dict] = []  # lives only for this run

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep the console for the agent's output
            pass

        def _send(self, status: int, body: dict):
            payload = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            url = urlsplit(self.path)
            query = {key: values[0] for key, values in parse_qs(url.query).items()}
            if url.path.startswith("/bookings/"):
                booking = data["bookings"].get(url.path.removeprefix("/bookings/"))
                return self._send(200, booking) if booking else self._send(404, {"error": "not found"})
            if url.path == "/stock":
                count = data["stock"].get(query.get("date"), {}).get(query.get("item"))
                if count is None:
                    return self._send(404, {"error": "no stock record for that item and date"})
                return self._send(200, {"available": count})
            self._send(404, {"error": "unknown path"})

        def do_POST(self):
            if self.path != "/refund-requests":
                return self._send(404, {"error": "unknown path"})
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            refund_requests.append(request)
            self._send(201, {"status": "waiting for Dana", "request_number": len(refund_requests)})

    # Port 0 asks the system for any free port. 127.0.0.1 keeps it on this machine.
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    # A short poll interval makes shutdown() return quickly.
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", refund_requests
    finally:
        server.shutdown()
        server.server_close()
