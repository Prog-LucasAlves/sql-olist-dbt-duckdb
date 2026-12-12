import plotly.express as px
import streamlit as st
from db import query_df
from ui import (
    PALETTE,
    apply_styles,
    fmt_dec,
    fmt_pct,
    kpi_card,
    page_header,
    render_chart,
)

st.set_page_config(page_title="Olist — Logística", page_icon="🚚", layout="wide")
apply_styles()

page_header(
    "Logística & Performance de Entregas",
    "Análise de prazos, taxa de atraso por estado e impacto na satisfação do cliente (pedidos entregues)",
)

kpi = query_df("""
    SELECT
        AVG(delivery_time_days) AS tempo_medio,
        AVG(estimated_time_days) AS prazo_estimado,
        AVG(CASE WHEN is_delayed THEN 1.0 ELSE 0.0 END) * 100 AS taxa_atraso,
        AVG(CASE WHEN is_delayed THEN delivery_delay_days END) AS atraso_medio_dias
    FROM main.fct_orders
    WHERE order_status = 'delivered'
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Tempo Médio de Entrega", f"{fmt_dec(kpi['tempo_medio'])} dias", "Da compra até a entrega")
with c2:
    kpi_card("Prazo Estimado Médio", f"{fmt_dec(kpi['prazo_estimado'])} dias", "Promessa ao cliente")
with c3:
    kpi_card("Taxa de Atraso", fmt_pct(kpi["taxa_atraso"]), "Pedidos fora do prazo")
with c4:
    kpi_card("Atraso Médio", f"{fmt_dec(kpi['atraso_medio_dias'])} dias", "Apenas pedidos atrasados")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

col_a, col_b = st.columns(2)

uf_log = query_df("""
    SELECT
        c.state AS estado,
        COUNT(*) AS pedidos,
        AVG(o.delivery_time_days) AS tempo_medio_dias,
        AVG(CASE WHEN o.is_delayed THEN 1.0 ELSE 0.0 END) * 100 AS taxa_atraso_pct
    FROM main.fct_orders o
    JOIN main.dim_customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
    HAVING COUNT(*) >= 50
    ORDER BY taxa_atraso_pct DESC
    LIMIT 15
""")

with col_a:
    fig_atraso = px.bar(
        uf_log,
        x="taxa_atraso_pct",
        y="estado",
        orientation="h",
        color="tempo_medio_dias",
        color_continuous_scale="Blues",
        title="Top 15 Estados com Maior Taxa de Atraso",
        labels={"taxa_atraso_pct": "Atraso (%)", "estado": "", "tempo_medio_dias": "Tempo (d)"},
    )
    fig_atraso.update_layout(yaxis=dict(autorange="reversed"))
    fig_atraso.update_traces(
        hovertemplate="<b>%{y}</b><br>Atraso: %{x:,.1f}%<br>Tempo médio: %{marker.color:,.1f} dias<extra></extra>"
    )
    fig_atraso.update_xaxes(ticksuffix="%")
    render_chart(fig_atraso, height=420)

impacto = query_df("""
    SELECT
        CASE WHEN is_delayed THEN 'Atrasado' ELSE 'No Prazo' END AS situacao,
        AVG(avg_review_score) AS nota_media,
        COUNT(*) AS pedidos
    FROM main.fct_orders
    WHERE order_status = 'delivered' AND avg_review_score IS NOT NULL
    GROUP BY 1
""")

with col_b:
    fig_rev = px.bar(
        impacto,
        x="situacao",
        y="nota_media",
        color="situacao",
        color_discrete_map={"No Prazo": PALETTE[1], "Atrasado": "#EF4444"},
        text=impacto["nota_media"].apply(lambda v: fmt_dec(v, 2)),
        title="Impacto do Atraso na Nota de Avaliação",
        labels={"situacao": "", "nota_media": "Nota Média (1 a 5)"},
    )
    fig_rev.update_layout(yaxis_range=[0, 5.2], showlegend=False)
    fig_rev.update_traces(
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Nota média: %{y:,.2f}<extra></extra>",
    )
    render_chart(fig_rev, height=420)