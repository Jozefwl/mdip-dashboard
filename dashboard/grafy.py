"""2. Grafy: každá funkce dostane již vyfiltrovaná data a vrátí figuru Plotly.

Cíl: jeden graf, jedna funkce vytvor_graf_..., jedno sdělení.
Patří sem: uprav_graf, prazdny_graf a funkce vytvor_graf_... pro každý graf.
Nepatří sem: filtrování dat (data.py) ani komponenty Dash. Modul neimportuje dash;
z data.py bere jen konstanty a pomocné výpočty (podíly, míra odezvy).
Pravidla: osa sloupců začíná nulou, rozsah procentní osy se s filtry nemění,
kde jsou roky série, má 2025 a 2026 vždy stejnou barvu, prázdný výběr vrací
prazdny_graf. Typ grafu volíme podle typu otázky.
Nad každou funkcí je komentář s účelem grafu.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from dashboard import styl
from dashboard.data import (MAX_FIREM_V_KRAJI, POLOHY_POPISKU, PORADI_DELKY_HLEDANI,
                            PORADI_DOSTUPNOSTI, PORADI_GENERACI, PORADI_ODMITNUTI,
                            PORADI_PRAXE, PORADI_STEREOTYPU, PORADI_VLIVU_VEKU,
                            PORADI_VNIMANI, PREFERENCE, kraje_geojson, mira_odezvy,
                            podily_podle_roku, roky)

# Roky jako text: v grafech jsou to názvy sérií a kategorie, ne čísla.
# První položka seznamu roky je volba Všechny, proto ji vynecháme.
TEXTY_ROKU = [str(rok) for rok in roky[1:]]
# Barvy všech roků v datech. Rok, který v styl.py barvu nemá, bude šedý.
BARVY_ROKU = {rok: styl.BARVY_ROKU.get(rok, styl.SEDA) for rok in TEXTY_ROKU}


def uprav_graf(fig, vyska=360):
    """Společný vzhled všech grafů: písmo, okraje, mřížka, legenda mimo graf."""
    fig.update_layout(
        template="plotly_white", font=dict(family="Arial", color=styl.TMAVA,
                                           size=styl.VELIKOST_TEXTU),
        paper_bgcolor="white", plot_bgcolor="white", height=vyska,
        margin=dict(l=60, r=25, t=70, b=55), separators=", ",
        title_font_size=styl.VELIKOST_NADPISU_GRAFU, bargap=0.25,
        legend=dict(orientation="h", x=1, xanchor="right", y=1.12, title_text=""),
    )
    # Mřížka jen na ose hodnot. Zoom a posun u sloupcových grafů vypínáme,
    # jinak si uživatel může omylem "rozbít" osu (viz docs/ARCHITECTURE.md).
    fig.update_xaxes(gridcolor=styl.MRIZKA, fixedrange=True)
    fig.update_yaxes(gridcolor=styl.MRIZKA, fixedrange=True)
    return fig


def prazdny_graf(nadpis):
    """Graf s vysvětlením pro výběr, ve kterém nejsou žádná data."""
    fig = go.Figure()
    fig.add_annotation(text="Pro tento výběr nejsou žádná data.<br>Změňte filtry.",
                       x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=16, color=styl.SEDA))
    fig.update_layout(title=nadpis)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return uprav_graf(fig)


# Grafy záložky Dotazník. Všechny porovnávají podíly odpovědí v letech 2025 a 2026.
# Typ grafu volíme podle typu otázky (viz docs/ARCHITECTURE.md, část 5).
def osa_procent(nejvyssi_podil):
    """Pevný rozsah procentní osy, aby malá skupina nevypadala dramatičtěji než celek.

    Když podíl v malé skupině přeleze 60 %, ukážeme celou škálu 0-100,
    protože oříznutý sloupec by lhal víc než větší osa.
    """
    if nejvyssi_podil > 60:
        return dict(range=[0, 100], dtick=20, ticksuffix=" %", title_text="")
    return dict(range=[0, 60], dtick=10, ticksuffix=" %", title_text="")


def uprav_osu_roku(fig):
    """Svislá osa s roky: starší rok nahoře, stejně jako v legendě ostatních grafů."""
    # Roky jsou zde kategorie; bez type="category" by z nich Plotly udělal čísla.
    fig.update_yaxes(type="category", categoryorder="array", categoryarray=TEXTY_ROKU,
                     autorange="reversed", ticksuffix="  ", title_text="",
                     showgrid=False)


def vytvor_graf_skladany(data, sloupec, poradi, nadpis):
    """Skládaný pruh do 100 %: jeden řádek za rok, série jsou odpovědi.

    Hodí se pro odpovědi, které dohromady tvoří celek (Ano / Nevím / Ne).
    """
    podily = podily_podle_roku(data, sloupec, poradi)
    if podily.empty:
        return prazdny_graf(nadpis)
    fig = px.bar(podily, x="podil", y="rok", color="odpoved", orientation="h",
                 title=nadpis, barmode="stack",
                 category_orders={"odpoved": poradi},
                 color_discrete_map=styl.BARVY_ODPOVEDI)
    fig.update_traces(texttemplate="%{x:.0f} %", textposition="inside",
                      insidetextanchor="middle",
                      hovertemplate="%{fullData.name}<br>%{y}: %{x:.1f} %<extra></extra>")
    fig.update_xaxes(range=[0, 100], dtick=20, ticksuffix=" %", title_text="")
    uprav_graf(fig)
    uprav_osu_roku(fig)
    return fig


def vytvor_graf_divergentni(data, sloupec, poradi, zaporne, stredni, kladne, nadpis):
    """Divergentní pruh pro škálu odpovědí: negativní vlevo od nuly, pozitivní vpravo.

    zaporne a kladne jsou seřazené od nuly ven. Střední odpověď (např. Neutrálně)
    rozdělíme napůl na obě strany, jak je u Likertových škál zvykem.
    Škála bez střední odpovědi má stredni=None.
    """
    podily = podily_podle_roku(data, sloupec, poradi)
    if podily.empty:
        return prazdny_graf(nadpis)

    # 1. Vrstvy pruhu: odpověď a číslo, kterým její podíl násobíme.
    # Záporné číslo kreslí doleva, polovina patří střední odpovědi.
    # Série se skládají od nuly v pořadí přidání, proto jdeme od středu ven.
    vrstvy = []
    if stredni is not None:
        vrstvy.append((stredni, -0.5))
        vrstvy.append((stredni, 0.5))
    for odpoved in zaporne:
        vrstvy.append((odpoved, -1))
    for odpoved in kladne:
        vrstvy.append((odpoved, 1))

    fig = go.Figure()
    for odpoved, nasobek in vrstvy:
        cast = podily.loc[podily["odpoved"] == odpoved]
        # Střední odpověď má dvě vrstvy, v legendě ji ale chceme jen jednou.
        # Pořadí v legendě určuje legendrank, ne pořadí přidání.
        fig.add_trace(go.Bar(
            x=cast["podil"] * nasobek, y=cast["rok"], orientation="h", name=odpoved,
            marker_color=styl.BARVY_SKALY[odpoved], legendgroup=odpoved,
            legendrank=poradi.index(odpoved), showlegend=nasobek != 0.5,
            customdata=cast["podil"],
            hovertemplate=odpoved + "<br>%{y}: %{customdata:.1f} %<extra></extra>",
        ))

    # 2. Na konce pruhů napíšeme součet negativních a pozitivních odpovědí,
    # aby hlavní sdělení bylo čitelné i bez najetí myší.
    nejdelsi_strana = 0
    for rok in podily["rok"].unique():
        cast = podily.loc[podily["rok"] == rok]
        soucet_zapornych = cast.loc[cast["odpoved"].isin(zaporne), "podil"].sum()
        soucet_kladnych = cast.loc[cast["odpoved"].isin(kladne), "podil"].sum()
        polovina_stredu = cast.loc[cast["odpoved"] == stredni, "podil"].sum() / 2
        levy_konec = soucet_zapornych + polovina_stredu
        pravy_konec = soucet_kladnych + polovina_stredu
        nejdelsi_strana = max(nejdelsi_strana, levy_konec, pravy_konec)
        # Na kategoriální ose se poloha anotace zadává pořadím kategorie, ne textem.
        radek = TEXTY_ROKU.index(rok)
        fig.add_annotation(x=-levy_konec, y=radek, text=f"{soucet_zapornych:.0f} %",
                           xanchor="right", showarrow=False, xshift=-4)
        fig.add_annotation(x=pravy_konec, y=radek, text=f"{soucet_kladnych:.0f} %",
                           xanchor="left", showarrow=False, xshift=4)

    # 3. Osa má pevný rozsah 80 % na obě strany. Rozšíříme ji jen tehdy,
    # když by se do ní pruh malé skupiny s popiskem nevešel.
    rozsah = 80
    if nejdelsi_strana > 70:
        rozsah = 100
    znacky = list(range(-rozsah, rozsah + 1, 20))
    fig.update_layout(title=nadpis, barmode="relative")
    fig.update_xaxes(range=[-rozsah, rozsah], tickvals=znacky,
                     ticktext=[f"{abs(z)} %" for z in znacky], zeroline=True,
                     zerolinecolor=styl.TMAVA, zerolinewidth=1.5, title_text="")
    uprav_graf(fig)
    uprav_osu_roku(fig)
    # Pět položek legendy se nahoru nevejde, dáváme ji pod graf.
    fig.update_layout(legend=dict(y=-0.15, x=0.5, xanchor="center", yanchor="top"),
                      margin=dict(b=75))
    return fig


# Účel: kolik respondentů si myslí, že jim věk brání v přijetí.
# Tři odpovědi tvoří celek, proto skládaný pruh do 100 %.
def vytvor_graf_vlivu_veku(data):
    return vytvor_graf_skladany(data, "vek_ovlivnuje_prijeti", PORADI_VLIVU_VEKU,
                                "Ovlivňuje věk šanci na přijetí?")


# Účel: jak respondenti vnímají český trh práce. Škála od negativní po pozitivní,
# proto divergentní pruh; na první pohled je vidět, která strana převažuje.
def vytvor_graf_vnimani(data):
    return vytvor_graf_divergentni(
        data, "vnimani_trhu", PORADI_VNIMANI,
        zaporne=["Spíše negativně", "Velmi negativně"],
        stredni="Neutrálně",
        kladne=["Spíše pozitivně", "Velmi pozitivně"],
        nadpis="Vnímání trhu práce",
    )


# Účel: jak dlouho respondenti hledali poslední zaměstnání (rozdělení podle roku).
# Odpovědi mají dlouhé názvy, proto vodorovné sloupce.
def vytvor_graf_delky_hledani(data):
    nadpis = "Doba hledání posledního zaměstnání"
    podily = podily_podle_roku(data, "delka_hledani", PORADI_DELKY_HLEDANI)
    if podily.empty:
        return prazdny_graf(nadpis)
    fig = px.bar(podily, x="podil", y="odpoved", color="rok", orientation="h",
                 title=nadpis, barmode="group", color_discrete_map=BARVY_ROKU)
    fig.update_traces(texttemplate="%{x:.0f} %", textposition="outside",
                      textfont_size=11, cliponaxis=False,
                      hovertemplate="%{y}<br>%{x:.1f} %<extra>%{fullData.name}</extra>")
    uprav_graf(fig)
    fig.update_xaxes(osa_procent(podily["podil"].max()))
    # Pořadí odpovědí čteme shora dolů, proto je osa kategorií obrácená.
    fig.update_yaxes(categoryorder="array", categoryarray=PORADI_DELKY_HLEDANI,
                     autorange="reversed", ticksuffix="  ", title_text="",
                     showgrid=False)
    return fig


# Účel: kolikrát byli respondenti při hledání práce odmítnuti (rozdělení podle roku).
def vytvor_graf_odmitnuti(data):
    nadpis = "Počet odmítnutí uchazeče"
    podily = podily_podle_roku(data, "pocet_odmitnuti", PORADI_ODMITNUTI)
    if podily.empty:
        return prazdny_graf(nadpis)
    fig = px.bar(podily, x="odpoved", y="podil", color="rok",
                 title=nadpis, barmode="group", color_discrete_map=BARVY_ROKU)
    fig.update_traces(texttemplate="%{y:.0f} %", textposition="outside",
                      textfont_size=11, cliponaxis=False,
                      hovertemplate="%{x}<br>%{y:.1f} %<extra>%{fullData.name}</extra>")
    uprav_graf(fig)
    # Poslední odpověď je na osu dlouhá, proto ji zalomíme na dva řádky.
    popisky = ["0×", "1–3×", "4–6×", "Více než 6×", "Dosud se<br>neucházel/a"]
    fig.update_xaxes(categoryorder="array", categoryarray=PORADI_ODMITNUTI,
                     tickvals=PORADI_ODMITNUTI, ticktext=popisky, title_text="",
                     showgrid=False)
    fig.update_yaxes(osa_procent(podily["podil"].max()))
    return fig


# Účel: jak respondenti vidí požadavek praxe u juniorských pozic.
# Tři části celku, proto prstencový graf; každý rok má vlastní prstenec.
def vytvor_graf_praxe(data):
    nadpis = "Praxe u juniorských pracovních pozic"
    podily = podily_podle_roku(data, "pozadavek_praxe", PORADI_PRAXE)
    if podily.empty:
        return prazdny_graf(nadpis)
    vybrane_roky = podily["rok"].unique()
    # Každý prstenec dostane svou část šířky grafu.
    sirka = 1 / len(vybrane_roky)
    fig = go.Figure()
    for i, rok in enumerate(vybrane_roky):
        cast = podily.loc[podily["rok"] == rok]
        zacatek = i * sirka
        fig.add_trace(go.Pie(
            labels=cast["odpoved"], values=cast["podil"], hole=0.55, sort=False,
            direction="clockwise", domain=dict(x=[zacatek + 0.02, zacatek + sirka - 0.02]),
            marker=dict(colors=[styl.BARVY_ODPOVEDI[o] for o in cast["odpoved"]],
                        line=dict(color="white", width=2)),
            texttemplate="%{value:.0f} %", name=rok,
            hovertemplate="%{label}: %{value:.1f} %<extra>" + rok + "</extra>",
        ))
        fig.add_annotation(text=f"<b>{rok}</b>", x=zacatek + sirka / 2, y=0.5, xanchor="center",
                           xref="paper", yref="paper", showarrow=False,
                           font=dict(size=18, color=BARVY_ROKU[rok]))
    fig.update_layout(title=nadpis)
    uprav_graf(fig)
    fig.update_layout(legend=dict(y=-0.05, x=0.5, xanchor="center", yanchor="top"))
    return fig


# Účel: kolik respondentů vidí na trhu dost pracovních příležitostí.
# Škála od Ne po Ano, proto divergentní pruh jako u vnímání trhu.
def vytvor_graf_dostupnosti(data):
    return vytvor_graf_divergentni(
        data, "dostupnost_prilezitosti", PORADI_DOSTUPNOSTI,
        zaporne=["Spíše ne", "Ne"],
        stredni=None,
        kladne=["Spíše ano", "Ano"],
        nadpis="Dostupnost pracovních příležitostí",
    )


# Účel: kolik respondentů se setkalo se stereotypem nebo předsudkem kvůli věku.
def vytvor_graf_stereotypu(data):
    return vytvor_graf_skladany(data, "stereotyp", PORADI_STEREOTYPU,
                                "Setkali se se stereotypy a předsudky?")


# Účel: co je pro Gen Z při výběru práce důležité a jak se to mezi roky změnilo.
# Osm položek a několik roků: bodový graf, kde čára spojuje roky jedné položky.
def vytvor_graf_preferenci(data):
    nadpis = "Preference Gen Z: co je při výběru práce důležité"
    if data.empty:
        return prazdny_graf(nadpis)

    # 1. Podíl odpovědí Ano v %: řádky jsou roky, sloupce jednotlivé položky.
    # Ano je 1, Ne je 0 a chybějící odpověď zůstane prázdná, průměr ji vynechá.
    odpovedi = data[list(PREFERENCE)]
    odpovedi_ano = (odpovedi == "Ano").astype(float).where(odpovedi.notna())
    odpovedi_ano = odpovedi_ano.rename(columns=PREFERENCE)
    podily = odpovedi_ano.groupby(data["rok"]).mean() * 100
    # Položky řadíme podle podílu v celém výběru, nejdůležitější nahoře.
    poradi = odpovedi_ano.mean().sort_values(ascending=False).index.tolist()
    podily = podily[poradi]

    # 2. Šedá čára mezi roky. S jedním vybraným rokem není co spojovat.
    fig = go.Figure()
    if len(podily) > 1:
        x_cary = []
        y_cary = []
        for polozka in poradi:
            # None čáru přeruší, aby se jednotlivé položky nespojily.
            x_cary += podily[polozka].tolist() + [None]
            y_cary += [polozka] * len(podily) + [None]
        fig.add_trace(go.Scatter(x=x_cary, y=y_cary, mode="lines", showlegend=False,
                                 line=dict(color=styl.MRIZKA, width=6), hoverinfo="skip"))

    # 3. Body. Nejvyšší hodnota má popisek vpravo, nejnižší vlevo a ostatní nad bodem,
    # aby si popisky jednotlivých roků nepřekážely.
    nejvyssi = podily.max()
    nejnizsi = podily.min()
    for rok in podily.index:
        hodnoty = podily.loc[rok]
        pozice_popisku = []
        for polozka in poradi:
            if hodnoty[polozka] == nejvyssi[polozka]:
                pozice_popisku.append("middle right")
            elif hodnoty[polozka] == nejnizsi[polozka]:
                pozice_popisku.append("middle left")
            else:
                pozice_popisku.append("top center")
        fig.add_trace(go.Scatter(
            x=hodnoty, y=poradi, mode="markers+text", name=str(rok),
            marker=dict(color=BARVY_ROKU[str(rok)], size=13),
            texttemplate="%{x:.0f} %", textposition=pozice_popisku,
            textfont=dict(size=11), cliponaxis=False,
            hovertemplate="%{y}<br>%{x:.1f} %<extra>" + str(rok) + "</extra>",
        ))
    fig.update_layout(title=nadpis)
    fig.update_xaxes(range=[0, 100], dtick=20, ticksuffix=" %", title_text="")
    fig.update_yaxes(categoryorder="array", categoryarray=poradi, autorange="reversed",
                     ticksuffix="  ", title_text="")
    uprav_graf(fig, vyska=400)
    fig.update_yaxes(showgrid=False)
    return fig


# Grafy záložky Audit. Data auditu jsou zatím simulovaná.

# Účel: kde jsou oslovené firmy. Kraj s nulou zůstává na mapě vidět,
# barevná škála je pevná pro celý audit, aby se kraje daly porovnat i po filtru.
def vytvor_graf_mapy(data):
    nadpis = "Oslovené firmy v rámci krajů"
    if data.empty:
        return prazdny_graf(nadpis)
    firmy = data.groupby("kraj")["id_firmy"].nunique()
    firmy = firmy.reindex(list(POLOHY_POPISKU), fill_value=0)
    fig = go.Figure(go.Choropleth(
        geojson=kraje_geojson, featureidkey="properties.kraj",
        locations=firmy.index, z=firmy.values, zmin=0, zmax=MAX_FIREM_V_KRAJI,
        colorscale=styl.BARVY_MAPY, marker_line_color=styl.TMAVA, marker_line_width=1.2,
        colorbar=dict(title="firem", thickness=14, len=0.8),
        hovertemplate="%{location}<br>%{z} firem<extra></extra>",
    ))
    # Čísla přímo v krajích, aby se mapa dala číst i bez najetí myší.
    # Na tmavších krajích je tmavé číslo špatně čitelné, tam píšeme bíle.
    barvy_cisel = []
    for pocet in firmy:
        if pocet > MAX_FIREM_V_KRAJI / 2:
            barvy_cisel.append("white")
        else:
            barvy_cisel.append(styl.TMAVA)
    fig.add_trace(go.Scattergeo(
        lon=[POLOHY_POPISKU[k][0] for k in firmy.index],
        lat=[POLOHY_POPISKU[k][1] for k in firmy.index],
        text=firmy.astype(str), mode="text", hoverinfo="skip",
        textfont=dict(size=15, family="Arial Black, Arial", color=barvy_cisel),
        showlegend=False,
    ))
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(title=nadpis)
    uprav_graf(fig, vyska=470)
    fig.update_layout(margin=dict(l=10, r=10, t=60, b=10))
    return fig


# Účel: jak často firmy odpověděly na CV podle generace uchazeče a pohlaví.
def vytvor_graf_reakci_generace(data):
    nadpis = "Reakce podle generace (% CV s odpovědí)"
    miry = mira_odezvy(data, ["generace", "pohlavi"])
    if miry.empty:
        return prazdny_graf(nadpis)
    fig = px.bar(miry, x="generace", y="mira", color="pohlavi",
                 title=nadpis, barmode="group", custom_data=["pocet"],
                 category_orders={"generace": PORADI_GENERACI, "pohlavi": ["Muž", "Žena"]},
                 color_discrete_map=styl.BARVY_POHLAVI)
    fig.update_traces(texttemplate="%{y:.0f} %", textposition="outside", cliponaxis=False,
                      hovertemplate="%{x}, %{fullData.name}<br>"
                                    "%{y:.1f} % z %{customdata[0]} CV<extra></extra>")
    uprav_graf(fig)
    fig.update_xaxes(title_text="", showgrid=False)
    fig.update_yaxes(osa_procent(miry["mira"].max()))
    return fig


# Účel: jak se míra odezvy liší mezi administrativními a manuálními pozicemi
# u jednotlivých generací. Dvě kategorie naráz, proto tepelná mapa s % v buňkách.
def vytvor_graf_reakci_pozice(data):
    nadpis = "Reakce podle typu pozice (% CV s odpovědí)"
    miry = mira_odezvy(data, ["typ_pozice", "generace"])
    if miry.empty:
        return prazdny_graf(nadpis)
    tabulka = miry.pivot(index="typ_pozice", columns="generace", values="mira")
    tabulka = tabulka.reindex(columns=PORADI_GENERACI)
    fig = go.Figure(go.Heatmap(
        z=tabulka.values, x=tabulka.columns, y=tabulka.index,
        # Škála je pevná 0-60 %. Vyšší hodnota má nejtmavší barvu,
        # číslo v buňce je ale vždy přesné.
        zmin=0, zmax=60, colorscale=styl.BARVY_MAPY, xgap=4, ygap=4,
        texttemplate="%{z:.0f} %", textfont=dict(size=16),
        colorbar=dict(ticksuffix=" %", thickness=14, len=0.8),
        hovertemplate="%{y}, %{x}<br>%{z:.1f} %<extra></extra>",
    ))
    fig.update_layout(title=nadpis)
    fig.update_yaxes(ticksuffix="  ", title_text="")
    fig.update_xaxes(title_text="", side="bottom")
    uprav_graf(fig)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    return fig


# Účel: kolik CV prošlo jednotlivými kroky náboru, zvlášť pro každou generaci.
# Kroky jdou po sobě a ubývá jich, proto trychtýř. Tři malé trychtýře vedle sebe
# jako v papírovém návrhu; přes sebe by se navzájem zakrývaly.
def vytvor_graf_trychtyre(data):
    nadpis = "Trychtýř náborového řízení"
    # Trychtýř potřebuje u každého CV generaci i výsledek všech kroků.
    data = data.dropna(subset=["generace", "reakce", "pohovor", "nabidka"])
    if data.empty:
        return prazdny_graf(nadpis)
    kroky = ["Odeslaná CV", "Reakce na CV", "Pozvání na pohovor", "Nabídka práce"]
    generace = [g for g in PORADI_GENERACI if g in set(data["generace"])]
    fig = make_subplots(rows=1, cols=len(generace), shared_yaxes=True,
                        subplot_titles=generace, horizontal_spacing=0.03)
    for i, nazev in enumerate(generace, start=1):
        cast = data.loc[data["generace"] == nazev]
        pocty = [len(cast), int(cast["reakce"].sum()), int(cast["pohovor"].sum()),
                 int(cast["nabidka"].sum())]
        fig.add_trace(go.Funnel(
            y=kroky, x=pocty, name=nazev, showlegend=False,
            marker=dict(color=styl.BARVY_GENERACI[nazev]),
            # První krok je vždy nejširší, popisek se do něj vejde; ostatní vedle.
            textposition=["inside", "outside", "outside", "outside"],
            texttemplate="%{value} (%{percentInitial:.0%})",
            connector=dict(fillcolor=styl.MRIZKA, line=dict(width=0)),
            hovertemplate=nazev + "<br>%{y}: %{value} CV"
                          "<br>%{percentInitial:.1%} odeslaných<extra></extra>",
        ), row=1, col=i)
    fig.update_layout(title=nadpis)
    fig.update_yaxes(ticksuffix="  ", title_text="")
    uprav_graf(fig, vyska=400)
    fig.update_xaxes(showgrid=False, visible=False)
    fig.update_yaxes(showgrid=False)
    return fig
