"""Eszköztár: Python-függvényből ágens-eszköz – a leírást (JSON-sémát) a függvény aláírásából és docstringjéből készítjük."""
import inspect
from pathlib import Path

REGISZTER: dict[str, dict] = {}   # név → {"fuggveny", "leiras", "megerosites"}
TIPUSOK = {str: "string", int: "integer", float: "number", bool: "boolean"}

MUNKATERULET = Path(__file__).resolve().parent / "munkaterulet"
ENGEDETT_KITERJESZTESEK = {".md", ".txt", ".csv"}


def eszkoz(megerosites: bool = False):
    """Dekorátor: a függvényt eszközként regisztrálja. megerosites=True: futtatás előtt a felhasználónak jóvá kell hagynia.

    A docstring első bekezdése lesz az eszköz leírása; a paraméterek leírását "nev: leírás" alakú sorokból veszi.
    """
    def becsomagol(fv):
        if fv.__name__ in REGISZTER:
            raise ValueError(f"Már van ilyen nevű eszköz: {fv.__name__}")
        doc = inspect.getdoc(fv) or ""
        ...  # TODO 1: ha nincs docstring → ValueError (a modell a leírásból tudja, mire jó az eszköz)
        #        TODO 2: leiras = a docstring első bekezdése (az első üres sorig), egy sorba fűzve
        #        TODO 3: param_leiras = {"nev": "leírás"} a docstring "nev: leírás" alakú soraiból (nev.isidentifier())
        #        TODO 4: inspect.signature(fv).parameters minden p paraméterére:
        #                 - ha p.annotation nincs a TIPUSOK között → TypeError
        #                 - tulajdonsagok[p.name] = {"type": TIPUSOK[p.annotation]} (+ "description", ha van)
        #                 - ha nincs alapértéke (p.default is inspect.Parameter.empty) → a kotelezo listába
        sema = ...  # TODO 5: {"type": "function", "function": {"name", "description", "parameters": {"type": "object", "properties", "required"}}}
        REGISZTER[fv.__name__] = {"fuggveny": fv, "leiras": sema, "megerosites": megerosites}
        return fv
    return becsomagol


def leirasok() -> list[dict]:
    """Az összes regisztrált eszköz leírása – ezt kapja a modell a tools mezőben."""
    return [e["leiras"] for e in REGISZTER.values()]


def biztonsagos_utvonal(nev: str) -> Path:
    """A munkaterület-beli fájl útvonala. ValueError, ha kilépne a munkaterületről, abszolút útvonal, vagy nem engedett a kiterjesztés."""
    ...  # TODO: üres, abszolút vagy "\\"-t tartalmazó név → ValueError
    #        utvonal = (MUNKATERULET.resolve() / nev).resolve(); ha nem is_relative_to(a munkaterület) → ValueError
    #        ha a kiterjesztés (suffix, kisbetűsen) nincs az ENGEDETT_KITERJESZTESEK között → ValueError
    #        visszatérés: utvonal
