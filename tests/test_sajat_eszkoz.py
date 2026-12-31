"""Feladatkártya #13 – legalább egy saját eszköz, rendesen leírva."""
import eszkozok  # noqa: F401
from eszkoztar import REGISZTER

ADOTT = {"tudastar_kereses", "szamol", "wiki_kereses", "arfolyam", "fajl_lista", "fajl_olvas", "jegyzet_ir"}


def test_van_sajat_eszkoz():
    sajat = set(REGISZTER) - ADOTT
    assert sajat, "Írj legalább egy saját @eszkoz() függvényt az eszkozok.py végére."


def test_minden_eszkoz_le_van_irva():
    for nev, e in REGISZTER.items():
        f = e["leiras"]["function"]
        assert len(f["description"]) >= 20, f"{nev}: legalább egy rendes mondat kell leírásnak"
        for p, tul in f["parameters"]["properties"].items():
            assert tul.get("description"), f"{nev}.{p}: hiányzik a paraméter leírása (\"{p}: ...\" sor a docstringben)"
