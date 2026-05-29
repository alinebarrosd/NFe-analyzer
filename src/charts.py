"""
charts.py — Gráficos Plotly para os relatórios analíticos de NF-e.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

PALETTE = {
    "primary": "#1D9E75",
    "secondary": "#378ADD",
    "warning": "#BA7517",
    "danger": "#E24B4A",
    "neutral": "#888780",
    "icms": "#534AB7",
    "pis": "#1D9E75",
    "cofins": "#378ADD",
    "ipi": "#D85A30",
}

LAYOUT_BASE = dict(
    font_family="Inter, sans-serif",
    paper_bgcolor="white",
    plot_bgcolor="white",
    margin=dict(t=50, b=40, l=40, r=20),
)


def fig_evolucao_mensal(df_periodo: pd.DataFrame) -> go.Figure:
    """Barras de valor NF por mês + linha de carga tributária."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(go.Bar(
        x=df_periodo["dhEmi"],
        y=df_periodo["valor_nf"],
        name="Valor NF (R$)",
        marker_color=PALETTE["primary"],
        opacity=0.85,
    ), secondary_y=False)

    fig.add_trace(go.Scatter(
        x=df_periodo["dhEmi"],
        y=df_periodo["pct_imposto"],
        name="Carga Tributária (%)",
        line=dict(color=PALETTE["danger"], width=2.5),
        mode="lines+markers",
    ), secondary_y=True)

    fig.update_layout(
        title="Evolução mensal — valor e carga tributária",
        xaxis_title="Período",
        legend=dict(orientation="h", y=1.1),
        **LAYOUT_BASE,
    )
    fig.update_yaxes(title_text="Valor (R$)", secondary_y=False, tickprefix="R$ ")
    fig.update_yaxes(title_text="% Impostos", secondary_y=True, ticksuffix="%")
    return fig


def fig_composicao_impostos(resumo: dict) -> go.Figure:
    """Pizza da composição de impostos."""
    labels = ["ICMS", "PIS", "COFINS", "IPI"]
    values = [
        resumo["valor_total_icms"],
        resumo["valor_total_pis"],
        resumo["valor_total_cofins"],
        resumo["valor_total_ipi"],
    ]
    colors = [PALETTE["icms"], PALETTE["pis"], PALETTE["cofins"], PALETTE["ipi"]]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.45,
        marker_colors=colors,
        textinfo="label+percent",
        textfont_size=13,
    ))
    fig.update_layout(
        title="Composição da carga tributária",
        **LAYOUT_BASE,
    )
    return fig


def fig_top_fornecedores(df_forn: pd.DataFrame) -> go.Figure:
    """Barras horizontais dos top fornecedores."""
    df = df_forn.sort_values("valor_total").tail(10)
    fig = go.Figure(go.Bar(
        x=df["valor_total"],
        y=df["emit_nome"].str[:35],
        orientation="h",
        marker_color=PALETTE["secondary"],
        text=df["valor_total"].apply(lambda v: f"R$ {v:,.2f}"),
        textposition="outside",
    ))
    fig.update_layout(
        title="Top fornecedores por valor",
        xaxis_title="Valor total (R$)",
        xaxis_tickprefix="R$ ",
        height=420,
        **LAYOUT_BASE,
    )
    return fig


def fig_top_produtos(df_prod: pd.DataFrame) -> go.Figure:
    """Barras horizontais dos top produtos."""
    df = df_prod.sort_values("valor_total").tail(12)
    fig = go.Figure(go.Bar(
        x=df["valor_total"],
        y=df["xProd"].str[:40],
        orientation="h",
        marker_color=PALETTE["primary"],
        text=df["valor_total"].apply(lambda v: f"R$ {v:,.2f}"),
        textposition="outside",
    ))
    fig.update_layout(
        title="Top produtos por valor",
        xaxis_title="Valor total (R$)",
        xaxis_tickprefix="R$ ",
        height=460,
        **LAYOUT_BASE,
    )
    return fig


def fig_impostos_por_componente(df_periodo: pd.DataFrame) -> go.Figure:
    """Área empilhada de impostos ao longo do tempo."""
    fig = go.Figure()
    componentes = [
        ("valor_icms", "ICMS", PALETTE["icms"]),
        ("valor_pis", "PIS", PALETTE["pis"]),
        ("valor_cofins", "COFINS", PALETTE["cofins"]),
        ("valor_ipi", "IPI", PALETTE["ipi"]),
    ]
    for col, name, color in componentes:
        if col in df_periodo.columns:
            fig.add_trace(go.Scatter(
                x=df_periodo["dhEmi"],
                y=df_periodo[col],
                name=name,
                stackgroup="one",
                line=dict(color=color, width=0.5),
                fillcolor=color,
                opacity=0.75,
            ))
    fig.update_layout(
        title="Impostos por componente ao longo do tempo",
        xaxis_title="Período",
        yaxis_title="Valor (R$)",
        yaxis_tickprefix="R$ ",
        **LAYOUT_BASE,
    )
    return fig


def fig_cfop(df_cfop: pd.DataFrame) -> go.Figure:
    """Barras de valor por CFOP."""
    fig = go.Figure(go.Bar(
        x=df_cfop["CFOP"].astype(str),
        y=df_cfop["valor_total"],
        marker_color=PALETTE["neutral"],
        text=df_cfop["valor_total"].apply(lambda v: f"R$ {v:,.0f}"),
        textposition="outside",
    ))
    fig.update_layout(
        title="Valor por CFOP",
        xaxis_title="CFOP",
        yaxis_title="Valor (R$)",
        yaxis_tickprefix="R$ ",
        **LAYOUT_BASE,
    )
    return fig


def fig_uf(df_uf: pd.DataFrame) -> go.Figure:
    """Mapa coroplético do Brasil por UF."""
    fig = go.Figure(go.Choropleth(
        locations=df_uf["emit_uf"],
        z=df_uf["valor_total"],
        locationmode="geojson-id",
        colorscale="Teal",
        text=df_uf["emit_uf"],
        hovertemplate="<b>%{text}</b><br>R$ %{z:,.2f}<extra></extra>",
        colorbar_title="Valor (R$)",
    ))

    # Fallback: barras se mapa não disponível
    fig2 = go.Figure(go.Bar(
        x=df_uf["emit_uf"],
        y=df_uf["valor_total"],
        marker_color=PALETTE["secondary"],
        text=df_uf["valor_total"].apply(lambda v: f"R$ {v:,.0f}"),
        textposition="outside",
    ))
    fig2.update_layout(
        title="Valor de NF-e por UF do emitente",
        xaxis_title="UF",
        yaxis_title="Valor (R$)",
        yaxis_tickprefix="R$ ",
        **LAYOUT_BASE,
    )
    return fig2
