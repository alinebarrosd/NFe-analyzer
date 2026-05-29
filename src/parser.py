"""
parser.py — Extração de dados de XMLs de NF-e (modelo 55)
Suporta namespace com e sem versão, NF-e e NFC-e.
"""

import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from typing import Optional
import re


NS_PATTERNS = [
    "http://www.portalfiscal.inf.br/nfe",
]


def _find_ns(root) -> str:
    tag = root.tag
    m = re.match(r"\{(.+?)\}", tag)
    return m.group(1) if m else ""


def _get(element, path: str, ns: str, default="") -> str:
    if element is None:
        return default
    ns_path = "/".join(
        f"{{{ns}}}{p}" if not p.startswith("{") else p for p in path.split("/")
    )
    el = element.find(ns_path)
    return el.text.strip() if el is not None and el.text else default


def _safe_float(val: str) -> float:
    try:
        return float(val.replace(",", ".")) if val else 0.0
    except (ValueError, AttributeError):
        return 0.0


def parse_nfe(xml_path: Path) -> Optional[dict]:
    """Parseia um arquivo XML de NF-e e retorna um dict estruturado."""
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except ET.ParseError as e:
        print(f"  [ERRO] XML inválido: {xml_path.name} — {e}")
        return None

    ns = _find_ns(root)

    def g(element, path, default=""):
        return _get(element, path, ns, default)

    # Encontra o elemento raiz da NF-e
    nfe = root.find(f"{{{ns}}}NFe") if root.tag != f"{{{ns}}}NFe" else root
    if nfe is None:
        nfe = root  # tenta direto

    inf_nfe = nfe.find(f"{{{ns}}}infNFe")
    if inf_nfe is None:
        inf_nfe = root.find(f".//{{{ns}}}infNFe")
    if inf_nfe is None:
        print(f"  [ERRO] infNFe não encontrado: {xml_path.name}")
        return None

    ide = inf_nfe.find(f"{{{ns}}}ide")
    emit = inf_nfe.find(f"{{{ns}}}emit")
    dest = inf_nfe.find(f"{{{ns}}}dest")
    total = inf_nfe.find(f"{{{ns}}}total")
    icms_tot = total.find(f"{{{ns}}}ICMSTot") if total is not None else None

    # Cabeçalho
    chave = inf_nfe.get("Id", "").replace("NFe", "")
    numero = g(ide, "nNF")
    serie = g(ide, "serie")
    dhemi_raw = g(ide, "dhEmi") or g(ide, "dEmi")
    try:
        dhemi = datetime.fromisoformat(dhemi_raw[:19]) if dhemi_raw else None
    except ValueError:
        dhemi = None

    # Emitente
    emit_cnpj = g(emit, "CNPJ")
    emit_nome = g(emit, "xNome")
    emit_uf = g(emit, "enderEmit/UF")

    # Destinatário
    dest_cnpj = g(dest, "CNPJ") or g(dest, "CPF")
    dest_nome = g(dest, "xNome")
    dest_uf = g(dest, "enderDest/UF")

    # Totais
    vbc = _safe_float(g(icms_tot, "vBC"))
    vicms = _safe_float(g(icms_tot, "vICMS"))
    vpis = _safe_float(g(icms_tot, "vPIS"))
    vcofins = _safe_float(g(icms_tot, "vCOFINS"))
    vipi = _safe_float(g(icms_tot, "vIPI"))
    vnf = _safe_float(g(icms_tot, "vNF"))
    vprod = _safe_float(g(icms_tot, "vProd"))
    vdesc = _safe_float(g(icms_tot, "vDesc"))
    vfrete = _safe_float(g(icms_tot, "vFrete"))

    # Itens
    itens = []
    for det in inf_nfe.findall(f"{{{ns}}}det"):
        prod = det.find(f"{{{ns}}}prod")
        imposto = det.find(f"{{{ns}}}imposto")

        if prod is None:
            continue

        # Impostos do item
        icms_el = None
        if imposto is not None:
            icms_group = imposto.find(f"{{{ns}}}ICMS")
            if icms_group is not None:
                # pega o primeiro filho (ICMS00, ICMS20, etc.)
                icms_el = list(icms_group) [0] if list(icms_group) else None

        pis_el = None
        if imposto is not None:
            pis_g = imposto.find(f"{{{ns}}}PIS")
            if pis_g is not None:
                pis_el = list(pis_g)[0] if list(pis_g) else None

        cofins_el = None
        if imposto is not None:
            cofins_g = imposto.find(f"{{{ns}}}COFINS")
            if cofins_g is not None:
                cofins_el = list(cofins_g)[0] if list(cofins_g) else None

        ipi_el = None
        if imposto is not None:
            ipi_g = imposto.find(f"{{{ns}}}IPI")
            if ipi_g is not None:
                ipi_el = ipi_g.find(f"{{{ns}}}IPITrib") or ipi_g.find(f"{{{ns}}}IPINT")

        def gi(el, path):
            return _get(el, path, ns) if el is not None else ""

        item = {
            "nItem": det.get("nItem", ""),
            "cProd": gi(prod, "cProd"),
            "xProd": gi(prod, "xProd"),
            "NCM": gi(prod, "NCM"),
            "CFOP": gi(prod, "CFOP"),
            "uCom": gi(prod, "uCom"),
            "qCom": _safe_float(gi(prod, "qCom")),
            "vUnCom": _safe_float(gi(prod, "vUnCom")),
            "vProd": _safe_float(gi(prod, "vProd")),
            "vDesc": _safe_float(gi(prod, "vDesc")),
            # ICMS
            "ICMS_CST": gi(icms_el, "CST") or gi(icms_el, "CSOSN"),
            "ICMS_vBC": _safe_float(gi(icms_el, "vBC")),
            "ICMS_pICMS": _safe_float(gi(icms_el, "pICMS")),
            "ICMS_vICMS": _safe_float(gi(icms_el, "vICMS")),
            # PIS
            "PIS_CST": gi(pis_el, "CST"),
            "PIS_vBC": _safe_float(gi(pis_el, "vBC")),
            "PIS_pPIS": _safe_float(gi(pis_el, "pPIS")),
            "PIS_vPIS": _safe_float(gi(pis_el, "vPIS")),
            # COFINS
            "COFINS_CST": gi(cofins_el, "CST"),
            "COFINS_vBC": _safe_float(gi(cofins_el, "vBC")),
            "COFINS_pCOFINS": _safe_float(gi(cofins_el, "pCOFINS")),
            "COFINS_vCOFINS": _safe_float(gi(cofins_el, "vCOFINS")),
            # IPI
            "IPI_CST": gi(ipi_el, "CST"),
            "IPI_vBC": _safe_float(gi(ipi_el, "vBC")),
            "IPI_pIPI": _safe_float(gi(ipi_el, "pIPI")),
            "IPI_vIPI": _safe_float(gi(ipi_el, "vIPI")),
        }
        itens.append(item)

    return {
        "arquivo": xml_path.name,
        "chave": chave,
        "numero": numero,
        "serie": serie,
        "dhEmi": dhemi,
        "emit_cnpj": emit_cnpj,
        "emit_nome": emit_nome,
        "emit_uf": emit_uf,
        "dest_cnpj": dest_cnpj,
        "dest_nome": dest_nome,
        "dest_uf": dest_uf,
        "vProd": vprod,
        "vDesc": vdesc,
        "vFrete": vfrete,
        "vBC": vbc,
        "vICMS": vicms,
        "vPIS": vpis,
        "vCOFINS": vcofins,
        "vIPI": vipi,
        "vNF": vnf,
        "itens": itens,
    }
