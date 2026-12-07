import datetime
import math
import time
import requests
import pandas as pd
import streamlit as st
import altair as alt
import pydeck as pdk

st.set_page_config(
    page_title="Clima FDS — ES (Caparaó, Serra, Sul, Litoral) & Divisas",
    page_icon="⛰️",
    layout="wide",
)

NOME_USUARIO = "Danilo"

ORIGENS_PADRAO = {
    "Alegre - ES": (-20.7636, -41.5331),
    "Vitória - ES": (-20.3155, -40.3128),
    "Vila Velha - ES": (-20.3297, -40.2925),
    "Serra - ES": (-20.1211, -40.3074),
    "Cariacica - ES": (-20.2632, -40.4165),
    "Guarapari - ES": (-20.6736, -40.4997),
    "Cachoeiro de Itapemirim - ES": (-20.8489, -41.1128),
    "Colatina - ES": (-19.5394, -40.6308),
    "Linhares - ES": (-19.3946, -40.0643),
    "Outra cidade (digitar)": None,
}

REGIOES_DISPONIVEIS = [
    "Caparaó Capixaba",
    "Região Serrana",
    "Sul Capixaba",
    "Litoral Capixaba",
    "Caparaó Mineiro (MG)",
    "Divisa RJ",
]

CIDADES = [
    # Caparaó Capixaba (11 municípios)
    {"cidade": "Alegre", "regiao": "Caparaó Capixaba", "lat": -20.7636, "lon": -41.5331},
    {"cidade": "Divino de São Lourenço", "regiao": "Caparaó Capixaba", "lat": -20.6197, "lon": -41.6858},
    {"cidade": "Dores do Rio Preto", "regiao": "Caparaó Capixaba", "lat": -20.6889, "lon": -41.8453},
    {"cidade": "Guaçuí", "regiao": "Caparaó Capixaba", "lat": -20.7756, "lon": -41.6794},
    {"cidade": "Ibatiba", "regiao": "Caparaó Capixaba", "lat": -20.2339, "lon": -41.5106},
    {"cidade": "Ibitirama", "regiao": "Caparaó Capixaba", "lat": -20.5408, "lon": -41.6669},
    {"cidade": "Irupi", "regiao": "Caparaó Capixaba", "lat": -20.3450, "lon": -41.6411},
    {"cidade": "Iúna", "regiao": "Caparaó Capixaba", "lat": -20.3458, "lon": -41.5358},
    {"cidade": "Jerônimo Monteiro", "regiao": "Caparaó Capixaba", "lat": -20.7894, "lon": -41.3953},
    {"cidade": "Muniz Freire", "regiao": "Caparaó Capixaba", "lat": -20.4642, "lon": -41.4131},
    {"cidade": "São José do Calçado", "regiao": "Caparaó Capixaba", "lat": -21.0253, "lon": -41.6544},
    # Região Serrana / Montanhas Capixabas (10 municípios + Santa Teresa)
    {"cidade": "Afonso Cláudio", "regiao": "Região Serrana", "lat": -20.0742, "lon": -41.1239},
    {"cidade": "Alfredo Chaves", "regiao": "Região Serrana", "lat": -20.6353, "lon": -40.7497},
    {"cidade": "Brejetuba", "regiao": "Região Serrana", "lat": -20.1458, "lon": -41.2903},
    {"cidade": "Castelo", "regiao": "Região Serrana", "lat": -20.6036, "lon": -41.1847},
    {"cidade": "Conceição do Castelo", "regiao": "Região Serrana", "lat": -20.3681, "lon": -41.2439},
    {"cidade": "Domingos Martins", "regiao": "Região Serrana", "lat": -20.3633, "lon": -40.6592},
    {"cidade": "Laranja da Terra", "regiao": "Região Serrana", "lat": -19.8989, "lon": -41.0567},
    {"cidade": "Marechal Floriano", "regiao": "Região Serrana", "lat": -20.4128, "lon": -40.6831},
    {"cidade": "Vargem Alta", "regiao": "Região Serrana", "lat": -20.6714, "lon": -41.0069},
    {"cidade": "Venda Nova do Imigrante", "regiao": "Região Serrana", "lat": -20.3267, "lon": -41.1319},
    {"cidade": "Santa Teresa", "regiao": "Região Serrana", "lat": -19.9358, "lon": -40.6003},
    # Sul Capixaba (Interior)
    {"cidade": "Cachoeiro de Itapemirim", "regiao": "Sul Capixaba", "lat": -20.8489, "lon": -41.1128},
    {"cidade": "Muqui", "regiao": "Sul Capixaba", "lat": -20.9517, "lon": -41.3458},
    {"cidade": "Mimoso do Sul", "regiao": "Sul Capixaba", "lat": -21.0642, "lon": -41.3664},
    {"cidade": "Atílio Vivácqua", "regiao": "Sul Capixaba", "lat": -20.9136, "lon": -41.1981},
    {"cidade": "Apiacá", "regiao": "Sul Capixaba", "lat": -21.1544, "lon": -41.5681},
    {"cidade": "Bom Jesus do Norte", "regiao": "Sul Capixaba", "lat": -21.1139, "lon": -41.6719},
    {"cidade": "Rio Novo do Sul", "regiao": "Sul Capixaba", "lat": -20.8625, "lon": -40.9364},
    {"cidade": "Iconha", "regiao": "Sul Capixaba", "lat": -20.7931, "lon": -40.8111},
    # Litoral Capixaba (Sul & Grande Vitória)
    {"cidade": "Marataízes", "regiao": "Litoral Capixaba", "lat": -21.0433, "lon": -40.8244},
    {"cidade": "Itapemirim (Itaipava)", "regiao": "Litoral Capixaba", "lat": -20.9031, "lon": -40.7836},
    {"cidade": "Piúma", "regiao": "Litoral Capixaba", "lat": -20.8353, "lon": -40.7283},
    {"cidade": "Iriri (Anchieta)", "regiao": "Litoral Capixaba", "lat": -20.8256, "lon": -40.6844},
    {"cidade": "Anchieta", "regiao": "Litoral Capixaba", "lat": -20.8058, "lon": -40.6442},
    {"cidade": "Guarapari", "regiao": "Litoral Capixaba", "lat": -20.6736, "lon": -40.4997},
    {"cidade": "Vila Velha", "regiao": "Litoral Capixaba", "lat": -20.3297, "lon": -40.2925},
    {"cidade": "Vitória", "regiao": "Litoral Capixaba", "lat": -20.3155, "lon": -40.3128},
    # Caparaó Mineiro & Serra do Brigadeiro (MG)
    {"cidade": "Alto Caparaó (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.4350, "lon": -41.8692},
    {"cidade": "Caparaó (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.5206, "lon": -41.9061},
    {"cidade": "Espera Feliz (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.6503, "lon": -41.9069},
    {"cidade": "Caiana (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.6928, "lon": -41.9258},
    {"cidade": "Alto Jequitibá (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.4275, "lon": -41.9647},
    {"cidade": "Manhumirim (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.3586, "lon": -41.9581},
    {"cidade": "Fervedouro (MG)", "regiao": "Caparaó Mineiro (MG)", "lat": -20.7286, "lon": -42.2939},
    # Divisa RJ (clima ameno de altitude)
    {"cidade": "Varre-Sai (RJ)", "regiao": "Divisa RJ", "lat": -20.9314, "lon": -41.8689},
]

MAPA_CIDADES = {c["cidade"]: c for c in CIDADES}
DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
UFS_IBGE = {"32": "ES", "31": "MG", "33": "RJ"}


def proximo_fim_de_semana():
    hoje = datetime.date.today()
    dias_ate_sexta = (4 - hoje.weekday()) % 7
    sexta = hoje + datetime.timedelta(days=dias_ate_sexta)
    domingo = sexta + datetime.timedelta(days=2)
    return sexta, domingo


def formatar_data_pt(data_iso):
    d = datetime.date.fromisoformat(data_iso)
    return f"{DIAS_SEMANA[d.weekday()]} {d.strftime('%d/%m')}"


def formatar_duracao(minutos):
    if pd.isna(minutos):
        return "-"
    total_min = int(round(minutos))
    horas = total_min // 60
    mins = total_min % 60
    if horas == 0:
        return f"{mins}min"
    return f"{horas}h {mins:02d}min"


def classificar_chuva(mm):
    if mm <= 2:
        return "☀️ Tempo firme"
    elif mm <= 15:
        return "⛅ Chuva fraca/isolada"
    return "🌧️ Muita chuva"


def calcular_match(chuva_mm, temp_max):
    """Retorna nota de 0 a 10 combinando pouca chuva (50%) e máxima amena (50%)."""
    nota_chuva = max(0.0, min(10.0, 10.0 - (chuva_mm / 3.0)))
    nota_temp = max(0.0, min(10.0, (34.0 - temp_max) / 1.4))
    return round((nota_chuva * 0.5) + (nota_temp * 0.5), 1)


def classificar_qualidade_dia(match_nota, chuva_mm, temp_max):
    """Classifica um dia específico de uma cidade em 4 faixas de qualidade para viagem."""
    if match_nota >= 8.5 and chuva_mm <= 2.5:
        return "🌟 Excelente"
    if match_nota >= 7.5 and chuva_mm <= 6.0 and temp_max <= 26.0:
        return "✅ Bom"
    if match_nota >= 6.0 and chuva_mm <= 15.0:
        return "⚠️ Regular"
    return "❌ Evitar"


def classificar_dias_cidade(
    df_diario,
    cidade,
    data_inicio,
    data_fim,
    match_min,
    chuva_max_dia,
    temp_max_dia,
    nome_usuario=NOME_USUARIO,
):
    """Gera o ranking e a classificação de todos os dias do período para uma cidade específica."""
    df_c = df_diario[df_diario["Cidade"] == cidade].copy()
    if df_c.empty:
        return df_c, ""

    df_c["Match (0-10)"] = df_c.apply(
        lambda row: calcular_match(row["Chuva (mm)"], row["Temp. Máx (°C)"]), axis=1
    )
    df_c["Condição"] = df_c["Chuva (mm)"].apply(classificar_chuva)
    df_c["Classificação"] = df_c.apply(
        lambda row: classificar_qualidade_dia(
            row["Match (0-10)"], row["Chuva (mm)"], row["Temp. Máx (°C)"]
        ),
        axis=1,
    )
    df_c["Status Radar"] = df_c.apply(
        lambda row: (
            "✅ Ideal"
            if (
                row["Match (0-10)"] >= match_min
                and row["Chuva (mm)"] <= chuva_max_dia
                and row["Temp. Máx (°C)"] <= temp_max_dia
            )
            else "🔎 Fora do radar"
        ),
        axis=1,
    )

    df_c = df_c.sort_values(
        by=["Match (0-10)", "Chuva (mm)", "Temp. Máx (°C)", "Prob. Chuva (%)", "Data"],
        ascending=[False, True, True, True, True],
    ).reset_index(drop=True)

    df_c.insert(0, "#", range(1, len(df_c) + 1))
    df_c["Posição"] = df_c["#"].map(lambda n: f"#{n}")

    melhor = df_c.iloc[0]
    qtd_excelente = int((df_c["Classificação"] == "🌟 Excelente").sum())
    qtd_bom = int((df_c["Classificação"] == "✅ Bom").sum())
    qtd_regular = int((df_c["Classificação"] == "⚠️ Regular").sum())
    qtd_evitar = int((df_c["Classificação"] == "❌ Evitar").sum())

    periodo_txt = (
        f"no dia **{data_inicio.strftime('%d/%m/%Y')}**"
        if data_inicio == data_fim
        else f"de **{data_inicio.strftime('%d/%m/%Y')}** até **{data_fim.strftime('%d/%m/%Y')}**"
    )

    resumo = (
        f"Para **{cidade}** {periodo_txt} ({len(df_c)} dia(s) analisado(s)), "
        f"o melhor dia é **{melhor['Dia']}** — **{melhor['Classificação']}** "
        f"(nota **{melhor['Match (0-10)']}/10**, máx **{melhor['Temp. Máx (°C)']}°C**, "
        f"**{melhor['Chuva (mm)']} mm**, prob. **{melhor['Prob. Chuva (%)']}%**).\n\n"
        f"**Distribuição dos dias:** 🌟 {qtd_excelente} Excelente(s) • "
        f"✅ {qtd_bom} Bom(ns) • ⚠️ {qtd_regular} Regular(es) • ❌ {qtd_evitar} Evitar"
    )
    return df_c, resumo


def gerar_previa_viagem(
    df_diario,
    rotas,
    origem_rotulo,
    data_inicio,
    data_fim,
    tempo_max_horas,
    match_min,
    chuva_max_dia,
    temp_max_dia,
    ignorar_origem=True,
    sem_repetir_cidade=False,
    top_n=10,
    nome_usuario=NOME_USUARIO,
):
    """Varre todos os dias x cidades do período e retorna a prévia textual, o Top 10 garantido e todas as opções aprovadas."""
    df = df_diario.copy()
    df["Match (0-10)"] = df.apply(
        lambda row: calcular_match(row["Chuva (mm)"], row["Temp. Máx (°C)"]), axis=1
    )
    df["Condição"] = df["Chuva (mm)"].apply(classificar_chuva)
    df["Distância (km)"] = df["Cidade"].map(lambda c: rotas[c]["dist_km"])
    df["Tempo (min)"] = df["Cidade"].map(lambda c: rotas[c]["tempo_min"])
    df["Tempo de Viagem"] = df["Tempo (min)"].apply(formatar_duracao)

    if ignorar_origem:
        df_sem_origem = df[df["Distância (km)"] >= 5.0]
        if not df_sem_origem.empty:
            df = df_sem_origem.copy()

    df["_dentro_tempo"] = df["Tempo (min)"] <= tempo_max_horas * 60
    df["_dentro_radar"] = (
        df["_dentro_tempo"]
        & (df["Match (0-10)"] >= match_min)
        & (df["Chuva (mm)"] <= chuva_max_dia)
        & (df["Temp. Máx (°C)"] <= temp_max_dia)
    )

    def _rotulo_status(row):
        if row["_dentro_radar"]:
            return "✅ Ideal"
        if not row["_dentro_tempo"]:
            return "⏱️ Acima do tempo"
        return "🔎 Alternativa"

    df["Status Radar"] = df.apply(_rotulo_status, axis=1)

    # Ranking geral: prioriza opções ideais -> dentro do tempo -> maior Match -> menos chuva -> mais fresco -> mais perto
    df_ranqueado = df.sort_values(
        by=[
            "_dentro_radar",
            "_dentro_tempo",
            "Match (0-10)",
            "Chuva (mm)",
            "Temp. Máx (°C)",
            "Tempo (min)",
        ],
        ascending=[False, False, False, True, True, True],
    )

    if sem_repetir_cidade:
        df_top = df_ranqueado.drop_duplicates(subset=["Cidade"], keep="first").head(top_n).copy()
    else:
        df_top = df_ranqueado.head(top_n).copy()

    df_top.insert(0, "#", range(1, len(df_top) + 1))

    df_bons = df[df["_dentro_radar"]].sort_values(
        by=["Data", "Match (0-10)", "Chuva (mm)", "Temp. Máx (°C)", "Tempo (min)"],
        ascending=[True, False, True, True, True],
    )

    periodo_txt = (
        f"no dia **{data_inicio.strftime('%d/%m/%Y')}**"
        if data_inicio == data_fim
        else f"de **{data_inicio.strftime('%d/%m/%Y')}** até **{data_fim.strftime('%d/%m/%Y')}**"
    )

    if df_bons.empty:
        melhor = df_top.iloc[0] if not df_top.empty else None
        linhas_msg = [
            f"Olha, {nome_usuario}, {periodo_txt} nenhum dia bateu todos os critérios rígidos do radar "
            f"(Match ≥ **{match_min:.1f}**, chuva ≤ **{chuva_max_dia:.1f} mm**, máx ≤ **{temp_max_dia:.1f}°C** "
            f"e até **{tempo_max_horas:.1f}h** de estrada)."
        ]
        if melhor is not None:
            linhas_msg.append(
                f"\nMesmo assim, já separei logo abaixo as **{len(df_top)} melhores opções** do período — "
                f"começando por **{melhor['Dia']} → {melhor['Cidade']}** "
                f"(nota **{melhor['Match (0-10)']}/10**, máx **{melhor['Temp. Máx (°C)']}°C**, "
                f"**{melhor['Chuva (mm)']} mm**, 🚗 {melhor['Tempo de Viagem']})."
            )
        return "\n".join(linhas_msg), df_top, df_bons, False

    dias_bons = sorted(df_bons["Data"].unique())
    melhor_geral = df_bons.sort_values(
        by=["Match (0-10)", "Chuva (mm)", "Temp. Máx (°C)", "Tempo (min)"],
        ascending=[False, True, True, True],
    ).iloc[0]

    linhas_msg = [
        f"Olha, {nome_usuario}, {periodo_txt}, bons dias para você viajar saindo de **{origem_rotulo}** "
        f"(até **{tempo_max_horas:.1f}h** de estrada) aparecem em **{len(dias_bons)} dia(s)** do período. "
        f"O melhor cenário encontrado é **{melhor_geral['Dia']}** indo para **{melhor_geral['Cidade']}** "
        f"(nota **{melhor_geral['Match (0-10)']}/10**, máx **{melhor_geral['Temp. Máx (°C)']}°C**, "
        f"**{melhor_geral['Chuva (mm)']} mm**, 🚗 {melhor_geral['Tempo de Viagem']}).\n",
        "**Resumo por dia:**",
    ]

    for data_iso in dias_bons:
        sub = df_bons[df_bons["Data"] == data_iso]
        dia_label = sub.iloc[0]["Dia"]
        top_cidades = sub.head(3)
        destaques = [
            f"**{r['Cidade']}** (nota {r['Match (0-10)']}, máx {r['Temp. Máx (°C)']}°C, "
            f"{r['Chuva (mm)']} mm, {r['Tempo de Viagem']})"
            for _, r in top_cidades.iterrows()
        ]
        extras = len(sub) - len(top_cidades)
        sufixo = f" *(+{extras} outra{'s' if extras > 1 else ''})*" if extras > 0 else ""
        linhas_msg.append(f"- **{dia_label}:** " + " • ".join(destaques) + sufixo)

    return "\n".join(linhas_msg), df_top, df_bons, True


def cor_por_match(nota):
    """Retorna [R, G, B, A] variando de vermelho (nota baixa) a verde (nota alta)."""
    ratio = max(0.0, min(1.0, float(nota) / 10.0))
    if ratio < 0.5:
        r = 220
        g = int(60 + (ratio * 2) * 160)
    else:
        r = int(220 - ((ratio - 0.5) * 2) * 180)
        g = 210
    return [int(r), int(g), 70, 215]


def calcular_zoom_mapa(lats, lons, zoom_padrao=7.8):
    """Estima o nível de zoom adequado conforme a dispersão dos pontos."""
    if not lats or not lons:
        return zoom_padrao
    span = max(max(lats) - min(lats), max(lons) - min(lons))
    if span <= 0.15:
        return 10.5
    if span <= 0.4:
        return 9.5
    if span <= 0.8:
        return 8.5
    if span <= 1.5:
        return 7.8
    if span <= 3.0:
        return 7.0
    return 6.2


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    a = max(0.0, min(1.0, a))
    return 2 * r * math.asin(math.sqrt(a))


def haversine_estrada_estimada(lat1, lon1, lat2, lon2):
    """Fallback caso o OSRM oscile: aplica fator de sinuosidade (1.35x) e média de 55 km/h."""
    dist_km = round(haversine_km(lat1, lon1, lat2, lon2) * 1.35, 1)
    tempo_min = round((dist_km / 55.0) * 60, 1)
    return dist_km, tempo_min


def _ponto_no_anel(lon, lat, anel):
    dentro = False
    n = len(anel)
    j = n - 1
    for i in range(n):
        xi, yi = anel[i][0], anel[i][1]
        xj, yj = anel[j][0], anel[j][1]
        if ((yi > lat) != (yj > lat)) and (
            lon < (xj - xi) * (lat - yi) / (yj - yi) + xi
        ):
            dentro = not dentro
        j = i
    return dentro


def _ponto_na_geometria(lon, lat, geometry):
    gtype = geometry.get("type")
    coords = geometry.get("coordinates")
    if not coords:
        return False

    poligonos = [coords] if gtype == "Polygon" else coords if gtype == "MultiPolygon" else []
    for poligono in poligonos:
        if not poligono:
            continue
        if _ponto_no_anel(lon, lat, poligono[0]):
            em_buraco = any(_ponto_no_anel(lon, lat, buraco) for buraco in poligono[1:])
            if not em_buraco:
                return True
    return False


def _bbox_geometria(geometry):
    lons, lats = [], []
    gtype = geometry.get("type")
    coords = geometry.get("coordinates") or []
    poligonos = [coords] if gtype == "Polygon" else coords if gtype == "MultiPolygon" else []
    for poligono in poligonos:
        if poligono:
            for pt in poligono[0]:
                lons.append(pt[0])
                lats.append(pt[1])
    if not lons:
        return None
    return (min(lons), max(lons), min(lats), max(lats))


@st.cache_data(ttl=86400)
def carregar_malha_ibge(ufs=("32", "31", "33")):
    """Baixa a malha municipal simplificada do IBGE (ES, MG e RJ) e pré-calcula bounding boxes."""
    municipios = []
    for uf_id in ufs:
        sigla = UFS_IBGE.get(uf_id, uf_id)
        try:
            url_nomes = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf_id}/municipios"
            r_nomes = requests.get(url_nomes, timeout=20)
            r_nomes.raise_for_status()
            mapa_nomes = {str(m["id"]): m["nome"] for m in r_nomes.json()}

            url_malha = (
                f"https://servicodados.ibge.gov.br/api/v3/malhas/estados/{uf_id}"
                "?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=municipio"
            )
            r_malha = requests.get(url_malha, timeout=20)
            r_malha.raise_for_status()
            features = r_malha.json().get("features", [])

            for feat in features:
                cod = str(feat.get("properties", {}).get("codarea", ""))
                geom = feat.get("geometry")
                if not cod or not geom:
                    continue
                bbox = _bbox_geometria(geom)
                if not bbox:
                    continue
                nome = mapa_nomes.get(cod, cod)
                municipios.append(
                    {
                        "nome": f"{nome} - {sigla}",
                        "bbox": bbox,
                        "geometry": geom,
                    }
                )
        except Exception:
            continue
    return municipios


def identificar_municipio_ibge(lon, lat, malha):
    for m in malha:
        min_lon, max_lon, min_lat, max_lat = m["bbox"]
        if min_lon <= lon <= max_lon and min_lat <= lat <= max_lat:
            if _ponto_na_geometria(lon, lat, m["geometry"]):
                return m["nome"]
    return None


@st.cache_data(ttl=86400)
def geocodificar_cidade(nome):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": nome, "count": 10, "language": "pt", "format": "json"}
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    resultados = resp.json().get("results") or []
    if not resultados:
        return None

    br = [r for r in resultados if r.get("country_code") == "BR"]
    es = [r for r in br if r.get("admin1") == "Espírito Santo"]
    escolhido = (es or br or resultados)[0]
    rotulo = f"{escolhido['name']} - {escolhido.get('admin1', escolhido.get('country', ''))}"
    return escolhido["latitude"], escolhido["longitude"], rotulo


@st.cache_data(ttl=86400)
def buscar_rotas(origem_lat, origem_lon, cidades):
    """Consulta OSRM Table API para obter distância e tempo de carro em uma única requisição."""
    coords = [f"{origem_lon},{origem_lat}"] + [f"{c['lon']},{c['lat']}" for c in cidades]
    destinos_idx = ";".join(str(i) for i in range(1, len(cidades) + 1))
    url = f"https://router.project-osrm.org/table/v1/driving/{';'.join(coords)}"
    params = {
        "sources": "0",
        "destinations": destinos_idx,
        "annotations": "distance,duration",
    }
    headers = {"User-Agent": "ClimaViagemES/1.0 (personal-use)"}

    rotas = {}
    usou_fallback = False

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        dados = resp.json()
        distancias = dados["distances"][0]
        duracoes = dados["durations"][0]

        for c, dist_m, dur_s in zip(cidades, distancias, duracoes):
            if dist_m is None or dur_s is None:
                dist_km, tempo_min = haversine_estrada_estimada(
                    origem_lat, origem_lon, c["lat"], c["lon"]
                )
                usou_fallback = True
            else:
                dist_km = round(dist_m / 1000.0, 1)
                tempo_min = round(dur_s / 60.0, 1)
            rotas[c["cidade"]] = {"dist_km": dist_km, "tempo_min": tempo_min}
    except Exception:
        usou_fallback = True
        for c in cidades:
            dist_km, tempo_min = haversine_estrada_estimada(
                origem_lat, origem_lon, c["lat"], c["lon"]
            )
            rotas[c["cidade"]] = {"dist_km": dist_km, "tempo_min": tempo_min}

    return rotas, usou_fallback


@st.cache_data(ttl=86400)
def buscar_cidades_no_caminho(origem_lat, origem_lon, dest_lat, dest_lon):
    """Busca o traçado completo no OSRM e identifica todos os municípios atravessados em ordem."""
    url = f"https://router.project-osrm.org/route/v1/driving/{origem_lon},{origem_lat};{dest_lon},{dest_lat}"
    params = {"overview": "full", "geometries": "geojson", "steps": "true"}
    headers = {"User-Agent": "ClimaViagemES/1.0 (personal-use)"}

    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    dados = resp.json()
    if not dados.get("routes"):
        return [], [], 0.0, 0.0, []

    rota = dados["routes"][0]
    dist_total_km = round(rota["distance"] / 1000.0, 1)
    tempo_total_min = round(rota["duration"] / 60.0, 1)
    coords = rota["geometry"]["coordinates"]

    # Extrai as siglas das rodovias principais (BR/ES/MG/RJ) em ordem
    rodovias = []
    for leg in rota.get("legs", []):
        for step in leg.get("steps", []):
            ref = step.get("ref")
            if ref:
                for codigo in ref.split(";"):
                    codigo = codigo.strip()
                    if codigo and codigo not in rodovias:
                        rodovias.append(codigo)

    # Amostra pontos ao longo do trajeto a cada 1.5 km
    amostras = []
    dist_acum = 0.0
    ultima_amostra_km = -10.0
    for idx, (lon, lat) in enumerate(coords):
        if idx > 0:
            lon_ant, lat_ant = coords[idx - 1]
            dist_acum += haversine_km(lat_ant, lon_ant, lat, lon)
        if idx == 0 or idx == len(coords) - 1 or (dist_acum - ultima_amostra_km) >= 1.5:
            amostras.append((lon, lat, dist_acum))
            ultima_amostra_km = dist_acum

    dist_polyline = max(dist_acum, 0.1)
    malha = carregar_malha_ibge()

    blocos = []
    if malha:
        for lon, lat, d_km in amostras:
            nome = identificar_municipio_ibge(lon, lat, malha)
            if not nome:
                continue
            if not blocos or blocos[-1]["nome"] != nome:
                blocos.append(
                    {
                        "nome": nome,
                        "dist_entrada_km": d_km,
                        "pontos": [(lon, lat, d_km)],
                    }
                )
            else:
                blocos[-1]["pontos"].append((lon, lat, d_km))

    # Remove oscilações pontuais de fronteira (ex: A -> B(1 ponto) -> A)
    if len(blocos) >= 3:
        filtrados = [blocos[0]]
        for i in range(1, len(blocos) - 1):
            if (
                len(blocos[i]["pontos"]) == 1
                and filtrados[-1]["nome"] == blocos[i + 1]["nome"]
            ):
                continue
            filtrados.append(blocos[i])
        filtrados.append(blocos[-1])

        blocos_limpos = []
        for b in filtrados:
            if not blocos_limpos or blocos_limpos[-1]["nome"] != b["nome"]:
                blocos_limpos.append(b)
            else:
                blocos_limpos[-1]["pontos"].extend(b["pontos"])
        blocos = blocos_limpos

    # Fallback com Nominatim caso a malha do IBGE não cubra o trajeto
    if not blocos:
        passo = max(1, len(amostras) // 8)
        amostras_reduzidas = amostras[::passo]
        if amostras[-1] not in amostras_reduzidas:
            amostras_reduzidas.append(amostras[-1])
        for lon, lat, d_km in amostras_reduzidas:
            try:
                r_nom = requests.get(
                    "https://nominatim.openstreetmap.org/reverse",
                    params={"lat": lat, "lon": lon, "format": "json", "zoom": 10},
                    headers=headers,
                    timeout=10,
                )
                if r_nom.ok:
                    addr = r_nom.json().get("address", {})
                    cidade = (
                        addr.get("city")
                        or addr.get("town")
                        or addr.get("municipality")
                        or addr.get("village")
                    )
                    if cidade and (not blocos or blocos[-1]["nome"] != cidade):
                        blocos.append(
                            {
                                "nome": cidade,
                                "dist_entrada_km": d_km,
                                "pontos": [(lon, lat, d_km)],
                            }
                        )
                time.sleep(1.0)
            except Exception:
                continue

    # Monta a lista final com ponto representativo, km e tempo estimado
    cidades_rota = []
    escala_dist = dist_total_km / dist_polyline if dist_polyline > 0 else 1.0

    for i, b in enumerate(blocos):
        ponto_meio = b["pontos"][len(b["pontos"]) // 2]
        if i == 0:
            etapa = "🚗 Saída"
            km_exibir = 0.0
            tempo_exibir = 0.0
            lat_ref, lon_ref = origem_lat, origem_lon
        elif i == len(blocos) - 1:
            etapa = "🏁 Destino"
            km_exibir = dist_total_km
            tempo_exibir = tempo_total_min
            lat_ref, lon_ref = dest_lat, dest_lon
        else:
            etapa = "🛣️ No caminho"
            km_exibir = round(b["dist_entrada_km"] * escala_dist, 1)
            tempo_exibir = round((b["dist_entrada_km"] / dist_polyline) * tempo_total_min, 1)
            lon_ref, lat_ref = ponto_meio[0], ponto_meio[1]

        cidades_rota.append(
            {
                "ordem": i + 1,
                "etapa": etapa,
                "municipio": b["nome"],
                "km": km_exibir,
                "tempo_min": tempo_exibir,
                "lat": lat_ref,
                "lon": lon_ref,
            }
        )

    return cidades_rota, rodovias, dist_total_km, tempo_total_min, coords


@st.cache_data(ttl=3600)
def buscar_previsao(cidades, data_inicio, data_fim):
    if not cidades:
        return []
    lats = ",".join(str(c["lat"]) for c in cidades)
    lons = ",".join(str(c["lon"]) for c in cidades)
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lats,
        "longitude": lons,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
        "timezone": "America/Sao_Paulo",
        "start_date": data_inicio.isoformat(),
        "end_date": data_fim.isoformat(),
    }
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    dados = resp.json()
    return dados if isinstance(dados, list) else [dados]


# --- Barra lateral (filtros) ---
st.sidebar.header("Filtros da Viagem")

origem_escolha = st.sidebar.selectbox(
    "Cidade de saída",
    options=list(ORIGENS_PADRAO.keys()),
    index=0,
)

if ORIGENS_PADRAO[origem_escolha] is not None:
    origem_lat, origem_lon = ORIGENS_PADRAO[origem_escolha]
    origem_rotulo = origem_escolha
else:
    cidade_digitada = st.sidebar.text_input("Digite a cidade de saída", value="Anchieta")
    if not cidade_digitada.strip():
        st.sidebar.warning("Digite o nome de uma cidade.")
        st.stop()
    try:
        geo = geocodificar_cidade(cidade_digitada.strip())
    except Exception:
        st.sidebar.error("Erro ao consultar a geocodificação. Tente novamente.")
        st.stop()
    if not geo:
        st.sidebar.error("Cidade não encontrada. Tente outro nome.")
        st.stop()
    origem_lat, origem_lon, origem_rotulo = geo
    st.sidebar.caption(f"Localizada: **{origem_rotulo}**")

sexta_padrao, domingo_padrao = proximo_fim_de_semana()
hoje = datetime.date.today()
limite_api = hoje + datetime.timedelta(days=15)

periodo = st.sidebar.date_input(
    "Período (até 15 dias à frente)",
    value=(sexta_padrao, domingo_padrao),
    min_value=hoje,
    max_value=limite_api,
)

regioes_sel = st.sidebar.multiselect(
    "Regiões",
    options=REGIOES_DISPONIVEIS,
    default=REGIOES_DISPONIVEIS,
)

chuva_max_filtro = st.sidebar.slider(
    "Chuva máxima no quadro geral (mm)",
    min_value=0,
    max_value=150,
    value=150,
    step=5,
)

tempo_max_horas = st.sidebar.slider(
    "Tempo máximo de viagem (horas)",
    min_value=0.5,
    max_value=8.0,
    value=2.0,
    step=0.5,
)

# --- Critérios do Radar de Boas Viagens ---
st.sidebar.divider()
st.sidebar.subheader("🧭 Critérios do Radar")

radar_match_min = st.sidebar.slider(
    "Nota Match mínima",
    min_value=5.0,
    max_value=9.5,
    value=8.0,
    step=0.5,
)

radar_chuva_max = st.sidebar.slider(
    "Chuva máxima no dia (mm)",
    min_value=0.0,
    max_value=30.0,
    value=5.0,
    step=0.5,
)

radar_temp_max = st.sidebar.slider(
    "Temperatura máxima no dia (°C)",
    min_value=18.0,
    max_value=35.0,
    value=24.0,
    step=0.5,
)

radar_ignorar_origem = st.sidebar.checkbox(
    "Ignorar a cidade de saída no radar",
    value=True,
)

# --- Cabeçalho ---
st.title("⛰️ Monitor de Clima: Caparaó, Serra, Sul, Litoral & Divisas")

if not isinstance(periodo, tuple) or len(periodo) != 2:
    st.info("Selecione a data de início e a data de fim na barra lateral.")
    st.stop()

data_inicio, data_fim = periodo
cidades_filtradas = [c for c in CIDADES if c["regiao"] in regioes_sel]

if not cidades_filtradas:
    st.warning("Selecione pelo menos uma região na barra lateral.")
    st.stop()

with st.spinner("Consultando clima (Open-Meteo) e rotas (OSRM)..."):
    try:
        respostas = buscar_previsao(cidades_filtradas, data_inicio, data_fim)
    except Exception:
        st.error("Não foi possível consultar a previsão na Open-Meteo no momento. Tente novamente em instantes.")
        st.stop()
    rotas, usou_fallback_rota = buscar_rotas(origem_lat, origem_lon, cidades_filtradas)

if usou_fallback_rota:
    st.warning(
        "O servidor de rotas OSRM oscilou; distância e tempo estão usando uma estimativa aproximada."
    )

# --- Montagem dos dados diários ---
linhas_diarias = []
for info, r in zip(cidades_filtradas, respostas):
    daily = r["daily"]
    for d, tmax, tmin, ch, pr in zip(
        daily["time"],
        daily["temperature_2m_max"],
        daily["temperature_2m_min"],
        daily["precipitation_sum"],
        daily["precipitation_probability_max"],
    ):
        linhas_diarias.append(
            {
                "Cidade": info["cidade"],
                "Região": info["regiao"],
                "Data": d,
                "Dia": formatar_data_pt(d),
                "Temp. Mín (°C)": tmin,
                "Temp. Máx (°C)": tmax,
                "Chuva (mm)": round(ch, 1),
                "Prob. Chuva (%)": pr,
            }
        )

df_diario = pd.DataFrame(linhas_diarias)

# --- Radar / Prévia Automática do Período + Top 10 Garantido ---
st.subheader("🧭 Prévia da Viagem (Varredura do Período)")

sem_repetir_cidade = st.checkbox(
    "Não repetir cidades no Top 10 (mostrar apenas o melhor dia de cada destino)",
    value=False,
)

texto_previa, df_top10, df_radar_bons, encontrou_bons = gerar_previa_viagem(
    df_diario=df_diario,
    rotas=rotas,
    origem_rotulo=origem_rotulo,
    data_inicio=data_inicio,
    data_fim=data_fim,
    tempo_max_horas=tempo_max_horas,
    match_min=radar_match_min,
    chuva_max_dia=radar_chuva_max,
    temp_max_dia=radar_temp_max,
    ignorar_origem=radar_ignorar_origem,
    sem_repetir_cidade=sem_repetir_cidade,
    top_n=10,
    nome_usuario=NOME_USUARIO,
)

if encontrou_bons:
    st.success(texto_previa)
else:
    st.info(texto_previa)

st.markdown(
    f"#### 🏅 Top {len(df_top10)} melhores opções no período "
    f"({data_inicio.strftime('%d/%m')} a {data_fim.strftime('%d/%m')})"
)

colunas_top10 = [
    "#",
    "Dia",
    "Cidade",
    "Região",
    "Status Radar",
    "Match (0-10)",
    "Condição",
    "Distância (km)",
    "Tempo de Viagem",
    "Chuva (mm)",
    "Prob. Chuva (%)",
    "Temp. Mín (°C)",
    "Temp. Máx (°C)",
]
st.dataframe(df_top10[colunas_top10], use_container_width=True, hide_index=True)

if len(df_radar_bons) > len(df_top10):
    with st.expander(
        f"📋 Ver todas as {len(df_radar_bons)} combinações (Dia + Cidade) aprovadas no radar"
    ):
        colunas_radar = [
            "Dia",
            "Cidade",
            "Região",
            "Condição",
            "Match (0-10)",
            "Distância (km)",
            "Tempo de Viagem",
            "Chuva (mm)",
            "Prob. Chuva (%)",
            "Temp. Mín (°C)",
            "Temp. Máx (°C)",
        ]
        st.dataframe(df_radar_bons[colunas_radar], use_container_width=True, hide_index=True)

st.divider()

# --- Classificação de Dias por Cidade (Raio-X de um Destino no Período) ---
st.subheader("📆 Classificação de Dias por Cidade")

cidades_raio_x_opcoes = sorted(df_diario["Cidade"].unique().tolist())
cidade_padrao_raio_x = (
    df_top10.iloc[0]["Cidade"]
    if not df_top10.empty and df_top10.iloc[0]["Cidade"] in cidades_raio_x_opcoes
    else cidades_raio_x_opcoes[0]
)

col_sel_cidade, col_ord_dias = st.columns([2, 1])
cidade_raio_x = col_sel_cidade.selectbox(
    "Indique a cidade para classificar todos os dias do período:",
    options=cidades_raio_x_opcoes,
    index=cidades_raio_x_opcoes.index(cidade_padrao_raio_x),
    key="select_cidade_raio_x",
)
ordem_raio_x = col_ord_dias.radio(
    "Ordenar tabela por:",
    options=["Ranking (melhor dia primeiro)", "Calendário (ordem cronológica)"],
    horizontal=True,
    key="radio_ordem_raio_x",
)

df_dias_cidade, resumo_cidade = classificar_dias_cidade(
    df_diario=df_diario,
    cidade=cidade_raio_x,
    data_inicio=data_inicio,
    data_fim=data_fim,
    match_min=radar_match_min,
    chuva_max_dia=radar_chuva_max,
    temp_max_dia=radar_temp_max,
    nome_usuario=NOME_USUARIO,
)

if not df_dias_cidade.empty:
    rota_rx = rotas[cidade_raio_x]
    melhor_dia_rx = df_dias_cidade.iloc[0]
    pior_dia_rx = df_dias_cidade.iloc[-1]
    media_match_rx = round(df_dias_cidade["Match (0-10)"].mean(), 1)

    st.info(resumo_cidade)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(
        "🥇 Melhor dia",
        melhor_dia_rx["Dia"],
        f"Nota {melhor_dia_rx['Match (0-10)']}/10 • {melhor_dia_rx['Classificação']}",
        delta_color="off",
    )
    m2.metric(
        "🔻 Pior dia",
        pior_dia_rx["Dia"],
        f"Nota {pior_dia_rx['Match (0-10)']}/10 • {pior_dia_rx['Chuva (mm)']} mm",
        delta_color="off",
    )
    m3.metric(
        "📊 Média do período",
        f"Nota {media_match_rx}/10",
        f"Máx entre {df_dias_cidade['Temp. Máx (°C)'].min()}°C e {df_dias_cidade['Temp. Máx (°C)'].max()}°C",
        delta_color="off",
    )
    m4.metric(
        "🚗 Trajeto (da saída)",
        formatar_duracao(rota_rx["tempo_min"]),
        f"{rota_rx['dist_km']} km",
        delta_color="off",
    )

    # Gráfico cronológico de classificação dos dias da cidade
    df_rx_crono = df_dias_cidade.sort_values(by="Data", ascending=True)
    ordem_datas_rx = df_rx_crono["Dia"].tolist()

    escala_cores_classif = alt.Scale(
        domain=["🌟 Excelente", "✅ Bom", "⚠️ Regular", "❌ Evitar"],
        range=["#27AE60", "#4A90E2", "#F39C12", "#E74C3C"],
    )

    barras_rx = (
        alt.Chart(df_rx_crono)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Dia:N", sort=ordem_datas_rx, title="Dia do período"),
            y=alt.Y("Match (0-10):Q", title="Nota Match (0-10)", scale=alt.Scale(domain=[0, 10.8])),
            color=alt.Color("Classificação:N", scale=escala_cores_classif, title="Classificação"),
            tooltip=[
                "Posição",
                "Dia",
                "Classificação",
                "Status Radar",
                "Match (0-10)",
                "Condição",
                "Chuva (mm)",
                "Prob. Chuva (%)",
                "Temp. Mín (°C)",
                "Temp. Máx (°C)",
            ],
        )
    )

    rotulos_rx = (
        alt.Chart(df_rx_crono)
        .mark_text(dy=-8, fontWeight="bold", fontSize=12)
        .encode(
            x=alt.X("Dia:N", sort=ordem_datas_rx),
            y=alt.Y("Match (0-10):Q"),
            text="Posição:N",
            color=alt.Color("Classificação:N", scale=escala_cores_classif, legend=None),
        )
    )

    linha_radar_rx = (
        alt.Chart(
            pd.DataFrame(
                {
                    "y": [radar_match_min],
                    "Referência": [f"Match mínimo do radar ({radar_match_min:.1f})"],
                }
            )
        )
        .mark_rule(color="#95A5A6", strokeDash=[6, 4], strokeWidth=2)
        .encode(y="y:Q", tooltip=["Referência"])
    )

    st.altair_chart(
        (barras_rx + rotulos_rx + linha_radar_rx).properties(height=320),
        use_container_width=True,
    )

    df_tabela_rx = (
        df_dias_cidade
        if ordem_raio_x.startswith("Ranking")
        else df_rx_crono
    )
    colunas_rx = [
        "#",
        "Dia",
        "Classificação",
        "Status Radar",
        "Match (0-10)",
        "Condição",
        "Chuva (mm)",
        "Prob. Chuva (%)",
        "Temp. Mín (°C)",
        "Temp. Máx (°C)",
    ]
    st.dataframe(df_tabela_rx[colunas_rx], use_container_width=True, hide_index=True)

st.divider()

# --- Seletor de visualização (Período completo vs Dia específico) ---
datas_disponiveis = sorted(df_diario["Data"].unique())
mapa_opcoes = {"Período completo (acumulado)": "TODOS"}
for d in datas_disponiveis:
    mapa_opcoes[formatar_data_pt(d)] = d

visao_label = st.radio(
    "Visualizar quadro e gráficos para:",
    options=list(mapa_opcoes.keys()),
    horizontal=True,
)
visao_codigo = mapa_opcoes[visao_label]

# --- Monta o DataFrame exibido conforme a seleção ---
if visao_codigo == "TODOS":
    df_exibicao = (
        df_diario.groupby(["Cidade", "Região"], as_index=False)
        .agg(
            **{
                "Chuva (mm)": ("Chuva (mm)", "sum"),
                "Prob. Chuva (%)": ("Prob. Chuva (%)", "max"),
                "Temp. Mín (°C)": ("Temp. Mín (°C)", "min"),
                "Temp. Máx (°C)": ("Temp. Máx (°C)", "max"),
            }
        )
    )
    df_exibicao["Chuva (mm)"] = df_exibicao["Chuva (mm)"].round(1)
    titulo_periodo = f"{data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')} (acumulado)"
else:
    df_exibicao = df_diario[df_diario["Data"] == visao_codigo].drop(columns=["Data", "Dia"]).copy()
    ano_visao = datetime.date.fromisoformat(visao_codigo).year
    titulo_periodo = f"{visao_label}/{ano_visao}"

df_exibicao["Condição"] = df_exibicao["Chuva (mm)"].apply(classificar_chuva)
df_exibicao["Match (0-10)"] = df_exibicao.apply(
    lambda row: calcular_match(row["Chuva (mm)"], row["Temp. Máx (°C)"]), axis=1
)
df_exibicao["Distância (km)"] = df_exibicao["Cidade"].map(lambda c: rotas[c]["dist_km"])
df_exibicao["Tempo (min)"] = df_exibicao["Cidade"].map(lambda c: rotas[c]["tempo_min"])
df_exibicao["Tempo de Viagem"] = df_exibicao["Tempo (min)"].apply(formatar_duracao)

df_exibicao = df_exibicao[
    (df_exibicao["Chuva (mm)"] <= chuva_max_filtro)
    & (df_exibicao["Tempo (min)"] <= tempo_max_horas * 60)
].sort_values(
    by=["Match (0-10)", "Chuva (mm)", "Temp. Máx (°C)", "Tempo (min)"],
    ascending=[False, True, True, True],
)

st.caption(
    f"Saída de **{origem_rotulo}** • Previsão para **{titulo_periodo}** • "
    f"{len(df_exibicao)} cidades exibidas"
)

if df_exibicao.empty:
    st.warning("Nenhuma cidade atende aos filtros de chuva e tempo de viagem.")
    st.stop()

# --- Top 3 Melhor Match (menos chuva + mais fresco) ---
st.subheader(f"🏆 Melhor Match (menos chuva + mais fresco) — {visao_label}")
cols = st.columns(min(3, len(df_exibicao)))
for col, (_, row) in zip(cols, df_exibicao.head(3).iterrows()):
    col.metric(
        label=f"{row['Cidade']} ({row['Região']})",
        value=f"Nota {row['Match (0-10)']}/10",
        delta=f"{row['Chuva (mm)']} mm • Máx {row['Temp. Máx (°C)']}°C",
        delta_color="off",
    )
    col.caption(f"🚗 {row['Distância (km)']} km • {row['Tempo de Viagem']}")

# --- Mapa Geral de Match ---
st.subheader(f"🗺️ Mapa de Match — {visao_label}")
st.caption("🔴 Nota baixa • 🟡 Nota média • 🟢 Melhor Match • 🔵 Cidade de saída")

df_mapa = df_exibicao.copy()
df_mapa["lat"] = df_mapa["Cidade"].map(lambda c: MAPA_CIDADES[c]["lat"])
df_mapa["lon"] = df_mapa["Cidade"].map(lambda c: MAPA_CIDADES[c]["lon"])
df_mapa["cor"] = df_mapa["Match (0-10)"].apply(cor_por_match)
df_mapa["tooltip_html"] = df_mapa.apply(
    lambda row: (
        f"<b>{row['Cidade']}</b> ({row['Região']})<br/>"
        f"Match: <b>{row['Match (0-10)']}/10</b> ({row['Condição']})<br/>"
        f"Chuva: {row['Chuva (mm)']} mm ({row['Prob. Chuva (%)']}%)<br/>"
        f"Temp: {row['Temp. Mín (°C)']}°C a {row['Temp. Máx (°C)']}°C<br/>"
        f"Viagem: {row['Tempo de Viagem']} ({row['Distância (km)']} km)"
    ),
    axis=1,
)

df_origem = pd.DataFrame(
    [
        {
            "lat": origem_lat,
            "lon": origem_lon,
            "tooltip_html": f"<b>🚗 Saída: {origem_rotulo}</b>",
        }
    ]
)

camada_cidades = pdk.Layer(
    "ScatterplotLayer",
    data=df_mapa,
    get_position="[lon, lat]",
    get_fill_color="cor",
    get_radius=4500,
    radius_min_pixels=7,
    radius_max_pixels=18,
    pickable=True,
    stroked=True,
    get_line_color=[255, 255, 255, 180],
    line_width_min_pixels=1,
)

camada_origem = pdk.Layer(
    "ScatterplotLayer",
    data=df_origem,
    get_position="[lon, lat]",
    get_fill_color=[74, 144, 226, 255],
    get_radius=5500,
    radius_min_pixels=9,
    radius_max_pixels=20,
    pickable=True,
    stroked=True,
    get_line_color=[255, 255, 255, 255],
    line_width_min_pixels=2,
)

todas_lats = df_mapa["lat"].tolist() + [origem_lat]
todas_lons = df_mapa["lon"].tolist() + [origem_lon]

view_geral = pdk.ViewState(
    latitude=sum(todas_lats) / len(todas_lats),
    longitude=sum(todas_lons) / len(todas_lons),
    zoom=calcular_zoom_mapa(todas_lats, todas_lons),
    pitch=0,
)

st.pydeck_chart(
    pdk.Deck(
        layers=[camada_cidades, camada_origem],
        initial_view_state=view_geral,
        map_style=None,
        tooltip={
            "html": "{tooltip_html}",
            "style": {"backgroundColor": "#1E1E1E", "color": "white", "fontSize": "13px"},
        },
    ),
    use_container_width=True,
)

# --- Tabela geral ---
colunas_tabela = [
    "Cidade",
    "Região",
    "Condição",
    "Match (0-10)",
    "Distância (km)",
    "Tempo de Viagem",
    "Chuva (mm)",
    "Prob. Chuva (%)",
    "Temp. Mín (°C)",
    "Temp. Máx (°C)",
]
st.subheader(f"📋 Quadro geral das cidades — {visao_label}")
st.dataframe(df_exibicao[colunas_tabela], use_container_width=True, hide_index=True)

# --- Gráfico de chuva (ordenado da menor para a maior chuva) ---
st.subheader(f"🌧️ Chuva por cidade (mm) — {visao_label} (mais secas primeiro)")
df_chuva = df_exibicao.sort_values(by=["Chuva (mm)", "Prob. Chuva (%)"], ascending=True)
ordem_chuva = df_chuva["Cidade"].tolist()

grafico_chuva = (
    alt.Chart(df_chuva)
    .mark_bar(color="#4A90E2")
    .encode(
        x=alt.X("Cidade:N", sort=ordem_chuva, title="Cidade"),
        y=alt.Y("Chuva (mm):Q", title="Chuva (mm)"),
        tooltip=[
            "Cidade",
            "Região",
            "Chuva (mm)",
            "Prob. Chuva (%)",
            "Distância (km)",
            "Tempo de Viagem",
        ],
    )
    .properties(height=360)
)
st.altair_chart(grafico_chuva, use_container_width=True)

# --- Gráfico de temperatura mínima e máxima (ordenado da menor para a maior máxima) ---
st.subheader(f"🌡️ Temperatura Mínima e Máxima (°C) — {visao_label} (mais frescas primeiro)")
df_temp = df_exibicao.sort_values(by=["Temp. Máx (°C)", "Temp. Mín (°C)"], ascending=True)
ordem_temp = df_temp["Cidade"].tolist()

df_temp_long = df_temp.melt(
    id_vars=["Cidade", "Distância (km)", "Tempo de Viagem"],
    value_vars=["Temp. Mín (°C)", "Temp. Máx (°C)"],
    var_name="Indicador",
    value_name="Temperatura (°C)",
)

barras_temp = (
    alt.Chart(df_temp_long)
    .mark_bar()
    .encode(
        x=alt.X("Cidade:N", sort=ordem_temp, title="Cidade"),
        xOffset="Indicador:N",
        y=alt.Y("Temperatura (°C):Q", title="Temperatura (°C)"),
        color=alt.Color(
            "Indicador:N",
            scale=alt.Scale(
                domain=["Temp. Mín (°C)", "Temp. Máx (°C)"],
                range=["#4A90E2", "#E25A4A"],
            ),
            title="",
        ),
        tooltip=["Cidade", "Indicador", "Temperatura (°C)", "Distância (km)", "Tempo de Viagem"],
    )
)

linha_20 = (
    alt.Chart(pd.DataFrame({"y": [20], "Referência": ["20 °C (faixa ideal)"]}))
    .mark_rule(color="#27AE60", strokeDash=[6, 4], strokeWidth=2)
    .encode(
        y="y:Q",
        tooltip=["Referência"],
    )
)

grafico_temp = (barras_temp + linha_20).properties(height=400)
st.altair_chart(grafico_temp, use_container_width=True)

# --- Explorar destino: Rota (mapa + cidades no caminho) + Detalhe dia a dia ---
st.divider()
st.subheader("🛣️ Rota, cidades no caminho e detalhe dia a dia")

cidade_escolhida = st.selectbox(
    "Escolha um destino para ver o trajeto e a previsão diária:",
    df_exibicao["Cidade"].tolist(),
    key="select_cidade_rota",
)

if cidade_escolhida:
    info_dest = MAPA_CIDADES[cidade_escolhida]
    dest_lat, dest_lon = info_dest["lat"], info_dest["lon"]
    rota_sel = rotas[cidade_escolhida]

    link_gmaps = (
        f"https://www.google.com/maps/dir/?api=1"
        f"&origin={origem_lat},{origem_lon}"
        f"&destination={dest_lat},{dest_lon}&travelmode=driving"
    )

    col_info, col_btn = st.columns([3, 1])
    col_info.markdown(
        f"**🚗 {origem_rotulo} → {cidade_escolhida}:** "
        f"**{rota_sel['dist_km']} km** ({formatar_duracao(rota_sel['tempo_min'])})"
    )
    col_btn.link_button("🗺️ Abrir no Google Maps", link_gmaps, use_container_width=True)

    # Mapa da rota + quadro de cidades atravessadas
    if haversine_km(origem_lat, origem_lon, dest_lat, dest_lon) < 1.0:
        st.info("Você selecionou a própria cidade de saída. Escolha outro destino para ver o trajeto.")
    else:
        with st.spinner(f"Mapeando o trajeto até {cidade_escolhida}..."):
            try:
                cidades_rota, rodovias, _, _, coords_rota = buscar_cidades_no_caminho(
                    origem_lat, origem_lon, dest_lat, dest_lon
                )
            except Exception:
                cidades_rota, rodovias, coords_rota = [], [], []

        if rodovias:
            st.caption(f"**Principais rodovias no trajeto:** {' → '.join(rodovias)}")

        linhas_rota = []
        pontos_mapa_rota = []

        if cidades_rota:
            try:
                respostas_rota = buscar_previsao(cidades_rota, data_inicio, data_fim)
            except Exception:
                respostas_rota = []

            for idx_r, item in enumerate(cidades_rota):
                chuva_r = None
                tmax_r = None
                if idx_r < len(respostas_rota):
                    d_rota = respostas_rota[idx_r]["daily"]
                    if visao_codigo == "TODOS":
                        chuva_r = round(sum(d_rota["precipitation_sum"]), 1)
                        tmax_r = max(d_rota["temperature_2m_max"])
                    elif visao_codigo in d_rota["time"]:
                        pos = d_rota["time"].index(visao_codigo)
                        chuva_r = round(d_rota["precipitation_sum"][pos], 1)
                        tmax_r = d_rota["temperature_2m_max"][pos]

                tempo_fmt = formatar_duracao(item["tempo_min"])
                linhas_rota.append(
                    {
                        "Ordem": item["ordem"],
                        "Etapa": item["etapa"],
                        "Município no trajeto": item["municipio"],
                        "Distância (km)": item["km"],
                        "Tempo estimado": tempo_fmt,
                        f"Chuva ({visao_label}) mm": chuva_r,
                        f"Temp. Máx ({visao_label}) °C": tmax_r,
                    }
                )

                if idx_r == 0:
                    cor_ponto = [74, 144, 226, 255]  # Saída (azul)
                elif idx_r == len(cidades_rota) - 1:
                    cor_ponto = [46, 204, 113, 255]  # Destino (verde)
                else:
                    cor_ponto = [255, 190, 50, 235]  # No caminho (amarelo)

                clima_txt = (
                    f"<br/>Chuva: {chuva_r} mm • Máx: {tmax_r}°C"
                    if chuva_r is not None and tmax_r is not None
                    else ""
                )
                pontos_mapa_rota.append(
                    {
                        "lat": item["lat"],
                        "lon": item["lon"],
                        "cor": cor_ponto,
                        "tooltip_html": (
                            f"<b>{item['etapa']}: {item['municipio']}</b><br/>"
                            f"Km {item['km']} • {tempo_fmt}{clima_txt}"
                        ),
                    }
                )

        if coords_rota:
            camadas_rota = [
                pdk.Layer(
                    "PathLayer",
                    data=pd.DataFrame([{"path": coords_rota}]),
                    get_path="path",
                    get_color=[74, 144, 226, 230],
                    width_scale=20,
                    width_min_pixels=4,
                    pickable=False,
                )
            ]

            if pontos_mapa_rota:
                camadas_rota.append(
                    pdk.Layer(
                        "ScatterplotLayer",
                        data=pd.DataFrame(pontos_mapa_rota),
                        get_position="[lon, lat]",
                        get_fill_color="cor",
                        get_radius=2500,
                        radius_min_pixels=6,
                        radius_max_pixels=13,
                        pickable=True,
                        stroked=True,
                        get_line_color=[255, 255, 255, 220],
                        line_width_min_pixels=1.5,
                    )
                )

            rota_lons = [pt[0] for pt in coords_rota]
            rota_lats = [pt[1] for pt in coords_rota]

            view_rota = pdk.ViewState(
                latitude=(min(rota_lats) + max(rota_lats)) / 2,
                longitude=(min(rota_lons) + max(rota_lons)) / 2,
                zoom=calcular_zoom_mapa(rota_lats, rota_lons, zoom_padrao=8.5),
                pitch=0,
            )

            st.pydeck_chart(
                pdk.Deck(
                    layers=camadas_rota,
                    initial_view_state=view_rota,
                    map_style=None,
                    tooltip={
                        "html": "{tooltip_html}",
                        "style": {"backgroundColor": "#1E1E1E", "color": "white", "fontSize": "13px"},
                    },
                ),
                use_container_width=True,
            )

        if linhas_rota:
            st.markdown(f"**Cidades que você passa no caminho ({len(linhas_rota)} municípios):**")
            st.dataframe(pd.DataFrame(linhas_rota), use_container_width=True, hide_index=True)
        else:
            st.warning("Não foi possível mapear as cidades intermediárias desta rota no momento.")

    # Previsão dia a dia do destino escolhido
    st.markdown(f"**📅 Previsão dia a dia em {cidade_escolhida}:**")
    st.dataframe(
        df_diario[df_diario["Cidade"] == cidade_escolhida][
            ["Dia", "Temp. Mín (°C)", "Temp. Máx (°C)", "Chuva (mm)", "Prob. Chuva (%)"]
        ],
        use_container_width=True,
        hide_index=True,
    )