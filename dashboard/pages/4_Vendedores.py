import plotly.express as px
import streamlit as st
from db import query_df
from ui import (
    PALETTE,
    apply_styles,
    fmt_brl,
    fmt_dec,
    fmt_int,
    fmt_pct,
    kpi_card,
    page_header,
    render_chart,
)

st.set_page_config(page_title="Olist — Vendedores & SLA", page_icon="🏪", layout="wide")
apply_styles()

page_header(
    "Vendedores — Receita, SLA & Qualidade",
    "Ranking de sellers, concentração de faturamento e relação entre atraso e avaliação",
)

with st.sidebar:
    st.markdown("### Filtros de Vendedores")
    min_orders = st.slider("Mínimo de pedidos entregues", min_value=1, max_value=100, value=20)

df = query_df(f"""
    SELECT
        seller_id,
        seller_state,
        seller_city,
        total_orders,
        total_items,
        products_revenue,
        avg_delivery_days,
        delay_rate_pct,
        avg_review_score
    FROM main.int_seller_performance
    WHERE total_orders >= {min_orders}
    ORDER BY products_revenue DESC
""")

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Sellers Filtrados", fmt_int(len(df)), f"Com {min_orders}+ pedidos")
with c2:
    kpi_card("Receita Acumulada", fmt_brl(df["products_revenue"].sum()), "Produtos entregues")
with c3:
    kpi_card("Taxa Média de Atraso", fmt_pct(df["delay_rate_pct"].mean()), "Média entre os sellers")
with c4:
    kpi_card("Nota Média", f"{fmt_dec(df['avg_review_score'].mean(), 2)} / 5,0", "Avaliação dos clientes")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

fig_scatter = px.scatter(
    df,
    x="delay_rate_pct",
    y="avg_review_score",
    size="products_revenue",
    color="seller_state",
    hover_name="seller_id",
    title="Relação entre Taxa de Atraso (%) e Nota Média (tamanho = Receita)",
    labels={
        "delay_rate_pct": "Taxa de Atraso (%)",
        "avg_review_score": "Nota Média",
        "seller_state": "UF",
    },
    color_discrete_sequence=PALETTE,
)
fig_scatter.update_xaxes(ticksuffix="%")
fig_scatter.update_yaxes(range=[1, 5.2])
render_chart(fig_scatter, height=420)

st.markdown("### Top 20 Vendedores por Receita")
top20 = df.head(20).copy()
top20["seller_id"] = top20["seller_id"].str[:10] + "..."
top20["total_orders"] = top20["total_orders"].apply(fmt_int)
top20["total_items"] = top20["total_items"].apply(fmt_int)
top20["products_revenue"] = top20["products_revenue"].apply(fmt_brl)
top20["avg_delivery_days"] = top20["avg_delivery_days"].apply(lambda v: f"{fmt_dec(v)} d")
top20["delay_rate_pct"] = top20["delay_rate_pct"].apply(fmt_pct)
top20["avg_review_score"] = top20["avg_review_score"].apply(lambda v: fmt_dec(v, 2))
top20.columns = [
    "Seller ID",
    "UF",
    "Cidade",
    "Pedidos",
    "Itens",
    "Receita",
    "Entrega Média",
    "Atraso",
    "Nota Média",
]
st.dataframe(top20, use_container_width=True, hide_index=True)