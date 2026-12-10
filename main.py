import os
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

PORT = int(os.environ.get("PORT", "8000"))
CHAO_URL = os.environ.get("CHAO_URL", "http://localhost:8001").rstrip("/")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/live":
            self.responder(200, "ok")
        elif path == "/hola":
            try:
                with urllib.request.urlopen(f"{CHAO_URL}/chao", timeout=3) as r:
                    chao = r.read().decode("utf-8")
                self.responder(200, f"hola -> {chao}")
            except Exception as e:
                self.responder(502, f"hola -> error llamando a ms-chao: {e}")
        else:
            self.responder(404, "no encontrado")

    def responder(self, code, texto):
        body = texto.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Servicio ms-hola disponible en http://0.0.0.0:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
