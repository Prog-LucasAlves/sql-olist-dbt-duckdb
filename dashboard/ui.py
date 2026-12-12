import streamlit as st

PALETTE = ["#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899", "#06B6D4"]


def fmt_brl(val: float) -> str:
    if val is None:
        return "R$ 0,00"
    return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_int(val: float) -> str:
    if val is None:
        return "0"
    return f"{int(round(val)):,}".replace(",", ".")


def fmt_dec(val: float, casas: int = 1) -> str:
    if val is None:
        return "0,0"
    return f"{val:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(val: float, casas: int = 1) -> str:
    return f"{fmt_dec(val, casas)}%"


def apply_styles():
    st.markdown(
        """
        <style>
            .block-container {
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 1400px;
            }
            .page-header {
                margin-bottom: 1.5rem;
            }
            .page-title {
                font-size: 1.85rem;
                font-weight: 700;
                color: #F9FAFB;
                letter-spacing: -0.02em;
                margin: 0;
            }
            .page-subtitle {
                font-size: 0.95rem;
                color: #9CA3AF;
                margin-top: 0.25rem;
            }
            .kpi-card {
                background: #111827;
                border: 1px solid #1F2937;
                border-radius: 12px;
                padding: 1.15rem 1.25rem;
                transition: border-color 0.2s ease;
            }
            .kpi-card:hover {
                border-color: #374151;
            }
            .kpi-label {
                font-size: 0.78rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: #9CA3AF;
                margin-bottom: 0.45rem;
            }
            .kpi-value {
                font-size: 1.65rem;
                font-weight: 700;
                color: #F9FAFB;
                line-height: 1.2;
                margin-bottom: 0.3rem;
            }
            .kpi-sub {
                font-size: 0.8rem;
                color: #6B7280;
            }
            .section-title {
                font-size: 1.05rem;
                font-weight: 600;
                color: #E5E7EB;
                margin: 0 0 0.5rem 0;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="page-header">
            <h1 class="page-title">{title}</h1>
            <div class="page-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, subtitle: str = ""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig, height: int = 380):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#D1D5DB", size=12),
        title_font=dict(size=15, color="#F9FAFB"),
        margin=dict(l=10, r=16, t=44, b=16),
        xaxis=dict(gridcolor="#1F2937", zerolinecolor="#1F2937"),
        yaxis=dict(gridcolor="#1F2937", zerolinecolor="#1F2937"),
        hoverlabel=dict(bgcolor="#1F2937", bordercolor="#374151", font_color="#F9FAFB"),
        separators=",.",
    )
    return fig


def render_chart(fig, height: int = 380):
    style_plotly(fig, height=height)
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})