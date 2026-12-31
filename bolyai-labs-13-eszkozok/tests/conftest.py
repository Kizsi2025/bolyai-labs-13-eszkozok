"""Ál-szerverek a tesztekhez: LLM (POST /v1/chat/completions), árfolyam (GET /arfolyam/latest), Wikipédia (GET /wiki)."""
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def eszkozhivas(nev, argumentumok, azon="h1", gondolat=None):
    return {"role": "assistant", "content": gondolat,
            "tool_calls": [{"id": azon, "type": "function",
                            "function": {"name": nev, "arguments": json.dumps(argumentumok, ensure_ascii=False)}}]}


ARFOLYAMOK = {("USD", "HUF"): 359.0, ("EUR", "HUF"): 386.5}


class AlSzerver:
    def __init__(self):
        self.valaszok = []
        self.keresek = []
        szerver = self

        class Kezelo(BaseHTTPRequestHandler):
            def valaszol(self, statusz, adat):
                kimenet = json.dumps(adat).encode()
                self.send_response(statusz)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(kimenet)))
                self.end_headers()
                self.wfile.write(kimenet)

            def do_GET(self):
                u = urlparse(self.path)
                p = {k: v[0] for k, v in parse_qs(u.query).items()}
                szerver.keresek.append({"path": u.path, "params": p, "headers": dict(self.headers)})
                if u.path == "/arfolyam/latest":
                    rata = ARFOLYAMOK.get((p.get("base"), p.get("symbols")))
                    if rata is None:
                        return self.valaszol(404, {"message": "not found"})
                    return self.valaszol(200, {"amount": 1.0, "base": p["base"], "date": "2026-11-12", "rates": {p["symbols"]: rata}})
                if u.path == "/wiki":
                    return self.valaszol(200, {"query": {"search": [
                        {"title": "Retrieval-augmented generation", "snippet": 'A <span class="searchmatch">RAG</span> keresés + generálás'}]}})
                self.valaszol(404, {})

            def do_POST(self):
                hossz = int(self.headers.get("Content-Length", 0))
                torzs = json.loads(self.rfile.read(hossz) or b"{}")
                szerver.keresek.append({"path": self.path, "body": torzs})
                if szerver.valaszok:
                    v = szerver.valaszok.pop(0)
                    uzenet = v if isinstance(v, dict) else {"role": "assistant", "content": v}
                    return self.valaszol(200, {"choices": [{"index": 0, "message": uzenet}]})
                self.valaszol(500, {"error": {"message": "nincs több válasz"}})

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), Kezelo)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.alap = f"http://127.0.0.1:{self.httpd.server_port}"


@pytest.fixture
def szerver(monkeypatch):
    s = AlSzerver()
    monkeypatch.setenv("LLM_BASE_URL", s.alap + "/v1")
    monkeypatch.setenv("LLM_API_KEY", "teszt-kulcs")
    monkeypatch.setenv("LLM_MODEL", "teszt-modell")
    monkeypatch.setenv("ARFOLYAM_URL", s.alap + "/arfolyam")
    monkeypatch.setenv("WIKI_URL", s.alap + "/wiki")
    monkeypatch.setattr(time, "sleep", lambda mp: None)
    yield s
    s.httpd.shutdown()


@pytest.fixture
def munkaterulet(tmp_path, monkeypatch):
    """Ideiglenes munkaterület, hogy a tesztek ne írjanak a valódiba."""
    import eszkozok
    import eszkoztar
    (tmp_path / "jegyek").mkdir()
    (tmp_path / "jegyek" / "proba.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    (tmp_path / "hosszu.txt").write_text("x" * 5000, encoding="utf-8")
    (tmp_path.parent / "titok.txt").write_text("TITOK", encoding="utf-8")
    monkeypatch.setattr(eszkoztar, "MUNKATERULET", tmp_path)
    monkeypatch.setattr(eszkozok, "MUNKATERULET", tmp_path)
    return tmp_path
