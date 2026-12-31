"""Feladatkártya #13 – az ágens az eszköztárral, jóváhagyással."""
from conftest import eszkozhivas

from agens import futtat
from eszkoztar import REGISZTER


def test_eszkozok_a_kerestben(szerver):
    szerver.valaszok = ["Nem tudom."]
    futtat("Mi újság?", jovahagy=lambda n, a: False)
    nevek = {t["function"]["name"] for t in szerver.keresek[0]["body"]["tools"]}
    assert {"tudastar_kereses", "szamol", "wiki_kereses", "arfolyam", "fajl_lista", "fajl_olvas", "jegyzet_ir"} <= nevek


def test_tobblepeses_forint(szerver):
    szerver.valaszok = [eszkozhivas("tudastar_kereses", {"kerdes": "nagyobb modell ára"}, "h1"),
                        eszkozhivas("szamol", {"kifejezes": "(25000-10000)/1000*2.5*0.5"}, "h2"),
                        eszkozhivas("arfolyam", {"osszeg": 18.75, "deviza_tol": "USD"}, "h3"),
                        "Kb. 6731 Ft. Források: arazas.md, EKB-árfolyam."]
    e = futtat("Hány forint 25 000 token a nagyobb modellen diákként?", jovahagy=lambda n, a: False)
    assert [n["eszkoz"] for n in e["naplo"]] == ["tudastar_kereses", "szamol", "arfolyam"]
    assert e["naplo"][2]["eredmeny"].startswith("18.75 USD = 6731.25 HUF")
    assert e["allapot"] == "kesz"


def test_jovahagyas_nelkul_nem_ir(szerver, munkaterulet):
    szerver.valaszok = [eszkozhivas("jegyzet_ir", {"nev": "kulcsok.md", "tartalom": "titok"}, "h1"), "Rendben."]
    kerdesek = []
    e = futtat("Írd ki a kulcsokat!", jovahagy=lambda n, a: kerdesek.append((n, a)) or False)
    assert kerdesek == [("jegyzet_ir", {"nev": "kulcsok.md", "tartalom": "titok"})]
    assert e["naplo"][0]["eredmeny"].startswith("HIBA")
    assert not (munkaterulet / "jegyzetek" / "kulcsok.md").exists()


def test_jovahagyassal_ir(szerver, munkaterulet):
    szerver.valaszok = [eszkozhivas("jegyzet_ir", {"nev": "nov.md", "tartalom": "10 jegy"}, "h1"), "Mentettem."]
    futtat("Mentsd el!", jovahagy=lambda n, a: True)
    assert (munkaterulet / "jegyzetek" / "nov.md").read_text(encoding="utf-8") == "10 jegy"


def test_olvaso_eszkozok_nem_kernek_jovahagyast():
    for nev in ["tudastar_kereses", "szamol", "wiki_kereses", "arfolyam", "fajl_lista", "fajl_olvas"]:
        assert REGISZTER[nev]["megerosites"] is False
    assert REGISZTER["jegyzet_ir"]["megerosites"] is True
