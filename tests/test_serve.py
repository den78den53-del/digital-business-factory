import base64, threading, urllib.request, urllib.error
import pytest
from app.serve import make_server

def _get(port, auth=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/")
    if auth:
        req.add_header("Authorization", "Basic " + base64.b64encode(auth.encode()).decode())
    return urllib.request.urlopen(req)

def test_auth(tmp_path):
    srv = make_server("admin", "long-password-123", "127.0.0.1", 0, str(tmp_path / "a.db"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    with pytest.raises(urllib.error.HTTPError) as e:
        _get(port)
    assert e.value.code == 401
    with pytest.raises(urllib.error.HTTPError) as e:
        _get(port, "admin:wrong-password-123")
    assert e.value.code == 401
    assert _get(port, "admin:long-password-123").status == 200
    srv.shutdown()

def test_weak_password_rejected(tmp_path):
    with pytest.raises(SystemExit):
        make_server("admin", "short", "127.0.0.1", 0, str(tmp_path / "b.db"))
