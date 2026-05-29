"""
app.py — Dashboard Streamlit para análise de NF-e em lote.
Execute: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import tempfile
from pathlib import Path

st.set_page_config(
    page_title="Analisador de NF-e",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS mínimo
st.markdown("""
<style>
[data-testid="metric-container"] { background: #f8f9fa; border-radius: 8px; padding: 12px; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _processar(arquivos_bytes: dict) -> tuple:
    from src.loader import load_files
    tmp_dir = Path(tempfile.mkdtemp())
    paths = []
    for nome, conteudo in arquivos_bytes.items():
        p = tmp_dir / nome
        p.write_bytes(conteudo)
        paths.append(p)
    return load_files(paths)


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🧾 Analisador de NF-e")
    st.caption("Fiscal · ETL · Análise de Dados")
    st.divider()

    uploaded = st.file_uploader(
        "Faça upload dos XMLs de NF-e",
        type=["xml"],
        accept_multiple_files=True,
        help="Arraste um ou vários arquivos XML de NF-e (modelo 55 ou 65).",
    )

    usar_demo = st.checkbox("Usar dados de demonstração", value=not bool(uploaded))

    st.divider()
    st.caption("Filtros")
    periodo_freq = st.selectbox("Agrupar por", ["Mensal", "Semanal", "Trimestral"],
                                 index=0)
    freq_map = {"Mensal": "ME", "Semanal": "W", "Trimestral": "QE"}
    freq = freq_map[periodo_freq]

    top_n = st.slider("Top N fornecedores/produtos", 5, 20, 10)


# ── Dados ─────────────────────────────────────────────────────────────────────
if usar_demo or not uploaded:
    # Gera dados sintéticos realistas para demonstração
    from src._demo import gerar_dados_demo
    df_notas, df_itens = gerar_dados_demo()
    st.info("🔵 Modo demonstração — carregue seus XMLs no painel lateral.", icon="ℹ️")
else:
    arquivos_bytes = {f.name: f.read() for f in uploaded}
    with st.spinner(f"Processando {len(arquivos_bytes)} arquivo(s)..."):
        try:
            df_notas, df_itens = _processar(arquivos_bytes)
        except Exception as e:
            st.error(f"Erro ao processar os arquivos: {e}")
            st.stop()

# ── Análises ──────────────────────────────────────────────────────────────────
from src.analytics import (
    resumo_geral, notas_por_periodo, top_fornecedores,
    top_produtos, cfop_summary, ncm_summary, notas_por_uf,
)
from src.charts import (
    fig_evolucao_mensal, fig_composicao_impostos, fig_top_fornecedores,
    fig_top_produtos, fig_impostos_por_componente, fig_cfop, fig_uf,
)

resumo = resumo_geral(df_notas)
df_periodo = notas_por_periodo(df_notas, freq)
df_forn = top_fornecedores(df_notas, top_n)
df_prod = top_produtos(df_itens, top_n) if not df_itens.empty else pd.DataFrame()
df_cfop = cfop_summary(df_itens) if not df_itens.empty else pd.DataFrame()
df_uf = notas_por_uf(df_notas)

# ── KPIs ──────────────────────────────────────────────────────────────────────
st.subheader("Visão Geral")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total de NF-e", f"{resumo['total_notas']:,}")
c2.metric("Valor Total", f"R$ {resumo['valor_total_nf']:,.2f}")
c3.metric("Total ICMS", f"R$ {resumo['valor_total_icms']:,.2f}")
c4.metric("Total PIS+COFINS", f"R$ {resumo['valor_total_pis'] + resumo['valor_total_cofins']:,.2f}")
c5.metric("Total IPI", f"R$ {resumo['valor_total_ipi']:,.2f}")

c6, c7, c8, c9, c10 = st.columns(5)
total_trib = (resumo['valor_total_icms'] + resumo['valor_total_pis'] +
              resumo['valor_total_cofins'] + resumo['valor_total_ipi'])
pct_trib = total_trib / resumo['valor_total_nf'] * 100 if resumo['valor_total_nf'] else 0
c6.metric("Carga Tributária", f"{pct_trib:.1f}%")
c7.metric("Total Descontos", f"R$ {resumo['valor_total_desconto']:,.2f}")
c8.metric("Emitentes únicos", resumo['total_emitentes'])
c9.metric("Destinatários únicos", resumo['total_destinatarios'])
c10.metric("Período", f"{resumo['periodo_inicio'].strftime('%d/%m/%y') if resumo['periodo_inicio'] else '–'} a "
           f"{resumo['periodo_fim'].strftime('%d/%m/%y') if resumo['periodo_fim'] else '–'}")

st.divider()

# ── Abas ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Evolução", "🏭 Fornecedores", "📦 Produtos", "🗂️ Fiscal", "📋 Dados brutos"
])

