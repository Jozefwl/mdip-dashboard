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

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from dashboard import styl
from dashboard.data import (MAX_FIREM_V_KRAJI, POLOHY_POPISKU, PORADI_DELKY_HLEDANI,
                            PORADI_GENERACI, PORADI_ODMITNUTI, PORADI_PRAXE,
                            PORADI_STEREOTYPU, PORADI_VLIVU_VEKU, PREFERENCE, ROKY,
                            kraje_geojson, mira_odezvy, podily_podle_roku)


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
def nastav_osu_hodnot(fig, max_osy, vodorovne):
    """Pevný rozsah procentní osy, aby malá skupina nevypadala dramatičtěji než celek."""
    krok = 20 if max_osy > 60 else 10
    osa = dict(range=[0, max_osy], dtick=krok, ticksuffix=" %", title_text="")
    if vodorovne:
        fig.update_xaxes(**osa)
    else:
        fig.update_yaxes(**osa)


def vytvor_graf_podilu(data, sloupec, poradi, nadpis, vodorovne=False, max_osy=100,
                       popisky=None):
    """Seskupené sloupce: jedna série za každý rok, podíl v % v rámci roku.

    Hodí se pro pořadové odpovědi, kde nás zajímá tvar rozdělení.
    popisky: kratší text na osu pro dlouhé odpovědi, {odpověď: popisek}.
    """
    if data.empty:
        return prazdny_graf(nadpis)
    podily = podily_podle_roku(data, sloupec, poradi)
    fig = go.Figure()
    for rok in ROKY:
        cast = podily.loc[podily["rok"] == rok]
        if cast.empty:
            continue
        if vodorovne:
            fig.add_trace(go.Bar(x=cast["podil"], y=cast["odpoved"], orientation="h",
                                 name=str(rok), marker_color=styl.BARVY_ROKU[rok],
                                 texttemplate="%{x:.0f} %", textposition="outside",
                                 hovertemplate="%{y}<br>%{x:.1f} %<extra>" + str(rok) + "</extra>"))
        else:
            fig.add_trace(go.Bar(x=cast["odpoved"], y=cast["podil"],
                                 name=str(rok), marker_color=styl.BARVY_ROKU[rok],
                                 texttemplate="%{y:.0f} %", textposition="outside",
                                 hovertemplate="%{x}<br>%{y:.1f} %<extra>" + str(rok) + "</extra>"))
    fig.update_traces(cliponaxis=False, textfont_size=11)
    # Když podíl v malé skupině přeleze maximum, ukážeme celou škálu 0-100,
    # protože oříznutý sloupec by lhal víc než větší osa.
    if podily["podil"].max() > max_osy:
        max_osy = 100
    osa_kategorii = dict(categoryorder="array", categoryarray=poradi, title_text="",
                         ticksuffix="  " if vodorovne else "")
    if popisky:
        osa_kategorii["tickvals"] = poradi
        osa_kategorii["ticktext"] = [popisky.get(o, o) for o in poradi]
    fig.update_layout(title=nadpis, barmode="group")
    nastav_osu_hodnot(fig, max_osy, vodorovne)
    if vodorovne:
        # Pořadí odpovědí čteme shora dolů, proto je osa kategorií obrácená.
        fig.update_yaxes(**osa_kategorii, autorange="reversed")
    else:
        fig.update_xaxes(**osa_kategorii)
    uprav_graf(fig)
    fig.update_xaxes(showgrid=vodorovne)
    fig.update_yaxes(showgrid=not vodorovne)
    return fig


def vytvor_graf_skladany(data, sloupec, poradi, nadpis):
    """Skládaný pruh do 100 %: jeden řádek za rok, série jsou odpovědi.

    Hodí se pro odpovědi, které dohromady tvoří celek (Ano / Nevím / Ne).
    """
    if data.empty:
        return prazdny_graf(nadpis)
    podily = podily_podle_roku(data, sloupec, poradi)
    podily["rok"] = podily["rok"].astype(str)
    fig = go.Figure()
    for odpoved in poradi:
        cast = podily.loc[podily["odpoved"] == odpoved]
        fig.add_trace(go.Bar(x=cast["podil"], y=cast["rok"], orientation="h",
                             name=odpoved, marker_color=styl.BARVY_ODPOVEDI[odpoved],
                             texttemplate="%{x:.0f} %", textposition="inside",
                             insidetextanchor="middle",
                             hovertemplate=odpoved + "<br>%{y}: %{x:.1f} %<extra></extra>"))
    fig.update_layout(title=nadpis, barmode="stack", legend_traceorder="normal")
    nastav_osu_hodnot(fig, 100, vodorovne=True)
    # Starší rok nahoře, stejně jako v legendě ostatních grafů.
    # Roky jsou zde kategorie; bez type="category" by z nich Plotly udělal čísla.
    fig.update_yaxes(type="category", categoryorder="array",
                     categoryarray=[str(r) for r in ROKY],
                     autorange="reversed", ticksuffix="  ", title_text="")
    uprav_graf(fig)
    fig.update_yaxes(showgrid=False)
    return fig


