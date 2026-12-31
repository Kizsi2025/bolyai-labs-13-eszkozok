"""Az ágens eszközei. Minden @eszkoz jelölésű függvényt megkap a modell – a docstring a használati utasítása."""
import ast
import operator
import os

import requests

from beagyazo import HelyiBeagyazo
from eszkoztar import MUNKATERULET, biztonsagos_utvonal, eszkoz
from rag import VektorTar, betolt_tudastar

IDOKORLAT_MP = 10
FEJLEC = {"User-Agent": "BolyaiLabs-oktatasi-agens/1.0 (iskolai projekt)"}
MAX_OLVASAS = 4000      # karakter – ennél többet ne adjunk a modellnek egyszerre
MAX_JEGYZET = 2000      # karakter

_tar = None


@eszkoz()
def tudastar_kereses(kerdes: str) -> str:
    """Keresés a Bolyai Labs belső dokumentumaiban (árak, kvóták, API-kulcsok, adatvédelem, ügyfélszolgálat, belépés).

    kerdes: a keresendő kérdés, saját szavaiddal
    """
    global _tar
    if _tar is None:
        _tar = VektorTar(HelyiBeagyazo())
        _tar.hozzaad(betolt_tudastar())
    return "\n".join(f"[{d['forras']}] {d['szoveg']}" for _, d in _tar.keres(kerdes, 3))


_MUVELETEK = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
              ast.USub: operator.neg, ast.UAdd: operator.pos}


@eszkoz()
def szamol(kifejezes: str) -> str:
    """Pontos számolás: számok, + - * / és zárójel. Minden számításhoz ezt használd, fejben ne számolj.

    kifejezes: például (25000-10000)/1000*2.5*0.5
    """
    def ertek(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _MUVELETEK:
            return _MUVELETEK[type(n.op)](ertek(n.left), ertek(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _MUVELETEK:
            return _MUVELETEK[type(n.op)](ertek(n.operand))
        raise ValueError("csak számok és + - * / ( ) használhatók")
    return f"{ertek(ast.parse(kifejezes.replace(',', '.').replace(' ', ''), mode='eval').body):g}"


@eszkoz()
def wiki_kereses(kifejezes: str, talalatok: int = 3) -> str:
    """Keresés a magyar Wikipédiában. Általános tudáshoz (fogalmak, személyek, események) – a cégről NEM ezt használd.

    kifejezes: a keresett szó vagy kifejezés
    talalatok: hány találat kell (1–5)
    """
    url = os.environ.get("WIKI_URL", "https://hu.wikipedia.org/w/api.php")
    parameterek = {"action": "query", "list": "search", "srsearch": kifejezes, "srlimit": max(1, min(talalatok, 5)),
                   "format": "json", "utf8": 1}
    v = requests.get(url, params=parameterek, headers=FEJLEC, timeout=IDOKORLAT_MP)
    if v.status_code != 200:
        raise ValueError(f"a Wikipédia HTTP {v.status_code} választ adott")
    lista = v.json().get("query", {}).get("search", [])
    if not lista:
        return "Nincs találat."
    tiszta = lambda s: s.replace('<span class="searchmatch">', "").replace("</span>", "")
    return "\n".join(f"- {t['title']}: {tiszta(t['snippet'])}" for t in lista)


@eszkoz()
def arfolyam(osszeg: float, deviza_tol: str, deviza_ig: str = "HUF") -> str:
    """Pénzösszeg átváltása az Európai Központi Bank napi árfolyamával (Frankfurter API).

    osszeg: az átváltandó összeg
    deviza_tol: háromjegyű devizakód, például USD
    deviza_ig: háromjegyű devizakód, például HUF
    """
    tol, ig = deviza_tol.strip().upper(), deviza_ig.strip().upper()
    ...  # TODO: a wiki_kereses mintájára:
    #        - érvénytelen devizakód (nem 3 betű) → ValueError
    #        - url = os.environ.get("ARFOLYAM_URL", "https://api.frankfurter.dev/v1") + "/latest"
    #        - requests.get(url, params={"base": tol, "symbols": ig}, headers=FEJLEC, timeout=IDOKORLAT_MP)
    #        - nem 200 → ValueError; a válasz: {"base": ..., "date": ..., "rates": {"HUF": ...}}
    #        - visszatérés: "18.75 USD = 6731.25 HUF (árfolyam: 359.0, dátum: 2026-11-12, forrás: EKB)"


@eszkoz()
def fajl_lista() -> str:
    """A munkaterület fájljainak listája (a munkaterulet mappán kívül semmit nem látsz)."""
    fajlok = sorted(str(f.relative_to(MUNKATERULET)).replace("\\", "/") for f in MUNKATERULET.rglob("*") if f.is_file())
    return "\n".join(fajlok) if fajlok else "A munkaterület üres."


@eszkoz()
def fajl_olvas(nev: str) -> str:
    """Egy munkaterület-beli szöveges fájl tartalma (legfeljebb 4000 karakter).

    nev: a fájl neve a munkaterületen belül, például jegyek/2026-11.csv
    """
    ...  # TODO: biztonsagos_utvonal; ha nincs ilyen fájl → ValueError;
    #        a tartalom (utf-8), de legfeljebb MAX_OLVASAS karakter, a végén "[… levágva]" jelzéssel


@eszkoz(megerosites=True)
def jegyzet_ir(nev: str, tartalom: str) -> str:
    """Új jegyzet mentése a munkaterület jegyzetek mappájába. Meglévő fájlt nem ír felül. Futás előtt a felhasználó jóváhagyja.

    nev: a jegyzet fájlneve, például osszefoglalo.md
    tartalom: a jegyzet szövege (legfeljebb 2000 karakter)
    """
    ...  # TODO: a nev csak fájlnév lehet (nincs benne / vagy \\) → különben ValueError
    #        utvonal = biztonsagos_utvonal(f"jegyzetek/{nev}"); túl hosszú tartalom → ValueError;
    #        meglévő fájlt NEM írunk felül → ValueError; mappa létrehozása, írás (utf-8)
    #        visszatérés: f"Mentve: jegyzetek/{nev} ({len(tartalom)} karakter)"


# ---------------------------------------------------------------------------
# TODO (saját eszköz): írj legalább egy SAJÁT eszközt @eszkoz() jelöléssel, docstringgel és paraméterleírással.
# Ötletek: jegy_statisztika(honap) – a munkaterulet/jegyek CSV-jéből kategóriánkénti darabszám;
#          datum_ma() – a mai dátum; munkanap_utan(datum, napok) – határidő-számítás (pl. 15 nap a számlára).