with tab1:
    col1, col2 = st.columns([3, 2])
    with col1:
        st.plotly_chart(fig_evolucao_mensal(df_periodo), use_container_width=True)
    with col2:
        st.plotly_chart(fig_composicao_impostos(resumo), use_container_width=True)
    st.plotly_chart(fig_impostos_por_componente(df_periodo), use_container_width=True)

with tab2:
    st.plotly_chart(fig_top_fornecedores(df_forn), use_container_width=True)
    st.plotly_chart(fig_uf(df_uf), use_container_width=True)
    st.dataframe(
        df_forn.rename(columns={
            "emit_cnpj": "CNPJ", "emit_nome": "Razão Social",
            "qtd_notas": "Qtd NF-e", "valor_total": "Valor Total (R$)",
            "icms_total": "ICMS (R$)", "pis_total": "PIS (R$)", "cofins_total": "COFINS (R$)",
        }).style.format({
            "Valor Total (R$)": "R$ {:,.2f}", "ICMS (R$)": "R$ {:,.2f}",
            "PIS (R$)": "R$ {:,.2f}", "COFINS (R$)": "R$ {:,.2f}",
        }),
        use_container_width=True, hide_index=True,
    )

with tab3:
    if df_prod.empty:
        st.info("Nenhum item encontrado nos XMLs.")
    else:
        st.plotly_chart(fig_top_produtos(df_prod), use_container_width=True)
        st.dataframe(
            df_prod.rename(columns={
                "cProd": "Cód Produto", "xProd": "Descrição",
                "qtd_total": "Qtd", "valor_total": "Valor (R$)",
                "icms_total": "ICMS", "pis_total": "PIS",
                "cofins_total": "COFINS", "ipi_total": "IPI",
            }).style.format({
                "Valor (R$)": "R$ {:,.2f}", "ICMS": "R$ {:,.2f}",
                "PIS": "R$ {:,.2f}", "COFINS": "R$ {:,.2f}", "IPI": "R$ {:,.2f}",
            }),
            use_container_width=True, hide_index=True,
        )

with tab4:
    col1, col2 = st.columns(2)
    with col1:
        if not df_cfop.empty:
            st.plotly_chart(fig_cfop(df_cfop), use_container_width=True)
    with col2:
        ncm = ncm_summary(df_itens) if not df_itens.empty else pd.DataFrame()
        if not ncm.empty:
            st.subheader("Top NCMs")
            st.dataframe(ncm.style.format({
                "valor_total": "R$ {:,.2f}", "icms": "R$ {:,.2f}", "ipi": "R$ {:,.2f}",
            }), use_container_width=True, hide_index=True)

with tab5:
    st.subheader("Cabeçalho das NF-e")
    st.dataframe(df_notas.drop(columns=["arquivo", "chave"], errors="ignore"),
                 use_container_width=True)
    if not df_itens.empty:
        st.subheader("Itens")
        st.dataframe(df_itens, use_container_width=True)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        csv_notas = df_notas.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Baixar notas (CSV)", csv_notas, "notas.csv", "text/csv")
    with col_dl2:
        if not df_itens.empty:
            csv_itens = df_itens.to_csv(index=False).encode("utf-8")
            st.download_button("⬇ Baixar itens (CSV)", csv_itens, "itens.csv", "text/csv")
