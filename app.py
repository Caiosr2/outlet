"""
Dashboard de Compras no Outlet — Gilroy Premium Outlets (jun/2026)
Rodar:  streamlit run app.py
Requer: streamlit, pandas, plotly, openpyxl  (ver requirements.txt)
"""
import io
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Compras no Outlet", page_icon="🛍️", layout="wide")

# ----------------- Paleta / estilo -----------------
NAVY, GOLD, GREEN, RED = "#1F3A5F", "#C9A227", "#2E7D32", "#B23A48"
SEQ = ["#1F3A5F", "#3D5A80", "#5E8AB4", "#98C1D9", "#C9A227", "#E0B973",
       "#2E7D32", "#6FA46F", "#B23A48", "#8C8C8C"]
PLOT_TEMPLATE = "plotly_white"

st.markdown(f"""
<style>
.block-container {{padding-top: 1.6rem;}}
h1, h2, h3 {{color:{NAVY};}}
div[data-testid="stMetric"] {{
    background:#ffffff;border:1px solid #e6e6e6;border-radius:14px;
    padding:14px 16px;box-shadow:0 1px 3px rgba(0,0,0,.05);}}
div[data-testid="stMetricValue"] {{color:{NAVY};font-weight:700;}}
div[data-testid="stMetricLabel"] {{color:#6b7280;}}
section[data-testid="stSidebar"] {{background:#f7f9fb;}}
</style>
""", unsafe_allow_html=True)

# ----------------- Dados -----------------
@st.cache_data
def load_data():
    p = Path(__file__).parent / "compras_outlet.csv"
    if not p.exists():
        st.error("Arquivo 'compras_outlet.csv' não encontrado. "
                 "Mantenha-o na mesma pasta de app.py.")
        st.stop()
    df = pd.read_csv(p, dtype={"codigo_sku_ean": str, "tamanho": str})
    df["data"] = pd.to_datetime(df["data"])
    df["desconto_pct_100"] = (df["desconto_pct"] * 100).round(1)
    return df

df = load_data()

def money(x): return f"$ {x:,.2f}"

# ----------------- Cabeçalho -----------------
st.markdown(f"## 🛍️ Compras no Outlet — Gilroy Premium Outlets")
st.caption("Day of shopping · 17–18 jun 2026 · valores em USD (pré-impostos). "
           "Cada linha da base = um item comprado.")

# ----------------- Filtros (sidebar) -----------------
st.sidebar.header("Filtros")

def msel(label, col):
    opts = sorted(df[col].dropna().unique().tolist())
    return st.sidebar.multiselect(label, opts, default=opts)

f_loja = msel("Loja", "loja")
f_marca = msel("Marca", "marca")
f_cat = msel("Categoria", "categoria")
f_pag = msel("Forma de pagamento", "forma_pagamento")
f_conf = msel("Confiança da identificação", "confianca_identificacao")

pmin, pmax = float(df.total_pago.min()), float(df.total_pago.max())
f_preco = st.sidebar.slider("Faixa de valor pago ($)", pmin, pmax, (pmin, pmax))

dmin, dmax = float(df.desconto_pct_100.min()), float(df.desconto_pct_100.max())
f_desc = st.sidebar.slider("Faixa de desconto (%)", dmin, dmax, (dmin, dmax))

datas = sorted(df.data.dt.date.unique().tolist())
f_data = st.sidebar.multiselect("Data", datas, default=datas)

f_busca = st.sidebar.text_input("Buscar produto / código / nome", "").strip().lower()

# ----------------- Aplicar filtros -----------------
m = (
    df.loja.isin(f_loja) & df.marca.isin(f_marca) & df.categoria.isin(f_cat) &
    df.forma_pagamento.isin(f_pag) & df.confianca_identificacao.isin(f_conf) &
    df.total_pago.between(*f_preco) & df.desconto_pct_100.between(*f_desc) &
    df.data.dt.date.isin(f_data)
)
if f_busca:
    m &= (
        df.produto_identificado.str.lower().str.contains(f_busca, na=False) |
        df.nome_na_nota.str.lower().str.contains(f_busca, na=False) |
        df.codigo_sku_ean.str.lower().str.contains(f_busca, na=False) |
        df.cor.str.lower().str.contains(f_busca, na=False)
    )
d = df[m].copy()

if d.empty:
    st.warning("Nenhum item corresponde aos filtros selecionados.")
    st.stop()

# ----------------- KPIs -----------------
tot_pago = d.total_pago.sum()
tot_orig = d.total_original.sum()
economia = d.desconto_valor.sum()
pct = economia / tot_orig if tot_orig else 0
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total pago", money(tot_pago))
c2.metric("Economia total", money(economia))
c3.metric("Desconto médio", f"{pct*100:.1f}%")
c4.metric("Itens", int(d.quantidade.sum()))
c5.metric("Lojas", d.loja.nunique())
c6.metric("Ticket médio/item", money(d.total_pago.mean()))

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📊 Visão geral", "🏬 Por loja", "👕 Por categoria",
     "🏆 Produtos & rankings", "📋 Base completa"])

