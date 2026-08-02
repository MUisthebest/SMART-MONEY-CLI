"""
Agent streaming test — the runner's HTTP observability surface replaces stderr.
Verifies SSE broadcast and NDJSON push both carry the full event sequence.
"""

from __future__ import annotations

import json
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from cli_anything_smartmoney.agent import AgentRunner, BUILTIN_PLAYBOOKS
from cli_anything_smartmoney.agent.stream import SseStreamServer, HttpPostSink, MultiSink


class FakeAPI:
    def create_project(self, **kw):
        return {"success": True, "data": {"id": "p1"}}

    def add_project_contribution(self, project_id, amount, note=None):
        return {"success": True, "data": {"id": "c1"}}

    def list_project_contributions(self, project_id):
        return {"success": True, "data": [{"id": "c1"}]}

    def get_project_contribution_summary(self, project_id):
        return {"success": True, "data": {}}

    def get_project_detail(self, project_id):
        return {"success": True, "data": {"id": "p1"}}


def test_sse_and_ndjson_carry_full_event_sequence(tmp_path):
    sse = SseStreamServer(port=0)  # ephemeral loopback port
    events: list[dict] = []

    def subscribe():
        resp = urllib.request.urlopen(sse.url, timeout=10)
        for line in resp:
            if line.startswith(b"data: "):
                ev = json.loads(line[6:].decode())
                events.append(ev)
                if ev["type"] == "run_end":
                    break

    sub = threading.Thread(target=subscribe)
    sub.start()
    time.sleep(0.3)  # let the subscriber connect

    posted: list[dict] = []

    class Collector(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            posted.append(json.loads(self.rfile.read(n)))
            self.send_response(204)
            self.end_headers()

    col = ThreadingHTTPServer(("127.0.0.1", 0), Collector)
    threading.Thread(target=col.serve_forever, daemon=True).start()
    post = HttpPostSink(f"http://127.0.0.1:{col.server_address[1]}/ingest")

    result = AgentRunner(FakeAPI(), out_root=tmp_path, sink=MultiSink(sse, post)).run(
        BUILTIN_PLAYBOOKS["project-lifecycle"],
        params={"name": "Quỹ Tết", "target": "5000000", "deadline": "2027-01-15"},
    )
    sub.join(timeout=10)
    time.sleep(0.3)  # let the post worker drain

    assert result["status"] == "SUCCESS"
    types = [e["type"] for e in events]
    assert types[0] == "run_start" and types[-1] == "run_end"
    assert "step_start" in types and "step_end" in types
    assert len(posted) == len(events)  # both transports saw the same events
    assert post.errors == 0
