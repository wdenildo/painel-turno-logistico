"""
========================================================================
PAINEL DE GESTÃO DE TURNO LOGÍSTICO
Indústria FMCG - dados simulados para demonstração
========================================================================
"""

import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

AVISO_DADOS_SIMULADOS = (
    "Dados simulados: os números deste painel são gerados por código "
    "para demonstração e não representam nenhuma empresa."
)
AVISO_CURTO_SIDEBAR = "Dados simulados"


def br(valor: float, casas: int = 1) -> str:
    """Número no padrão pt-BR: vírgula decimal e ponto de milhar (ex.: 96,3)."""
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))

# ─────────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Painel de Gestão de Turno Logístico",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="auto",
)

# ─────────────────────────────────────────────────────────────────────
# ESTILOS GLOBAIS (CSS) - PALETA ESCURA NEUTRA
# Tons de cinza/ardósia com uma cor de destaque azul clara
# ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Syne', sans-serif; }

    /* Fundo escuro em tom de ardósia */
    .stApp { background-color: #111418; color: #f1f5f9; }

    /* Sidebar mais escura */
    [data-testid="stSidebar"] { background-color: #0b0d10; border-right: 1px solid #2a2f36; }

    /* Espaço livre acima do título: a barra superior tem cerca de 3,75rem */
    .block-container { padding-top: 5rem; padding-bottom: 1rem; }

    /* Celular: o botão de abrir a barra lateral fica na barra superior,
       então o título precisa de folga extra para não ficar coberto */
    @media (max-width: 640px) {
        .block-container { padding-top: 5.5rem; padding-left: 1rem; padding-right: 1rem; }
    }

    /* Código inline (crases no st.markdown) com texto claro sobre fundo escuro */
    .stApp :not(pre) > code {
        color: #f1f5f9;
        background-color: #1c2027;
        border: 1px solid #2f353d;
    }

    /* Caixa st.info com fundo sólido e texto claro (contraste acima de 4,5:1) */
    [data-testid="stAlert"] [role="alert"],
    [data-testid="stAlertContainer"] {
        background-color: #12283a;
        border: 1px solid #2f5f80;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlertContentInfo"],
    [data-testid="stAlertContentInfo"] p { color: #e0f2fe; }

    /* ── Cartões KPI (tons de cinza) ── */
    .kpi-card {
        background: linear-gradient(135deg, #1c2027 0%, #16191e 100%);
        border: 1px solid #2f353d;
        border-radius: 8px;
        padding: 20px 24px;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: transform 0.2s;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.4);
    }

    /* Linha superior do card usando a cor de destaque (accent) */
    .kpi-card::before {
        content: ''; position: absolute; top: 0; left: 0; right: 0; height: 4px;
        background: var(--accent);
    }

    .kpi-card:hover { transform: translateY(-4px); box-shadow: 0 8px 15px rgba(0, 0, 0, 0.5); border-color: #7dd3fc; }

    .kpi-label { font-size: 0.72rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #cbd5e1; margin-bottom: 8px; }
    .kpi-value { font-family: 'JetBrains Mono', monospace; font-size: 2.2rem; font-weight: 700; line-height: 1; color: var(--accent); }
    .kpi-sub { font-size: 0.78rem; color: #94a3b8; margin-top: 6px; font-family: 'JetBrains Mono', monospace; }

    /* Headers de seção na cor de destaque */
    .section-header { font-size: 0.9rem; font-weight: 800; letter-spacing: 0.15em; text-transform: uppercase; color: #7dd3fc; border-bottom: 2px solid #2f353d; padding-bottom: 8px; margin: 30px 0 20px 0; }

    /* Produto Card */
    .prod-card { background: #1c2027; border: 1px solid #2f353d; border-radius: 8px; padding: 15px; text-align: center; }

    /* Marcador simples do produto (quadrado com a inicial) */
    .prod-marker {
        width: 44px; height: 44px; border-radius: 6px; background: #2a2f36;
        border: 1px solid #3a414b; color: #e2e8f0; font-family: 'JetBrains Mono', monospace;
        font-weight: 700; font-size: 1.2rem; display: flex; align-items: center; justify-content: center;
    }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# SEÇÃO 1 - GERAÇÃO DE DADOS
# ═══════════════════════════════════════════════════════════════════════
def gerar_dados_turno(turno: str, seed: int = 42) -> dict:
    random.seed(seed)
    np.random.seed(seed)

    config = {
        "Manhã":  {"otif": 96.3, "vol_exp": 512, "vol_plan": 540, "pend": 18,  "diverg": 3, "absenteismo": 2},
        "Tarde":  {"otif": 88.7, "vol_exp": 390, "vol_plan": 600, "pend": 47,  "diverg": 11, "absenteismo": 8},
        "Noite":  {"otif": 93.1, "vol_exp": 445, "vol_plan": 500, "pend": 29,  "diverg": 6, "absenteismo": 4},
    }
    cfg = config[turno]

    status_opcoes = ["Carregando", "Aguardando", "Atrasada", "Livre"]
    pesos = {"Manhã": [0.4, 0.25, 0.1, 0.25], "Tarde": [0.25, 0.3, 0.3, 0.15], "Noite": [0.35, 0.2, 0.15, 0.3]}
    docas = []
    transportadoras = ["Transportadora A", "Transportadora B", "Transportadora C", "Transportadora D", "-"]
    for i in range(1, 11):
        status = random.choices(status_opcoes, weights=pesos[turno])[0]
        trans = random.choice(transportadoras[:-1]) if status != "Livre" else "-"
        inicio = datetime.now() - timedelta(hours=random.uniform(0.5, 3.5))
        docas.append({
            "Doca": f"Doca {i:02d}", "Status": status, "Transportadora": trans,
            "Início": inicio.strftime("%H:%M") if status != "Livre" else "-",
            "Tempo (h)": round((datetime.now() - inicio).seconds / 3600, 1) if status != "Livre" else 0,
        })

    produtos_curva_a = {
        "Produto A 5L": {"estoque": random.randint(80, 100), "status": "Saudável", "cor": "#10b981"},  # Verde
        "Produto B 1L": {"estoque": random.randint(30, 50), "status": "Alerta Baixa", "cor": "#f59e0b"},  # Âmbar
        "Produto C 2L": {"estoque": random.randint(10, 25), "status": "Risco Ruptura", "cor": "#ef4444"},  # Vermelho
    }

    return {
        "otif": cfg["otif"], "vol_exp": cfg["vol_exp"], "vol_plan": cfg["vol_plan"],
        "pendentes": cfg["pend"], "divergencias": cfg["diverg"], "absenteismo": cfg["absenteismo"],
        "df_docas": pd.DataFrame(docas), "produtos": produtos_curva_a
    }

# ═══════════════════════════════════════════════════════════════════════
# SEÇÃO 2 - SIDEBAR / FILTROS
# ═══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 15px; background: linear-gradient(135deg, #2a2f36 0%, #111418 100%); border-radius: 8px; border: 1px solid #7dd3fc; margin-bottom: 20px;">
        <h2 style="margin:0; color:#7dd3fc; font-family:'Syne'; font-weight: 800; letter-spacing: 2px;">PAINEL<br><span style="color: white;">DE TURNO</span></h2>
    </div>
    """, unsafe_allow_html=True)

    turno_sel = st.selectbox("🕐 Selecione o Turno", ["Manhã", "Tarde", "Noite"], index=0)
    horarios = {"Manhã": "06:00 - 14:00", "Tarde": "14:00 - 22:00", "Noite": "22:00 - 06:00"}

    st.markdown("---")
    st.markdown(f"**Horário do Turno:**<br>`{horarios[turno_sel]}`", unsafe_allow_html=True)
    st.markdown(f"**Página carregada em:**<br>`{datetime.now().strftime('%d/%m/%Y %H:%M')}`", unsafe_allow_html=True)

    st.markdown("---")
    st.info(AVISO_CURTO_SIDEBAR)

seeds = {"Manhã": 42, "Tarde": 77, "Noite": 13}
dados = gerar_dados_turno(turno_sel, seed=seeds[turno_sel])

# ─────────────────────────────────────────────────────────────────────
# CABEÇALHO PRINCIPAL
# ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<h1 style='font-weight:800; color:#f1f5f9; margin-bottom: 0px;'>Painel de Controle Logístico</h1>
<h4 style='color:#7dd3fc; margin-top: 0px;'>Operação de expedição, turno {turno_sel}</h4>
""", unsafe_allow_html=True)

st.info(AVISO_DADOS_SIMULADOS)

# ═══════════════════════════════════════════════════════════════════════
# SEÇÃO 3 - KPIs
# ═══════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">▸ Visão Geral de Indicadores</div>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)

# Cores dos KPIs com bom contraste sobre o fundo escuro
cor_ok = "#10b981"  # Esmeralda
cor_alerta = "#f59e0b"  # Âmbar
cor_critico = "#ef4444"  # Vermelho
cor_neutro = "#7dd3fc"  # Azul claro (destaque)

otif = dados["otif"]
otif_cor = cor_ok if otif >= 95 else (cor_alerta if otif >= 90 else cor_critico)
with col1:
    st.markdown(f"""<div class="kpi-card" style="--accent:{otif_cor};"><div class="kpi-label">OTIF (Nível Serviço)</div><div class="kpi-value">{br(otif, 1)}%</div><div class="kpi-sub">Meta: 95,0%</div></div>""", unsafe_allow_html=True)

vol_pct = dados["vol_exp"] / dados["vol_plan"] * 100
vol_cor = cor_ok if vol_pct >= 80 else cor_alerta
with col2:
    st.markdown(f"""<div class="kpi-card" style="--accent:{vol_cor};"><div class="kpi-label">Expedição (Ton)</div><div class="kpi-value">{dados['vol_exp']}</div><div class="kpi-sub">{vol_pct:.0f}% da Meta ({dados['vol_plan']}t)</div></div>""", unsafe_allow_html=True)

pend = dados["pendentes"]
with col3:
    st.markdown(f"""<div class="kpi-card" style="--accent:{cor_neutro};"><div class="kpi-label">Pedidos na Fila</div><div class="kpi-value">{pend}</div><div class="kpi-sub">Aguardando Picking</div></div>""", unsafe_allow_html=True)

diverg = dados["divergencias"]
div_cor = cor_ok if diverg == 0 else cor_critico
with col4:
    st.markdown(f"""<div class="kpi-card" style="--accent:{div_cor};"><div class="kpi-label">Erros Inventário</div><div class="kpi-value">{diverg}</div><div class="kpi-sub">Requerem Auditoria</div></div>""", unsafe_allow_html=True)

absent = dados["absenteismo"]
abs_cor = cor_ok if absent <= 3 else cor_critico
with col5:
    st.markdown(f"""<div class="kpi-card" style="--accent:{abs_cor};"><div class="kpi-label">Faltas Equipe</div><div class="kpi-value">{absent}</div><div class="kpi-sub">Colaboradores Ausentes</div></div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# SEÇÃO 4 - GESTÃO DE PÁTIO E PRODUTOS CURVA A
# ═══════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">▸ Gestão de Pátio e Produtos Chave</div>', unsafe_allow_html=True)

col_docas, col_produtos = st.columns([2, 1])

with col_docas:
    df_docas = dados["df_docas"]
    cor_status = {"Carregando": "#3b82f6", "Aguardando": "#f59e0b", "Atrasada": "#ef4444", "Livre": "#4b5563"}

    fig_docas = go.Figure()
    for _, row in df_docas.iterrows():
        fig_docas.add_trace(go.Bar(
            y=[row["Doca"]], x=[1], orientation="h", marker_color=cor_status[row["Status"]],
            text=f"{row['Status']} • {row['Transportadora']}",  # Bullet de separação
            textposition="inside",
            insidetextanchor="middle",  # Garante a centralização absoluta
            textfont={"size": 12, "color": "#111418" if row["Status"] == "Aguardando" else "white", "family": "Syne", "weight": "bold"},
            showlegend=False
        ))

    fig_docas.update_layout(
        barmode="stack", height=350, margin={"t": 30, "b": 10, "l": 10, "r": 10},
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"showticklabels": False, "showgrid": False, "zeroline": False},
        yaxis={"autorange": "reversed", "tickfont": {"color": "#cbd5e1", "size": 12}},
        title={"text": "STATUS DAS DOCAS", "font": {"color": "#7dd3fc", "size": 14}}
    )
    st.plotly_chart(fig_docas, use_container_width=True, config={"displayModeBar": False})

with col_produtos:
    st.markdown("<h4 style='color:#7dd3fc; margin-top:0; font-size: 14px;'>SAÚDE DO ESTOQUE (CURVA A)</h4>", unsafe_allow_html=True)

    for prod, info in dados["produtos"].items():
        inicial = prod.split()[1] if len(prod.split()) > 1 else prod[:1]
        st.markdown(f"""
        <div class="prod-card" style="border-left: 4px solid {info['cor']}; margin-bottom: 12px; display:flex; align-items:center;">
            <div style="flex: 1; display:flex; justify-content:center;">
                <div class="prod-marker">{inicial}</div>
            </div>
            <div style="flex: 3; text-align: left; padding-left: 15px;">
                <div style="font-weight: 800; font-size: 1.1rem; color: #f1f5f9;">{prod}</div>
                <div style="color: #cbd5e1; font-family:'JetBrains Mono'; font-size: 0.85rem; margin-top: 4px;">Nível: {info['estoque']}% | <span style="color:{info['cor']}; font-weight: bold;">{info['status']}</span></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