def vytvor_graf_divergentni(data, sloupec, zaporne, stredni, kladne, nadpis, max_osy=80):
    """Divergentní pruh pro škálu odpovědí: negativní vlevo od nuly, pozitivní vpravo.

    zaporne a kladne jsou seřazené od nuly ven. Střední odpověď (např. Neutrálně)
    rozdělíme napůl na obě strany, jak je u Likertových škál zvykem.
    """
    if data.empty:
        return prazdny_graf(nadpis)
    poradi = list(reversed(zaporne)) + ([stredni] if stredni else []) + kladne
    podily = podily_podle_roku(data, sloupec, poradi)
    podily["rok"] = podily["rok"].astype(str)
    fig = go.Figure()
    # Při barmode="relative" se série skládají od nuly v pořadí přidání,
    # proto přidáváme od středu ven. Pořadí v legendě určuje legendrank.
    poradi_vrstev = []
    if stredni:
        poradi_vrstev += [(stredni, -0.5), (stredni, 0.5)]
    poradi_vrstev += [(o, -1) for o in zaporne] + [(o, 1) for o in kladne]
    for odpoved, smer in poradi_vrstev:
        cast = podily.loc[podily["odpoved"] == odpoved]
        fig.add_trace(go.Bar(
            x=cast["podil"] * smer, y=cast["rok"], orientation="h", name=odpoved,
            marker_color=styl.BARVY_SKALY[odpoved], legendgroup=odpoved,
            legendrank=poradi.index(odpoved), showlegend=smer != 0.5,
            customdata=cast["podil"],
            hovertemplate=odpoved + "<br>%{y}: %{customdata:.1f} %<extra></extra>",
        ))
    # Na konce pruhů napíšeme součet negativních a pozitivních odpovědí,
    # aby hlavní sdělení bylo čitelné i bez najetí myší.
    nejvic = 0
    for rok in podily["rok"].unique():
        cast = podily.loc[podily["rok"] == rok]
        stred = cast.loc[cast["odpoved"] == stredni, "podil"].sum() / 2
        vlevo = cast.loc[cast["odpoved"].isin(zaporne), "podil"].sum()
        vpravo = cast.loc[cast["odpoved"].isin(kladne), "podil"].sum()
        nejvic = max(nejvic, vlevo + stred, vpravo + stred)
        # Na kategoriální ose se poloha anotace zadává pořadím kategorie, ne textem.
        radek = ROKY.index(int(rok))
        fig.add_annotation(x=-(vlevo + stred), y=radek, text=f"{vlevo:.0f} %",
                           xanchor="right", showarrow=False, xshift=-4)
        fig.add_annotation(x=vpravo + stred, y=radek, text=f"{vpravo:.0f} %",
                           xanchor="left", showarrow=False, xshift=4)
    # Kdyby malá skupina měla na jedné straně víc než max_osy, rozšíříme osu.
    if nejvic > max_osy - 10:
        max_osy = 100
    hodnoty = list(range(-max_osy, max_osy + 1, 20))
    fig.update_layout(title=nadpis, barmode="relative")
    fig.update_xaxes(range=[-max_osy, max_osy], tickvals=hodnoty,
                     ticktext=[f"{abs(h)} %" for h in hodnoty], zeroline=True,
                     zerolinecolor=styl.TMAVA, zerolinewidth=1.5, title_text="")
    # Roky jsou zde kategorie; bez type="category" by z nich Plotly udělal čísla.
    fig.update_yaxes(type="category", categoryorder="array",
                     categoryarray=[str(r) for r in ROKY],
                     autorange="reversed", ticksuffix="  ", title_text="")
    uprav_graf(fig)
    # Pět položek legendy se nahoru nevejde, dáváme ji pod graf.
    fig.update_layout(legend=dict(y=-0.15, x=0.5, xanchor="center", yanchor="top"),
                      margin=dict(b=75))
    fig.update_yaxes(showgrid=False)
    return fig


