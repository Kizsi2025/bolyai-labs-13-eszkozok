"""Feladatkártya #13 – függvényből eszköz: a dekorátor és a JSON-séma."""
import pytest

from eszkoztar import REGISZTER, eszkoz


@pytest.fixture(autouse=True)
def takarit():
    elotte = set(REGISZTER)
    yield
    for nev in set(REGISZTER) - elotte:
        del REGISZTER[nev]


def test_sema_a_fuggvenybol():
    @eszkoz()
    def proba_eszkoz(szoveg: str, darab: int, arany: float = 0.5, nagybetus: bool = False) -> str:
        """Próba eszköz a teszthez.
        Második sor ugyanabban a bekezdésben.

        szoveg: a feldolgozandó szöveg
        darab: hányszor
        """
        return szoveg * darab

    s = REGISZTER["proba_eszkoz"]["leiras"]
    assert s["type"] == "function"
    f = s["function"]
    assert f["name"] == "proba_eszkoz"
    assert f["description"] == "Próba eszköz a teszthez. Második sor ugyanabban a bekezdésben."
    assert f["parameters"]["type"] == "object"
    assert f["parameters"]["properties"] == {
        "szoveg": {"type": "string", "description": "a feldolgozandó szöveg"},
        "darab": {"type": "integer", "description": "hányszor"},
        "arany": {"type": "number"}, "nagybetus": {"type": "boolean"}}
    assert f["parameters"]["required"] == ["szoveg", "darab"]
    assert REGISZTER["proba_eszkoz"]["megerosites"] is False
    assert REGISZTER["proba_eszkoz"]["fuggveny"]("ab", 2) == "abab"


def test_megerosites_jelzo():
    @eszkoz(megerosites=True)
    def veszelyes_proba() -> str:
        """Valami, amihez engedély kell."""
        return "ok"
    assert REGISZTER["veszelyes_proba"]["megerosites"] is True
    assert REGISZTER["veszelyes_proba"]["leiras"]["function"]["parameters"]["required"] == []


def test_docstring_kotelezo():
    with pytest.raises(ValueError):
        @eszkoz()
        def leiras_nelkul(x: str) -> str:
            return x


def test_nem_tamogatott_tipus():
    with pytest.raises(TypeError):
        @eszkoz()
        def lista_param(elemek: list) -> str:
            """Lista nem lehet paraméter."""
            return ""


def test_nincs_ket_azonos_nev():
    @eszkoz()
    def dupla() -> str:
        """Első."""
        return "1"
    with pytest.raises(ValueError):
        @eszkoz()
        def dupla() -> str:  # noqa: F811
            """Második."""
            return "2"
