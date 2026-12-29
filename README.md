# Gen Z na trhu práce

Dashboard týmu 6 pro předmět MDIP Interpretace a prezentace dat (zima 2026).
Má dvě záložky: odpovědi generace Z v dotazníku za roky 2025 a 2026 a audit,
který ukazuje, jak firmy odpovídaly na zaslaná CV.

**Data v obou záložkách jsou syntetická a rok 2025 je modelový.** Připravil je
Jan Jonák podle své bakalářské práce [Generace Z na trhu práce](https://theses.unicornuniversity.net/jonak-jan)
(Unicorn Vysoká škola, 2026). Hodnoty se od práce liší, proto dashboard ukazuje
práci s daty, ne skutečná zjištění o trhu práce.

Stav: obě záložky jsou hotové. Skutečná data lze nahrát na CDN ve stejném tvaru,
kód se nezmění.

## Spuštění

Potřebujete Python 3.12 a připojení k internetu. Příkazy spouštějte ve složce,
kde je `app.py`.

### Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Pokud na Ubuntu nebo Debianu první příkaz selže, nainstalujte balík
`python3.12-venv`.

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

Dashboard poběží na http://127.0.0.1:8050. Po úpravě kódu Stop a znovu Run.

## Data

Data nejsou součástí repozitáře. Aplikace je načítá z
`https://cdn.waldhauser.sk/data/janjonak/`. Pokud soubory uložíte do složky
`data/`, použije místní kopie a poběží i bez internetu:

- `kvantititativni_vyzkum_data_2025.csv` (400 odpovědí, syntetická data)
- `kvantititativni_vyzkum_data_2026.csv` (800 odpovědí, syntetická data)
- `audit_cv.csv` (1 350 CV pro 225 firem, syntetická data)
- `kraje.geojson` (hranice krajů pro mapu)

Jinou adresu lze nastavit proměnnou prostředí `DATA_URL`.

## Nasazení

Nasazení je ve větvi `main`.

- `Dockerfile`: Python 3.12, aplikaci spouští gunicorn na portu 8050
  (`app:server`), data si při startu stáhne z CDN.
- `k8s/`: manifesty pro Argo CD (namespace `apps`, doména
  `dashboard.waldhauser.sk`, certifikát Let's Encrypt přes traefik).
- `.github/workflows/main.yml`: ruční workflow „Build and Deploy“, které
  sestaví obraz, nahraje ho do Harboru a změní verzi a CDN uri v `k8s/deployment.yaml`;
  Argo CD změnu nasadí. Nakonec vytvoří tag a GitHub Release.

Číslo verze se zvýší samo podle zaškrtnutých voleb:

| Zaškrtnuto | Příklad z 0.1.4 |
|---|---|
| nic | 0.1.5 |
| minor | 0.2.0 |
| major | 1.0.0 |
| major i minor | 1.1.0 |

První nasazení:

1. DNS záznam `dashboard.waldhauser.sk` musí mířit na cluster.
2. Jednou `kubectl apply -f k8s/argocd-application.yaml`.
3. GitHub → Actions → Build and Deploy → větev `main`, případně zaškrtnout minor nebo major.

Obraz lze vyzkoušet i místně:

```bash
docker build -t mdip-dashboard .
docker run --rm -p 8050:8050 mdip-dashboard
```

## Struktura

| Soubor | Obsah |
|---|---|
| `app.py` | spuštění, rozvržení stránky, záložky |
| `dashboard/data.py` | načtení a čištění dat, výběr podle filtrů, výpočty |
| `dashboard/styl.py` | barvy, velikosti písma, slovníky stylů |
| `dashboard/grafy.py` | funkce vytvářející grafy |
| `dashboard/komponenty.py` | karty a filtry |
| `dashboard/dotaznik.py` | záložka Dotazník |
| `dashboard/audit.py` | záložka Audit |
| `pruzkum_dat.py` | průzkum dat s výpisem do konzole |
| `docs/PRUZKUM_DAT.md` | zjištění z průzkumu dat |
| `docs/ARCHITECTURE.md` | návrh architektury a pravidla vizualizace |
| `docs/navrh/` | papírový návrh dashboardu |
| `PDF/Dokumentacia/` | dokumentace ke kódu (slovensky): verze pro kontrolu kódu a grafiky, zdroj v LaTeXu a obrázky |
| `PDF/Prezentacia/` | prezentace pro kontrolu kódu a grafiky, podklady a snímky grafů |
| `PDF/Snimky/` | snímky obrazovky s popisy (slovensky): PDF, zdroj v LaTeXu a obrázky |

Podrobnosti jsou v [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Kontrolní scénáře

Po úpravě kódu spusťte aplikaci a ověřte tyto hodnoty.

| Záložka a filtry | Očekávaný výsledek |
|---|---|
| Dotazník, vše Všechny | 1 200 respondentů; negativní vnímání 45,0 %; nedostatek příležitostí 64,8 %; doba hledání 1–3 měsíce |
| Dotazník, Rok 2025 | 400 respondentů; grafy ukazují jen rok 2025, osy se nezmění |
| Dotazník, 2025 + Žena + 1997–1999 + Pardubický kraj | prázdný výběr: počet 0, ostatní karty „—“, grafy s vysvětlením |
| Dotazník, Rok 2025 + Žena, Export | CSV se 191 řádky dat a původními názvy sloupců |
| Audit, vše Všechny | 225 firem; 1 350 CV; míra odezvy 24,8 %; pozvání na pohovor 15,6 % |
| Audit, Generace Gen Y | míra odezvy 42,2 % |
| Audit, trychtýř, vše Všechny | Gen Y 450 → 190 → 110 → 44; Gen Z práce 450 → 35 → 22 → 8; Gen Z brigády 450 → 110 → 79 → 25 |
| Audit, 2025 + Karlovarský + Administrativní | prázdný výběr: 0 firem, 0 CV, „—“ |
| Návrat na Všechny nebo Resetovat filtry | znovu celá data, žádné staré hodnoty |

## Spoluautorství AI

Spoluautorem kódu je AI asistent Claude (Anthropic).
