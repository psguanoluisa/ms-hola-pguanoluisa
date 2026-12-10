import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from urllib.parse import urlsplit


CHAO_URL = os.environ.get(
    "CHAO_URL", "http://ms-chao-pguanoluisa:8000"
).rstrip("/")


class HolaHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path != "/hola":
            self.send_error(404, "Ruta no encontrada")
            return

        try:
            with urlopen(f"{CHAO_URL}/", timeout=5) as response:
                status = response.status
                content_type = response.headers.get(
                    "Content-Type", "text/plain; charset=utf-8"
                )
                body = response.read()
        except HTTPError as error:
            status = error.code
            content_type = error.headers.get(
                "Content-Type", "text/plain; charset=utf-8"
            )
            body = error.read()
        except URLError as error:
            status = 502
            content_type = "text/plain; charset=utf-8"
            body = f"No se pudo contactar al servicio Chao: {error.reason}".encode(
                "utf-8"
            )

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HolaHandler)
    print(f"Servicio Hola disponible en http://localhost:{port}/hola")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
