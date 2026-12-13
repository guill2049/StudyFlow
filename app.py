"""StudyFlow — interface principal."""

import html
import importlib
import json
from datetime import date, datetime, timedelta

import streamlit as st
import streamlit.components.v1 as components

import db
import ai
# O Streamlit reexecuta este arquivo, mas pode manter módulos importados em cache.
# Recarregá-los evita que a interface use funções antigas após uma atualização.
db = importlib.reload(db)
ai = importlib.reload(ai)
from ai import ErroIA, gerar_plano


# ---------- Configuração ----------

st.set_page_config(
    page_title="StudyFlow",
    page_icon=":material/menu_book:",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.inicializar()


# ---------- Ícones (SVG inline, traço estilo Lucide) ----------

ICONES = {
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    "list": '<rect x="8" y="2" width="8" height="4" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "sparkles": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8 1.8.7-1.8.7L19 20l-.7-1.8-1.8-.7 1.8-.7z"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "alert": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "info": '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
}


def svg(nome: str, tamanho: int = 18, cor: str = "currentColor") -> str:
    """Retorna um ícone SVG inline em uma única linha."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tamanho}" height="{tamanho}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        f'style="vertical-align:-0.2em;flex-shrink:0">{ICONES[nome]}</svg>'
    )


PAGINAS = {
    "Painel": "dashboard",
    "Atividades": "checklist",
    "Histórico": "history",
}


# ---------- Estilização ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --sf-ink: #1f2e2e;
    --sf-surface: #e0ebeb;
    --sf-accent: #75a3a3;
    --sf-accent-dark: #3f6666;
    --sf-tint: #cadcdc;
    --sf-mist: #f0f5f5;
    --sf-line: #c2d4d4;
    --sf-radio: #94b8b8;
    --sf-muted: #5b7171;
    --sf-hot: #c93c41;
    --sf-warn: #a56a00;
    --sf-ok: #1a7f55;
    --sf-sidebar: #1f2e2e;
    --sf-sidebar-text: #e0ebeb;
    --sf-sidebar-muted: #8fb0b0;
    --sf-tag-ok-bg: #c9e8da;
    --sf-tag-warn-bg: #f1e2bd;
    --sf-tag-hot-bg: #f2d3d4;
    --sf-alert-hot-bg: #f2d3d4;
    --sf-alert-hot-border: #e3b0b2;
    --sf-alert-hot-text: #8f2429;
    --sf-alert-warn-bg: #f1e2bd;
    --sf-alert-warn-border: #e0cb94;
    --sf-alert-warn-text: #7a4f00;
    --sf-alert-ok-bg: #c9e8da;
    --sf-alert-ok-border: #a5d3bd;
    --sf-alert-ok-text: #14603f;
    --sf-welcome-start: #f7fafa;
    --sf-welcome-hint: rgba(255,255,255,0.62);
}

html, body, .stApp, [class*="st-"] {
    font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;
}

/* Mantém a fonte dos ícones Material (sem isso aparece o texto "add", "delete"...) */
[data-testid="stIconMaterial"],
[class*="material-symbols"] {
    font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important;
}

.stApp { background: var(--sf-mist); }
[data-testid="stAppViewContainer"], section.main { background: var(--sf-mist); color: var(--sf-ink); }

#MainMenu, footer, .stAppDeployButton, [data-testid="stDeployButton"] { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1280px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1, h2, h3, h4 { color: var(--sf-ink); letter-spacing: -0.02em; }

/* ----- Barra lateral ----- */
[data-testid="stSidebar"] {
    background: var(--sf-sidebar);
    border-right: none;
}

[data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }

[data-testid="stSidebar"] .st-key-login-footer {
    position: static;
    margin-top: 1.5rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(224,235,235,0.14);
}
[data-testid="stSidebar"] .st-key-login-footer button {
    border-color: rgba(224,235,235,0.25);
    background: rgba(224,235,235,0.08);
    color: var(--sf-sidebar-text);
}
[data-testid="stSidebar"] .st-key-login-footer button:hover {
    border-color: var(--sf-accent);
    color: var(--sf-sidebar-text);
}
[data-testid="stSidebar"] .st-key-login-footer button * { color: inherit !important; }

/* Usuário logado: avatar + nome */
.sf-user {
    display: flex; align-items: center; gap: 10px;
    margin-bottom: 10px; min-width: 0;
}
.sf-user-avatar {
    width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
    background: var(--sf-accent); color: var(--sf-ink);
    display: grid; place-items: center; font-weight: 800; font-size: 0.9rem;
}
.sf-user-name {
    color: var(--sf-sidebar-text); font-weight: 700; font-size: 0.95rem;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}

.sf-brand { display: flex; align-items: center; gap: 12px; padding: 4px 8px 22px; }
.sf-logo {
    width: 42px; height: 42px; border-radius: 12px;
    background: var(--sf-accent); color: var(--sf-ink);
    display: grid; place-items: center;
}
.sf-brand-name { color: var(--sf-sidebar-text); font-weight: 800; font-size: 1.2rem; letter-spacing: -0.02em; }
.sf-brand-sub { color: var(--sf-sidebar-muted); font-size: 0.78rem; }

[data-testid="stSidebar"] [role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    display: flex; align-items: center; gap: 12px;
    padding: 11px 14px;
    border-radius: 12px;
    width: 100%;
    cursor: pointer;
    transition: background 0.15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:not(:has(p)) { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #a9c4c4; font-weight: 600; font-size: 0.95rem; margin: 0;
}
[data-testid="stSidebar"] [role="radiogroup"] label [data-testid="stMarkdownContainer"] { display: flex; align-items: center; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(224,235,235,0.07); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: var(--sf-accent); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: var(--sf-ink); }

/* ----- Cabeçalho de página ----- */
.sf-page-title { font-size: 1.9rem; font-weight: 800; color: var(--sf-ink); letter-spacing: -0.03em; margin: 0; }
.sf-page-sub { color: var(--sf-muted); margin: 4px 0 18px; font-size: 0.97rem; }

/* ----- Cartões ----- */
[class*="st-key-sfcard"] {
    background: var(--sf-surface);
    border: 1px solid var(--sf-line);
    border-radius: 18px;
    padding: 1.15rem 1.3rem;
    box-shadow: 0 1px 2px rgba(31, 46, 46, 0.05);
}
[data-testid="stForm"] { border: none; padding: 0; }

.sf-card-title { font-weight: 700; color: var(--sf-ink); font-size: 1.02rem; margin-bottom: 2px; }
.sf-card-sub { color: var(--sf-muted); font-size: 0.85rem; margin-bottom: 14px; }

/* ----- Indicadores ----- */
.sf-stat {
    background: var(--sf-surface); border: 1px solid var(--sf-line); border-radius: 18px;
    padding: 16px 18px; display: flex; align-items: center; gap: 14px;
}
.sf-stat-icon {
    width: 46px; height: 46px; border-radius: 13px;
    display: grid; place-items: center; background: var(--sf-tint); color: var(--sf-accent-dark);
}
.sf-stat-num { font-size: 1.55rem; font-weight: 800; color: var(--sf-ink); line-height: 1.1; letter-spacing: -0.03em; }
.sf-stat-label { color: var(--sf-muted); font-size: 0.82rem; font-weight: 500; }

/* ----- Etiquetas ----- */
.sf-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.sf-tag {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 3px 10px; border-radius: 999px;
    font-size: 0.74rem; font-weight: 700; white-space: nowrap;
}
.sf-tag-neutral { background: var(--sf-tint); color: var(--sf-accent-dark); }
.sf-tag-ok { background: var(--sf-tag-ok-bg); color: var(--sf-ok); }
.sf-tag-warn { background: var(--sf-tag-warn-bg); color: var(--sf-warn); }
.sf-tag-hot { background: var(--sf-tag-hot-bg); color: var(--sf-hot); }

/* ----- Cartões de atividade ----- */
.sf-task {
    background: var(--sf-surface); border: 1px solid var(--sf-line); border-radius: 18px;
    padding: 18px; height: 100%; display: flex; flex-direction: column; gap: 10px;
}
div[class*="st-key-dashboard-task-"] {
    background: var(--sf-surface); border: 1px solid var(--sf-line);
    border-radius: 18px; padding: 18px; height: 100%;
}
.sf-task-title { font-weight: 700; color: var(--sf-ink); font-size: 1.02rem; line-height: 1.3; }
.sf-task-desc { color: var(--sf-muted); font-size: 0.87rem; line-height: 1.5; flex: 1; }
.sf-due { display: inline-flex; align-items: center; gap: 6px; font-size: 0.8rem; font-weight: 700; color: var(--sf-muted); }
.sf-due-hot { color: var(--sf-hot); }
.sf-due-warn { color: var(--sf-warn); }
.sf-due-ok { color: var(--sf-ok); }
.sf-act-title-done { color: var(--sf-muted); text-decoration: line-through; text-decoration-color: var(--sf-accent); }

.sf-act-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.sf-act-title { font-weight: 700; font-size: 1.12rem; color: var(--sf-ink); margin: 8px 0 4px; }
.sf-act-desc { color: var(--sf-muted); font-size: 0.92rem; line-height: 1.55; margin-bottom: 4px; }

/* ----- Gráficos ----- */
.sf-donut-wrap { display: flex; flex-wrap: wrap; align-items: center; gap: 14px 22px; padding: 6px 0; }
.sf-donut { width: 128px; height: 128px; border-radius: 50%; display: grid; place-items: center; flex-shrink: 0; }
.sf-donut-hole {
    width: 90px; height: 90px; border-radius: 50%; background: var(--sf-surface);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.sf-donut-hole b { font-size: 1.35rem; color: var(--sf-ink); letter-spacing: -0.03em; }
.sf-donut-hole span { font-size: 0.7rem; color: var(--sf-muted); }
.sf-legend { display: flex; flex-direction: column; gap: 8px; font-size: 0.88rem; color: var(--sf-ink); }
.sf-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; }

.sf-bars { display: flex; align-items: flex-end; justify-content: space-between; gap: 10px; height: 150px; padding-top: 6px; }
.sf-bar-col { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 4px; }
.sf-bar { width: 100%; max-width: 34px; border-radius: 8px 8px 4px 4px; background: var(--sf-accent); }
.sf-bar-empty { background: var(--sf-line); }
.sf-bar-val { font-size: 0.78rem; font-weight: 700; color: var(--sf-ink); }
.sf-bar-day { font-size: 0.74rem; color: var(--sf-muted); }

/* ----- Agenda ----- */
.sf-agenda-item {
    display: flex; align-items: center; gap: 12px;
    padding: 10px 0; border-bottom: 1px solid var(--sf-line);
}
.sf-agenda-item:last-child { border-bottom: none; }
.sf-date {
    min-width: 48px; border-radius: 12px; background: var(--sf-tint);
    text-align: center; padding: 6px 0; display: flex; flex-direction: column;
}
.sf-date b { color: var(--sf-accent-dark); font-size: 1.1rem; line-height: 1.1; }
.sf-date span { color: var(--sf-accent-dark); font-size: 0.68rem; font-weight: 600; }
.sf-agenda-body { flex: 1; min-width: 0; }
.sf-agenda-title { font-weight: 600; color: var(--sf-ink); font-size: 0.9rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sf-agenda-meta { color: var(--sf-muted); font-size: 0.78rem; }

.sf-empty { text-align: center; padding: 28px 12px; color: var(--sf-muted); font-size: 0.92rem; }
.sf-empty b { display: block; color: var(--sf-ink); font-size: 1rem; margin-bottom: 4px; }

/* ----- Boas-vindas / acesso ----- */
.sf-welcome {
    max-width: 820px; margin: 8vh auto 0; padding: 42px;
    border: 1px solid var(--sf-line); border-radius: 24px;
    background: linear-gradient(145deg, var(--sf-welcome-start) 0%, var(--sf-surface) 100%);
    box-shadow: 0 18px 50px rgba(31,46,46,0.08);
}
.sf-welcome-brand { display: flex; align-items: center; gap: 15px; margin-bottom: 28px; }
.sf-welcome-logo {
    width: 54px; height: 54px; display: grid; place-items: center;
    border-radius: 16px; background: var(--sf-accent); color: var(--sf-ink);
}
.sf-welcome-eyebrow {
    color: var(--sf-accent-dark); font-size: 0.78rem; font-weight: 800;
    letter-spacing: 0.12em; text-transform: uppercase;
}
.sf-welcome h1 { margin: 0; color: var(--sf-ink); font-size: clamp(2rem, 4vw, 3.15rem); line-height: 1.1; }
.sf-welcome-copy { max-width: 620px; margin-top: 14px; color: var(--sf-muted); font-size: 1.05rem; line-height: 1.7; }
.sf-welcome-hint {
    display: flex; align-items: center; gap: 12px; margin-top: 30px;
    padding: 15px 17px; border: 1px solid var(--sf-line); border-radius: 14px;
    background: var(--sf-welcome-hint); color: var(--sf-ink); font-size: 0.92rem;
}
.sf-welcome-hint-icon { color: var(--sf-accent-dark); display: flex; }
@media (max-width: 768px) {
    .sf-welcome { margin: 3vh auto 0; padding: 26px 22px; }
    .sf-welcome-copy { font-size: 0.97rem; }
}

/* ----- Plano de execução ----- */
.sf-analysis { color: var(--sf-ink); line-height: 1.65; font-size: 0.97rem; }
.sf-step { display: flex; gap: 14px; padding: 14px 0; border-bottom: 1px solid var(--sf-line); }
.sf-step:last-child { border-bottom: none; }
.sf-step-n {
    width: 32px; height: 32px; border-radius: 50%; flex-shrink: 0;
    background: var(--sf-accent); color: var(--sf-ink); font-weight: 800; font-size: 0.88rem;
    display: grid; place-items: center;
}
.sf-step-body { flex: 1; }
.sf-step-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.sf-step-title { font-weight: 700; color: var(--sf-ink); }
.sf-step-body p { color: var(--sf-muted); font-size: 0.9rem; line-height: 1.55; margin: 4px 0 0; }
.sf-step-detail { margin-top: 10px; }
.sf-step-detail b { color: var(--sf-ink); font-size: 0.86rem; }
.sf-step-detail ul { margin: 4px 0 0; padding-left: 20px; color: var(--sf-muted); font-size: 0.88rem; line-height: 1.55; }
.sf-step-detail li { padding: 2px 0; }
.sf-rec { display: flex; gap: 10px; padding: 7px 0; color: var(--sf-ink); font-size: 0.93rem; line-height: 1.5; }
.sf-rec i { color: var(--sf-ok); display: inline-flex; padding-top: 3px; }

/* ----- Botões e campos ----- */
.stButton > button, .stFormSubmitButton > button {
    border-radius: 11px; min-height: 2.6rem; font-weight: 600;
    border: 1px solid var(--sf-line); background: var(--sf-surface); color: var(--sf-ink);
    transition: 0.15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    border-color: var(--sf-accent-dark); color: var(--sf-accent-dark);
}
.st-key-theme-toggle button {
    width: 2.8rem;
    min-width: 2.8rem;
    padding: 0;
    background: var(--sf-theme-toggle-bg) !important;
    border-color: var(--sf-line) !important;
    color: var(--sf-theme-toggle-fg) !important;
}
.st-key-theme-toggle button:hover {
    background: var(--sf-tint) !important;
    color: var(--sf-ink) !important;
}
.st-key-theme-toggle button *, .st-key-theme-toggle [data-testid="stIconMaterial"] {
    color: var(--sf-theme-toggle-fg) !important;
    opacity: 1 !important;
}

/* Engrenagem de configurações da conta (botão simples que alterna o mini card) */
.st-key-account-settings-toggle button {
    width: 2.5rem;
    min-width: 2.5rem;
    height: 2.5rem;
    padding: 0 !important;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent !important;
    border-color: transparent !important;
    color: var(--sf-sidebar-text) !important;
}
.st-key-account-settings-toggle button:hover {
    background: rgba(224,235,235,0.12) !important;
    border-color: var(--sf-sidebar-muted) !important;
}
.st-key-account-settings-toggle button *,
.st-key-account-settings-toggle [data-testid="stIconMaterial"] {
    color: var(--sf-sidebar-text) !important;
    opacity: 1 !important;
}

/* Mini card de opções da conta (renderizado na própria sidebar) */
.st-key-account-options {
    margin: 0 0 .75rem;
    padding: .8rem;
    border: 1px solid rgba(224,235,235,0.18);
    border-radius: 12px;
    background: rgba(224,235,235,0.06);
}
.st-key-account-options .sf-card-title {
    color: var(--sf-sidebar-text);
    font-size: .85rem;
    margin-bottom: 8px;
}
[data-testid="stSidebar"] .st-key-login-footer .st-key-account-options button:hover {
    border-color: var(--sf-hot);
    color: var(--sf-hot);
}

.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
    background: var(--sf-accent); border-color: var(--sf-accent); color: var(--sf-ink);
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background: var(--sf-accent-dark); border-color: var(--sf-accent-dark); color: var(--sf-surface);
}

/* Campos: cores explícitas, independentes do tema claro/escuro do navegador */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] * { color: var(--sf-ink) !important; }
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] * { color: var(--sf-muted) !important; }

[data-testid="stTextInputRootElement"],
[data-testid="stTextAreaRootElement"],
[data-testid="stSelectbox"] [role="group"],
[data-testid="stDateInputField"] {
    background: var(--sf-mist) !important;
    border: 1px solid var(--sf-line) !important;
    border-radius: 11px !important;
}
[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stSelectbox"] [role="group"]:focus-within,
[data-testid="stDateInputField"]:focus-within {
    border-color: var(--sf-accent-dark) !important;
    box-shadow: 0 0 0 1px var(--sf-accent-dark);
}
[data-testid="stTextInputRootElement"] input,
[data-testid="stTextAreaRootElement"] textarea,
[data-testid="stSelectbox"] input,
[data-testid="stDateInputField"] *,
[data-testid="stSelectbox"] [role="group"] * {
    color: var(--sf-ink) !important;
    background-color: transparent;
}
[data-testid="stTextInputRootElement"] input::placeholder,
[data-testid="stTextAreaRootElement"] textarea::placeholder {
    color: var(--sf-muted) !important;
    opacity: 1;
}
[data-testid="stTextInputRootElement"] button {
    color: var(--sf-ink) !important;
    opacity: 1 !important;
}
[data-testid="stTextInputRootElement"] button svg {
    color: var(--sf-ink) !important;
    stroke: var(--sf-ink) !important;
    opacity: 1 !important;
}
[data-testid="stTextInputRootElement"] [data-baseweb="base-input"] {
    align-items: stretch !important;
}
[data-testid="stTextInputRootElement"] div:has(> button) {
    padding: 0 !important;
    align-self: stretch;
    display: flex;
}
[data-testid="stTextInputRootElement"] button {
    color: var(--sf-ink) !important;
    opacity: 1 !important;
    height: 100% !important;
    min-height: 0 !important;
    width: 2.5rem;
    border-radius: 0 !important;
}
[data-testid="stTextInputRootElement"] button:hover {
    background: var(--sf-tint) !important;
}
[data-testid="stSelectbox"] svg, [data-testid="stDateInputField"] svg { fill: var(--sf-ink) !important; }

/* Expander */
[data-testid="stExpander"] {
    border: 1px solid var(--sf-line) !important;
    border-radius: 14px;
    background: var(--sf-surface) !important;
    overflow: hidden;
}
[data-testid="stExpander"] details { background: transparent !important; border: none !important; }
[data-testid="stExpander"] summary { background: var(--sf-tint) !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--sf-ink) !important; }
[data-testid="stChatMessage"] { background: var(--sf-surface); border: 1px solid var(--sf-line); }
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] { background: var(--sf-surface) !important; }
[role="option"], [role="option"] * { color: var(--sf-ink) !important; }
[data-testid="stDialog"] [role="dialog"] { background: var(--sf-mist); color: var(--sf-ink); }
[data-testid="stDialog"] button[aria-label*="Close"],
[data-testid="stDialog"] button[aria-label*="close"],
[data-testid="stDialog"] button[title*="Close"] {
    color: var(--sf-dialog-close) !important;
    opacity: 1 !important;
}
[data-testid="stDialog"] button[aria-label*="Close"] svg,
[data-testid="stDialog"] button[aria-label*="close"] svg,
[data-testid="stDialog"] button[title*="Close"] svg {
    color: var(--sf-dialog-close) !important;
    stroke: var(--sf-dialog-close) !important;
    opacity: 1 !important;
}

/* Botões de abrir/recolher a barra lateral */
[data-testid="stExpandSidebarButton"] {
    background: var(--sf-ink) !important;
    border-radius: 10px;
    padding: 6px 8px;
}
[data-testid="stExpandSidebarButton"] * { color: var(--sf-surface) !important; }
[data-testid="stSidebarCollapseButton"] * { color: var(--sf-sidebar-muted) !important; }

/* Seletor (rádio) do menu: #94b8b8 no lugar do vermelho padrão */
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {
    background: transparent !important;
    border: 2px solid var(--sf-radio) !important;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child {
    background: var(--sf-radio) !important;
    border-color: var(--sf-ink) !important;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child > div {
    background: var(--sf-ink) !important;
}

/* Spinner e avisos independentes do tema do navegador */
[data-testid="stSpinner"], [data-testid="stSpinner"] * { color: var(--sf-ink) !important; }

.sf-alert {
    display: flex; align-items: flex-start; gap: 10px;
    padding: 12px 16px; border-radius: 12px; border: 1px solid;
    font-size: 0.92rem; line-height: 1.5; margin: 4px 0;
}
.sf-alert svg { margin-top: 2px; }
.sf-alert-hot { background: var(--sf-alert-hot-bg); border-color: var(--sf-alert-hot-border); color: var(--sf-alert-hot-text); }
.sf-alert-warn { background: var(--sf-alert-warn-bg); border-color: var(--sf-alert-warn-border); color: var(--sf-alert-warn-text); }
.sf-alert-ok { background: var(--sf-alert-ok-bg); border-color: var(--sf-alert-ok-border); color: var(--sf-alert-ok-text); }
.sf-alert-neutral { background: var(--sf-tint); border-color: var(--sf-line); color: var(--sf-ink); }

/* Gráficos do painel com a mesma altura */
.st-key-sfcard-graf-cobertura, .st-key-sfcard-graf-semana { min-height: 265px; }
.sf-legend div { white-space: nowrap; }

@media (max-width: 768px) {
    .sf-donut-wrap { flex-direction: column; align-items: flex-start; }
}
</style>
""", unsafe_allow_html=True)