# Účel: kolik respondentů si myslí, že jim věk brání v přijetí.
# Tři odpovědi tvoří celek, proto skládaný pruh do 100 %.
def vytvor_graf_vlivu_veku(data):
    return vytvor_graf_skladany(data, "vek_ovlivnuje_prijeti", PORADI_VLIVU_VEKU,
                                "Ovlivňuje věk šanci na přijetí?")


# Účel: jak respondenti vnímají český trh práce. Škála od negativní po pozitivní,
# proto divergentní pruh; na první pohled je vidět, která strana převažuje.
def vytvor_graf_vnimani(data):
    return vytvor_graf_divergentni(data, "vnimani_trhu",
                                   ["Spíše negativně", "Velmi negativně"], "Neutrálně",
                                   ["Spíše pozitivně", "Velmi pozitivně"],
                                   "Vnímání trhu práce")


# Účel: jak dlouho respondenti hledali poslední zaměstnání (rozdělení podle roku).
def vytvor_graf_delky_hledani(data):
    return vytvor_graf_podilu(data, "delka_hledani", PORADI_DELKY_HLEDANI,
                              "Doba hledání posledního zaměstnání", vodorovne=True,
                              max_osy=60)


# Účel: kolikrát byli respondenti při hledání práce odmítnuti (rozdělení podle roku).
def vytvor_graf_odmitnuti(data):
    return vytvor_graf_podilu(data, "pocet_odmitnuti", PORADI_ODMITNUTI,
                              "Počet odmítnutí uchazeče", max_osy=60,
                              popisky={"Dosud se neucházel/a": "Dosud se<br>neucházel/a"})


# Účel: jak respondenti vidí požadavek praxe u juniorských pozic.
# Tři části celku, proto prstencový graf; každý rok má vlastní prstenec.
def vytvor_graf_praxe(data):
    nadpis = "Praxe u juniorských pracovních pozic"
    if data.empty:
        return prazdny_graf(nadpis)
    podily = podily_podle_roku(data, "pozadavek_praxe", PORADI_PRAXE)
    roky = [r for r in ROKY if r in podily["rok"].values]
    fig = go.Figure()
    for i, rok in enumerate(roky):
        cast = podily.loc[podily["rok"] == rok]
        # Každý prstenec dostane svou část šířky grafu.
        sirka = 1 / len(roky)
        fig.add_trace(go.Pie(
            labels=cast["odpoved"], values=cast["podil"], hole=0.55, sort=False,
            direction="clockwise", domain=dict(x=[i * sirka + 0.02, (i + 1) * sirka - 0.02]),
            marker=dict(colors=[styl.BARVY_ODPOVEDI[o] for o in cast["odpoved"]],
                        line=dict(color="white", width=2)),
            texttemplate="%{value:.0f} %", name=str(rok),
            hovertemplate="%{label}: %{value:.1f} %<extra>" + str(rok) + "</extra>",
        ))
        fig.add_annotation(text=f"<b>{rok}</b>", x=(i + 0.5) * sirka, y=0.5,
                           xref="paper", yref="paper", showarrow=False,
                           font=dict(size=18, color=styl.BARVY_ROKU[rok]))
    fig.update_layout(title=nadpis)
    uprav_graf(fig)
    fig.update_layout(legend=dict(y=-0.05, x=0.5, xanchor="center", yanchor="top"))
    return fig


# Účel: kolik respondentů vidí na trhu dost pracovních příležitostí.
# Škála od Ne po Ano, proto divergentní pruh jako u vnímání trhu.
def vytvor_graf_dostupnosti(data):
    return vytvor_graf_divergentni(data, "dostupnost_prilezitosti", ["Spíše ne", "Ne"],
                                   None, ["Spíše ano", "Ano"],
                                   "Dostupnost pracovních příležitostí")


# Účel: kolik respondentů se setkalo se stereotypem nebo předsudkem kvůli věku.
def vytvor_graf_stereotypu(data):
    return vytvor_graf_skladany(data, "stereotyp", PORADI_STEREOTYPU,
                                "Setkali se se stereotypy a předsudky?")


