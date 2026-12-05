"""Servidor local para testar a demo sem AWS além do Bedrock.

Serve a pasta site/ e responde POST /api/interpretar com o mesmo código da Lambda.
Uso: python servidor_local.py [porta]   (usa o perfil hacka do AWS CLI)
"""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

os.environ.setdefault("AWS_PROFILE", "hacka")
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
os.environ.setdefault("DEMO_KEY", "local")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "lambda"))
import handler  # noqa: E402


class Req(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(RAIZ / "site"), **k)

    def do_POST(self):
        if self.path != "/api/interpretar":
            self.send_error(404)
            return
        corpo = self.rfile.read(int(self.headers.get("content-length", 0))).decode("utf-8")
        r = handler.lambda_handler({"headers": dict(self.headers), "body": corpo}, None)
        dados = r["body"].encode("utf-8")
        self.send_response(r["statusCode"])
        for k, v in r["headers"].items():
            self.send_header(k, v)
        self.send_header("content-length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)


if __name__ == "__main__":
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"demo local em http://localhost:{porta}  (chave: {os.environ['DEMO_KEY']})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", porta), Req).serve_forever()
