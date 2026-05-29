"""
loader.py — Carrega lote de XMLs de NF-e em DataFrames Pandas.
"""

from pathlib import Path
from typing import Union
import pandas as pd
from .parser import parse_nfe


def load_folder(path: Union[str, Path]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Lê todos os XMLs de uma pasta e retorna dois DataFrames:
      - df_notas: uma linha por NF-e (cabeçalho + totais)
      - df_itens: uma linha por item de NF-e
    """
    folder = Path(path)
    xmls = list(folder.glob("*.xml")) + list(folder.glob("*.XML"))

    if not xmls:
        raise FileNotFoundError(f"Nenhum XML encontrado em: {folder}")

    print(f"Encontrados {len(xmls)} arquivo(s) XML. Processando...\n")

    notas = []
    itens = []

    for xml_path in sorted(xmls):
        print(f"  → {xml_path.name}")
        result = parse_nfe(xml_path)
        if result is None:
            continue

        nota = {k: v for k, v in result.items() if k != "itens"}
        notas.append(nota)

        for item in result["itens"]:
            itens.append({
                "chave": result["chave"],
                "numero": result["numero"],
                "dhEmi": result["dhEmi"],
                "emit_cnpj": result["emit_cnpj"],
                "emit_nome": result["emit_nome"],
                **item,
            })

    if not notas:
        raise ValueError("Nenhuma NF-e válida foi processada.")

    df_notas = pd.DataFrame(notas)
    df_itens = pd.DataFrame(itens) if itens else pd.DataFrame()

    # Tipos
    df_notas["dhEmi"] = pd.to_datetime(df_notas["dhEmi"], errors="coerce")
    df_notas["vNF"] = pd.to_numeric(df_notas["vNF"], errors="coerce")

    if not df_itens.empty:
        df_itens["dhEmi"] = pd.to_datetime(df_itens["dhEmi"], errors="coerce")
        df_itens["vProd"] = pd.to_numeric(df_itens["vProd"], errors="coerce")

    print(f"\n✓ {len(df_notas)} nota(s) carregada(s) | {len(df_itens)} item(ns) no total.\n")
    return df_notas, df_itens


def load_files(files: list[Path]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Carrega uma lista específica de arquivos XML."""
    notas, itens = [], []
    for xml_path in files:
        result = parse_nfe(xml_path)
        if result is None:
            continue
        nota = {k: v for k, v in result.items() if k != "itens"}
        notas.append(nota)
        for item in result["itens"]:
            itens.append({"chave": result["chave"], "numero": result["numero"],
                          "dhEmi": result["dhEmi"], "emit_cnpj": result["emit_cnpj"],
                          "emit_nome": result["emit_nome"], **item})

    df_notas = pd.DataFrame(notas) if notas else pd.DataFrame()
    df_itens = pd.DataFrame(itens) if itens else pd.DataFrame()
    return df_notas, df_itens