# Účel: co je pro Gen Z při výběru práce důležité a jak se to mezi roky změnilo.
# Osm položek a dva roky: bodový graf, kde čára spojuje rok 2025 a 2026.
def vytvor_graf_preferenci(data):
    nadpis = "Preference Gen Z: co je při výběru práce důležité"
    if data.empty:
        return prazdny_graf(nadpis)
    sloupce = list(PREFERENCE)
    podily = (data[sloupce] == "Ano").groupby(data["rok"]).mean() * 100
    podily.columns = [PREFERENCE[s] for s in sloupce]
    # Položky řadíme podle podílu v celém výběru, nejdůležitější nahoře.
    celek = ((data[sloupce] == "Ano").mean() * 100).rename(PREFERENCE)
    poradi = list(celek.sort_values(ascending=False).index)
    fig = go.Figure()
    if len(podily) == 2:
        x_car, y_car = [], []
        for polozka in poradi:
            x_car += [podily.loc[ROKY[0], polozka], podily.loc[ROKY[1], polozka], None]
            y_car += [polozka, polozka, None]
        fig.add_trace(go.Scatter(x=x_car, y=y_car, mode="lines", showlegend=False,
                                 line=dict(color=styl.MRIZKA, width=6), hoverinfo="skip"))
    for rok in podily.index:
        hodnoty = podily.loc[rok, poradi]
        # Popisek dáme na tu stranu bodu, kde nepřekáží druhému roku.
        if len(podily) == 2:
            jiny = podily.loc[[r for r in podily.index if r != rok][0], poradi]
            pozice = ["middle right" if h >= j else "middle left"
                      for h, j in zip(hodnoty, jiny)]
        else:
            pozice = "middle right"
        fig.add_trace(go.Scatter(
            x=hodnoty, y=poradi, mode="markers+text", name=str(rok),
            marker=dict(color=styl.BARVY_ROKU[rok], size=13),
            text=[f"{h:.0f} %" for h in hodnoty], textposition=pozice,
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
    fig.add_trace(go.Scattergeo(
        lon=[POLOHY_POPISKU[k][0] for k in firmy.index],
        lat=[POLOHY_POPISKU[k][1] for k in firmy.index],
        text=[str(n) for n in firmy.values], mode="text", hoverinfo="skip",
        # Na tmavších krajích je tmavé číslo špatně čitelné, tam píšeme bíle.
        textfont=dict(size=15, family="Arial Black, Arial",
                      color=["white" if n > MAX_FIREM_V_KRAJI / 2 else styl.TMAVA
                             for n in firmy.values]),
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
    if data.empty:
        return prazdny_graf(nadpis)
    miry = mira_odezvy(data, ["generace", "pohlavi"])
    fig = go.Figure()
    for pohlavi in ["Muž", "Žena"]:
        cast = miry.loc[miry["pohlavi"] == pohlavi].set_index("generace")
        cast = cast.reindex([g for g in PORADI_GENERACI if g in cast.index])
        if cast.empty:
            continue
        fig.add_trace(go.Bar(
            x=cast.index, y=cast["mira"], name=pohlavi,
            marker_color=styl.BARVY_POHLAVI[pohlavi], customdata=cast["pocet"],
            texttemplate="%{y:.0f} %", textposition="outside", cliponaxis=False,
            hovertemplate="%{x}, " + pohlavi + "<br>%{y:.1f} % z %{customdata} CV<extra></extra>",
        ))
    fig.update_layout(title=nadpis, barmode="group")
    fig.update_xaxes(categoryorder="array", categoryarray=PORADI_GENERACI, title_text="")
    # Stejné pravidlo jako u dotazníku: pevná osa, jen při přetečení celá škála.
    nastav_osu_hodnot(fig, 100 if miry["mira"].max() > 60 else 60, vodorovne=False)
    uprav_graf(fig)
    fig.update_xaxes(showgrid=False)
    return fig


# Účel: jak se míra odezvy liší mezi administrativními a manuálními pozicemi
# u jednotlivých generací. Dvě kategorie naráz, proto tepelná mapa s % v buňkách.
def vytvor_graf_reakci_pozice(data):
    nadpis = "Reakce podle typu pozice (% CV s odpovědí)"
    if data.empty:
        return prazdny_graf(nadpis)
    miry = mira_odezvy(data, ["typ_pozice", "generace"])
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
