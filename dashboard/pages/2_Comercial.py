import plotly.express as px
import streamlit as st
from db import query_df
from ui import (
    PALETTE,
    apply_styles,
    fmt_brl,
    fmt_int,
    fmt_pct,
    kpi_card,
    page_header,
    render_chart,
)

st.set_page_config(page_title="Olist — Comercial", page_icon="🛍️", layout="wide")
apply_styles()

page_header(
    "Comercial — Categorias & Vendedores",
    "Mix de produtos, concentração de receita por categoria e distribuição geográfica de sellers",
)

kpi = query_df("""
    SELECT
        SUM(price) AS receita_produtos,
        SUM(freight_value) AS total_frete,
        COUNT(*) AS itens_vendidos,
        COUNT(DISTINCT seller_id) AS vendedores_ativos
    FROM main.fct_order_items
    WHERE order_status = 'delivered'
""").iloc[0]

pct_frete = (kpi["total_frete"] / (kpi["receita_produtos"] + kpi["total_frete"])) * 100

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Receita de Produtos", fmt_brl(kpi["receita_produtos"]), "Sem incluir frete")
with c2:
    kpi_card("Total de Frete", fmt_brl(kpi["total_frete"]), f"{fmt_pct(pct_frete)} do valor bruto")
with c3:
    kpi_card("Itens Vendidos", fmt_int(kpi["itens_vendidos"]), "Unidades entregues")
with c4:
    kpi_card("Vendedores Ativos", fmt_int(kpi["vendedores_ativos"]), "Sellers com vendas entregues")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

col_a, col_b = st.columns(2)

categorias = query_df("""
    SELECT
        REPLACE(COALESCE(p.category_name_pt, 'Sem categoria'), '_', ' ') AS categoria,
        SUM(i.price) AS receita,
        COUNT(*) AS itens
    FROM main.fct_order_items i
    LEFT JOIN main.dim_products p ON i.product_id = p.product_id
    WHERE i.order_status = 'delivered'
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 15
""")

with col_a:
    fig_cat = px.bar(
        categorias,
        x="receita",
        y="categoria",
        orientation="h",
        title="Top 15 Categorias por Receita",
        labels={"receita": "", "categoria": ""},
        color_discrete_sequence=[PALETTE[0]],
    )
    fig_cat.update_layout(yaxis=dict(autorange="reversed"))
    fig_cat.update_traces(hovertemplate="<b>%{y}</b><br>Receita: R$ %{x:,.2f}<extra></extra>")
    fig_cat.update_xaxes(tickprefix="R$ ", tickformat=",.0f")
    render_chart(fig_cat, height=440)

vendedores_uf = query_df("""
    SELECT
        s.state AS estado,
        SUM(i.price) AS receita,
        COUNT(DISTINCT i.seller_id) AS vendedores
    FROM main.fct_order_items i
    JOIN main.dim_sellers s ON i.seller_id = s.seller_id
    WHERE i.order_status = 'delivered'
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 10
""")

with col_b:
    fig_vend = px.bar(
        vendedores_uf,
        x="receita",
        y="estado",
        orientation="h",
        title="Top 10 Estados de Vendedores por Receita",
        labels={"receita": "", "estado": ""},
        color_discrete_sequence=[PALETTE[1]],
    )
    fig_vend.update_layout(yaxis=dict(autorange="reversed"))
    fig_vend.update_traces(hovertemplate="<b>%{y}</b><br>Receita: R$ %{x:,.2f}<extra></extra>")
    fig_vend.update_xaxes(tickprefix="R$ ", tickformat=",.0f")
    render_chart(fig_vend, height=440)