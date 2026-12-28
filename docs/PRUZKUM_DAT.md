# Průzkum dat dotazníku

Výstup skriptu `pruzkum_dat.py` nad soubory
`kvantititativni_vyzkum_data_2025.csv` a `kvantititativni_vyzkum_data_2026.csv`.

## Co jsme zjistili

- 2025: 400 respondentů, 2026: 800 respondentů, v obou souborech stejných
  22 sloupců. Vzorek 2026 je dvakrát větší, proto grafy ukazují podíly
  v rámci roku, ne počty.
- Žádné chybějící hodnoty, žádné duplicitní ID, žádné mezery okolo odpovědí.
- Některé názvy sloupců mají na konci mezeru (`ROK ŠETŘENÍ `,
  `VNÍMÁNÍ ČESKÉHO TRHU PRÁCE ` a další). Odstraňujeme je při načtení.
- V hlavičce je překlep `SETKA/A SE SE STEREOTYPEM`. Necháváme ho, sloupec
  v kódu přejmenujeme na `stereotyp`.
- ID respondentů má každý rok jiný tvar (`GZ-2025-0001` a `2026-0001`).
  Nevadí to, ID nikde nespojujeme.
- Věk vždy odpovídá rozdílu rok šetření − rok narození a každý respondent
  je ve správné věkové skupině. Rok narození 1997–2010.
- Kraje jsou zapsané celým názvem (`Jihočeský kraj`, `Kraj Vysočina`,
  `Hlavní město Praha`), všech 14 krajů je zastoupeno.
- Odpovědi jsou jen v pevných variantách, žádné překlepy ani varianty
  s jinou velikostí písmen.

## Odpovědi, které nejsou chyba

Tyto varianty jsou skutečné odpovědi a v datech zůstávají:

| Sloupec | Odpověď | Počet |
|---|---|---|
| Délka hledání posledního zaměstnání | Dosud nehledal/a | 50 |
| Počet odmítnutí | Dosud se neucházel/a | 57 |
| Věk ovlivňuje přijetí | Nevím | 245 |
| Požadavek praxe u juniorské pozice | Netýká se mě | 135 |

## Co z toho plyne pro `vycisti_data`

Data není potřeba opravovat. Funkce přejmenuje sloupce a ověří, že žádný
očekávaný sloupec nechybí. Další pravidla chrání před chybami v budoucích
datech:

- řádek bez roku šetření vynechá a počet vypíše do konzole,
- chybějící pohlaví, věkovou skupinu nebo kraj doplní textem `Neuvedeno`,
- neznámou odpověď bere jako chybějící, do podílů se nepočítá.

Mezery okolo odpovědí odstraní už `nacti_csv`. Pořadí odpovědí určují konstanty
`PORADI_…` až při výpočtu podílů.