PALETAS_TEMA = {
    "claro": {
        "ink": "#1f2e2e", "surface": "#e0ebeb", "accent": "#75a3a3",
        "accent-dark": "#3f6666", "tint": "#cadcdc", "mist": "#f0f5f5",
        "line": "#c2d4d4", "radio": "#94b8b8", "muted": "#5b7171",
        "hot": "#c93c41", "warn": "#a56a00", "ok": "#1a7f55",
        "sidebar": "#1f2e2e", "sidebar-text": "#e0ebeb", "sidebar-muted": "#8fb0b0",
        "tag-ok-bg": "#c9e8da", "tag-warn-bg": "#f1e2bd",
        "tag-hot-bg": "#f2d3d4", "alert-hot-bg": "#f2d3d4",
        "alert-hot-border": "#e3b0b2", "alert-hot-text": "#8f2429",
        "alert-warn-bg": "#f1e2bd", "alert-warn-border": "#e0cb94",
        "alert-warn-text": "#7a4f00", "alert-ok-bg": "#c9e8da",
        "alert-ok-border": "#a5d3bd", "alert-ok-text": "#14603f",
        "welcome-start": "#f7fafa", "welcome-hint": "rgba(255,255,255,0.62)",
        "theme-toggle-bg": "#e0ebeb", "theme-toggle-fg": "#1f2e2e",
        "dialog-close": "#5b7171",
    },
    "escuro": {
        "ink": "#e3eeee", "surface": "#202e2e", "accent": "#83b1b1",
        "accent-dark": "#b0d0d0", "tint": "#2b3c3c", "mist": "#141f1f",
        "line": "#3b5050", "radio": "#75a3a3", "muted": "#a4b8b8",
        "hot": "#ff8585", "warn": "#f0c46e", "ok": "#73d3a5",
        "sidebar": "#101919", "sidebar-text": "#e3eeee", "sidebar-muted": "#a9c4c4",
        "tag-ok-bg": "#244536", "tag-warn-bg": "#514326",
        "tag-hot-bg": "#512d30", "alert-hot-bg": "#512d30",
        "alert-hot-border": "#80464a", "alert-hot-text": "#ffc2c4",
        "alert-warn-bg": "#514326", "alert-warn-border": "#796335",
        "alert-warn-text": "#ffdfa0", "alert-ok-bg": "#244536",
        "alert-ok-border": "#3d7659", "alert-ok-text": "#b5f0ce",
        "welcome-start": "#263737", "welcome-hint": "rgba(255,255,255,0.04)",
        "theme-toggle-bg": "#101919", "theme-toggle-fg": "#e3eeee",
        "dialog-close": "#d4e2e2",
    },
}

