import urllib.parse

import pandas as pd
import requests

WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbzMnbnhBT5IchLyH0HB6jxtQ_90gbGLwon9d12xxr87Sl_h8xXSdxG-VtQSEFie2wrM1g/exec"
def dar_baixa_caixa_sheets(id_caixa: str, endereco: str, usuario: str = "PC-OFinder") -> bool:
    try:
        resp = requests.post(
            WEBHOOK_URL,
            json={
                "id_caixa": id_caixa,
                "endereco": endereco,
                "usuario": usuario,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            dados_resp = resp.json()
            return bool(dados_resp.get("sucesso", False))
        return False
    except Exception:
        return False


import streamlit as st
from st_keyup import st_keyup

from src.mapa_galpao import desenhar_planta_galpao


st.set_page_config(
    page_title="OFinder | WMS Grupo Benck",
    page_icon="assets/grupobehcnk.jpg",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "aba_ativa" not in st.session_state:
    st.session_state.aba_ativa = "Buscar / Endereços"


st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .stApp {
            background-color: #090D16;
        }

        header[data-testid="stHeader"] {
            background-color: rgba(9, 13, 22, 0.85);
            backdrop-filter: blur(8px);
        }

        section[data-testid="stSidebar"] {
            background-color: #0D1320;
            border-right: 1px solid #1E293B;
        }

        .block-container {
            padding-top: 3.4rem;
            padding-bottom: 1.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px !important;
            border: 1px solid #1E293B !important;
            background-color: #111827 !important;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
            padding: 0.9rem 1.1rem !important;
        }

        section[data-testid="stSidebar"]
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(135deg, #0F172A 0%, #064E3B 150%) !important;
            border: 1px solid rgba(16, 185, 129, 0.4) !important;
            padding: 0.65rem 0.85rem !important;
        }

        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            display: flex !important;
            justify-content: flex-start !important;
            padding: 0.7rem 0.95rem !important;
            border-radius: 10px !important;
            border: 1px solid transparent !important;
            background-color: transparent !important;
            color: #94A3B8 !important;
            margin-bottom: 3px;
        }

        section[data-testid="stSidebar"] .stButton > button div {
            display: flex !important;
            justify-content: flex-start !important;
            width: 100% !important;
            text-align: left !important;
            font-size: 0.92rem !important;
            font-weight: 600 !important;
        }

        section[data-testid="stSidebar"] .stButton > button:hover {
            background-color: #1E293B !important;
            color: #F8FAFC !important;
        }

        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: linear-gradient(
                90deg,
                rgba(16, 185, 129, 0.2),
                rgba(16, 185, 129, 0.04)
            ) !important;
            border: 1px solid rgba(16, 185, 129, 0.45) !important;
            border-left: 4px solid #10B981 !important;
            color: #34D399 !important;
        }

        .kpi-card {
            background: #111827;
            border: 1px solid #1E293B;
            border-radius: 14px;
            padding: 14px 18px;
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .kpi-title {
            color: #64748B;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
        }

        .kpi-value {
            color: #F8FAFC;
            font-size: 1.55rem;
            font-weight: 800;
        }

        .kpi-sub {
            color: #10B981;
            font-size: 0.76rem;
            font-weight: 600;
        }

        iframe[title="st_keyup.st_keyup"] {
            border: 1.5px solid #10B981 !important;
            border-radius: 12px !important;
            background-color: #111827 !important;
            height: 46px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


SHEET_ID = "1ZqlW7hdMxm8NzzeOs_AaFMmwNzroynITKbvVt8ZHbQA"


GIDS = {
    "Enderecos": "839786958",
    "Caixas": "1993633909",
    "Itens_Caixa": "40499746",
    "Catalogo": "2001565971",
    "Historico_Auditoria": "155236796",
}


def ler_aba_sheets(nome_aba: str) -> pd.DataFrame:
    gid = GIDS[nome_aba]
    url = (
        f"https://docs.google.com/spreadsheets/d/{SHEET_ID}"
        f"/export?format=csv&gid={gid}"
    )
    return pd.read_csv(url, dtype=str)


@st.cache_data(ttl=60)
def carregar_dados_reais():
    try:
        df_caixas = ler_aba_sheets("Caixas")
        df_itens = ler_aba_sheets("Itens_Caixa")
        df_enderecos = ler_aba_sheets("Enderecos")
        df_historico = ler_aba_sheets("Historico_Auditoria")

        for dataframe in (df_caixas, df_itens, df_enderecos, df_historico):
            dataframe.columns = dataframe.columns.str.strip()

        df_caixas["Status"] = (
            df_caixas["Status"].fillna("").astype(str).str.strip()
        )
        df_ativas = df_caixas[
            df_caixas["Status"].str.lower() == "ativo"
        ].copy()

        df_ativas["ID_Caixa"] = (
            df_ativas["ID_Caixa"].fillna("").astype(str).str.strip()
        )
        df_itens["ID_Caixa"] = (
            df_itens["ID_Caixa"].fillna("").astype(str).str.strip()
        )

        df_merged = df_ativas.merge(
            df_itens[
                [
                    "ID_Caixa",
                    "Codigo_Material",
                    "Nome_Produto",
                    "Quantidade",
                ]
            ],
            on="ID_Caixa",
            how="inner",
        )

        df_merged["ID_Endereco"] = (
            df_merged["ID_Endereco"].fillna("").astype(str).str.strip()
        )
        df_merged["Codigo"] = (
            df_merged["Codigo_Material"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.replace(r"\.0$", "", regex=True)
        )
        df_merged["Produto"] = (
            df_merged["Nome_Produto"]
            .fillna("SEM NOME")
            .astype(str)
            .str.strip()
        )
        df_merged["Qtd_Caixas"] = (
            pd.to_numeric(df_merged["Qtd_Caixas"], errors="coerce")
            .fillna(1)
            .astype(int)
        )
        df_merged["Qtd_Unidades"] = (
            pd.to_numeric(df_merged["Quantidade"], errors="coerce")
            .fillna(0)
            .astype(int)
        )
        df_merged["Tipo"] = (
            df_merged["Tipo"].fillna("Fechada").astype(str).str.strip()
        )

        df_merged["Data_Ordenacao"] = pd.to_datetime(
            df_merged["Data_Hora"],
            dayfirst=True,
            errors="coerce",
        )
        df_merged = (
            df_merged.sort_values(
                by=["Data_Ordenacao", "ID_Caixa"],
                ascending=[True, True],
            )
            .reset_index(drop=True)
        )
        df_merged["Ordem_Entrada"] = range(1, len(df_merged) + 1)

        total_racks = (
            df_enderecos["ID_Endereco"]
            .dropna()
            .apply(
                lambda endereco:
                "-".join(str(endereco).split("-")[:2])
            )
            .nunique()
        )

        return df_merged, max(int(total_racks), 33), df_enderecos, df_historico

    except Exception as error:
        st.error(
            "Erro ao conectar com o Google Sheets. "
            "Verifique o compartilhamento e os nomes das abas. "
            f"Detalhes: {error}"
        )

        df_vazio = pd.DataFrame(
            columns=[
                "ID_Caixa",
                "ID_Endereco",
                "Codigo",
                "Produto",
                "Qtd_Caixas",
                "Qtd_Unidades",
                "Tipo",
                "Ordem_Entrada",
                "Data_Hora",
                "Data_Ordenacao",
            ]
        )
        return df_vazio, 33, pd.DataFrame(columns=["ID_Endereco"]), pd.DataFrame()


df, total_racks_galpao, df_enderecos, df_historico = carregar_dados_reais()


with st.sidebar:
    with st.container(border=True):
        s_logo, s_nome = st.columns([0.36, 1.45], vertical_alignment="center")
        with s_logo:
            st.image("assets/grupobehcnk.jpg", width=40)
        with s_nome:
            st.markdown(
                """
                <div style="line-height: 1.15;">
                    <span style="font-size: 1.2rem; font-weight: 800; color: #F8FAFC;">OFinder</span><br>
                    <span style="font-size: 0.72rem; font-weight: 700; color: #10B981;">WMS Grupo Benck</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


    st.markdown(
        "<p style='font-size:0.7rem;font-weight:700;color:#475569;"
        "letter-spacing:1.2px;padding-left:6px;'>OPERAÇÃO</p>",
        unsafe_allow_html=True,
    )

    abas = [
        ("🔍  Buscar / Endereços", "Buscar / Endereços"),
        ("📊  Painel Geral", "Painel Geral"),
        ("📥  Baixa Bipe", "Baixa Bipe"),
        ("📋  Baixadas", "Baixadas"),
        ("⚠️  Anomalias", "Anomalias"),
        ("✅  Conferência", "Conferência"),
    ]

    for rotulo, chave in abas:
        tipo_botao = (
            "primary"
            if st.session_state.aba_ativa == chave
            else "secondary"
        )

        if st.button(
            rotulo,
            key=f"nav_{chave}",
            type=tipo_botao,
            use_container_width=True,
        ):
            st.session_state.aba_ativa = chave
            st.rerun()


if st.session_state.aba_ativa == "Buscar / Endereços":
    c_head, c_busca, c_filtro = st.columns(
        [1.4, 2.3, 0.9],
        vertical_alignment="center",
    )

    with c_head:
        st.markdown(
            """
            <h2 style="margin:0;font-size:1.45rem;font-weight:800;
                       color:#F8FAFC;">
                Localizador de Estoque
            </h2>
            <span style="font-size:0.82rem;color:#64748B;">
                Consulta rápida por SKU e prioridade FIFO
            </span>
            """,
            unsafe_allow_html=True,
        )

    with c_busca:
        busca = st_keyup(
            "Busca",
            placeholder="🔍 Bipar ou digitar código ou produto...",
            label_visibility="collapsed",
            debounce=150,
        )
        termo = busca.strip() if busca else ""

    with c_filtro:
        apenas_somente = st.toggle(
            "Somente exclusivas",
            value=False,
        )

    st.markdown(
        "<div style='margin-top:12px;'></div>",
        unsafe_allow_html=True,
    )

    total_geral_cx = int(
        pd.to_numeric(
            df["Qtd_Caixas"],
            errors="coerce",
        ).fillna(0).sum()
    )

    racks_ocupados = (
        df["ID_Endereco"]
        .dropna()
        .apply(
            lambda endereco:
            "-".join(str(endereco).split("-")[:2])
        )
        .nunique()
    )
    skus_ativos = df["Codigo"].nunique()

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <span class="kpi-title">Caixas Armazenadas</span>
                <span class="kpi-value">{total_geral_cx} cx</span>
                <span class="kpi-sub">● Estoque ativo nos racks</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <span class="kpi-title">Racks Ocupados</span>
                <span class="kpi-value">
                    {racks_ocupados} / {total_racks_galpao}
                </span>
                <span class="kpi-sub">
                    ● {max(total_racks_galpao - racks_ocupados, 0)} livres
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <span class="kpi-title">SKUs Endereçados</span>
                <span class="kpi-value">{skus_ativos}</span>
                <span class="kpi-sub">● Produtos ativos</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k4:
        st.markdown(
            """
            <div class="kpi-card">
                <span class="kpi-title">Regra de Saída</span>
                <span class="kpi-value">FIFO</span>
                <span class="kpi-sub">● Mais antigo primeiro</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        "<div style='margin-top:14px;'></div>",
        unsafe_allow_html=True,
    )

    if not termo:
        col_mapa, col_info = st.columns([1.45, 1.0])

        with col_mapa:
            with st.container(border=True):
                st.markdown("🗺️ Planta Baixa do Depósito")
                st.pyplot(
                    desenhar_planta_galpao(rack_destaque=None),
                    use_container_width=True,
                )

        with col_info:
            with st.container(border=True):
                st.markdown("📦 Posições Ativas Recentes")
                st.caption(
                    "Digite um SKU para destacar o endereço prioritário."
                )

                if df.empty:
                    st.info("Nenhum dado ativo disponível.")
                else:
                    st.dataframe(
                        df[
                            [
                                "ID_Endereco",
                                "Codigo",
                                "Produto",
                                "Qtd_Caixas",
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "ID_Endereco": st.column_config.TextColumn(
                                "Endereço",
                                width="medium",
                            ),
                            "Codigo": st.column_config.TextColumn(
                                "SKU",
                                width="small",
                            ),
                            "Produto": st.column_config.TextColumn(
                                "Produto",
                                width="medium",
                            ),
                            "Qtd_Caixas":
                                st.column_config.NumberColumn(
                                    "Qtd",
                                    format="%d cx",
                                    width="small",
                                ),
                        },
                    )
    else:
        mask_texto = (
            df["Codigo"].fillna("").astype(str).str.contains(
                termo,
                case=False,
                na=False,
            )
            | df["Produto"].fillna("").astype(str).str.contains(
                termo,
                case=False,
                na=False,
            )
        )
        resultado = df[mask_texto].copy()
        
        if apenas_somente:
                resultado = resultado[
                resultado["Tipo"].astype(str).str.lower() == "fechada"
            ]

        if resultado.empty:
            st.warning(f"Nenhuma caixa ativa encontrada para '{termo}'.")
        else:
            resultado = resultado.sort_values("Ordem_Entrada").reset_index(drop=True)

            primeira_linha = resultado.iloc[0]
            rack_fifo = "-".join(str(primeira_linha["ID_Endereco"]).split("-")[:2])
            total_caixas = int(
                pd.to_numeric(resultado["Qtd_Caixas"], errors="coerce").fillna(0).sum()
            )

            resultado["Status_FIFO"] = [
                "⭐ PEGAR 1º" if indice == 0 else "Aguardando"
                for indice in range(len(resultado))
            ]

            tabela_exibicao = resultado[
                [
                    "Status_FIFO",
                    "ID_Caixa",
                    "ID_Endereco",
                    "Codigo",
                    "Produto",
                    "Qtd_Unidades",
                    "Tipo",
                ]
            ]


            def destacar_fifo(row):
                if row.name == 0:
                    return [
                        "background-color: rgba(16, 185, 129, 0.22);"
                        "color:#6EE7B7;font-weight:bold"
                    ] * len(row)
                return [""] * len(row)

            col_mapa, col_detalhes = st.columns(
                [1.2, 1.25]
            )

            with col_mapa:
                with st.container(border=True):
                    st.markdown(
                        f"🗺️ Rack Iluminado: {rack_fifo}"
                    )
                    st.pyplot(
                        desenhar_planta_galpao(
                            rack_destaque=rack_fifo
                        ),
                        use_container_width=True,
                    )

            with col_detalhes:
                st.markdown(
                    f"""
                    <div>
                        <span style="color:#10B981;font-weight:800;">
                            ⭐ PRIORIDADE DE RETIRADA (FIFO)
                        </span>
                        <h3 style="margin:4px 0;">
                            {primeira_linha['ID_Endereco']}
                        </h3>
                        <span>
                            {primeira_linha['Produto']}
                            • Saldo total: {total_caixas} cx
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                c_op, c_btn_baixa = st.columns([1.2, 1.5], vertical_alignment="center")
                with c_op:
                    operador = st.text_input(
                        "Operador",
                        placeholder="Seu nome (opcional)",
                        label_visibility="collapsed",
                        key=f"op_{primeira_linha['ID_Caixa']}",
                    )
                with c_btn_baixa:
                    if st.button(
                        f"✅ Dar Baixa ({primeira_linha['ID_Caixa']})",
                        key=f"baixar_{primeira_linha['ID_Caixa']}",
                        type="primary",
                        use_container_width=True,
                    ):
                        with st.spinner("Registrando baixa na planilha..."):
                            ok = dar_baixa_caixa_sheets(
                                id_caixa=primeira_linha["ID_Caixa"],
                                endereco=primeira_linha["ID_Endereco"],
                                usuario=operador.strip() or "Separador (PC)",
                            )
                        if ok:
                            st.success(f"Caixa {primeira_linha['ID_Caixa']} baixada com sucesso!")
                            st.cache_data.clear()
                            st.rerun()
                        else:
                            st.error("Não foi possível registrar a baixa. Verifique a URL do Apps Script.")

                with st.container(border=True):
                    st.markdown("📋 Todas as Caixas deste Produto")
                    st.dataframe(
                        tabela_exibicao.style.apply(
                            destacar_fifo,
                            axis=1,
                        ),
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Status_FIFO":
                                st.column_config.TextColumn(
                                    "Prioridade",
                                    width="small",
                                ),
                            "ID_Endereco":
                                st.column_config.TextColumn(
                                    "Endereço",
                                    width="medium",
                                ),
                            "Codigo":
                                st.column_config.TextColumn(
                                    "SKU",
                                    width="small",
                                ),
                            "Produto":
                                st.column_config.TextColumn(
                                    "Produto",
                                    width="medium",
                                ),
                            "Qtd_Caixas":
                                st.column_config.NumberColumn(
                                    "Qtd",
                                    format="%d cx",
                                    width="small",
                                ),
                            "Tipo":
                                st.column_config.TextColumn(
                                    "Tipo",
                                    width="small",
                                ),
                        },
                    )

elif st.session_state.aba_ativa == "Painel Geral":
    st.markdown(
        """
        <h2 style="margin:0;font-size:1.45rem;font-weight:800;color:#F8FAFC;">Painel Geral do Depósito</h2>
        <span style="font-size:0.82rem;color:#64748B;">Ocupação por avenida, endereços livres e concentração de estoque</span>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)

    # Calcula endereços ocupados vs livres usando a aba Enderecos
    todos_ends = set(df_enderecos["ID_Endereco"].dropna().astype(str).str.strip())
    ocupados_ends = set(df["ID_Endereco"].dropna().astype(str).str.strip())
    livres_ends = sorted(list(todos_ends - ocupados_ends))

    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown(
            f'<div class="kpi-card"><span class="kpi-title">Nichos Ocupados</span><span class="kpi-value">{len(ocupados_ends)} / {len(todos_ends)}</span><span class="kpi-sub">● {round((len(ocupados_ends)/max(len(todos_ends),1))*100, 1)}% de ocupação</span></div>',
            unsafe_allow_html=True,
        )
    with p2:
        st.markdown(
            f'<div class="kpi-card"><span class="kpi-title">Nichos Vazios (Livres)</span><span class="kpi-value">{len(livres_ends)}</span><span class="kpi-sub">● Disponíveis para armazenagem</span></div>',
            unsafe_allow_html=True,
        )
    with p3:
        total_un = int(df["Qtd_Unidades"].sum()) if not df.empty else 0
        st.markdown(
            f'<div class="kpi-card"><span class="kpi-title">Total de Unidades</span><span class="kpi-value">{total_un:,} un</span><span class="kpi-sub">● Somatório das caixas ativas</span></div>'.replace(",", "."),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)
    col_esq, col_dir = st.columns([1.1, 1.2])

    with col_esq:
        with st.container(border=True):
            st.markdown("**📊 Volume de Caixas por Avenida**")
            if not df.empty:
                df["Avenida"] = df["ID_Endereco"].apply(lambda x: str(x).split("-")[0])
                resumo_av = df.groupby("Avenida")["Qtd_Caixas"].sum().reset_index()
                st.bar_chart(resumo_av.set_index("Avenida"), color="#10B981")
            else:
                st.info("Sem dados ativos.")

    with col_dir:
        with st.container(border=True):
            st.markdown(f"**🟢 Nichos Vazios Prontos para Recebimento ({len(livres_ends)})**")
            if livres_ends:
                df_livres = pd.DataFrame({"ID_Endereco_Livre": livres_ends})
                df_livres["Avenida"] = df_livres["ID_Endereco_Livre"].apply(lambda x: x.split("-")[0])
                df_livres["Nivel"] = df_livres["ID_Endereco_Livre"].apply(lambda x: x.split("-")[2] if len(x.split("-")) > 2 else "-")
                st.dataframe(df_livres, use_container_width=True, hide_index=True, height=280)
            else:
                st.warning("Nenhum nicho vazio encontrado.")

elif st.session_state.aba_ativa == "Baixa Bipe":
    st.markdown(
        """
        <h2 style="margin:0;font-size:1.45rem;font-weight:800;color:#F8FAFC;">Fila Prioritária de Saída (FIFO)</h2>
        <span style="font-size:0.82rem;color:#64748B;">Ordem recomendada para retirada e bipe no AppSheet</span>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)

    c_btn, _ = st.columns([1, 3])
    with c_btn:
        if st.button("🔄 Sincronizar Agora com AppSheet", type="primary", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    with st.container(border=True):
        st.markdown("**⭐ 1ª Caixa de Cada SKU a Ser Retirada (Mais Antiga)**")
        if not df.empty:
            fila_fifo = df.sort_values("Ordem_Entrada").drop_duplicates("Codigo", keep="first")
            st.dataframe(
                fila_fifo[["ID_Caixa", "ID_Endereco", "Codigo", "Produto", "Qtd_Unidades", "Data_Hora"]],
                use_container_width=True,
                hide_index=True,
                height=420,
            )
        else:
            st.info("Nenhuma caixa ativa na fila.")

elif st.session_state.aba_ativa == "Baixadas":
    st.markdown(
        """
        <h2 style="margin:0;font-size:1.45rem;font-weight:800;color:#F8FAFC;">Histórico de Movimentações e Baixas</h2>
        <span style="font-size:0.82rem;color:#64748B;">Log em tempo real da aba Historico_Auditoria</span>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        if not df_historico.empty:
            filtro_acao = st.multiselect(
                "Filtrar por Ação:",
                options=df_historico["Acao"].dropna().unique().tolist(),
                default=["BAIXA"] if "BAIXA" in df_historico["Acao"].values else None,
            )
            df_hist_view = df_historico.copy()
            if filtro_acao:
                df_hist_view = df_hist_view[df_hist_view["Acao"].isin(filtro_acao)]
            st.dataframe(df_hist_view.iloc[::-1], use_container_width=True, hide_index=True, height=430)
        else:
            st.info("Nenhum registro encontrado na aba Historico_Auditoria.")

elif st.session_state.aba_ativa == "Anomalias":
    st.markdown(
        """
        <h2 style="margin:0;font-size:1.45rem;font-weight:800;color:#F8FAFC;">Conciliação VD+ & Detecção de Caixas Fantasmas</h2>
        <span style="font-size:0.82rem;color:#64748B;">Cruza o saldo atual do VD+ com as caixas fechadas dos racks para apontar etiquetas (MIG) sem baixa</span>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        col_up, col_carencia = st.columns([2.2, 1.0], vertical_alignment="center")
        with col_up:
            arquivo_vd = st.file_uploader("Suba o relatório de estoque do VD+ (.csv ou .xlsx)", type=["csv", "xlsx"])
        with col_carencia:
            horas_carencia = st.number_input("Carência entradas recentes (horas)", min_value=0, max_value=48, value=4)

        if arquivo_vd is not None and not df.empty:
            df_vd = (
                pd.read_csv(arquivo_vd, dtype=str)
                if arquivo_vd.name.endswith(".csv")
                else pd.read_excel(arquivo_vd, dtype=str)
            )
            df_vd.columns = df_vd.columns.str.strip()

            c1, c2 = st.columns(2)
            col_sku_vd = c1.selectbox("Coluna de Código (SKU) no VD+:", df_vd.columns)
            col_saldo_vd = c2.selectbox("Coluna de Saldo (Unidades) no VD+:", df_vd.columns)

            df_vd["Codigo"] = df_vd[col_sku_vd].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
            df_vd["Saldo_VD"] = pd.to_numeric(
                df_vd[col_saldo_vd].astype(str).str.replace(",", "."), errors="coerce"
            ).fillna(0).astype(int)
            saldo_vd_sku = df_vd.groupby("Codigo")["Saldo_VD"].sum().reset_index()

            limite_tempo = pd.Timestamp.now() - pd.Timedelta(hours=horas_carencia)
            df_elegiveis = df[(df["Data_Ordenacao"].isna()) | (df["Data_Ordenacao"] <= limite_tempo)].copy()

            galpao_sku = df_elegiveis.groupby(["Codigo", "Produto"]).agg(
                Caixas_Galpao=("Qtd_Caixas", "sum"),
                Unidades_Galpao=("Qtd_Unidades", "sum"),
            ).reset_index()
            galpao_sku["Fator_Caixa"] = (
                (galpao_sku["Unidades_Galpao"] / galpao_sku["Caixas_Galpao"])
                .round()
                .astype(int)
                .clip(lower=1)
            )

            cruzamento = galpao_sku.merge(saldo_vd_sku, on="Codigo", how="left")
            cruzamento["Saldo_VD"] = cruzamento["Saldo_VD"].fillna(0).astype(int)

            cruzamento["Caixas_Reais_VD"] = cruzamento["Saldo_VD"] // cruzamento["Fator_Caixa"]
            cruzamento["Caixas_Fantasmas"] = (cruzamento["Caixas_Galpao"] - cruzamento["Caixas_Reais_VD"]).clip(lower=0)

            anomalias = cruzamento[cruzamento["Caixas_Fantasmas"] > 0].copy()

            if anomalias.empty:
                st.success("✅ Nenhuma divergência encontrada! Todas as caixas nos racks batem com o saldo do VD+.")
            else:
                sugestoes_baixa = []
                for _, row_anom in anomalias.iterrows():
                    sku = row_anom["Codigo"]
                    qtd_baixar = int(row_anom["Caixas_Fantasmas"])
                    caixas_sku = df_elegiveis[df_elegiveis["Codigo"] == sku].sort_values("Ordem_Entrada").head(qtd_baixar)
                    sugestoes_baixa.append(caixas_sku)

                df_baixas_sugeridas = pd.concat(sugestoes_baixa, ignore_index=True)[
                    ["ID_Caixa", "ID_Endereco", "Codigo", "Produto", "Qtd_Unidades", "Data_Hora"]
                ]
                df_baixas_sugeridas["Motivo_Sugerido"] = "Conciliação VD+ (FIFO)"

                st.warning(
                    f"⚠️ Foram identificadas **{len(df_baixas_sugeridas)} caixas fantasmas** "
                    f"em **{len(anomalias)} SKUs** que já saíram do saldo do VD+."
                )

                tab1, tab2 = st.tabs(["🏷️ Etiquetas (MIG) Sugeridas para Baixa", "📊 Resumo por SKU"])
                with tab1:
                    st.dataframe(df_baixas_sugeridas, use_container_width=True, hide_index=True)
                    csv_baixas = df_baixas_sugeridas.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")
                    st.download_button(
                        label="📥 Baixar Lista de Baixas Sugeridas (.CSV)",
                        data=csv_baixas,
                        file_name="baixas_sugeridas_ofinder_vdplus.csv",
                        mime="text/csv",
                        type="primary",
                    )
                with tab2:
                    st.dataframe(anomalias, use_container_width=True, hide_index=True)

elif st.session_state.aba_ativa == "Conferência":
    st.markdown(
        """
        <h2 style="margin:0;font-size:1.45rem;font-weight:800;color:#F8FAFC;">Conferência Física por Corredor e Rack</h2>
        <span style="font-size:0.82rem;color:#64748B;">Auditoria rápida do que deve constar fisicamente em cada rack</span>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)

    if not df.empty:
        df["Avenida"] = df["ID_Endereco"].apply(lambda x: str(x).split("-")[0])
        df["Rack"] = df["ID_Endereco"].apply(lambda x: str(x).split("-")[1] if len(str(x).split("-")) > 1 else "-")

        f1, f2 = st.columns(2)
        av_sel = f1.selectbox("Selecione a Avenida:", sorted(df["Avenida"].unique()))
        racks_av = sorted(df[df["Avenida"] == av_sel]["Rack"].unique())
        rack_sel = f2.selectbox("Selecione o Rack:", ["Todos"] + racks_av)

        df_conf = df[df["Avenida"] == av_sel].copy()
        if rack_sel != "Todos":
            df_conf = df_conf[df_conf["Rack"] == rack_sel]

        with st.container(border=True):
            st.markdown(f"**📋 Inventário Esperado — {av_sel} ({rack_sel}) | Total: {len(df_conf)} caixas**")
            st.dataframe(
                df_conf[["ID_Endereco", "ID_Caixa", "Codigo", "Produto", "Qtd_Unidades", "Data_Hora"]].sort_values("ID_Endereco"),
                use_container_width=True,
                hide_index=True,
                height=400,
            )
    else:
        st.info("Sem caixas ativas para conferência.")
