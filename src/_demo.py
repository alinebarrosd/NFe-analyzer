"""
_demo.py — Gera dados sintéticos realistas para demonstração sem XMLs reais.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

FORNECEDORES = [
    ("12.345.678/0001-90", "DISTRIBUIDORA ALFA LTDA", "SP"),
    ("98.765.432/0001-10", "COMERCIAL BETA S/A", "MG"),
    ("11.222.333/0001-44", "INDUSTRIA GAMA LTDA", "RS"),
    ("44.555.666/0001-77", "ATACADO DELTA EIRELI", "PR"),
    ("77.888.999/0001-11", "FORNECEDORA EPSILON LTDA", "SC"),
    ("22.333.444/0001-55", "SUPRIMENTOS ZETA S/A", "RJ"),
    ("55.666.777/0001-88", "LOGÍSTICA ETA LTDA", "GO"),
]

PRODUTOS = [
    ("001", "PAPEL A4 75G RESMA 500FLS", "4802", "1102", "RM", 3.80),
    ("002", "CANETA ESFEROGRAFICA AZUL CX12", "9608", "1102", "CX", 8.50),
    ("003", "TONER HP LASERJET PRETO", "8443", "1102", "UN", 145.00),
    ("004", "NOTEBOOK 15.6 I5 8GB 256SSD", "8471", "1102", "UN", 2890.00),
    ("005", "MOUSE OPTICO USB PRETO", "8471", "1102", "UN", 32.00),
    ("006", "TECLADO ABNT2 USB", "8471", "1102", "UN", 48.00),
    ("007", "CADEIRA ERGONOMICA ESCRITORIO", "9401", "1102", "UN", 620.00),
    ("008", "MESA ESCRITORIO 1,20M MDF", "9403", "1102", "UN", 380.00),
    ("009", "GARRAFA TERMICA 1L", "9617", "1102", "UN", 45.00),
    ("010", "PAPEL TOALHA PCT 1000FLS", "4803", "1102", "PCT", 12.50),
    ("011", "CAFE TORRADO E MOIDO 500G", "0901", "1102", "KG", 28.00),
    ("012", "AGUA MINERAL 20L GALAO", "2201", "1102", "UN", 14.00),
]


def gerar_dados_demo() -> tuple[pd.DataFrame, pd.DataFrame]:
    notas = []
    itens = []

    data_inicio = datetime(2024, 1, 5)

    for i in range(120):
        fornec = random.choice(FORNECEDORES)
        data = data_inicio + timedelta(days=random.randint(0, 364))
        num_itens = random.randint(1, 6)
        produtos_nota = random.sample(PRODUTOS, min(num_itens, len(PRODUTOS)))

        vprod_total = 0.0
        vicms_total = 0.0
        vpis_total = 0.0
        vcofins_total = 0.0
        vipi_total = 0.0
        vdesc_total = 0.0

        nota_itens = []
        for j, (cprod, xprod, ncm, cfop, ucom, preco_base) in enumerate(produtos_nota, 1):
            qtd = round(random.uniform(1, 50), 2)
            preco = preco_base * random.uniform(0.90, 1.15)
            vprod = round(qtd * preco, 2)
            vdesc = round(vprod * random.uniform(0, 0.05), 2)
            vbc_icms = vprod - vdesc

            # Alíquotas realistas
            p_icms = random.choice([0, 7, 12, 18])
            vicms = round(vbc_icms * p_icms / 100, 2)

            p_pis = 1.65
            vpis = round(vbc_icms * p_pis / 100, 2)

            p_cofins = 7.60
            vcofins = round(vbc_icms * p_cofins / 100, 2)

            p_ipi = random.choice([0, 0, 0, 5, 10])
            vipi = round(vbc_icms * p_ipi / 100, 2)

            vprod_total += vprod
            vicms_total += vicms
            vpis_total += vpis
            vcofins_total += vcofins
            vipi_total += vipi
            vdesc_total += vdesc

            nota_itens.append({
                "chave": f"DEMO{i:06d}",
                "numero": str(1000 + i),
                "dhEmi": data,
                "emit_cnpj": fornec[0],
                "emit_nome": fornec[1],
                "nItem": str(j),
                "cProd": cprod,
                "xProd": xprod,
                "NCM": ncm,
                "CFOP": cfop,
                "uCom": ucom,
                "qCom": qtd,
                "vUnCom": round(preco, 4),
                "vProd": vprod,
                "vDesc": vdesc,
                "ICMS_CST": "00" if p_icms > 0 else "40",
                "ICMS_vBC": vbc_icms,
                "ICMS_pICMS": p_icms,
                "ICMS_vICMS": vicms,
                "PIS_CST": "01",
                "PIS_vBC": vbc_icms,
                "PIS_pPIS": p_pis,
                "PIS_vPIS": vpis,
                "COFINS_CST": "01",
                "COFINS_vBC": vbc_icms,
                "COFINS_pCOFINS": p_cofins,
                "COFINS_vCOFINS": vcofins,
                "IPI_CST": "50" if p_ipi > 0 else "99",
                "IPI_vBC": vbc_icms if p_ipi > 0 else 0,
                "IPI_pIPI": p_ipi,
                "IPI_vIPI": vipi,
            })

        vfrete = round(vprod_total * random.uniform(0, 0.03), 2)
        vnf = round(vprod_total - vdesc_total + vfrete + vipi_total, 2)

        notas.append({
            "arquivo": f"nfe_{i:04d}.xml",
            "chave": f"DEMO{i:06d}",
            "numero": str(1000 + i),
            "serie": "1",
            "dhEmi": data,
            "emit_cnpj": fornec[0],
            "emit_nome": fornec[1],
            "emit_uf": fornec[2],
            "dest_cnpj": "00.000.000/0001-00",
            "dest_nome": "EMPRESA DEMONSTRACAO LTDA",
            "dest_uf": "MT",
            "vProd": round(vprod_total, 2),
            "vDesc": round(vdesc_total, 2),
            "vFrete": vfrete,
            "vBC": round(vprod_total - vdesc_total, 2),
            "vICMS": round(vicms_total, 2),
            "vPIS": round(vpis_total, 2),
            "vCOFINS": round(vcofins_total, 2),
            "vIPI": round(vipi_total, 2),
            "vNF": vnf,
        })
        itens.extend(nota_itens)

    df_notas = pd.DataFrame(notas)
    df_itens = pd.DataFrame(itens)
    df_notas["dhEmi"] = pd.to_datetime(df_notas["dhEmi"])
    df_itens["dhEmi"] = pd.to_datetime(df_itens["dhEmi"])
    return df_notas, df_itens
