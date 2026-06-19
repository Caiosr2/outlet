# 🛍️ Dashboard de Compras no Outlet — Gilroy Premium Outlets (jun/2026)

Solução completa para analisar um dia de compras: base estruturada (item a item),
identificação dos produtos a partir dos códigos/SKUs das notas, dashboard interativo
em **Streamlit + Pandas + Plotly**, relatório executivo e exportação CSV/Excel.

## Conteúdo do pacote
| Arquivo | Descrição |
|---|---|
| `app.py` | Dashboard interativo (Streamlit + Plotly) |
| `compras_outlet.csv` | **Base consolidada** — cada linha = 1 item comprado |
| `compras_outlet.xlsx` | Mesma base em Excel + abas de resumo (Por Loja/Marca/Categoria/Pagamento) com fórmulas |
| `relatorio_executivo.md` | Relatório executivo com insights |
| `build_data.py` | Script-fonte que gera o CSV (auditável/editável) |
| `requirements.txt` | Dependências |

## Como rodar localmente

1. Tenha **Python 3.9+** instalado.
2. Abra um terminal na pasta do projeto e instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Inicie o dashboard:
   ```bash
   streamlit run app.py
   ```
4. O navegador abre em `http://localhost:8501`. Mantenha `compras_outlet.csv` na **mesma pasta** do `app.py`.

> Dica: para recriar a base do zero (após editar `build_data.py`), rode `python build_data.py`.

## O que o dashboard oferece
- **KPIs**: total pago, economia total, desconto médio, nº de itens, nº de lojas, ticket médio.
- **Filtros** (barra lateral): loja, marca, categoria, forma de pagamento, confiança da
  identificação, faixa de valor pago, faixa de desconto, data e busca por produto/código/cor.
- **Abas**:
  - *Visão geral*: gasto × economia por loja, gasto por categoria, por pagamento, dispersão original × pago.
  - *Por loja* e *Por categoria*: barras, treemap e tabelas detalhadas.
  - *Produtos & rankings*: top itens mais caros, maiores economias, **ranking das melhores compras**.
  - *Base completa*: tabela com todos os campos.
- **Exportação**: botões de download em CSV e Excel respeitando os filtros ativos.

## Notas metodológicas
- Valores em **USD**, **anteriores a impostos** (sales tax varia ~9,1–9,75%).
- Descontos de transação (estudante 10%, First Responder 10%) foram **alocados
  proporcionalmente** no preço pago de cada item, de modo que os totais batem com as notas.
- O **dado original da nota é preservado** e a **identificação inferida** fica em coluna
  separada, com **nível de confiança**. Itens incertos são marcados como hipótese (sem invenção).
- lululemon não imprime o preço cheio na nota → seus 2 itens entram com economia 0 (a real é maior).
