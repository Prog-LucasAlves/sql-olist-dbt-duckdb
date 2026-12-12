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

st.set_page_config(page_title="Olist — Clientes & RFM", page_icon="👥", layout="wide")
apply_styles()

page_header(
    "Clientes, Retenção & Segmentação RFM",
    "Análise de recorrência, valor vitalício (LTV) e distribuição de clientes por segmento",
)

kpi = query_df("""
    SELECT
        COUNT(*) AS clientes_unicos,
        AVG(CASE WHEN frequency > 1 THEN 1.0 ELSE 0.0 END) * 100 AS taxa_recompra,
        AVG(monetary) AS ltv_medio,
        AVG(recency_days) AS recencia_media
    FROM main.int_customer_rfm
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Clientes Únicos", fmt_int(kpi["clientes_unicos"]), "Com pedidos entregues")
with c2:
    kpi_card("Taxa de Recompra", fmt_pct(kpi["taxa_recompra"], 2), "Clientes com 2+ pedidos")
with c3:
    kpi_card("LTV Médio", fmt_brl(kpi["ltv_medio"]), "Receita média por cliente")
with c4:
    kpi_card("Recência Média", f"{fmt_dec(kpi['recencia_media'], 0)} dias", "Desde a última compra")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

seg = query_df("""
    SELECT
        rfm_segment AS segmento,
        COUNT(*) AS clientes,
        SUM(monetary) AS receita_total,
        AVG(monetary) AS ltv_medio,
        AVG(avg_review_score) AS nota_media
    FROM main.int_customer_rfm
    GROUP BY 1
    ORDER BY receita_total DESC
""")

col_a, col_b = st.columns(2)

with col_a:
    fig_seg_cli = px.bar(
        seg,
        x="clientes",
        y="segmento",
        orientation="h",
        title="Clientes por Segmento RFM",
        labels={"clientes": "", "segmento": ""},
        color_discrete_sequence=[PALETTE[0]],
    )
    fig_seg_cli.update_layout(yaxis=dict(autorange="reversed"))
    fig_seg_cli.update_traces(hovertemplate="<b>%{y}</b><br>Clientes: %{x:,.0f}<extra></extra>")
    render_chart(fig_seg_cli, height=360)

with col_b:
    fig_seg_rec = px.bar(
        seg,
        x="receita_total",
        y="segmento",
        orientation="h",
        title="Receita Total por Segmento RFM",
        labels={"receita_total": "", "segmento": ""},
        color_discrete_sequence=[PALETTE[1]],
    )
    fig_seg_rec.update_layout(yaxis=dict(autorange="reversed"))
    fig_seg_rec.update_traces(hovertemplate="<b>%{y}</b><br>Receita: R$ %{x:,.2f}<extra></extra>")
    fig_seg_rec.update_xaxes(tickprefix="R$ ", tickformat=",.0f")
    render_chart(fig_seg_rec, height=360)

st.markdown("### Resumo por Segmento")
seg_view = seg.copy()
seg_view["clientes"] = seg_view["clientes"].apply(fmt_int)
seg_view["receita_total"] = seg_view["receita_total"].apply(fmt_brl)
seg_view["ltv_medio"] = seg_view["ltv_medio"].apply(fmt_brl)
seg_view["nota_media"] = seg_view["nota_media"].apply(lambda v: fmt_dec(v, 2))
seg_view.columns = ["Segmento RFM", "Clientes", "Receita Total", "LTV Médio", "Nota Média"]

st.dataframe(seg_view, use_container_width=True, hide_index=True)