# A preferência vive na sessão e alimenta tanto as variáveis CSS quanto os gráficos.
tema_escuro = st.session_state.get("tema_escuro", False)
paleta_atual = PALETAS_TEMA["escuro" if tema_escuro else "claro"]
variaveis_tema = ";".join(f"--sf-{nome}:{valor}" for nome, valor in paleta_atual.items())
st.markdown(
    f"<style>:root {{{variaveis_tema}}}</style>",
    unsafe_allow_html=True,
)

# O Streamlit não oferece Enter-para-avançar como opção nativa. Este listener
# captura Enter nos controles de formulário, move o foco e envia ao chegar ao fim.
components.html(
    """
    <script>
    (() => {
      let doc;
      try { doc = window.parent.document; } catch (_) { return; }
      if (doc.__studyflowEnterNavigationHandler) {
        doc.removeEventListener("keydown", doc.__studyflowEnterNavigationHandler, true);
      }

      const enterHandler = (event) => {
        if (event.key !== "Enter" || event.altKey || event.metaKey) return;
        const active = doc.activeElement;
        if (!active || active.isContentEditable || active.tagName === "BUTTON") return;

        const form = active.closest('[data-testid="stForm"]');
        if (!form) return;

        if (active.matches('input[type="checkbox"]')) {
          event.preventDefault();
          active.click();
          const submit = form.querySelector('button[type="submit"]');
          if (submit) submit.focus();
          return;
        }

        const combo = active.closest('[role="combobox"]');
        if (combo && combo.getAttribute("aria-expanded") === "true") return;
        if (active.tagName === "TEXTAREA" && event.shiftKey) return;

        const fields = [...form.querySelectorAll(
          'input:not([type="hidden"]):not([type="submit"]), textarea, [role="combobox"]'
        )].filter((field) => {
          if (field.matches("input") && field.closest('[role="combobox"]')) return false;
          if (field.disabled || field.getAttribute("aria-hidden") === "true") return false;
          return field.getClientRects().length > 0;
        });

        const current = combo || active;
        const index = fields.indexOf(current);
        if (index < 0) return;

        const next = fields[index + 1];
        if (next) {
          event.preventDefault();
          event.stopPropagation();
          const focusTarget = next.matches('[role="combobox"]')
            ? next.querySelector('input') || next
            : next;
          focusTarget.focus();
          if (focusTarget.select && focusTarget.tagName === "INPUT") focusTarget.select();
          return;
        }

        // No último campo, deixamos o Enter nativo do formulário enviar os dados.
        if (combo) {
          const submit = form.querySelector('button[type="submit"]');
          if (submit) {
            event.preventDefault();
            event.stopPropagation();
            submit.focus();
          }
        }
      };
      doc.__studyflowEnterNavigationHandler = enterHandler;
      doc.addEventListener("keydown", enterHandler, true);
    })();
    </script>
    """,
    height=0,
    width=0,
    tab_index=-1,
)

