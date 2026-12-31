"""Feladatkártya #13 – külső API-k eszközként (ál-szerverrel, hálózat nélkül)."""
import pytest
import requests

from eszkozok import arfolyam, wiki_kereses


def test_arfolyam(szerver):
    assert arfolyam(18.75, "usd", "huf") == "18.75 USD = 6731.25 HUF (árfolyam: 359.0, dátum: 2026-11-12, forrás: EKB)"
    k = szerver.keresek[-1]
    assert k["path"] == "/arfolyam/latest" and k["params"] == {"base": "USD", "symbols": "HUF"}
    assert "User-Agent" in k["headers"]


def test_arfolyam_alapertelmezett_huf(szerver):
    assert arfolyam(10, "EUR").startswith("10 EUR = 3865.00 HUF")


def test_arfolyam_hibak(szerver):
    with pytest.raises(ValueError):
        arfolyam(1, "USD", "XYZ")      # 404 a szolgáltatótól
    with pytest.raises(ValueError):
        arfolyam(1, "dollár", "HUF")   # érvénytelen kód – ne is hívjuk a szolgáltatót
    assert all(k["params"].get("base") != "DOLLÁR" for k in szerver.keresek)


def test_arfolyam_idokorlat(szerver, monkeypatch):
    kapott = {}
    eredeti = requests.get
    def kem(*a, **kw):
        kapott.update(kw)
        return eredeti(*a, **kw)
    monkeypatch.setattr(requests, "get", kem)
    arfolyam(1, "USD")
    assert kapott.get("timeout"), "Külső API-t mindig időkorláttal hívj."


def test_wiki(szerver):
    assert wiki_kereses("RAG") == "- Retrieval-augmented generation: A RAG keresés + generálás"
