"""Gaia AI Lab - loopback-only HTTP service, Python 3 standard library."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

HOST, PORT = "127.0.0.1", 8765
OLLAMA = "http://127.0.0.1:11434"
ROOT = Path(__file__).resolve().parent
MODELS = {
    "dolphin3:8b", "dolphin-mistral:7b", "deepseek-r1:8b",
    "qwen3.5:4b", "qwen2.5-coder:7b", "gemma4:e2b",
    "llama3:8b", "mistral:7b", "phi3:mini",
    "deepseek-v4.1-flash:1214-cloud",
}
ORIGINS = {f"http://{HOST}:{PORT}", f"http://localhost:{PORT}"}

class OllamaClient:
    def request(self, path, payload=None):
        raw = json.dumps(payload).encode() if payload is not None else None
        req = Request(OLLAMA + path, data=raw, headers={"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=300) as response:
                return response.status, json.load(response)
        except HTTPError as exc:
            try:
                return exc.code, json.load(exc)
            except ValueError:
                return exc.code, {"error": "Ollama retornou um erro."}
        except (URLError, TimeoutError, OSError, ValueError):
            return 503, {"error": "Ollama indisponível. Verifique se está em execução."}

class Handler(BaseHTTPRequestHandler):
    client = OllamaClient()
    def reply(self, code, body, content_type="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def trusted_host(self):
        return self.headers.get("Host") in {f"{HOST}:{PORT}", f"localhost:{PORT}"}

    def do_GET(self):
        if not self.trusted_host():
            return self.reply(403, {"error": "Host inválido."})
        if self.path in ("/", "/index.html"):
            return self.reply(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/tags":
            status, result = self.client.request("/api/tags")
            return self.reply(status, result)
        return self.reply(404, {"error": "Rota não encontrada."})

    def do_POST(self):
        if not self.trusted_host() or self.headers.get("Origin") not in ORIGINS:
            return self.reply(403, {"error": "Origem inválida."})
        if self.path != "/api/chat":
            return self.reply(404, {"error": "Rota não encontrada."})
        try:
            if self.headers.get_content_type() != "application/json":
                raise ValueError()
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 2_000_000:
                raise ValueError()
            payload = json.loads(self.rfile.read(size))
            model = payload["model"]
            messages = payload["messages"]
            if model not in MODELS or not isinstance(messages, list) or not messages:
                raise ValueError()
            for msg in messages:
                if msg.get("role") not in ("user", "assistant") or not isinstance(msg.get("content"), str):
                    raise ValueError()
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.reply(400, {"error": "Solicitação inválida."})
        status, result = self.client.request("/api/chat", {"model": model, "messages": messages, "stream": False})
        return self.reply(status, result)

if __name__ == "__main__":
    print(f"Gaia AI Lab: http://{HOST}:{PORT}")
    with ThreadingHTTPServer((HOST, PORT), Handler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Encerrado.")