# ---------- Constantes e utilitários ----------

COR_ACENTO = paleta_atual["accent"]
COR_LINHA = paleta_atual["line"]

MESES = ["jan", "fev", "mar", "abr", "mai", "jun",
         "jul", "ago", "set", "out", "nov", "dez"]

MESES_LONGOS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

DIAS_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]


def h(texto) -> str:
    """Escapa texto para uso seguro em HTML (conteúdo do usuário e da IA)."""
    return html.escape(str(texto)).replace("\n", "<br>")


def render(markup: str):
    """Renderiza HTML sem que o Markdown o interprete como bloco de código."""
    linhas = (linha.strip() for linha in markup.splitlines())
    st.markdown("".join(linhas), unsafe_allow_html=True)


def resumo(texto, limite: int = 110) -> str:
    texto = " ".join(str(texto).split())
    if len(texto) <= limite:
        return texto
    return texto[: limite - 1].rstrip() + "…"


def tag(texto, classe: str = "neutral", icone: str | None = None) -> str:
    símbolo = svg(icone, 13) if icone else ""
    return f'<span class="sf-tag sf-tag-{classe}">{símbolo}{h(texto)}</span>'


def parse_data(valor):
    try:
        return date.fromisoformat(str(valor)[:10])
    except ValueError:
        return None


def parse_datahora(valor):
    try:
        return datetime.fromisoformat(str(valor).replace("T", " "))
    except ValueError:
        return None


def formatar_data(data) -> str:
    return data.strftime("%d/%m/%Y") if data else "—"


def formatar_datahora(valor) -> str:
    momento = parse_datahora(valor)
    return momento.strftime("%d/%m/%Y %H:%M") if momento else str(valor)


def formatar_minutos(minutos: int) -> str:
    if minutos < 60:
        return f"{minutos} min"
    return f"{minutos // 60}h{minutos % 60:02d}"


def rotulo_prazo(data) -> tuple[str, str]:
    """Retorna (texto, classe de urgência) para um prazo."""
    if not data:
        return "Sem prazo", ""
    dias = (data - date.today()).days
    if dias < 0:
        return f"Atrasada há {-dias} dia(s)", "sf-due-hot"
    if dias == 0:
        return "Vence hoje", "sf-due-hot"
    if dias == 1:
        return "Vence amanhã", "sf-due-hot"
    if dias <= 3:
        return f"Em {dias} dias", "sf-due-warn"
    return f"Em {dias} dias", ""


def linha_prazo(data) -> str:
    """HTML da linha de prazo (ícone + data + urgência)."""
    texto, classe = rotulo_prazo(data)
    return (
        f'<div class="sf-due {classe}">{svg("calendar", 15)}'
        f'{formatar_data(data)} · {texto}</div>'
    )


def linha_conclusao(atividade: dict, prazo) -> str:
    """HTML da linha de conclusão, comparando a data com o prazo."""
    momento = parse_datahora(atividade["concluida_em"])
    if not momento:
        return linha_prazo(prazo)

    if prazo and momento.date() < prazo:
        texto, classe = "antes do prazo", "sf-due-ok"
    elif prazo and momento.date() > prazo:
        texto, classe = "com atraso", "sf-due-warn"
    else:
        texto, classe = "no prazo", "sf-due-ok"

    return (
        f'<div class="sf-due {classe}">{svg("check-circle", 15)}'
        f'Concluída em {momento.strftime("%d/%m/%Y")} · {texto}</div>'
    )


def classe_dificuldade(nome) -> str:
    n = str(nome).lower()
    if n.startswith(("fác", "fac")):
        return "ok"
    if n.startswith(("méd", "med")):
        return "warn"
    if n.startswith("dif"):
        return "hot"
    return "neutral"


def classe_prioridade(nome) -> str:
    n = str(nome).lower()
    if n.startswith("alta"):
        return "hot"
    if n.startswith(("méd", "med")):
        return "warn"
    if n.startswith("baixa"):
        return "ok"
    return "neutral"


def alerta(tipo: str, texto):
    """Aviso próprio (hot = erro, warn = atenção, ok = sucesso, neutral = info)."""
    icone = {"hot": "alert", "warn": "alert", "ok": "check", "neutral": "info"}[tipo]
    render(f'<div class="sf-alert sf-alert-{tipo}">{svg(icone, 18)}<span>{h(texto)}</span></div>')


def card(chave: str):
    """Cartão estilizado: container com chave, que o CSS localiza por classe."""
    return st.container(key=f"sfcard-{chave}")


def ir_para(pagina: str):
    st.session_state["pagina"] = pagina


def ir_para_plano(atividade_id: int, plano_id: int):
    # Guarda o ID exato para a lista abrir a versão recém-gerada, não outra versão.
    st.session_state["pagina"] = "Histórico"
    st.session_state["plano_para_abrir"] = {
        "atividade_id": atividade_id,
        "plano_id": plano_id,
    }


def alternar_opcoes_conta():
    """Abre/fecha o mini card de configurações da conta na barra lateral."""
    st.session_state["mostrar_opcoes_conta"] = not st.session_state.get(
        "mostrar_opcoes_conta", False
    )


def abrir_exclusao_conta():
    """Fecha o mini card e solicita a abertura do diálogo de exclusão."""
    st.session_state["mostrar_opcoes_conta"] = False
    st.session_state["abrir_dialogo_exclusao"] = True


def limpar_estado_usuario():
    """Remove dados temporários associados à conta da sessão atual."""
    # Evita mostrar dados ou diálogos da conta anterior após logout ou troca de conta.
    for chave in (
        "plano_atual", "mensagem_plano_gerado", "intake_plano",
        "confirmar_exclusao", "atividade_com_plano",
        "login_senha_visual", "registro_senha_visual", "registro_confirmar_visual",
        "abrir_dialogo_exclusao", "mostrar_opcoes_conta",
    ):
        st.session_state.pop(chave, None)


def cabecalho(titulo: str, subtitulo: str):
    render(
        f'<div class="sf-page-title">{h(titulo)}</div>'
        f'<div class="sf-page-sub">{h(subtitulo)}</div>'
    )


def card_indicador(icone: str, valor, rotulo: str):
    render(f"""
        <div class="sf-stat">
            <div class="sf-stat-icon">{svg(icone, 22)}</div>
            <div>
                <div class="sf-stat-num">{h(valor)}</div>
                <div class="sf-stat-label">{h(rotulo)}</div>
            </div>
        </div>
    """)


def minutos_do_plano(conteudo) -> int:
    try:
        plano = json.loads(conteudo)
        return sum(e["tempo_estimado_min"] for e in plano["etapas"])
    except (json.JSONDecodeError, KeyError, TypeError):
        return 0


# ---------- Componentes ----------

def exibir_plano(plano: dict):
    """Apresenta um plano de execução na interface."""

    tempo_total = sum(e["tempo_estimado_min"] for e in plano["etapas"])

    def lista_itens(itens):
        return "".join(f"<li>{h(item)}</li>" for item in itens or [])

    col1, col2 = st.columns(2)

    with col1:
        render(f"""
            <div class="sf-stat">
                <div class="sf-stat-icon">{svg("target", 22)}</div>
                <div>
                    <div class="sf-stat-num">{tag(plano["prioridade"], classe_prioridade(plano["prioridade"]))}</div>
                    <div class="sf-stat-label" style="margin-top:6px">Prioridade</div>
                </div>
            </div>
        """)

    with col2:
        card_indicador("clock", formatar_minutos(tempo_total), "Tempo estimado")

    render('<div class="sf-card-title" style="margin-top:18px">Análise da atividade</div>')
    render(f'<div class="sf-analysis">{h(plano["analise"])}</div>')

    justificativa = plano.get("justificativa_prioridade")
    carga = plano.get("carga_diaria_sugerida")
    if justificativa:
        render('<div class="sf-step-detail"><b>Por que esta prioridade?</b><p>'
               f'{h(justificativa)}</p></div>')
    if carga:
        render('<div class="sf-step-detail"><b>Ritmo sugerido</b><p>'
               f'{h(carga)}</p></div>')

    render('<div class="sf-card-title" style="margin-top:22px">Etapas de execução</div>')
    etapas = "".join(
        f"""
        <div class="sf-step">
            <div class="sf-step-n">{indice}</div>
            <div class="sf-step-body">
                <div class="sf-step-head">
                    <span class="sf-step-title">{h(etapa["titulo"])}</span>
                    {tag(f"{etapa['tempo_estimado_min']} min", icone="clock")}
                </div>
                <p>{h(etapa["descricao"])}</p>
                {f'<div class="sf-step-detail"><b>Objetivo</b><p>{h(etapa["objetivo"])}</p></div>' if etapa.get("objetivo") else ''}
                {f'<div class="sf-step-detail"><b>Como fazer</b><ul>{lista_itens(etapa.get("subtarefas"))}</ul></div>' if etapa.get("subtarefas") else ''}
                {f'<div class="sf-step-detail"><b>Método sugerido</b><p>{h(etapa["metodo_sugerido"])}</p></div>' if etapa.get("metodo_sugerido") else ''}
                {f'<div class="sf-step-detail"><b>Onde encontrar o conteúdo</b><ul>{lista_itens(etapa.get("recursos_sugeridos"))}</ul></div>' if etapa.get("recursos_sugeridos") else ''}
                {f'<div class="sf-step-detail"><b>Considere concluída quando</b><p>{h(etapa["criterio_conclusao"])}</p></div>' if etapa.get("criterio_conclusao") else ''}
            </div>
        </div>
        """
        for indice, etapa in enumerate(plano["etapas"], start=1)
    )
    render(f"<div>{etapas}</div>")

    render('<div class="sf-card-title" style="margin-top:22px">Recomendações</div>')
    recomendacoes = "".join(
        f'<div class="sf-rec"><i>{svg("check", 16)}</i><span>{h(r)}</span></div>'
        for r in plano["recomendacoes"]
    )
    render(f"<div>{recomendacoes}</div>")


