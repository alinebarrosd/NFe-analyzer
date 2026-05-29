# 🧾 Analisador de NF-e

Ferramenta open source para **análise fiscal e contábil de Notas Fiscais Eletrônicas** (NF-e modelo 55 e NFC-e modelo 65) em lote.

Processa XMLs, extrai dados de produtos, fornecedores e impostos (ICMS, PIS, COFINS, IPI) e gera relatórios analíticos interativos via dashboard Streamlit ou exportação para Excel/CSV via CLI.

---

## ✨ Funcionalidades

- **Leitura em lote** de XMLs de NF-e (qualquer versão de schema)
- **Extração completa**: cabeçalho, emitente, destinatário, itens, impostos por CST
- **Dashboard interativo** (Streamlit) com:
  - KPIs: valor total, carga tributária, ICMS/PIS/COFINS/IPI
  - Evolução mensal de valores e percentual de impostos
  - Composição da carga tributária (pizza)
  - Top fornecedores por valor
  - Top produtos por valor
  - Distribuição por CFOP e NCM
  - Distribuição por UF do emitente
- **CLI** para exportação em Excel (planilhas por aba) ou CSV
- **Modo demonstração** com 120 NF-e sintéticas realistas (sem precisar de XMLs reais)

---

## 🚀 Início rápido

### 1. Clone e instale

```bash
git clone https://github.com/seu-usuario/nfe-analyzer.git
cd nfe-analyzer
pip install -r requirements.txt
```

### 2. Dashboard (recomendado)

```bash
streamlit run app.py
```

Acesse `http://localhost:8501`, faça upload dos seus XMLs ou use o modo demonstração.

### 3. CLI — gerar relatório Excel/CSV

```bash
# Processa todos os XMLs de uma pasta e gera Excel
python cli.py --pasta data/xmls --saida reports --formato excel

# Também exporta CSVs
python cli.py --pasta data/xmls --formato ambos

# Agrupamento trimestral
python cli.py --pasta data/xmls --freq QE
```

---

## 📁 Estrutura do projeto

```
nfe-analyzer/
├── app.py              # Dashboard Streamlit
├── cli.py              # Interface de linha de comando
├── requirements.txt
├── data/
│   └── xmls/           # Coloque seus XMLs aqui
├── reports/            # Relatórios gerados pela CLI
└── src/
    ├── parser.py       # Leitura e extração de dados do XML
    ├── loader.py       # Carregamento em lote → DataFrames
    ├── analytics.py    # Cálculos analíticos (KPIs, agrupamentos)
    ├── charts.py       # Gráficos Plotly
    └── _demo.py        # Gerador de dados sintéticos
```

---

## 📊 Impostos extraídos

| Imposto | Campos extraídos |
|---------|-----------------|
| **ICMS** | CST/CSOSN, Base de Cálculo, Alíquota, Valor |
| **PIS** | CST, Base de Cálculo, Alíquota, Valor |
| **COFINS** | CST, Base de Cálculo, Alíquota, Valor |
| **IPI** | CST, Base de Cálculo, Alíquota, Valor |

---

## 🔧 Uso programático

```python
from src.loader import load_folder
from src.analytics import resumo_geral, notas_por_periodo, top_fornecedores

# Carrega todos os XMLs de uma pasta
df_notas, df_itens = load_folder("data/xmls")

# KPIs gerais
resumo = resumo_geral(df_notas)
print(f"Total: R$ {resumo['valor_total_nf']:,.2f}")
print(f"ICMS:  R$ {resumo['valor_total_icms']:,.2f}")

# Evolução mensal
df_mensal = notas_por_periodo(df_notas, freq="ME")

# Top 10 fornecedores
df_forn = top_fornecedores(df_notas, n=10)
```

---

## 🗂️ Formatos de XML suportados

- NF-e modelo 55 (versões 3.10 e 4.00)
- NFC-e modelo 65
- XMLs brutos (sem o wrapper `nfeProc`)
- XMLs com ou sem assinatura digital

---

## 📦 Dependências

| Pacote | Uso |
|--------|-----|
| `pandas` | Manipulação e análise dos dados |
| `plotly` | Gráficos interativos |
| `streamlit` | Dashboard web |
| `openpyxl` | Exportação para Excel |

---

## 🤝 Contribuindo

Pull requests são bem-vindos! Áreas de melhoria:

- Suporte a CT-e e MDF-e
- Exportação de relatório em PDF
- Cálculo de DIFAL e FCP
- Integração com API da SEFAZ para consulta de status
- Suporte a NF-e de serviço (NFS-e)

---

## 📄 Licença

MIT — veja [LICENSE](LICENSE) para detalhes.

---

> Desenvolvido como ferramenta open source para profissionais de ciências contábeis e fiscal.
