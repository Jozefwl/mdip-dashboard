"""1. Data: načtení, čištění, výběr podle filtrů a výpočty.

Cíl: jediné místo, které ví, odkud data pocházejí a jak se jmenují sloupce.
Patří sem: načtení CSV, pravidla čištění, vyber_data, pořadí kategorií, podíly.
Nepatří sem: grafy ani komponenty. Modul importuje pouze pandas.
Pravidlo: df se načte jednou při importu a potom se už nemění.
Data nejsou v gitu. Čtou se z CDN, nebo ze složky data/, pokud tam soubory jsou.
"""

import os
from pathlib import Path

import pandas as pd

URL_DAT = os.environ.get("DATA_URL", "https://cdn.waldhauser.sk/data/janjonak/")
SLOZKA_DAT = Path(__file__).resolve().parents[1] / "data"
SOUBORY_DAT = [
    "kvantititativni_vyzkum_data_2025.csv",
    "kvantititativni_vyzkum_data_2026.csv",
]

# Původní hlavička CSV (po odstranění mezer) -> krátký název sloupce v kódu.
# Překlep "SETKA/A" je přímo v datech, proto ho tu necháváme.
SLOUPCE = {
    "ID RESPONDENTA": "id_respondenta",
    "ROK ŠETŘENÍ": "rok",
    "ROK NAROZENÍ": "rok_narozeni",
    "VĚK V ROCE ŠETŘENÍ": "vek",
    "VĚKOVÁ SKUPINA": "vekova_skupina",
    "POHLAVÍ": "pohlavi",
    "KRAJ": "kraj",
    "VNÍMÁNÍ ČESKÉHO TRHU PRÁCE": "vnimani_trhu",
    "DOSTUPNOST PRACOVNÍCH PŘÍLEŽITOSTÍ": "dostupnost_prilezitosti",
    "DÉLKA HLEDÁNÍ POSLEDNÍHO ZAMĚSTNÁNÍ": "delka_hledani",
    "POČET ODMÍTNUTÍ": "pocet_odmitnuti",
    "VĚK OVLIVŇUJE PŘIJETÍ": "vek_ovlivnuje_prijeti",
    "SETKA/A SE SE STEREOTYPEM": "stereotyp",
    "POŽADAVEK PRAXE U JUNIORSKÉHO POZICE": "pozadavek_praxe",
    "MZDA": "mzda",
    "BONUSY A BENEFITY": "bonusy",
    "DOVOLENÁ NAVÍC": "dovolena",
    "FLEXIBILNÍ PRACOVNÍ DOBA": "flexibilni_doba",
    "WORK-LIFE BALANCE": "work_life_balance",
    "HOME OFFICE": "home_office",
    "KARIÉRNÍ RŮST": "karierni_rust",
    "JISTOTA ZAMĚSTNÁNÍ": "jistota",
}

ROKY = [2025, 2026]

# Logické pořadí odpovědí. Grafy je ukazují v tomto pořadí, ne podle abecedy.
PORADI_VNIMANI = ["Velmi negativně", "Spíše negativně", "Neutrálně",
                  "Spíše pozitivně", "Velmi pozitivně"]
PORADI_DOSTUPNOSTI = ["Ne", "Spíše ne", "Spíše ano", "Ano"]
PORADI_DELKY_HLEDANI = ["Méně než 1 měsíc", "1–3 měsíce", "3–6 měsíců",
                        "Více než 6 měsíců", "Dosud nehledal/a"]
PORADI_ODMITNUTI = ["0×", "1–3×", "4–6×", "Více než 6×", "Dosud se neucházel/a"]
PORADI_VLIVU_VEKU = ["Ano", "Nevím", "Ne"]
PORADI_PRAXE = ["Ano", "Ne", "Netýká se mě"]
PORADI_STEREOTYPU = ["Ano", "Ne"]

# Osm otázek "Co je pro vás při výběru práce důležité" (odpověď Ano/Ne).
PREFERENCE = {
    "mzda": "Mzda",
    "bonusy": "Bonusy a benefity",
    "dovolena": "Dovolená navíc",
    "flexibilni_doba": "Flexibilní doba",
    "work_life_balance": "Work-life balance",
    "home_office": "Home office",
    "karierni_rust": "Kariérní růst",
    "jistota": "Jistota zaměstnání",
}