@st.dialog("Acesse o StudyFlow", width="small")
def dialogo_conta():
    modo = st.session_state.get("login_modo", "login")
    if modo == "login":
        st.caption("Entre na sua conta para continuar.")
        with st.form("form_login_visual"):
            email = st.text_input("E-mail", placeholder="voce@exemplo.com", key="login_email_visual")
            senha = st.text_input("Senha", type="password", placeholder="Sua senha", key="login_senha_visual")
            entrar = st.form_submit_button("Entrar", type="primary", use_container_width=True)
        if entrar:
            usuario = db.autenticar_usuario(email, senha)
            if usuario and usuario.get("bloqueado"):
                st.error("Muitas tentativas de acesso. Aguarde 15 minutos antes de tentar novamente.")
            elif usuario:
                usuario_anterior = st.session_state.get("usuario_autenticado")
                if not usuario_anterior or usuario_anterior["id"] != usuario["id"]:
                    limpar_estado_usuario()
                st.session_state["usuario_autenticado"] = usuario
                st.session_state["abrir_dialogo_conta"] = False
                st.rerun()
            else:
                st.error("E-mail ou senha incorretos.")
        if st.button("Ainda não tenho conta · Criar conta", use_container_width=True, key="ir_registro_visual"):
            st.session_state["login_modo"] = "registro"
            st.rerun()
    else:
        st.caption("Crie uma conta para começar.")
        with st.form("form_registro_visual"):
            nome = st.text_input("Nome", placeholder="Seu nome", key="registro_nome_visual")
            email = st.text_input("E-mail", placeholder="voce@exemplo.com", key="registro_email_visual")
            senha = st.text_input("Senha", type="password", placeholder="Mínimo de 10 caracteres", key="registro_senha_visual")
            confirmar_senha = st.text_input("Confirmar senha", type="password", placeholder="Digite a senha novamente", key="registro_confirmar_visual")
            criar_conta = st.form_submit_button("Criar conta", type="primary", use_container_width=True)
        if criar_conta:
            if senha != confirmar_senha:
                st.error("As senhas não coincidem.")
            else:
                try:
                    db.criar_usuario(nome, email, senha)
                    usuario = db.autenticar_usuario(email, senha)
                    limpar_estado_usuario()
                    st.session_state["usuario_autenticado"] = usuario
                    st.session_state["abrir_dialogo_conta"] = False
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))
        if st.button("Já tenho conta · Fazer login", use_container_width=True, key="voltar_login_visual"):
            st.session_state["login_modo"] = "login"
            st.rerun()


@st.dialog("Excluir conta", width="small")
def dialogo_excluir_conta():
    alerta(
        "hot",
        "Esta ação é permanente. Sua conta, atividades e todos os planos associados serão excluídos."
    )
    with st.form("form_excluir_conta"):
        senha = st.text_input(
            "Confirme sua senha", type="password", key="senha_excluir_conta"
        )
        confirmar = st.checkbox(
            "Entendo que a exclusão é permanente.", key="confirmar_exclusao_conta"
        )
        excluir = st.form_submit_button(
            "Excluir minha conta", type="primary", use_container_width=True
        )

    if st.button("Cancelar", key="cancelar_exclusao_conta"):
        st.session_state.pop("abrir_dialogo_exclusao", None)
        st.rerun()

    if excluir:
        if not confirmar:
            alerta("warn", "Marque a confirmação para continuar.")
            return
        if not senha:
            alerta("warn", "Digite sua senha para confirmar a exclusão.")
            return

        resultado = db.excluir_usuario(
            st.session_state["usuario_autenticado"]["id"], senha
        )
        if resultado == "deleted":
            limpar_estado_usuario()
            st.session_state.pop("usuario_autenticado", None)
            st.session_state.pop("abrir_dialogo_exclusao", None)
            st.toast("Sua conta foi excluída.")
            st.rerun()
        elif resultado == "blocked":
            alerta("hot", "Muitas tentativas. Aguarde 15 minutos antes de tentar novamente.")
        elif resultado == "not_found":
            limpar_estado_usuario()
            st.session_state.pop("usuario_autenticado", None)
            st.session_state.pop("abrir_dialogo_exclusao", None)
            st.rerun()
        else:
            alerta("hot", "A senha está incorreta.")


# ---------- Barra lateral ----------

with st.sidebar:
    render(f"""
        <div class="sf-brand">
            <div class="sf-logo">{svg("book", 22)}</div>
            <div>
                <div class="sf-brand-name">StudyFlow</div>
                <div class="sf-brand-sub">Planejador de estudos com IA</div>
            </div>
        </div>
    """)

    usuario_atual = st.session_state.get("usuario_autenticado")
    if usuario_atual:
        pagina = st.radio(
            "Navegação",
            list(PAGINAS),
            format_func=lambda p: f":material/{PAGINAS[p]}: {'Cadastro' if p == 'Atividades' else 'Atividades' if p == 'Histórico' else p}",
            key="pagina",
            label_visibility="collapsed",
        )
    else:
        pagina = None

    with st.container(key="login-footer"):
        if usuario_atual:
            nome_usuario = usuario_atual["nome"]
            col_usuario, col_configuracoes = st.columns([6, 1], vertical_alignment="center")
            with col_usuario:
                render(f"""
                    <div class="sf-user">
                        <div class="sf-user-avatar">{h(nome_usuario[:1].upper())}</div>
                        <div class="sf-user-name">{h(nome_usuario)}</div>
                    </div>
                """)
            with col_configuracoes:
                with st.container(key="account-settings-toggle"):
                    st.button(
                        ":material/settings:",
                        help="Configurações da conta",
                        key="alternar_opcoes_conta",
                        on_click=alternar_opcoes_conta,
                    )

            if st.session_state.get("mostrar_opcoes_conta"):
                with st.container(key="account-options"):
                    render('<div class="sf-card-title">Configurações da conta</div>')
                    st.button(
                        "Excluir conta",
                        icon=":material/person_remove:",
                        key="abrir_exclusao_conta",
                        on_click=abrir_exclusao_conta,
                        use_container_width=True,
                    )

            if st.button("Sair", icon=":material/logout:", use_container_width=True, key="logout"):
                limpar_estado_usuario()
                st.session_state.pop("usuario_autenticado", None)
                st.rerun()
        elif st.button("Fazer login", icon=":material/login:", use_container_width=True, key="abrir_login"):
            st.session_state["login_modo"] = "login"
            st.session_state["abrir_dialogo_conta"] = True
            st.rerun()


# ==================================================
# PÁGINA 1 — PAINEL
# ==================================================

