"""Запуск с паролем (HTTP Basic). Переменные: SI_USER, SI_PASSWORD, SI_HOST, SI_PORT, SI_DB."""
import base64, hmac, os, sys
from http.server import ThreadingHTTPServer
from . import db
from .server import App

def _eq(a, b):
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))

class AuthApp(App):
    user = ""
    password = ""

    def _ok(self):
        h = self.headers.get("Authorization", "")
        if not h.startswith("Basic "):
            return False
        try:
            u, _, p = base64.b64decode(h[6:]).decode("utf-8").partition(":")
        except Exception:
            return False
        return _eq(u, self.user) and _eq(p, self.password)

    def _deny(self):
        body = "Нужен вход".encode("utf-8")
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Sales Intelligence"')
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._ok():
            return self._deny()
        super().do_GET()

    def do_POST(self):
        if not self._ok():
            return self._deny()
        super().do_POST()

def make_server(user, password, host="127.0.0.1", port=8000, path="si.db"):
    if not user or not password:
        raise SystemExit("Задайте SI_USER и SI_PASSWORD")
    if len(password) < 12:
        raise SystemExit("Пароль должен быть не короче 12 символов")
    AuthApp.user, AuthApp.password = user, password
    AuthApp.conn = db.connect(path)
    return ThreadingHTTPServer((host, port), AuthApp)

def main():
    srv = make_server(os.environ.get("SI_USER", ""), os.environ.get("SI_PASSWORD", ""),
                      os.environ.get("SI_HOST", "127.0.0.1"), int(os.environ.get("SI_PORT", "8000")),
                      os.environ.get("SI_DB", "si.db"))
    print("listening", srv.server_address)
    srv.serve_forever()

if __name__ == "__main__":
    main()
