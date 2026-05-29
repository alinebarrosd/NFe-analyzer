from .parser import parse_nfe
from .loader import load_folder, load_files
from .analytics import (
    resumo_geral,
    notas_por_periodo,
    top_fornecedores,
    top_produtos,
    impostos_por_cst,
    cfop_summary,
    ncm_summary,
    notas_por_uf,
)
from .charts import (
    fig_evolucao_mensal,
    fig_composicao_impostos,
    fig_top_fornecedores,
    fig_top_produtos,
    fig_impostos_por_componente,
    fig_cfop,
    fig_uf,
)
