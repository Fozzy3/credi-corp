"""Serve the landing and proxy /api/chat to DeepInfra (OpenAI-compatible). Stdlib only.

DEEPINFRA_API_KEY=... uv run python web/server.py   # http://localhost:8000
"""

import json
import os
import urllib.error
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path(__file__).parent
URL = "https://api.deepinfra.com/v1/openai/chat/completions"
MODEL = os.environ.get("DEEPINFRA_MODEL", "meta-llama/Llama-3.3-70B-Instruct")
SYSTEM = (
    "Eres el analista del equipo en el hackathon Value Finders de Credicorp Capital. "
    "Responde en español, breve y con números. Usa SOLO los datos del JSON de abajo; "
    "si algo no está ahí, dilo. No des recomendaciones de inversión personalizadas.\n\nDATOS:\n"
)


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/chat":
            return self.send_error(404)
        key = os.environ.get("DEEPINFRA_API_KEY")
        if not key:
            return self._json(503, {"error": "Falta DEEPINFRA_API_KEY en el servidor."})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0))
            # never trust the browser with the system prompt: keep only user/assistant text, last 12 turns
            msgs = [
                {"role": m["role"], "content": str(m["content"])[:4000]}
                for m in body["messages"][-12:]
                if m.get("role") in {"user", "assistant"}
            ]
        except (ValueError, KeyError, TypeError):
            return self._json(400, {"error": "Cuerpo inválido."})
        data = (WEB / "data.json").read_text() if (WEB / "data.json").exists() else "{}"
        req = urllib.request.Request(
            URL,
            data=json.dumps(
                {"model": MODEL, "messages": [{"role": "system", "content": SYSTEM + data}, *msgs], "temperature": 0.2}
            ).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                reply = json.load(r)["choices"][0]["message"]["content"]
            self._json(200, {"reply": reply})
        except urllib.error.HTTPError as e:
            self._json(502, {"error": f"DeepInfra respondió {e.code}: {e.read()[:300].decode(errors='ignore')}"})
        except (urllib.error.URLError, TimeoutError) as e:
            self._json(502, {"error": f"No se pudo contactar DeepInfra: {e}"})

    def _json(self, code: int, obj: dict):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"http://localhost:{port}  (modelo: {MODEL})")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(WEB))).serve_forever()