def pagina_painel():

    atividades = db.listar_atividades(st.session_state["usuario_autenticado"]["id"])

    if st.session_state.pop("mensagem_plano_gerado", False):
        alerta("ok", "Plano gerado e salvo com sucesso!")

    planos = db.listar_planos(st.session_state["usuario_autenticado"]["id"])
    hoje = date.today()

    nomes_com_plano = {p["atividade"] for p in planos}

    # Concluídas não entram em prazos, destaques nem agenda
    pendentes = [a for a in atividades if not a["concluida_em"]]
    concluidas = len(atividades) - len(pendentes)

    itens = sorted(
        ((a, parse_data(a["prazo"])) for a in pendentes),
        key=lambda par: par[1] or date.max,
    )

    # Último plano de cada atividade, para somar o tempo planejado
    ultimo_por_atividade = {}
    for p in planos:
        atual = ultimo_por_atividade.get(p["atividade"])
        if atual is None or str(p["criado_em"]) > str(atual["criado_em"]):
            ultimo_por_atividade[p["atividade"]] = p
    minutos_planejados = sum(
        minutos_do_plano(p["conteudo"]) for p in ultimo_por_atividade.values()
    )

    prazos_7_dias = sum(
        1 for _, d in itens if d and 0 <= (d - hoje).days <= 7
    )
    com_plano = sum(1 for a in atividades if a["nome"] in nomes_com_plano)

    # ---------- Cabeçalho ----------

    topo_esq, topo_dir = st.columns([4, 1], vertical_alignment="center")

    with topo_esq:
        cabecalho(
            "Painel",
            f"Hoje, {hoje.day} de {MESES_LONGOS[hoje.month - 1]} — "
            "veja o que precisa de atenção primeiro.",
        )

    with topo_dir:
        st.button(
            "Nova atividade",
            icon=":material/add:",
            type="primary",
            on_click=ir_para,
            args=("Atividades",),
            key="btn_nova_atividade",
        )

    # ---------- Indicadores ----------

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        card_indicador("check-circle", f"{concluidas}/{len(atividades)}", "Concluídas")
    with c2:
        card_indicador("sparkles", len(planos), "Planos gerados")
    with c3:
        card_indicador("calendar", prazos_7_dias, "Prazos em 7 dias")
    with c4:
        card_indicador("clock", formatar_minutos(minutos_planejados), "Tempo planejado")

    st.write("")

    if not atividades:
        with card("c1"):
            render("""
                <div class="sf-empty">
                    <b>Nenhuma atividade por aqui ainda</b>
                    Cadastre sua primeira atividade para gerar um plano de execução com IA.
                </div>
            """)
            st.button(
                "Cadastrar atividade",
                icon=":material/add:",
                type="primary",
                on_click=ir_para,
                args=("Atividades",),
                key="btn_vazio_cadastrar",
            )
        return

    esquerda, direita = st.columns([2.3, 1], gap="large")

    # ---------- Coluna principal ----------

    with esquerda:

        render('<div class="sf-card-title">Prazos mais próximos</div>')
        render('<div class="sf-card-sub">As atividades que vencem primeiro.</div>')

        destaque = itens[:3]

        if not destaque:
            alerta("ok", "Tudo em dia: nenhuma atividade pendente.")
            colunas = []
        else:
            colunas = st.columns(len(destaque))

        for coluna, (atividade, prazo) in zip(colunas, destaque):
            status = (
                tag("Plano gerado", "ok", "check")
                if atividade["nome"] in nomes_com_plano
                else tag("Sem plano", "neutral")
            )
            with coluna:
                with st.container(key=f"dashboard-task-{atividade['id']}"):
                    render(f"""
                        <div class="sf-tags">
                            {tag(atividade["dificuldade"], classe_dificuldade(atividade["dificuldade"]))}
                            {status}
                        </div>
                        <div class="sf-task-title">{h(atividade["nome"])}</div>
                        <div class="sf-task-desc">{h(resumo(atividade["descricao"]))}</div>
                        {linha_prazo(prazo)}
                    """)
                    if st.button(
                        "Concluir", icon=":material/check_circle:",
                        key=f"painel_concluir_{atividade['id']}",
                        use_container_width=True,
                    ):
                        db.concluir_atividade(
                            atividade["id"],
                            st.session_state["usuario_autenticado"]["id"],
                        )
                        st.toast("Atividade concluída. Bom trabalho!")
                        st.rerun()

        st.write("")

        graf1, graf2 = st.columns(2, gap="medium")

        # Rosca: cobertura de planejamento
        with graf1:
            with card("graf-cobertura"):
                render('<div class="sf-card-title">Cobertura de planejamento</div>')
                render('<div class="sf-card-sub">Atividades que já têm plano gerado.</div>')

                total = len(atividades)
                pct = round(com_plano / total * 100)
                sem_plano = total - com_plano

                render(f"""
                    <div class="sf-donut-wrap">
                        <div class="sf-donut" style="background: conic-gradient({COR_ACENTO} 0 {pct}%, {COR_LINHA} {pct}% 100%);">
                            <div class="sf-donut-hole"><b>{pct}%</b><span>planejado</span></div>
                        </div>
                        <div class="sf-legend">
                            <div><span class="sf-dot" style="background:{COR_ACENTO}"></span>Com plano: {com_plano}</div>
                            <div><span class="sf-dot" style="background:{COR_LINHA}"></span>Sem plano: {sem_plano}</div>
                        </div>
                    </div>
                """)

        # Barras: planos gerados nos últimos 7 dias
        with graf2:
            with card("graf-semana"):
                render('<div class="sf-card-title">Planos nos últimos 7 dias</div>')
                render('<div class="sf-card-sub">Quantos planos você gerou por dia.</div>')

                dias = [hoje - timedelta(days=i) for i in range(6, -1, -1)]
                contagem = {d: 0 for d in dias}

                for p in planos:
                    momento = parse_datahora(p["criado_em"])
                    if momento and momento.date() in contagem:
                        contagem[momento.date()] += 1

                maximo = max(contagem.values()) or 1

                barras = "".join(
                    f"""
                    <div class="sf-bar-col">
                        <div class="sf-bar-val">{n}</div>
                        <div class="sf-bar {'sf-bar-empty' if n == 0 else ''}"
                             style="height:{max(6, int(n / maximo * 90))}px"></div>
                        <div class="sf-bar-day">{DIAS_SEMANA[d.weekday()]}</div>
                    </div>
                    """
                    for d, n in contagem.items()
                )
                render(f'<div class="sf-bars">{barras}</div>')

    # ---------- Agenda ----------

    with direita:
        with card("c4"):
            render('<div class="sf-card-title">Agenda</div>')
            render('<div class="sf-card-sub">Próximos prazos.</div>')

            proximas = [(a, d) for a, d in itens if d and d >= hoje][:6]

            if not proximas:
                render("""
                    <div class="sf-empty">
                        <b>Agenda livre</b>
                        Nenhum prazo pela frente.
                    </div>
                """)
            else:
                linhas = "".join(
                    f"""
                    <div class="sf-agenda-item">
                        <div class="sf-date"><b>{d.day:02d}</b><span>{MESES[d.month - 1]}</span></div>
                        <div class="sf-agenda-body">
                            <div class="sf-agenda-title">{h(a["nome"])}</div>
                            <div class="sf-agenda-meta">{rotulo_prazo(d)[0]}</div>
                        </div>
                        {tag(a["dificuldade"], classe_dificuldade(a["dificuldade"]))}
                    </div>
                    """
                    for a, d in proximas
                )
                render(f"<div>{linhas}</div>")


# ==================================================
# PÁGINA 2 — ATIVIDADES
# ==================================================

