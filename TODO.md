# TODO: čo treba dorobiť pred odovzdaním

Hotové je zaškrtnuté. Miesta v `[zátvorkách]` musí doplniť tím.

## 1. Rozhodnúť a zistiť

- [x] Pôvod dát: všetky dáta v dashboarde sú syntetické, inšpirované bakalárskou prácou (107 respondentov, zber 5. až 23. marca 2026; 204 životopisov pre 34 firiem)
- [x] Citácia: Jan Jonák, Generace Z na trhu práce, bakalárska práca, Unicorn Vysoká škola, 2026, https://theses.unicornuniversity.net/jonak-jan
- [x] Prečo sa hodnoty líšia od bakalárky: súbory pre dashboard dorobil synteticky Jan Jonák
- [x] Autor vie o použití dát aj o tom, že súbory sú na CDN
- [ ] Rozhodnúť, či audit zostane simulovaný, alebo sa nahradí skutočnými dátami
- [ ] Overiť v indexe termín a miesta odovzdania: `[dátum]`
- [ ] Spýtať sa učiteľa, či môže byť kód vo viacerých súboroch

## 2. Dashboard a kód

- [x] Viac typov grafov, filtre, export
- [x] Ošetrenie nových rokov, prázdnych hodnôt, neznámych odpovedí v dotazníku a výpadku CDN
- [x] Označiť na oboch záložkách, že dáta sú syntetické a rok 2025 je modelový
- [x] Upraviť v `README.md` opis dát, aby uvádzal, že sú syntetické
- [x] Skontrolovať legendu grafu „Vnímání trhu práce“ pri šírke okna 1280 px (na jednej snímke prekryla popisky osi)
- [x] Doplniť docstringy funkciám, ktoré ich nemajú (účel, parametre, návratová hodnota)
- [x] Napísať do kódu, prečo používame Plotly a Dash
- [x] Doplniť nové pravidlá čistenia dát do `docs/ARCHITECTURE.md` a `docs/PRUZKUM_DAT.md`

## 3. Používateľské testovanie

- [x] Prvý človek mimo tímu (28. 12. 2026, bez zadaných úloh): preklikal obe záložky, prehľadné a zaujímavé, bez výhrad; niektoré výsledky dotazníka by pocitovo čakal iné, konkrétnu chybu nenašiel
- [ ] Nájsť ešte 1 až 2 ľudí mimo tímu
- [ ] Dať im úlohy: nájsť podiel negatívneho vnímania, zobraziť ženy z roku 2025, nájsť skupinu s najvyššou odozvou firiem, vrátiť filtre späť
- [ ] Zapísať, kde zaváhali a čo povedali
- [ ] Zapracovať pripomienky

## 4. Snímky obrazovky (PNG alebo JPG)

Hotové v `PDF/Snimky/`, 12 grafov je v `PDF/Prezentacia/obrazky/`. Po zmene dashboardu treba prefotiť. Každá snímka potrebuje popis, interpretáciu a využitie pre cieľovú skupinu.

- [x] Celá záložka Dotazník a celá záložka Audit
- [x] Detail každého z 12 grafov
- [x] Detail filtrov, kariet a tlačidiel
- [x] Stav pred použitím filtra a po ňom
- [x] Hodnota pri prejdení myšou
- [x] Prázdny výber a hlásenie o výpadku dát

## 5. Dokumentácia ku kódu (PDF)

- [x] Obsah s číslami strán
- [x] Verzia pre kontrolu kódu: `dokumentace_kod.pdf`, verzia pre grafickú kontrolu: `dokumentace_grafika.pdf`
- [x] Úvod: účel aplikácie, typy grafov, interaktívne prvky
- [x] Každá funkcia: názov, umiestnenie, účel, parametre s typmi, návratová hodnota
- [x] Príklady použitia s reálnymi dátami
- [x] Závislosti s verziami, inštalácia a spustenie krok za krokom

## 6. Prezentácia (PDF alebo PPTX, aspoň 10 slidov)

- [x] Uviesť, že dáta sú syntetické, a rozdiely medzi rokmi 2025 a 2026 neprezentovať ako zistenia
- [x] Úvod: výber a zdroj dát, cieľová skupina, typ dashboardu (analytický) a zdôvodnenie
- [x] Každý graf: typ, prečo sme ho zvolili, aké dáta ukazuje, čím prispieva
- [x] Každý interaktívny prvok: funkcia, umiestnenie, vplyv na grafy
- [x] Správanie grafov pri interakcii a používateľská prívetivosť
- [x] Testovanie: postup, nájdené chyby a ich opravy, spätná väzba používateľov
- [x] Nečakané situácie: aktualizácia dát (treba reštart), chýbajúce a extrémne hodnoty, chybové hlásenia
- [x] Verzia pre kontrolu kódu: `prezentace_kod.pdf`
- [x] Verzia pre grafickú kontrolu: `prezentace_grafika.pdf`

## 7. Odovzdanie

Všetky štyri výstupy sa odovzdávajú dvakrát, lebo ich hodnotia rôzni učitelia.

- [ ] Verzia pre kontrolu kódu: prezentácia, snímky, kód, dokumentácia
- [ ] Verzia pre grafickú kontrolu: prezentácia, snímky, kód, dokumentácia
- [ ] Skontrolovať názvy a formáty súborov
- [ ] Spustiť odovzdaný kód na čistom počítači podľa návodu
