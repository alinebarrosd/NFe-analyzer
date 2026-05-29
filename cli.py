#!/usr/bin/env python3
"""
cli.py — Interface de linha de comando para o Analisador de NF-e.

Uso:
  python cli.py --pasta data/xmls
  python cli.py --pasta data/xmls --saida reports/ --formato excel
  python cli.py --pasta data/xmls --formato csv
"""

import argparse
import sys
from pathlib import Path
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description="Analisador de NF-e — processa XMLs e gera relatórios.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--pasta", "-p", required=True, help="Pasta com os arquivos XML de NF-e")
    parser.add_argument("--saida", "-o", default="reports", help="Pasta de saída dos relatórios (padrão: reports/)")
    parser.add_argument("--formato", "-f", choices=["excel", "csv", "ambos"], default="ambos",
                        help="Formato de saída: excel, csv ou ambos (padrão: ambos)")
    parser.add_argument("--freq", choices=["ME", "W", "QE"], default="ME",
                        help="Frequência de agrupamento: ME=mensal, W=semanal, QE=trimestral")
    args = parser.parse_args()

    pasta = Path(args.pasta)
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)

    if not pasta.exists():
        print(f"[ERRO] Pasta não encontrada: {pasta}")
        sys.exit(1)

    print("=" * 60)
    print("  Analisador de NF-e — Relatório Fiscal")
    print("=" * 60)

    from src.loader import load_folder
    from src.analytics import (
        resumo_geral, notas_por_periodo, top_fornecedores,
        top_produtos, cfop_summary, ncm_summary, notas_por_uf,
    )

    df_notas, df_itens = load_folder(pasta)
    resumo = resumo_geral(df_notas)

    print("\n📊 RESUMO GERAL")
    print(f"  Total de NF-e:       {resumo['total_notas']:,}")
    print(f"  Valor Total:         R$ {resumo['valor_total_nf']:,.2f}")
    print(f"  Total ICMS:          R$ {resumo['valor_total_icms']:,.2f}")
    print(f"  Total PIS:           R$ {resumo['valor_total_pis']:,.2f}")
    print(f"  Total COFINS:        R$ {resumo['valor_total_cofins']:,.2f}")
    print(f"  Total IPI:           R$ {resumo['valor_total_ipi']:,.2f}")
    total_trib = sum([resumo[f"valor_total_{x}"] for x in ["icms", "pis", "cofins", "ipi"]])
    pct = total_trib / resumo["valor_total_nf"] * 100 if resumo["valor_total_nf"] else 0
    print(f"  Carga tributária:    {pct:.1f}%")
    print(f"  Período:             {resumo['periodo_inicio']} a {resumo['periodo_fim']}")

    # DataFrames analíticos
    sheets = {
        "Notas": df_notas.drop(columns=["arquivo"], errors="ignore"),
        "Itens": df_itens if not df_itens.empty else pd.DataFrame({"msg": ["Sem itens"]}),
        "Período": notas_por_periodo(df_notas, args.freq),
        "Fornecedores": top_fornecedores(df_notas),
        "Produtos": top_produtos(df_itens) if not df_itens.empty else pd.DataFrame(),
        "CFOP": cfop_summary(df_itens) if not df_itens.empty else pd.DataFrame(),
        "NCM": ncm_summary(df_itens) if not df_itens.empty else pd.DataFrame(),
        "Por UF": notas_por_uf(df_notas),
    }

    # Exportação
    if args.formato in ("excel", "ambos"):
        path_excel = saida / "relatorio_nfe.xlsx"
        with pd.ExcelWriter(path_excel, engine="openpyxl") as writer:
            for sheet_name, df in sheets.items():
                if not df.empty:
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
        print(f"\n✓ Excel gerado: {path_excel}")

    if args.formato in ("csv", "ambos"):
        for nome, df in sheets.items():
            if not df.empty:
                nome_arquivo = nome.lower().replace(" ", "_").replace("/", "_")
                path_csv = saida / f"{nome_arquivo}.csv"
                df.to_csv(path_csv, index=False, encoding="utf-8-sig")
        print(f"✓ CSVs gerados em: {saida}/")

    print("\n✅ Concluído!\n")


if __name__ == "__main__":
    main()
