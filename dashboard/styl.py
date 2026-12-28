"""Společný vzhled: barvy, velikosti písma a slovníky stylů.

Cíl: každá barva a velikost je určena jednou a znamená v celém dashboardu totéž.
Patří sem: konstanty barev, velikosti písma, slovníky pro parametr style.
Nepatří sem: komponenty (komponenty.py) ani úprava figur (grafy.py).
Tento modul neimportuje nic z projektu.
"""

# Barvy podle papírového návrhu v docs/navrh.
TMAVA = "#1c3d6e"        # nadpis "Gen Z", rámečky grafů, text
MODRA = "#2ea3dc"        # nadpis "na trhu práce", tlačítka
SVETLE_MODRA = "#d4effa"  # pozadí filtrů a tlačítka Export
SEDA = "#5d6f86"
MRIZKA = "#e6ebf1"
POZADI = "#f7f9fb"

# Roky šetření mají ve všech grafech stejnou barvu i pořadí.
# Tyto dvě barvy nepoužíváme nikde jinde, aby se nepletly.
# Další roky mají barvu připravenou předem, rok mimo seznam bude šedý.
BARVY_ROKU = {"2025": "#35b6e6", "2026": "#3f9d5c", "2027": "#8a5fb5",
              "2028": "#d4a017", "2029": "#c2558f"}

# Skládané grafy mají jako série odpovědi, ne roky. Ano je tmavé, Ne světlé,
# nerozhodné odpovědi šedé, aby šlo o jinou paletu než barvy roků.
BARVY_ODPOVEDI = {"Ano": "#1c3d6e", "Ne": "#9db4cf", "Nevím": "#d5dbe2",
                  "Netýká se mě": "#d5dbe2"}
# Škála od negativní po pozitivní: červené odstíny, šedý střed, modré odstíny.
BARVY_SKALY = {"Velmi negativně": "#b8312f", "Spíše negativně": "#ec8b6b",
               "Neutrálně": "#cfd6de", "Spíše pozitivně": "#7aa6d6",
               "Velmi pozitivně": "#1f4e8c",
               "Ne": "#b8312f", "Spíše ne": "#ec8b6b",
               "Spíše ano": "#7aa6d6", "Ano": "#1f4e8c"}

# Záložka Audit nemá roky jako série, má vlastní dvojice barev.
BARVY_POHLAVI = {"Muž": "#2f6db3", "Žena": "#e08a2e"}
BARVY_POZICE = {"Administrativní": "#6a4c93", "Manuální": "#c9a227"}
BARVY_GENERACI = {"Gen Y": "#1c3d6e", "Gen Z práce": "#4f8fc9", "Gen Z brigády": "#9cc8e8"}
BARVY_MAPY = ["#e3f3fb", "#9fd6f0", "#4fb0e0", "#2273b5", "#163f78"]

# Karty: modrá pro neutrální počty, žlutá a červená pro varovné ukazatele.
BARVA_KARTY_NEUTRALNI = "#4cbbe8"
BARVA_KARTY_VAROVANI = "#ffd43b"
BARVA_KARTY_PROBLEM = "#f0554f"

# Hierarchie textu: nadpis, hodnota karty, nadpis grafu, popisky, poznámky.
PISMO = "Arial, sans-serif"
# clamp(nejméně, podle šířky okna, nejvíce): na mobilu se nadpis sám zmenší.
VELIKOST_NADPISU = "clamp(28px, 8vw, 46px)"
VELIKOST_HODNOTY = "34px"
VELIKOST_NADPISU_GRAFU = 17
VELIKOST_TEXTU = 13
VELIKOST_POZNAMKY = "12px"

STYL_RADKU = {"display": "flex", "flexWrap": "wrap", "gap": "18px"}
STYL_KARTY = {"borderRadius": "14px", "padding": "18px 20px",
              "flex": "1 1 210px", "minWidth": 0, "color": TMAVA,
              "border": f"2px solid {TMAVA}"}
STYL_RAMECKU = {"flex": "1 1 460px", "minWidth": 0, "backgroundColor": "white",
                "border": f"2px solid {TMAVA}", "borderRadius": "14px",
                "overflow": "hidden"}
STYL_PANELU_FILTRU = {"backgroundColor": "white", "padding": "20px",
                      "borderRadius": "14px", "marginBottom": "18px",
                      "border": f"2px solid {TMAVA}"}
STYL_TLACITKA = {"backgroundColor": SVETLE_MODRA, "color": TMAVA,
                 "border": f"2px solid {TMAVA}", "borderRadius": "20px",
                 "padding": "8px 22px", "fontWeight": "700", "fontSize": "15px",
                 "cursor": "pointer", "textDecoration": "none",
                 "fontFamily": PISMO, "letterSpacing": "1px"}
STYL_ZALOZKY = {"border": f"2px solid {TMAVA}", "borderRadius": "20px",
                "padding": "8px 20px", "marginLeft": "8px", "color": TMAVA,
                "backgroundColor": "white", "fontWeight": "700",
                "letterSpacing": "1px"}
STYL_VYBRANE_ZALOZKY = {**STYL_ZALOZKY, "backgroundColor": TMAVA, "color": "white"}
STYL_STRANKY = {"fontFamily": PISMO, "color": TMAVA,
                "backgroundColor": POZADI, "maxWidth": "1280px",
                "margin": "0 auto", "padding": "clamp(10px, 3vw, 24px)"}
# Na širokém okně posune záložky nahoru vedle nadpisu. V okně užším než 980 px
# by nadpis překryly, proto tam posun není (výraz vyjde 0) a záložky jsou pod ním.
POSUN_ZALOZEK = "clamp(-52px, calc((980px - 100vw) * 100), 0px)"
STYL_UPOZORNENI = {"fontSize": "14px", "fontWeight": "700", "color": "#b8312f",
                   "margin": "8px 0 0"}
