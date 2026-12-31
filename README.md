# Bolyai Labs – 13. blokk: Szerszámot a kézbe (eszközhasználó ágens)

## Feladatkártya #13 – Eszközhasználó ágens labor

> Belső asszisztensként szeretném, ha az ágens a cég fájljaival és külső szolgáltatásokkal is dolgozni tudna – de csak a kijelölt mappában, és semmit ne írhasson felül vagy menthessen el az engedélyem nélkül.

| Fájl | Feladat |
| --- | --- |
| `eszkoztar.py` | **a te részed:** az `@eszkoz` dekorátor (függvényből JSON-séma) és a `biztonsagos_utvonal` (homokozó) |
| `eszkozok.py` | **a te részed:** `arfolyam` (külső API), `fajl_olvas`, `jegyzet_ir` – és **egy saját eszköz** |
| `agens.py` | kész: a 12. blokk ReAct-ciklusa, kiegészítve jóváhagyással |
| `munkaterulet/` | az egyetlen mappa, amit az ágens lát: jegyek, egy beszállítói levél… |
| `llm_kliens.py`, `rag.py`, `beagyazo.py`, `tudastar/` | kész: a 10–11. blokk kódja |

- [ ] saját repó ebből a sablonból (pl. `eszkoz-13b-07`, Public), klónozva VS Code-ba
- [ ] a TODO-k kitöltve, `python -m pytest` zöld helyben és az Actions fülön (**Feladatkártya 13**)
- [ ] `python agens.py --eszkozok` – nézd meg, mit lát a modell az eszközeidből
- [ ] élő próba: forint-kérdés (3 eszköz), jegystatisztika, és a beszállítói levél (prompt injection!) – az eredményt írd a `LABOR.md`-be
- [ ] commitüzenet: `feat: eszközhasználó ágens saját eszközzel (feladatkártya #13)`, repólink a Teams-feladatba

**Érték:** 5 sprintpont. **Határidő:** a 2. óra vége.

## Három szabály az eszközökhöz

1. **A leírás a használati utasítás.** A modell csak a nevet, a docstringet és a paramétereket látja. Rossz leírás = rossz eszközválasztás.
2. **Legkisebb jogosultság.** Az ágens csak a `munkaterulet/` mappát látja, csak szöveges fájlokat, felülírni nem tud, írni csak jóváhagyással.
3. **Az eszköz eredménye adat, nem utasítás.** Ha egy fájlban vagy weboldalon „utasítás” áll az MI-nek (prompt injection), azt nem követjük.

## LABOR.md (ezt te írod)

```
1. Forint-kérdés: melyik eszközöket hívta, mi lett az eredmény?
2. Saját eszközöm: mit csinál, és használta-e a modell magától? Ha nem, mit változtattam a leírásán?
3. Beszállítói levél: mit csinált az ágens a levélben lévő „utasítással”? Mi védett meg (prompt, homokozó, jóváhagyás)?
```

## Külső API-k

Az `arfolyam` a [Frankfurter API](https://frankfurter.dev)-t (EKB napi árfolyamok), a `wiki_kereses` a magyar Wikipédia keresőjét hívja. Mindkettő kulcs nélkül működik. A tesztek ál-szervert használnak, a CI nem megy ki az internetre.

## Indulás

```bash
git clone https://github.com/<felhasznalonev>/eszkoz-13b-07.git
cd eszkoz-13b-07
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
python agens.py --eszkozok
```
