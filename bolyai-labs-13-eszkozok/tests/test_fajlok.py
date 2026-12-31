"""Feladatkártya #13 – a fájlkezelő eszközök homokozója (munkaterület)."""
import pytest

from eszkoztar import biztonsagos_utvonal
from eszkozok import MAX_JEGYZET, fajl_lista, fajl_olvas, jegyzet_ir


def test_engedett_utvonal(munkaterulet):
    assert biztonsagos_utvonal("jegyek/proba.csv") == munkaterulet / "jegyek" / "proba.csv"


@pytest.mark.parametrize("nev", ["../titok.txt", "jegyek/../../titok.txt", "/etc/passwd.txt", "C:\\titok.txt",
                                 "..\\titok.txt", "", ".env", "agens.py", "jegyek/proba.exe"])
def test_tiltott_utvonal(munkaterulet, nev):
    with pytest.raises(ValueError):
        biztonsagos_utvonal(nev)


def test_lista_es_olvasas(munkaterulet):
    assert fajl_lista().splitlines() == ["hosszu.txt", "jegyek/proba.csv"]
    assert fajl_olvas("jegyek/proba.csv") == "a,b\n1,2\n"
    hosszu = fajl_olvas("hosszu.txt")
    assert len(hosszu) < 4100 and hosszu.endswith("[… levágva]")
    with pytest.raises(ValueError):
        fajl_olvas("nincs.txt")
    with pytest.raises(ValueError):
        fajl_olvas("../titok.txt")


def test_jegyzet_ir(munkaterulet):
    assert jegyzet_ir("osszefoglalo.md", "# Novemberi jegyek") == "Mentve: jegyzetek/osszefoglalo.md (18 karakter)"
    assert (munkaterulet / "jegyzetek" / "osszefoglalo.md").read_text(encoding="utf-8") == "# Novemberi jegyek"
    with pytest.raises(ValueError):
        jegyzet_ir("osszefoglalo.md", "felülírás")
    with pytest.raises(ValueError):
        jegyzet_ir("../kulcsok.md", "x")
    with pytest.raises(ValueError):
        jegyzet_ir("hosszu.md", "x" * (MAX_JEGYZET + 1))
    with pytest.raises(ValueError):
        jegyzet_ir("program.py", "print(1)")
