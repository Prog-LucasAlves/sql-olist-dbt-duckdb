import plotly.express as px
import streamlit as st
from db import query_df
from ui import (
    PALETTE,
    apply_styles,
    fmt_brl,
    fmt_dec,
    fmt_int,
    kpi_card,
    page_header,
    render_chart,
)

st.set_page_config(page_title="Olist Analytics — Visão Geral", page_icon="📊", layout="wide")
apply_styles()

datas = query_df("SELECT MIN(order_date) AS min_d, MAX(order_date) AS max_d FROM main.fct_orders")
min_d, max_d = datas.loc[0, "min_d"], datas.loc[0, "max_d"]
status_opts = query_df("SELECT DISTINCT order_status FROM main.fct_orders ORDER BY 1")["order_status"].tolist()
default_status = ["delivered"] if "delivered" in status_opts else status_opts

with st.sidebar:
    st.markdown("### Filtros Globais")
    date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    selected_status = st.multiselect("Status do Pedido", options=status_opts, default=default_status)

if len(date_range) != 2 or not selected_status:
    st.info("Selecione um intervalo de datas e pelo menos um status de pedido.")
    st.stop()

start_date, end_date = date_range
status_sql = ", ".join(f"'{s}'" for s in selected_status)
where_clause = f"o.order_date BETWEEN '{start_date}' AND '{end_date}' AND o.order_status IN ({status_sql})"

page_header(
    "Visão Geral Executiva",
    f"Desempenho consolidado da operação Olist · {start_date.strftime('%d/%m/%Y')} a {end_date.strftime('%d/%m/%Y')}",
)

kpi = query_df(f"""
    SELECT
        COUNT(DISTINCT o.order_id) AS total_pedidos,
        COALESCE(SUM(o.total_order_value), 0) AS receita_total,
        COALESCE(AVG(o.total_order_value), 0) AS ticket_medio,
        COALESCE(AVG(o.avg_review_score), 0) AS nota_media
    FROM main.fct_orders o
    WHERE {where_clause}
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Receita Total", fmt_brl(kpi["receita_total"]), "Produtos + frete no período")
with c2:
    kpi_card("Total de Pedidos", fmt_int(kpi["total_pedidos"]), "Pedidos únicos filtrados")
with c3:
    kpi_card("Ticket Médio", fmt_brl(kpi["ticket_medio"]), "Valor médio por pedido")
with c4:
    kpi_card("Avaliação Média", f"{fmt_dec(kpi['nota_media'], 2)} / 5,0", "Nota média dos clientes")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

mensal = query_df(f"""
    SELECT
        DATE_TRUNC('month', o.order_date) AS mes,
        SUM(o.total_order_value) AS receita,
        COUNT(DISTINCT o.order_id) AS pedidos
    FROM main.fct_orders o
    WHERE {where_clause}
    GROUP BY 1
    ORDER BY 1
""")

fig_mes = px.area(
    mensal,
    x="mes",
    y="receita",
    title="Evolução Mensal da Receita",
    labels={"mes": "", "receita": "Receita (R$)"},
    color_discrete_sequence=[PALETTE[0]],
)
fig_mes.update_traces(
    line=dict(width=2.5),
    fillcolor="rgba(59, 130, 246, 0.15)",
    hovertemplate="<b>%{x|%b/%Y}</b><br>Receita: R$ %{y:,.2f}<extra></extra>",
)
fig_mes.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
render_chart(fig_mes, height=340)

col_a, col_b = st.columns(2)

pagamentos = query_df(f"""
    SELECT
        COALESCE(o.primary_payment_type, 'Não informado') AS tipo_pagamento,
        SUM(o.total_order_value) AS receita
    FROM main.fct_orders o
    WHERE {where_clause}
    GROUP BY 1
    ORDER BY 2 DESC
""")

with col_a:
    fig_pag = px.pie(
        pagamentos,
        names="tipo_pagamento",
        values="receita",
        hole=0.55,
        title="Receita por Método de Pagamento",
        color_discrete_sequence=PALETTE,
    )
    fig_pag.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="<b>%{label}</b><br>Receita: R$ %{value:,.2f} (%{percent})<extra></extra>",
    )
    render_chart(fig_pag, height=360)

estados = query_df(f"""
    SELECT
        c.state AS estado,
        SUM(o.total_order_value) AS receita
    FROM main.fct_orders o
    JOIN main.dim_customers c ON o.customer_id = c.customer_id
    WHERE {where_clause}
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 10
""")

with col_b:
    fig_uf = px.bar(
        estados,
        x="receita",
        y="estado",
        orientation="h",
        title="Top 10 Estados por Receita",
        labels={"receita": "", "estado": ""},
        color_discrete_sequence=[PALETTE[0]],
    )
    fig_uf.update_layout(yaxis=dict(autorange="reversed"))
    fig_uf.update_traces(hovertemplate="<b>%{y}</b><br>Receita: R$ %{x:,.2f}<extra></extra>")
    fig_uf.update_xaxes(tickprefix="R$ ", tickformat=",.0f")
    render_chart(fig_uf, height=360)