def cesta_k_souboru(nazev):
    """Místní kopie ve složce data/ má přednost, jinak čteme z CDN."""
    mistni = SLOZKA_DAT / nazev
    if mistni.exists():
        return mistni
    return URL_DAT + nazev


def nacti_surova_data():
    """Načte oba soubory tak, jak jsou, a spojí je pod sebe. Nic nečistí."""
    casti = []
    for nazev in SOUBORY_DAT:
        cast = pd.read_csv(cesta_k_souboru(nazev), encoding="utf-8")
        # Některé názvy sloupců mají na konci mezeru, například "ROK ŠETŘENÍ ".
        cast.columns = cast.columns.str.strip()
        casti.append(cast)
    return pd.concat(casti, ignore_index=True)


def vycisti_data(surova):
    """Jediné místo s pravidly čištění. Každé pravidlo má komentář s důvodem."""
    # Bez očekávaného sloupce by grafy ukázaly nesmysl, proto raději skončíme
    # chybou, která řekne, co chybí.
    chybi = [sloupec for sloupec in SLOUPCE if sloupec not in surova.columns]
    if chybi:
        raise ValueError(f"V datech chybí sloupce: {', '.join(chybi)}")
    # Průzkum (docs/PRUZKUM_DAT.md) nenašel chybějící hodnoty, duplicity ani
    # překlepy v odpovědích. Data proto jen přejmenujeme a nic nemažeme.
    # Odpovědi "Nevím", "Netýká se mě" a "Dosud nehledal/a" jsou skutečné
    # odpovědi, ne chyby, a zůstávají.
    return surova.rename(columns=SLOUPCE)[list(SLOUPCE.values())]


def nacti_data():
    """Surová data přejmenuje podle SLOUPCE a vyčistí."""
    return vycisti_data(nacti_surova_data())


def vyber_data(rok, pohlavi, vekova_skupina, kraj):
    """Všechny podmínky platí současně. Původní df neměníme."""
    vyber = df
    if rok != "Všechny":
        vyber = vyber.loc[vyber["rok"] == rok]
    if pohlavi != "Všechny":
        vyber = vyber.loc[vyber["pohlavi"] == pohlavi]
    if vekova_skupina != "Všechny":
        vyber = vyber.loc[vyber["vekova_skupina"] == vekova_skupina]
    if kraj != "Všechny":
        vyber = vyber.loc[vyber["kraj"] == kraj]
    return vyber


def podily_podle_roku(data, sloupec, poradi):
    """Podíl odpovědí v procentech v rámci každého roku šetření.

    Vrací tabulku se sloupci rok, odpoved, podil. Odpovědi jsou v pořadí
    podle poradi a chybějící odpověď má podíl 0, aby se sloupce neposouvaly.
    """
    if data.empty:
        return pd.DataFrame(columns=["rok", "odpoved", "podil"])
    # normalize="index" dělí počty součtem řádku, tedy počtem respondentů roku.
    tabulka = pd.crosstab(data["rok"], data[sloupec], normalize="index") * 100
    tabulka = tabulka.reindex(columns=poradi, fill_value=0)
    tabulka = tabulka.reset_index().melt(id_vars="rok", var_name="odpoved",
                                         value_name="podil")
    return tabulka.sort_values(["rok"], kind="stable").reset_index(drop=True)


def na_puvodni_hlavicky(data):
    """Pro export vrátí původní názvy sloupců, jak jsou v CSV šetření."""
    puvodni = {kratky: dlouhy for dlouhy, kratky in SLOUPCE.items()}
    return data.rename(columns=puvodni)


df = nacti_data()
pohlavi = ["Všechny"] + sorted(df["pohlavi"].unique())
vekove_skupiny = ["Všechny"] + sorted(df["vekova_skupina"].unique())
kraje = ["Všechny"] + sorted(df["kraj"].unique())