def pagina_atividades():

    cabecalho(
        "Cadastrar atividade",
        "Cadastre suas atividades e gere um plano de execução para cada uma.",
    )

    # ---------- Cadastro ----------

    with card("c5"):

        render('<div class="sf-card-title">Nova atividade</div>')
        render('<div class="sf-card-sub">Quanto mais detalhes, melhor o plano gerado.</div>')

        # Enter envia o formulário; falhas de validação mantêm os campos preenchidos.
        token_form = st.session_state.get("token_form_atividade", 0)
        with st.form(f"form_atividade_{token_form}"):

            nome = st.text_input(
                "Nome da atividade",
                max_chars=80,
                placeholder="Ex.: Estudar programação orientada a objetos",
                key=f"nome_atividade_{token_form}",
            )

            descricao = st.text_area(
                "Descrição",
                height=120,
                max_chars=1000,
                placeholder="Descreva o que precisa aprender ou realizar...",
                key=f"descricao_atividade_{token_form}",
            )

            col1, col2 = st.columns(2)

            prazo = col1.date_input(
                "Prazo",
                min_value=date.today(),
                format="DD/MM/YYYY",
                key=f"prazo_atividade_{token_form}",
            )

            dificuldade = col2.selectbox(
                "Dificuldade",
                db.DIFICULDADES,
                index=1,
                key=f"dificuldade_atividade_{token_form}",
            )

            enviado = st.form_submit_button(
                "Cadastrar atividade",
                icon=":material/add_task:",
                type="primary"
            )

        if enviado:

            nome = nome.strip()
            descricao = descricao.strip()

            if not nome and not descricao:
                alerta("hot", "Preencha os campos de nome e descrição.")

            elif not nome:
                alerta("hot", "Preencha o campo de nome.")

            elif not descricao:
                alerta("hot", "Preencha o campo de descrição.")

            elif len(nome) < 3:
                alerta("hot", "O nome deve possuir pelo menos 3 caracteres.")

            elif len(descricao) < 10:
                alerta("hot", "A descrição deve possuir pelo menos 10 caracteres.")

            else:
                try:
                    atividade_id = db.criar_atividade(
                        st.session_state["usuario_autenticado"]["id"], nome,
                        descricao,
                        prazo.isoformat(),
                        dificuldade
                    )
                    st.session_state["intake_plano"] = {
                        "atividade_id": atividade_id,
                        "preferencias": "",
                        "fase": "perguntas",
                    }
                    # Uma chave nova limpa o formulário após o cadastro bem-sucedido.
                    st.session_state["token_form_atividade"] = token_form + 1
                    st.toast("Atividade cadastrada. Vamos personalizar seu plano.")

                except ValueError as erro:
                    alerta("hot", str(erro))

    # ---------- Conversa de personalização ----------

    intake = st.session_state.get("intake_plano")
    if intake:
        atividade_intake = db.obter_atividade(intake["atividade_id"], st.session_state["usuario_autenticado"]["id"])
        if not atividade_intake:
            st.session_state.pop("intake_plano", None)
        else:
            with card("personalizar-plano"):
                render(f'<div class="sf-card-title">Vamos montar seu plano</div>'
                       f'<div class="sf-card-sub">Para <b>{h(atividade_intake["nome"])}</b>, conte um pouco sobre sua rotina e preferências.</div>')
                st.chat_message("assistant").write(
                    "Como você prefere estudar este conteúdo? Se puder, diga também "
                    "quanto tempo tem por dia, quais materiais ou fontes costuma usar "
                    "e quais pontos quer que eu explique com mais cuidado."
                )
                resposta = st.chat_input("Conte suas preferências (ou deixe em branco)", key="preferencias_plano")
                col_gerar_pref, col_pular_pref = st.columns(2)
                gerar_personalizado = col_gerar_pref.button(
                    "Gerar plano personalizado", type="primary", key="gerar_personalizado"
                )
                pular_preferencias = col_pular_pref.button(
                    "Pular e gerar plano", key="pular_preferencias"
                )
                if resposta:
                    intake["preferencias"] = resposta.strip()
                    st.session_state["intake_plano"] = intake
                    st.chat_message("user").write(resposta)
                    st.rerun()
                if gerar_personalizado or pular_preferencias:
                    preferencias = intake.get("preferencias", "")
                    atividade_intake["id"] = atividade_intake["id"]
                    with st.spinner("A IA está preparando seu plano..."):
                        try:
                            plano, modelo = gerar_plano(atividade_intake, preferencias)
                            plano_id = db.salvar_plano(intake["atividade_id"], st.session_state["usuario_autenticado"]["id"], plano.model_dump_json(ensure_ascii=False), modelo)
                            st.session_state["plano_atual"] = {
                                "atividade_id": intake["atividade_id"],
                                "plano_id": plano_id,
                                "atividade": atividade_intake["nome"],
                                "plano": plano.model_dump(),
                                "modelo": modelo,
                            }
                            st.session_state["mensagem_plano_gerado"] = True
                            st.session_state.pop("intake_plano", None)
                            st.rerun()
                        except ErroIA as erro:
                            alerta("hot", str(erro))

    # ---------- Acesso ao plano recém-gerado ----------

    resultado = st.session_state.get("plano_atual")

    if resultado:

        alerta("ok", f'Plano de estudos de "{resultado["atividade"]}" gerado e salvo.')
        st.button(
            "Acessar plano",
            icon=":material/arrow_forward:",
            type="primary",
            on_click=ir_para_plano,
            args=(resultado["atividade_id"], resultado["plano_id"]),
            key="acessar_plano_recente",
        )


