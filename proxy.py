from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request
import json
import os

def load_env(path=".env"):
    if not os.path.exists(path):
        return

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())

load_env()

PORTKEY_GATEWAY = "https://portkeygateway.perficient.com/v1/messages"
PORTKEY_API_KEY = os.environ.get("PORTKEY_API_KEY")
PORT = 3000


def validate_config():
    if not PORTKEY_API_KEY:
        raise RuntimeError(
            "Falta PORTKEY_API_KEY. Agrega la variable en el archivo .env con el formato: PORTKEY_API_KEY=tu_valor"
        )


class ProxyHandler(BaseHTTPRequestHandler):

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors_headers()
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        req = urllib.request.Request(
            PORTKEY_GATEWAY,
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-portkey-api-key": PORTKEY_API_KEY,
                "x-portkey-provider": "anthropic",
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req) as resp:
                data = resp.read()
                self.send_response(200)
                self._cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            print(f"  ERROR {e.code}: {data.decode('utf-8')}")
            self.send_response(e.code)
            self._cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, anthropic-version")

    def log_message(self, format, *args):
        print(f"  {args[0]} {args[1]}")


if __name__ == "__main__":
    try:
        validate_config()
        server = HTTPServer(("localhost", PORT), ProxyHandler)
        print(f"Proxy corriendo en http://localhost:{PORT}")
        print("Presiona Ctrl+C para detener\n")
        server.serve_forever()
    except RuntimeError as e:
        print(f"Error de configuración: {e}")
