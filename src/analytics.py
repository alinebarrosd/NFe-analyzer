"""
analytics.py — Cálculos analíticos sobre os DataFrames de NF-e.
"""

import pandas as pd


def resumo_geral(df_notas: pd.DataFrame) -> dict:
    """KPIs gerais do lote de notas."""
    return {
        "total_notas": len(df_notas),
        "total_emitentes": df_notas["emit_cnpj"].nunique(),
        "total_destinatarios": df_notas["dest_cnpj"].nunique(),
        "valor_total_nf": df_notas["vNF"].sum(),
        "valor_total_produtos": df_notas["vProd"].sum(),
        "valor_total_icms": df_notas["vICMS"].sum(),
        "valor_total_pis": df_notas["vPIS"].sum(),
        "valor_total_cofins": df_notas["vCOFINS"].sum(),
        "valor_total_ipi": df_notas["vIPI"].sum(),
        "valor_total_desconto": df_notas["vDesc"].sum(),
        "periodo_inicio": df_notas["dhEmi"].min(),
        "periodo_fim": df_notas["dhEmi"].max(),
    }


def notas_por_periodo(df_notas: pd.DataFrame, freq: str = "ME") -> pd.DataFrame:
    """
    Agrupa notas por período (padrão: mensal).
    freq: 'ME' = mensal, 'W' = semanal, 'QE' = trimestral
    """
    df = df_notas.copy()
    df = df.set_index("dhEmi").sort_index()
    agg = df[["vNF", "vICMS", "vPIS", "vCOFINS", "vIPI", "vProd", "vDesc"]].resample(freq).agg(
        qtd_notas=("vNF", "count"),
        valor_nf=("vNF", "sum"),
        valor_prod=("vProd", "sum"),
        valor_icms=("vICMS", "sum"),
        valor_pis=("vPIS", "sum"),
        valor_cofins=("vCOFINS", "sum"),
        valor_ipi=("vIPI", "sum"),
        valor_desc=("vDesc", "sum"),
    )
    agg["carga_tributaria"] = agg["valor_icms"] + agg["valor_pis"] + agg["valor_cofins"] + agg["valor_ipi"]
    agg["pct_imposto"] = (agg["carga_tributaria"] / agg["valor_nf"].replace(0, pd.NA) * 100).round(2)
    return agg.reset_index()


def top_fornecedores(df_notas: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top N emitentes por valor total."""
    return (
        df_notas.groupby(["emit_cnpj", "emit_nome"])
        .agg(
            qtd_notas=("vNF", "count"),
            valor_total=("vNF", "sum"),
            icms_total=("vICMS", "sum"),
            pis_total=("vPIS", "sum"),
            cofins_total=("vCOFINS", "sum"),
        )
        .reset_index()
        .sort_values("valor_total", ascending=False)
        .head(n)
    )


def top_produtos(df_itens: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Top N produtos por valor total."""
    if df_itens.empty:
        return pd.DataFrame()
    return (
        df_itens.groupby(["cProd", "xProd"])
        .agg(
            qtd_total=("qCom", "sum"),
            valor_total=("vProd", "sum"),
            icms_total=("ICMS_vICMS", "sum"),
            pis_total=("PIS_vPIS", "sum"),
            cofins_total=("COFINS_vCOFINS", "sum"),
            ipi_total=("IPI_vIPI", "sum"),
        )
        .reset_index()
        .sort_values("valor_total", ascending=False)
        .head(n)
    )


def impostos_por_cst(df_itens: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Distribui valores de imposto por CST/CSOSN."""
    if df_itens.empty:
        return {}
    result = {}

    for imp in ["ICMS", "PIS", "COFINS", "IPI"]:
        cst_col = f"{imp}_CST"
        val_col = f"{imp}_v{imp}"
        if cst_col not in df_itens.columns:
            continue
        df_imp = (
            df_itens.groupby(cst_col)[val_col]
            .sum()
            .reset_index()
            .rename(columns={cst_col: "CST", val_col: "valor"})
            .sort_values("valor", ascending=False)
        )
        result[imp] = df_imp

    return result


def cfop_summary(df_itens: pd.DataFrame) -> pd.DataFrame:
    """Resumo por CFOP."""
    if df_itens.empty:
        return pd.DataFrame()
    return (
        df_itens.groupby("CFOP")
        .agg(
            qtd_itens=("vProd", "count"),
            valor_total=("vProd", "sum"),
        )
        .reset_index()
        .sort_values("valor_total", ascending=False)
    )


def ncm_summary(df_itens: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top NCMs por valor."""
    if df_itens.empty:
        return pd.DataFrame()
    return (
        df_itens.groupby("NCM")
        .agg(
            qtd_itens=("vProd", "count"),
            valor_total=("vProd", "sum"),
            icms=("ICMS_vICMS", "sum"),
            ipi=("IPI_vIPI", "sum"),
        )
        .reset_index()
        .sort_values("valor_total", ascending=False)
        .head(n)
    )


def notas_por_uf(df_notas: pd.DataFrame) -> pd.DataFrame:
    """Distribuição de valor por UF do emitente."""
    return (
        df_notas.groupby("emit_uf")
        .agg(
            qtd_notas=("vNF", "count"),
            valor_total=("vNF", "sum"),
        )
        .reset_index()
        .sort_values("valor_total", ascending=False)
    )