def render_lista_atividades():

    # ---------- Listagem ----------

    usuario_id = st.session_state["usuario_autenticado"]["id"]
    atividades = db.listar_atividades(usuario_id)
    planos = db.listar_planos(usuario_id)
    planos_por_atividade = {}
    for registro_plano in planos:  # listados do mais recente para o mais antigo
        planos_por_atividade.setdefault(registro_plano["atividade_id"], []).append(registro_plano)
    ids_com_plano = set(planos_por_atividade)
    planos_atuais = {
        atividade_id: registros[0]
        for atividade_id, registros in planos_por_atividade.items()
    }

    st.write("")
    render('<div class="sf-card-title" style="font-size:1.25rem">Minhas atividades</div>')

    if not atividades:

        with card("c6"):
            render("""
                <div class="sf-empty">
                    <b>Nenhuma atividade cadastrada</b>
                    Cadastre uma atividade para começar a organizar seus estudos.
                </div>
            """)
            st.button(
                "Cadastrar atividade",
                icon=":material/add:",
                type="primary",
                on_click=ir_para,
                args=("Atividades",),
                key="btn_lista_vazia_cadastrar",
            )

    else:

        col_busca, col_status, col_dificuldade, col_prazo = st.columns([2.2, 1.2, 1.2, 1.5])
        busca_atividade = col_busca.text_input(
            "Buscar atividade ou plano",
            placeholder="Nome, descrição ou conteúdo do plano...",
            key="busca_minhas_atividades",
        ).strip().casefold()
        filtro_status = col_status.selectbox(
            "Status", ["Todas", "Pendentes", "Concluídas"], key="filtro_status_atividades"
        )
        filtro_dificuldade = col_dificuldade.selectbox(
            "Dificuldade", ["Todas", *db.DIFICULDADES], key="filtro_dificuldade_atividades"
        )
        filtro_prazo = col_prazo.selectbox(
            "Prazo",
            ["Todos", "Vencidos", "Vence hoje", "Próximos 7 dias", "Mais de 7 dias"],
            key="filtro_prazo_atividades",
        )

        hoje_filtro = date.today()
        filtradas = []
        for atividade_filtro in atividades:
            prazo_filtro = parse_data(atividade_filtro["prazo"])
            esta_concluida = bool(atividade_filtro["concluida_em"])
            if busca_atividade:
                textos_busca = [
                    atividade_filtro["nome"],
                    atividade_filtro["descricao"],
                    *[
                        registro_plano["conteudo"]
                        for registro_plano in planos_por_atividade.get(atividade_filtro["id"], [])
                    ],
                ]
                if not any(busca_atividade in str(texto).casefold() for texto in textos_busca):
                    continue
            if filtro_status == "Pendentes" and esta_concluida:
                continue
            if filtro_status == "Concluídas" and not esta_concluida:
                continue
            if filtro_dificuldade != "Todas" and atividade_filtro["dificuldade"] != filtro_dificuldade:
                continue
            if filtro_prazo == "Vencidos" and (not prazo_filtro or prazo_filtro >= hoje_filtro):
                continue
            if filtro_prazo == "Vence hoje" and prazo_filtro != hoje_filtro:
                continue
            if filtro_prazo == "Próximos 7 dias" and not (
                prazo_filtro and hoje_filtro <= prazo_filtro <= hoje_filtro + timedelta(days=7)
            ):
                continue
            if filtro_prazo == "Mais de 7 dias" and not (
                prazo_filtro and prazo_filtro > hoje_filtro + timedelta(days=7)
            ):
                continue
            filtradas.append(atividade_filtro)

        render(
            f'<div class="sf-card-sub">Exibindo {len(filtradas)} de {len(atividades)} atividade(s).</div>'
        )

        if not filtradas:
            alerta("neutral", "Nenhuma atividade corresponde aos filtros selecionados.")

        for atividade in filtradas:

            prazo_data = parse_data(atividade["prazo"])
            concluida = bool(atividade["concluida_em"])

            registro_atual = planos_atuais.get(atividade["id"])
            if not registro_atual:
                status = tag("Sem plano", "neutral")
            elif registro_atual.get("vigente", 1):
                status = tag("Plano vigente", "ok", "check")
            else:
                status = tag("Plano desatualizado", "warn")

            tag_conclusao = tag("Concluída", "ok", "check") if concluida else ""

            with card(f"atividade-{atividade['id']}"):

                render(f"""
                    <div class="sf-act-head">
                        <div class="sf-tags">
                            {tag(atividade["dificuldade"], classe_dificuldade(atividade["dificuldade"]))}
                            {tag_conclusao}
                            {status}
                        </div>
                        {linha_conclusao(atividade, prazo_data) if concluida else linha_prazo(prazo_data)}
                    </div>
                    <div class="sf-act-title {'sf-act-title-done' if concluida else ''}">{h(atividade["nome"])}</div>
                    <div class="sf-act-desc">{h(atividade["descricao"])}</div>
                """)

                editando = (
                    st.session_state.get("editando_atividade_id") == atividade["id"]
                )
                if editando:
                    token_edicao = st.session_state.get("token_edicao_atividade", 0)
                    with st.form(f"form_editar_atividade_{atividade['id']}_{token_edicao}"):
                        nome_editado = st.text_input(
                            "Nome da atividade", value=atividade["nome"],
                            max_chars=80,
                            key=f"editar_nome_{atividade['id']}_{token_edicao}",
                        )
                        descricao_editada = st.text_area(
                            "Descrição", value=atividade["descricao"],
                            max_chars=1000,
                            key=f"editar_descricao_{atividade['id']}_{token_edicao}",
                        )
                        col_prazo_editado, col_dificuldade_editada = st.columns(2)
                        prazo_editado = col_prazo_editado.date_input(
                            "Prazo", value=prazo_data, format="DD/MM/YYYY",
                            key=f"editar_prazo_{atividade['id']}_{token_edicao}",
                        )
                        dificuldade_editada = col_dificuldade_editada.selectbox(
                            "Dificuldade", db.DIFICULDADES,
                            index=db.DIFICULDADES.index(atividade["dificuldade"]),
                            key=f"editar_dificuldade_{atividade['id']}_{token_edicao}",
                        )
                        col_salvar_edicao, col_cancelar_edicao = st.columns(2)
                        salvar_edicao = col_salvar_edicao.form_submit_button(
                            "Salvar alterações", type="primary",
                        )
                        cancelar_edicao = col_cancelar_edicao.form_submit_button("Cancelar")

                    if salvar_edicao:
                        try:
                            db.atualizar_atividade(
                                atividade["id"], usuario_id, nome_editado,
                                descricao_editada, prazo_editado.isoformat(),
                                dificuldade_editada,
                            )
                            st.session_state.pop("editando_atividade_id", None)
                            plano_atual = st.session_state.get("plano_atual")
                            if plano_atual and plano_atual.get("atividade_id") == atividade["id"]:
                                st.session_state.pop("plano_atual", None)
                            st.toast("Atividade atualizada. O plano anterior foi preservado no histórico.")
                            st.rerun()
                        except ValueError as erro:
                            alerta("hot", str(erro))
                    if cancelar_edicao:
                        st.session_state.pop("editando_atividade_id", None)
                        st.session_state["token_edicao_atividade"] = token_edicao + 1
                        st.rerun()

                confirmar_exclusao = (
                    st.session_state.get("confirmar_exclusao")
                    == atividade["id"]
                )

                # ---------- Botões ----------

                if editando:
                    gerar = False
                    alternar_conclusao = False
                    editar = False
                    excluir = False
                    confirmar = False
                    cancelar = False

                elif not confirmar_exclusao:

                    col_gerar, col_concluir, col_editar, col_excluir = st.columns([1.6, 1.1, 0.9, 0.9])

                    plano_vigente = bool(registro_atual and registro_atual.get("vigente", 1))
                    tem_plano = atividade["id"] in ids_com_plano

                    gerar = col_gerar.button(
                        label=(
                            "Plano vigente" if plano_vigente
                            else "Gerar plano atualizado" if tem_plano
                            else "Gerar plano com IA"
                        ),
                        icon=":material/auto_awesome:",
                        key=f"gerar_{atividade['id']}",
                        type="primary",
                        disabled=plano_vigente or concluida
                    )

                    alternar_conclusao = col_concluir.button(
                        "Reabrir" if concluida else "Concluir",
                        icon=":material/undo:" if concluida else ":material/check_circle:",
                        key=f"concluir_{atividade['id']}"
                    )

                    editar = col_editar.button(
                        "Editar", icon=":material/edit:",
                        key=f"editar_{atividade['id']}",
                    )

                    excluir = col_excluir.button(
                        "Excluir",
                        icon=":material/delete:",
                        key=f"excluir_{atividade['id']}"
                    )

                    confirmar = False
                    cancelar = False

                else:

                    alerta("warn",
                        "Tem certeza de que deseja excluir esta atividade? "
                        "Os planos associados também serão apagados."
                    )

                    col_confirmar, col_cancelar, _ = st.columns([1.5, 1.2, 3])

                    confirmar = col_confirmar.button(
                        "Sim, excluir",
                        icon=":material/delete:",
                        key=f"confirmar_{atividade['id']}",
                        type="primary"
                    )

                    cancelar = col_cancelar.button(
                        "Cancelar",
                        key=f"cancelar_{atividade['id']}"
                    )

                    gerar = False
                    alternar_conclusao = False
                    editar = False
                    excluir = False

                # ---------- Geração do plano ----------

                if gerar:
                    with st.spinner(
                        "A inteligência artificial está "
                        "organizando sua atividade..."
                    ):

                        try:

                            plano, modelo = gerar_plano(atividade)

                            conteudo = plano.model_dump_json(
                                ensure_ascii=False
                            )

                            plano_id = db.salvar_plano(
                                atividade["id"], st.session_state["usuario_autenticado"]["id"],
                                conteudo,
                                modelo
                            )

                            st.session_state["plano_atual"] = {
                                "atividade_id": atividade["id"],
                                "plano_id": plano_id,
                                "atividade": atividade["nome"],
                                "plano": plano.model_dump(),
                                "modelo": modelo
                            }

                            st.session_state["mensagem_plano_gerado"] = True

                            st.rerun()

                        except ErroIA as erro:

                            alerta("hot", str(erro))

                        except Exception as erro:

                            alerta("hot",
                                "Ocorreu um erro inesperado "
                                "ao gerar o planejamento."
                            )

                            st.exception(erro)

                # ---------- Conclusão ----------

                if alternar_conclusao:

                    if concluida:
                        db.reabrir_atividade(atividade["id"], st.session_state["usuario_autenticado"]["id"])
                        st.toast("Atividade reaberta.")
                    else:
                        db.concluir_atividade(atividade["id"], st.session_state["usuario_autenticado"]["id"])
                        st.toast("Atividade concluída. Bom trabalho!")

                    st.rerun()

                if editar:
                    st.session_state["editando_atividade_id"] = atividade["id"]
                    st.session_state["token_edicao_atividade"] = (
                        st.session_state.get("token_edicao_atividade", 0) + 1
                    )
                    st.rerun()

                # ---------- Exclusão ----------

                if excluir:

                    st.session_state["confirmar_exclusao"] = atividade["id"]
                    st.rerun()

                if cancelar:

                    st.session_state.pop("confirmar_exclusao", None)
                    st.rerun()

                if confirmar:

                    removida = db.excluir_atividade(atividade["id"], st.session_state["usuario_autenticado"]["id"])

                    if removida:

                        plano_atual = st.session_state.get("plano_atual")

                        if (
                            plano_atual
                            and plano_atual["atividade"] == atividade["nome"]
                        ):
                            del st.session_state["plano_atual"]

                        st.session_state.pop("confirmar_exclusao", None)

                        st.toast("Atividade excluída com sucesso!")
                        st.rerun()

                    else:

                        st.session_state.pop("confirmar_exclusao", None)

                        alerta("warn",
                            "Não foi possível encontrar essa atividade."
                        )

            # Exibe cada plano logo abaixo do card da atividade correspondente.
            planos_da_atividade = planos_por_atividade.get(atividade["id"], [])
            total_planos = len(planos_da_atividade)
            for indice_plano, registro_plano in enumerate(planos_da_atividade):
                try:
                    conteudo_plano = json.loads(registro_plano["conteudo"])
                except (json.JSONDecodeError, TypeError):
                    alerta("hot", "Não foi possível carregar um plano desta atividade.")
                    continue

                criado_em = formatar_datahora(registro_plano["criado_em"])
                numero_versao = total_planos - indice_plano
                plano_para_abrir = st.session_state.get("plano_para_abrir", {})
                abrir_plano = plano_para_abrir.get("plano_id") == registro_plano["id"]
                with st.expander(
                    f"Plano {numero_versao} · {criado_em}",
                    expanded=abrir_plano,
                ):
                    render(
                        tag("Vigente", "ok", "check")
                        if registro_plano.get("vigente", 1)
                        else tag("Versão anterior", "neutral")
                    )
                    render(tag(f"Modelo: {registro_plano['modelo']}"))
                    exibir_plano(conteudo_plano)


# ==================================================
# PÁGINA 3 — HISTÓRICO
# ==================================================

def pagina_historico():

    cabecalho(
        "Atividades",
        "Acompanhe suas atividades e consulte cada plano logo abaixo do card correspondente.",
    )

    render_lista_atividades()
    st.session_state.pop("plano_para_abrir", None)


# ---------- Roteamento ----------

_, coluna_tema = st.columns([16, 1])
with coluna_tema:
    with st.container(key="theme-toggle"):
        if st.button(
            ":material/light_mode:" if tema_escuro else ":material/dark_mode:",
            help="Ativar tema claro" if tema_escuro else "Ativar tema escuro",
            key="alternar_tema",
        ):
            st.session_state["tema_escuro"] = not tema_escuro
            st.rerun()

if not st.session_state.get("usuario_autenticado"):
    render(f"""
        <section class="sf-welcome">
            <div class="sf-welcome-brand">
                <div class="sf-welcome-logo">{svg("book", 28)}</div>
                <div>
                    <div class="sf-welcome-eyebrow">StudyFlow</div>
                    <div style="color:var(--sf-muted);font-size:.88rem">Seu espaço de organização acadêmica</div>
                </div>
            </div>
            <h1>Estude com mais clareza e tranquilidade.</h1>
            <div class="sf-welcome-copy">
                Transforme suas atividades em planos de estudo detalhados, acompanhe prazos
                e organize sua rotina com apoio de inteligência artificial.
            </div>
            <div class="sf-welcome-hint">
                <span class="sf-welcome-hint-icon">{svg("info", 19)}</span>
                Entre ou crie uma conta pelo botão no rodapé da barra lateral para acessar
                seu painel, atividades e histórico.
            </div>
        </section>
    """)
else:
    if pagina == "Painel":
        pagina_painel()
    elif pagina == "Atividades":
        pagina_atividades()
    else:
        pagina_historico()

if st.session_state.get("abrir_dialogo_conta", False):
    dialogo_conta()

# .pop consome a flag: fechar o diálogo (X ou Cancelar) não o reabre no próximo rerun
if st.session_state.pop("abrir_dialogo_exclusao", False):
    # Consumir a flag impede que fechar o diálogo faça com que ele reabra no rerun seguinte.
    dialogo_excluir_conta()