# ===================== TAB 1: VISÃO GERAL =====================
with tab1:
    colA, colB = st.columns(2)
    by_loja = (d.groupby("loja", as_index=False)
                 .agg(pago=("total_pago","sum"), economia=("desconto_valor","sum"))
                 .sort_values("pago", ascending=False))
    fig = go.Figure()
    fig.add_bar(y=by_loja.loja, x=by_loja.pago, name="Pago", orientation="h",
                marker_color=NAVY)
    fig.add_bar(y=by_loja.loja, x=by_loja.economia, name="Economia", orientation="h",
                marker_color=GOLD)
    fig.update_layout(barmode="group", template=PLOT_TEMPLATE, height=470,
                      title="Gasto e economia por loja",
                      yaxis=dict(autorange="reversed"), legend_title_text="")
    colA.plotly_chart(fig, use_container_width=True)

    by_cat = (d.groupby("categoria", as_index=False)
                .agg(pago=("total_pago","sum"))
                .sort_values("pago", ascending=False))
    figc = px.pie(by_cat, names="categoria", values="pago", hole=.45,
                  color_discrete_sequence=SEQ, title="Distribuição do gasto por categoria")
    figc.update_traces(textposition="inside", textinfo="percent+label")
    figc.update_layout(template=PLOT_TEMPLATE, height=470, showlegend=False)
    colB.plotly_chart(figc, use_container_width=True)

    colC, colD = st.columns(2)
    figp = px.pie(d.groupby("forma_pagamento", as_index=False).agg(pago=("total_pago","sum")),
                  names="forma_pagamento", values="pago", hole=.45,
                  color_discrete_sequence=SEQ, title="Gasto por forma de pagamento")
    figp.update_traces(textposition="inside", textinfo="percent+label")
    figp.update_layout(template=PLOT_TEMPLATE, height=420, showlegend=False)
    colC.plotly_chart(figp, use_container_width=True)

    figs = px.scatter(d, x="total_original", y="total_pago", size="desconto_valor",
                      color="categoria", hover_name="produto_identificado",
                      color_discrete_sequence=SEQ,
                      labels={"total_original":"Preço original ($)","total_pago":"Pago ($)"},
                      title="Original × pago (bolha = economia)")
    mx = max(d.total_original.max(), d.total_pago.max())
    figs.add_trace(go.Scatter(x=[0,mx], y=[0,mx], mode="lines",
                   line=dict(dash="dash", color="#bbb"), showlegend=False))
    figs.update_layout(template=PLOT_TEMPLATE, height=420)
    colD.plotly_chart(figs, use_container_width=True)

# ===================== TAB 2: POR LOJA =====================
with tab2:
    agg = (d.groupby(["loja","marca"], as_index=False)
             .agg(itens=("quantidade","sum"), original=("total_original","sum"),
                  pago=("total_pago","sum"), economia=("desconto_valor","sum")))
    agg["desc_%"] = (agg.economia / agg.original * 100).round(1)
    agg = agg.sort_values("pago", ascending=False)
    figl = px.bar(agg, x="loja", y="economia", color="desc_%",
                  color_continuous_scale="Tealgrn", text="economia",
                  title="Economia por loja (cor = % desconto)")
    figl.update_traces(texttemplate="$%{text:.0f}", textposition="outside")
    figl.update_layout(template=PLOT_TEMPLATE, height=440, xaxis_tickangle=-30)
    st.plotly_chart(figl, use_container_width=True)
    st.dataframe(
        agg.rename(columns={"loja":"Loja","marca":"Marca","itens":"Itens",
                            "original":"Original ($)","pago":"Pago ($)",
                            "economia":"Economia ($)","desc_%":"Desc. %"}),
        use_container_width=True, hide_index=True)

