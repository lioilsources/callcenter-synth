import asyncio
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from synth import llm

GOOD = {"turns": [{"speaker": "agent", "text": "Jiskra Mobil, dobrý den."},
                  {"speaker": "customer", "text": "Dobrý den, platím 500 Kč navíc."},
                  {"speaker": "agent", "text": "Podívám se."}, {"speaker": "customer", "text": "Dobře."},
                  {"speaker": "agent", "text": "Hotovo."}, {"speaker": "customer", "text": "Díky, na shledanou."}]}


class Handler(BaseHTTPRequestHandler):
    calls = 0

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert body["response_format"] == {"type": "json_object"}
        assert "chat_template_kwargs" not in body
        Handler.calls += 1
        content = "nonsense" if Handler.calls == 1 else json.dumps(GOOD, ensure_ascii=False)
        out = json.dumps({"choices": [{"finish_reason": "stop", "message": {"content": content}}],
                          "usage": {"prompt_tokens": 100, "completion_tokens": 50}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


def test_generator_retry_and_cache(tmp_path, monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("SYNTH_LLM_URL", f"http://127.0.0.1:{srv.server_port}/v1")
    gen = llm.Generator(tmp_path, concurrency=2)
    st = asyncio.run(gen.run([("c-1", "prompt")]))
    srv.shutdown()
    assert st["ok"] == 1 and st["retries"] == 1
    turns = gen.cached("c-1", "prompt")
    assert turns[1]["text"] == "Dobrý den, platím pět set Kč navíc."
    assert gen.cached("c-1", "other prompt") is None
