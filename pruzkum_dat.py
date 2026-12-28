"""Průzkum dat: výpis struktury a kontrol do konzole.

Cíl: poznat data dřív, než z nich vznikne první graf.
Vypíše: počet řádků a sloupců podle roku, chybějící hodnoty ve sloupcích,
varianty a četnosti kategoriálních sloupců, duplicitní ID respondentů
a kontroly souladu (věk = rok šetření − rok narození, věková skupina
odpovídá roku narození).
Spuštění: Run. Skript nic nekreslí a dashboard na něm nezávisí.
Zjištění zapisujeme do docs/PRUZKUM_DAT.md; podle nich vznikají pravidla
ve funkci vycisti_data v dashboard/data.py.
"""

from dashboard import data


def nadpis(text):
    """Vypíše do konzole nadpis části mezi dvěma čarami."""
    print()
    print("=" * 70)
    print(text)
    print("=" * 70)


if __name__ == "__main__":
    surova = data.nacti_surova_data()

    nadpis("1. Rozměry podle roku šetření")
    print(surova.groupby("ROK ŠETŘENÍ").size().rename("řádků").to_string())
    print(f"Sloupců: {surova.shape[1]}, celkem řádků: {surova.shape[0]}")

    nadpis("2. Chybějící hodnoty ve sloupcích (jen nenulové)")
    chybejici = surova.isna().sum()
    chybejici = chybejici[chybejici > 0]
    if chybejici.empty:
        print("Žádné chybějící hodnoty.")
    else:
        print(chybejici.to_string())

    nadpis("3. Sloupce, které kód nezná")
    nezname = [sloupec for sloupec in surova.columns if sloupec not in data.SLOUPCE]
    if nezname:
        print("Neznámé sloupce:", nezname)
    else:
        print("Neznámé sloupce: žádné")

    nadpis("4. Varianty kategoriálních sloupců a jejich četnosti")
    for sloupec in surova.columns:
        if sloupec in ("ID RESPONDENTA", "ROK NAROZENÍ", "VĚK V ROCE ŠETŘENÍ"):
            continue
        print(f"\n{sloupec}:")
        print(surova[sloupec].value_counts().to_string())

    # Mezery na začátku odpovědí vynechá už nacti_csv, zbývají ty na konci.
    nadpis("5. Mezery na konci odpovědí")
    for sloupec in surova.select_dtypes("object").columns:
        pocet = surova[sloupec].str.endswith(" ", na=False).sum()
        print(f"{sloupec}: {pocet}")

    nadpis("6. Duplicitní ID respondentů")
    print(surova["ID RESPONDENTA"].duplicated().sum())

    nadpis("7. Věk = rok šetření − rok narození")
    rozdil = surova["ROK ŠETŘENÍ"] - surova["ROK NAROZENÍ"] - surova["VĚK V ROCE ŠETŘENÍ"]
    print(f"Řádků, kde to nesedí: {(rozdil != 0).sum()}")

    nadpis("8. Věková skupina odpovídá roku narození")
    od = surova["VĚKOVÁ SKUPINA"].str[:4].astype(int)
    do = surova["VĚKOVÁ SKUPINA"].str[-4:].astype(int)
    mimo = ~surova["ROK NAROZENÍ"].between(od, do)
    print(f"Řádků mimo svou skupinu: {mimo.sum()}")
    print(surova.groupby("VĚKOVÁ SKUPINA")["ROK NAROZENÍ"].agg(["min", "max"]).to_string())