# ===================== TAB 3: POR CATEGORIA =====================
with tab3:
    cat = (d.groupby("categoria", as_index=False)
             .agg(itens=("quantidade","sum"), original=("total_original","sum"),
                  pago=("total_pago","sum"), economia=("desconto_valor","sum")))
    cat["desc_%"] = (cat.economia / cat.original * 100).round(1)
    cat = cat.sort_values("pago", ascending=False)
    colA, colB = st.columns(2)
    fig1 = px.bar(cat, x="pago", y="categoria", orientation="h", text="pago",
                  color_discrete_sequence=[NAVY], title="Gasto por categoria")
    fig1.update_traces(texttemplate="$%{text:.0f}", textposition="outside")
    fig1.update_layout(template=PLOT_TEMPLATE, height=460,
                       yaxis=dict(autorange="reversed"))
    colA.plotly_chart(fig1, use_container_width=True)
    fig2 = px.bar(cat, x="economia", y="categoria", orientation="h", text="desc_%",
                  color_discrete_sequence=[GOLD], title="Economia por categoria (rótulo = %)")
    fig2.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
    fig2.update_layout(template=PLOT_TEMPLATE, height=460,
                       yaxis=dict(autorange="reversed"))
    colB.plotly_chart(fig2, use_container_width=True)
    tree = px.treemap(d, path=["categoria","marca"], values="total_pago",
                      color="desconto_pct_100", color_continuous_scale="Tealgrn",
                      title="Mapa de gasto: categoria → marca (cor = % desconto)")
    tree.update_layout(template=PLOT_TEMPLATE, height=480)
    st.plotly_chart(tree, use_container_width=True)

# ===================== TAB 4: PRODUTOS & RANKINGS =====================
with tab4:
    colA, colB = st.columns(2)
    topcaro = d.nlargest(10, "total_pago")[["produto_identificado","loja","total_pago"]]
    figc = px.bar(topcaro[::-1], x="total_pago", y="produto_identificado", orientation="h",
                  text="total_pago", color_discrete_sequence=[NAVY],
                  title="Top 10 — itens mais caros (pago)")
    figc.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
    figc.update_layout(template=PLOT_TEMPLATE, height=470, yaxis_title="")
    colA.plotly_chart(figc, use_container_width=True)

    topdesc = d.nlargest(10, "desconto_valor")[["produto_identificado","loja","desconto_valor"]]
    figd = px.bar(topdesc[::-1], x="desconto_valor", y="produto_identificado", orientation="h",
                  text="desconto_valor", color_discrete_sequence=[GOLD],
                  title="Top 10 — maior economia em $ ")
    figd.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
    figd.update_layout(template=PLOT_TEMPLATE, height=470, yaxis_title="")
    colB.plotly_chart(figd, use_container_width=True)

    st.markdown("#### 🏆 Ranking das melhores compras")
    st.caption("Ordenado por % de desconto e, em seguida, pela economia em valor.")
    rank = (d.sort_values(["desconto_pct","desconto_valor"], ascending=False)
              .head(15)
              [["produto_identificado","loja","marca","total_original",
                "total_pago","desconto_valor","desconto_pct_100"]]
              .reset_index(drop=True))
    rank.index += 1
    st.dataframe(rank.rename(columns={
        "produto_identificado":"Produto","loja":"Loja","marca":"Marca",
        "total_original":"Original ($)","total_pago":"Pago ($)",
        "desconto_valor":"Economia ($)","desconto_pct_100":"Desc. %"}),
        use_container_width=True)

    cc = st.columns(3)
    caro = d.loc[d.total_pago.idxmax()]
    dmax = d.loc[d.desconto_valor.idxmax()]
    pmaxr = d.loc[d.desconto_pct.idxmax()]
    cc[0].info(f"**Mais caro**\n\n{caro.produto_identificado}\n\n{money(caro.total_pago)} · {caro.loja}")
    cc[1].success(f"**Maior economia $**\n\n{dmax.produto_identificado}\n\n{money(dmax.desconto_valor)} · {dmax.loja}")
    cc[2].warning(f"**Maior % desconto**\n\n{pmaxr.produto_identificado}\n\n{pmaxr.desconto_pct_100:.0f}% · {pmaxr.loja}")

# ===================== TAB 5: BASE COMPLETA =====================
with tab5:
    show = d[["loja","marca","data","nota_fiscal","codigo_sku_ean","nome_na_nota",
              "produto_identificado","categoria","cor","tamanho","quantidade",
              "preco_original_unit","preco_pago_unit","total_original","total_pago",
              "desconto_valor","desconto_pct_100","forma_pagamento",
              "confianca_identificacao","observacoes"]].copy()
    show["data"] = show["data"].dt.date
    st.dataframe(show, use_container_width=True, hide_index=True, height=560)

# ----------------- Downloads -----------------
st.sidebar.divider()
st.sidebar.subheader("Exportar (com filtros aplicados)")
csv_bytes = d.to_csv(index=False).encode("utf-8-sig")
st.sidebar.download_button("⬇️ CSV", csv_bytes, "compras_filtradas.csv", "text/csv")

xbuf = io.BytesIO()
with pd.ExcelWriter(xbuf, engine="openpyxl") as wr:
    d.to_excel(wr, index=False, sheet_name="Base filtrada")
st.sidebar.download_button("⬇️ Excel", xbuf.getvalue(), "compras_filtradas.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
st.sidebar.caption(f"{len(d)} linhas · {int(d.quantidade.sum())} itens no recorte atual")
