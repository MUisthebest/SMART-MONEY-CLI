"""
HTTP streaming of agent run events — the live observability surface.

Two transports, same event schema:

  SseStreamServer  the runner HOSTS a local SSE endpoint; subscribers watch live
                       curl -N http://127.0.0.1:8765/events
                   Late subscribers get a replay of prior events, then live ones.

  HttpPostSink     the runner PUSHES each event as one NDJSON line via POST to a
                   user-supplied collector URL. Failures are counted, never
                   raised — a dead observer must not fail the run.

  MultiSink        fan out to several sinks at once.

Event shape (one JSON object per event):
  {"type": "run_start|log|step_start|step_end|run_end", "ts": iso8601, ...}

Server uses only stdlib; HttpPostSink reuses `requests` (already a dependency).
Both bind/emit to loopback / user-named URLs only — never to a URL taken from
playbook data.
"""

from __future__ import annotations

import json
import queue
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def make_event(etype: str, **payload) -> dict:
    return {"type": etype, "ts": datetime.now().isoformat(timespec="seconds"), **payload}


class StreamSink:
    """No-op base: runner calls emit() per event and close() at the end."""

    def emit(self, event: dict) -> None:  # pragma: no cover - interface
        pass

    def close(self) -> None:
        pass


class MultiSink(StreamSink):
    def __init__(self, *sinks: StreamSink):
        self.sinks = [s for s in sinks if s]

    def emit(self, event: dict) -> None:
        for s in self.sinks:
            s.emit(event)

    def close(self) -> None:
        for s in self.sinks:
            s.close()


class SseStreamServer(StreamSink):
    """Serve events as Server-Sent Events on 127.0.0.1:<port>/events."""

    REPLAY_LIMIT = 1000

    def __init__(self, port: int = 8765, host: str = "127.0.0.1"):
        self._clients: list[queue.Queue] = []
        self._replay: list[dict] = []
        self._lock = threading.Lock()
        self._closed = threading.Event()
        sink = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):  # silence default logging
                pass

            def do_GET(self):
                if self.path.rstrip("/") not in ("", "/events"):
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                q: queue.Queue = queue.Queue()
                with sink._lock:
                    backlog = list(sink._replay)
                    sink._clients.append(q)
                try:
                    for ev in backlog:
                        self._write(ev)
                    while not sink._closed.is_set():
                        try:
                            ev = q.get(timeout=1.0)
                        except queue.Empty:
                            self.wfile.write(b": keep-alive\n\n")
                            self.wfile.flush()
                            continue
                        self._write(ev)
                        if ev.get("type") == "run_end":
                            break
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    with sink._lock:
                        if q in sink._clients:
                            sink._clients.remove(q)

            def _write(self, ev: dict):
                data = json.dumps(ev, ensure_ascii=False)
                self.wfile.write(
                    f"event: {ev.get('type', 'message')}\ndata: {data}\n\n".encode("utf-8"))
                self.wfile.flush()

        self._server = ThreadingHTTPServer((host, port), _Handler)
        self.url = f"http://{host}:{self._server.server_address[1]}/events"
        self._thread = threading.Thread(
            target=self._server.serve_forever, name="sse-stream", daemon=True)
        self._thread.start()

    def emit(self, event: dict) -> None:
        with self._lock:
            self._replay.append(event)
            if len(self._replay) > self.REPLAY_LIMIT:
                self._replay.pop(0)
            for q in self._clients:
                q.put(event)

    def close(self, linger: float = 2.0) -> None:
        self._closed.wait(timeout=linger)
        self._closed.set()
        self._server.shutdown()
        self._server.server_close()


class HttpPostSink(StreamSink):
    """POST each event as NDJSON to `url` from a background worker."""

    def __init__(self, url: str, timeout: float = 5.0):
        import requests
        self.url = url
        self.timeout = timeout
        self.errors = 0
        self._session = requests.Session()
        self._q: queue.Queue = queue.Queue()
        self._stop = object()
        self._thread = threading.Thread(
            target=self._worker, name="http-post-stream", daemon=True)
        self._thread.start()

    def _worker(self):
        while True:
            item = self._q.get()
            if item is self._stop:
                return
            try:
                self._session.post(
                    self.url,
                    data=(json.dumps(item, ensure_ascii=False) + "\n").encode("utf-8"),
                    headers={"Content-Type": "application/x-ndjson"},
                    timeout=self.timeout,
                )
            except Exception:
                self.errors += 1

    def emit(self, event: dict) -> None:
        self._q.put(event)

    def close(self) -> None:
        self._q.put(self._stop)
        self._thread.join(timeout=self.timeout + 1)
