"""Enterprise navy-blue and white CSS theme with high-contrast text across all views."""

from __future__ import annotations

import streamlit as st

from src.config import COLORS


def inject_theme() -> None:
    """Apply enterprise SaaS navy-and-white styling and WCAG-friendly contrast fixes."""
    c = COLORS
    css = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {{
            color-scheme: light;
            --navy-primary: {c["navy_900"]};
            --navy-elevated: {c["navy_800"]};
            --navy-secondary: {c["navy_700"]};
            --accent-blue: {c["blue_600"]};
            --accent-hover: {c["blue_500"]};
            --blue-soft: {c["blue_50"]};
            --blue-border: {c["blue_100"]};
            --bg-main: {c["bg_main"]};
            --bg-card: {c["white"]};
            --text-primary: {c["text_primary"]};
            --text-secondary: {c["text_secondary"]};
            --text-muted: {c["text_muted"]};
            --border: {c["border"]};
            --border-strong: {c["slate_300"]};
            --success: {c["survived"]};
            --success-bg: {c["survived_light"]};
            --warning: {c["amber"]};
            --warning-text: {c["amber_dark"]};
            --warning-bg: {c["amber_light"]};
            --error: {c["not_survived"]};
            --error-bg: {c["not_survived_light"]};
            --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
            --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.04);
            --shadow-md: 0 10px 28px rgba(15, 23, 42, 0.08), 0 2px 6px rgba(15, 23, 42, 0.04);
        }}

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: var(--text-primary);
            -webkit-font-smoothing: antialiased;
        }}

        /* Force consistent light executive canvas regardless of OS dark mode */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {{
            background-color: var(--bg-main) !important;
            color: var(--text-primary) !important;
        }}

        header[data-testid="stHeader"] {{
            background-color: rgba(248, 250, 252, 0.92) !important;
            backdrop-filter: blur(8px);
            border-bottom: 1px solid var(--border);
        }}

        header[data-testid="stHeader"] button,
        header[data-testid="stHeader"] svg {{
            color: var(--navy-primary) !important;
            fill: var(--navy-primary) !important;
        }}

        .main .block-container {{
            max-width: 1260px;
            padding: 1.75rem 2.1rem 3rem 2.1rem;
        }}

        /* High-contrast base typography inside main content */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {{
            color: var(--text-primary) !important;
            letter-spacing: -0.02em;
            font-weight: 700;
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] li {{
            color: var(--text-secondary);
            line-height: 1.6;
        }}

        [data-testid="stMain"] strong {{
            color: var(--text-primary);
        }}

        /* Fix faded captions & widget help/labels */
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p,
        [data-testid="stMain"] .stCaption {{
            color: var(--text-secondary) !important;
            font-size: 0.85rem !important;
            opacity: 1 !important;
            line-height: 1.5 !important;
        }}

        [data-testid="stMain"] [data-testid="stWidgetLabel"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
        [data-testid="stMain"] [data-testid="stWidgetLabel"] label {{
            color: var(--text-primary) !important;
            font-size: 0.88rem !important;
            font-weight: 600 !important;
            opacity: 1 !important;
        }}

        /* Crisp inline code badges on light surfaces */
        [data-testid="stMain"] code {{
            background-color: var(--blue-soft) !important;
            color: var(--navy-secondary) !important;
            border: 1px solid var(--blue-border);
            border-radius: 6px;
            padding: 0.1rem 0.4rem;
            font-size: 0.84em;
            font-weight: 600;
        }}

        /* Code blocks inside expanders */
        [data-testid="stMain"] [data-testid="stCode"],
        [data-testid="stMain"] pre {{
            background-color: #0F172A !important;
            border: 1px solid #1E293B !important;
            border-radius: 10px !important;
        }}

        [data-testid="stMain"] pre code {{
            background-color: transparent !important;
            color: #F8FAFC !important;
            border: none !important;
            padding: 0 !important;
            font-weight: 400 !important;
            font-size: 0.84rem !important;
        }}

        /* Bordered Streamlit containers styled as crisp SaaS cards */
        [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: var(--bg-card) !important;
            border: 1px solid var(--border) !important;
            border-radius: 14px !important;
            box-shadow: var(--shadow-sm) !important;
            padding: 1rem 1.15rem !important;
        }}

        /* Form controls */
        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea,
        [data-testid="stMain"] div[data-baseweb="select"] > div,
        [data-testid="stMain"] div[data-baseweb="input"] > div {{
            background-color: var(--bg-card) !important;
            color: var(--text-primary) !important;
            border-color: var(--border-strong) !important;
            border-radius: 10px !important;
        }}

        [data-testid="stMain"] input::placeholder {{
            color: var(--text-muted) !important;
            opacity: 1 !important;
        }}

        [data-testid="stMain"] div[data-baseweb="select"] span,
        [data-testid="stMain"] div[data-baseweb="select"] div {{
            color: var(--text-primary) !important;
        }}

        [data-testid="stMain"] div[data-baseweb="select"] svg,
        [data-testid="stMain"] [data-testid="stNumberInput"] button svg {{
            color: var(--text-primary) !important;
            fill: var(--text-primary) !important;
        }}

        [data-testid="stMain"] [data-testid="stRadio"] label p,
        [data-testid="stMain"] [data-testid="stRadio"] div {{
            color: var(--text-primary) !important;
            font-weight: 500;
        }}

        /* Input focus ring */
        [data-testid="stMain"] input:focus,
        [data-testid="stMain"] div[data-baseweb="select"] > div:focus-within,
        [data-testid="stMain"] div[data-baseweb="input"] > div:focus-within {{
            border-color: var(--accent-blue) !important;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14) !important;
        }}

        /* Tabs */
        [data-testid="stMain"] [data-baseweb="tab-list"] {{
            gap: 0.35rem;
            border-bottom: 1px solid var(--border);
            margin-bottom: 1rem;
        }}

        [data-testid="stMain"] button[data-baseweb="tab"] {{
            background: transparent !important;
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
            font-size: 0.92rem !important;
            padding: 0.65rem 1.05rem !important;
            border-radius: 8px 8px 0 0 !important;
            border-bottom: 2px solid transparent !important;
            opacity: 1 !important;
        }}

        [data-testid="stMain"] button[data-baseweb="tab"] p {{
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
        }}

        [data-testid="stMain"] button[data-baseweb="tab"]:hover {{
            background: var(--blue-soft) !important;
            color: var(--navy-secondary) !important;
        }}

        [data-testid="stMain"] button[data-baseweb="tab"]:hover p {{
            color: var(--navy-secondary) !important;
        }}

        [data-testid="stMain"] button[data-baseweb="tab"][aria-selected="true"] {{
            color: var(--navy-secondary) !important;
            background: var(--bg-card) !important;
            border-bottom: 2px solid var(--accent-blue) !important;
        }}

        [data-testid="stMain"] button[data-baseweb="tab"][aria-selected="true"] p {{
            color: var(--navy-secondary) !important;
            font-weight: 700 !important;
        }}

        /* Expanders */
        [data-testid="stMain"] [data-testid="stExpander"] {{
            background-color: var(--bg-card) !important;
            border: 1px solid var(--border) !important;
            border-radius: 12px !important;
            box-shadow: var(--shadow-xs) !important;
        }}

        [data-testid="stMain"] [data-testid="stExpander"] summary,
        [data-testid="stMain"] [data-testid="stExpander"] summary p,
        [data-testid="stMain"] [data-testid="stExpander"] summary span,
        [data-testid="stMain"] [data-testid="stExpander"] summary svg {{
            color: var(--text-primary) !important;
            fill: var(--text-primary) !important;
            font-weight: 600 !important;
        }}

        /* File uploader */
        [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {{
            background-color: var(--bg-card) !important;
            border: 1.5px dashed #94A3B8 !important;
            border-radius: 12px !important;
            padding: 1.25rem !important;
        }}

        [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] * {{
            color: var(--text-secondary) !important;
        }}

        [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] button {{
            background-color: var(--blue-soft) !important;
            color: var(--navy-secondary) !important;
            border: 1px solid var(--blue-border) !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
        }}

        /* Buttons */
        [data-testid="stMain"] div.stButton > button[kind="primary"],
        [data-testid="stMain"] div.stFormSubmitButton > button[kind="primary"],
        [data-testid="stMain"] div.stDownloadButton > button[kind="primary"] {{
            background: linear-gradient(135deg, var(--navy-secondary) 0%, var(--accent-blue) 100%) !important;
            border: 1px solid rgba(30, 58, 138, 0.4) !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 0.92rem !important;
            border-radius: 10px !important;
            padding: 0.62rem 1.25rem !important;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.22) !important;
            transition: all 0.16s ease !important;
        }}

        [data-testid="stMain"] div.stButton > button[kind="primary"] *,
        [data-testid="stMain"] div.stFormSubmitButton > button[kind="primary"] *,
        [data-testid="stMain"] div.stDownloadButton > button[kind="primary"] * {{
            color: #FFFFFF !important;
        }}

        [data-testid="stMain"] div.stButton > button[kind="primary"]:hover,
        [data-testid="stMain"] div.stFormSubmitButton > button[kind="primary"]:hover,
        [data-testid="stMain"] div.stDownloadButton > button[kind="primary"]:hover {{
            background: linear-gradient(135deg, var(--navy-primary) 0%, var(--navy-secondary) 100%) !important;
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.24) !important;
            transform: translateY(-1px);
        }}

        [data-testid="stMain"] div.stButton > button[kind="secondary"],
        [data-testid="stMain"] div.stDownloadButton > button[kind="secondary"] {{
            background-color: var(--bg-card) !important;
            border: 1px solid var(--border-strong) !important;
            color: var(--text-primary) !important;
            font-weight: 600 !important;
            border-radius: 10px !important;
            padding: 0.6rem 1.15rem !important;
            box-shadow: var(--shadow-xs) !important;
            transition: all 0.16s ease !important;
        }}

        [data-testid="stMain"] div.stButton > button[kind="secondary"] *,
        [data-testid="stMain"] div.stDownloadButton > button[kind="secondary"] * {{
            color: var(--text-primary) !important;
        }}

        [data-testid="stMain"] div.stButton > button[kind="secondary"]:hover,
        [data-testid="stMain"] div.stDownloadButton > button[kind="secondary"]:hover {{
            background-color: var(--blue-soft) !important;
            border-color: var(--accent-blue) !important;
            color: var(--navy-secondary) !important;
        }}

        [data-testid="stMain"] div.stButton > button[kind="secondary"]:hover *,
        [data-testid="stMain"] div.stDownloadButton > button[kind="secondary"]:hover * {{
            color: var(--navy-secondary) !important;
        }}

        /* Alerts */
        [data-testid="stMain"] [data-testid="stAlert"] p {{
            color: var(--text-primary) !important;
            font-weight: 500 !important;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0B1222 0%, #0F172A 58%, #172554 100%) !important;
            border-right: 1px solid rgba(148, 163, 184, 0.18) !important;
        }}

        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] div,
        section[data-testid="stSidebar"] label {{
            color: #F1F5F9 !important;
        }}

        section[data-testid="stSidebar"] code {{
            background: rgba(59, 130, 246, 0.22) !important;
            color: #DBEAFE !important;
            border: 1px solid rgba(147, 197, 253, 0.35) !important;
            border-radius: 5px;
            padding: 0.06rem 0.35rem;
            font-size: 0.78rem;
        }}

        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.32rem;
        }}

        section[data-testid="stSidebar"] .stRadio label {{
            background: transparent;
            border: 1px solid transparent;
            border-radius: 10px;
            padding: 0.62rem 0.85rem;
            margin: 0;
            transition: all 0.16s ease;
            width: 100%;
            cursor: pointer;
        }}

        section[data-testid="stSidebar"] .stRadio label p {{
            color: #CBD5E1 !important;
            font-size: 0.91rem !important;
            font-weight: 500 !important;
        }}

        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(37, 99, 235, 0.2);
            border-color: rgba(96, 165, 250, 0.36);
        }}

        section[data-testid="stSidebar"] .stRadio label:hover p {{
            color: #FFFFFF !important;
        }}

        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
            background: linear-gradient(90deg, #2563EB 0%, #1E3A8A 100%);
            border-color: rgba(147, 197, 253, 0.5);
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.45);
        }}

        section[data-testid="stSidebar"] .stRadio label:has(input:checked) p {{
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}

        section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label > div:first-child {{
            display: none;
        }}

        .sidebar-brand {{
            padding: 0.35rem 0.2rem 1.05rem 0.2rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.22);
            margin-bottom: 1rem;
        }}

        .sidebar-brand-title {{
            font-size: 1.15rem;
            font-weight: 800;
            color: #FFFFFF !important;
            letter-spacing: -0.02em;
            line-height: 1.25;
        }}

        .sidebar-brand-sub {{
            font-size: 0.72rem;
            color: #BFDBFE !important;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            margin-top: 0.25rem;
            font-weight: 700;
        }}

        .sidebar-section-label {{
            font-size: 0.69rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #93C5FD !important;
            margin: 0.1rem 0 0.45rem 0.35rem;
        }}

        .sidebar-status-card {{
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.25);
            border-radius: 12px;
            padding: 0.9rem;
            margin-top: 1.35rem;
            font-size: 0.81rem;
            line-height: 1.65;
            color: #F1F5F9 !important;
        }}

        .sidebar-status-title {{
            font-size: 0.69rem;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: #BFDBFE !important;
            font-weight: 700;
            margin-bottom: 0.38rem;
        }}

        .sidebar-badge {{
            display: inline-block;
            background: rgba(21, 128, 61, 0.32);
            color: #BBF7D0 !important;
            border: 1px solid rgba(134, 239, 172, 0.45);
            border-radius: 999px;
            padding: 0.14rem 0.6rem;
            font-size: 0.72rem;
            font-weight: 700;
            margin-bottom: 0.45rem;
        }}

        .sidebar-badge-error {{
            display: inline-block;
            background: rgba(220, 38, 38, 0.28);
            color: #FECACA !important;
            border: 1px solid rgba(252, 165, 165, 0.45);
            border-radius: 999px;
            padding: 0.14rem 0.6rem;
            font-size: 0.72rem;
            font-weight: 700;
            margin-bottom: 0.45rem;
        }}

        /* Hero banner */
        .hero-banner {{
            background: linear-gradient(135deg, var(--navy-primary) 0%, #172554 55%, var(--navy-secondary) 100%);
            color: #FFFFFF;
            border-radius: 18px;
            padding: 2.1rem 2.35rem;
            margin-bottom: 1.5rem;
            box-shadow: var(--shadow-md);
            border: 1px solid rgba(147, 197, 253, 0.24);
        }}

        .hero-eyebrow {{
            display: inline-block;
            background: rgba(37, 99, 235, 0.32);
            border: 1px solid rgba(191, 219, 254, 0.45);
            color: #EFF6FF !important;
            font-size: 0.73rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            text-transform: uppercase;
            padding: 0.3rem 0.78rem;
            border-radius: 999px;
            margin-bottom: 0.9rem;
        }}

        .hero-title {{
            font-size: 2.05rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1.18;
            color: #FFFFFF !important;
            margin: 0 0 0.6rem 0;
        }}

        .hero-subtitle {{
            font-size: 0.99rem;
            color: #E2E8F0 !important;
            max-width: 760px;
            line-height: 1.6;
            margin: 0;
        }}

        .hero-banner code {{
            background: rgba(255, 255, 255, 0.14) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.28) !important;
        }}

        .hero-meta-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.6rem;
            margin-top: 1.15rem;
        }}

        .hero-meta-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.22);
            color: #F8FAFC !important;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.28rem 0.7rem;
            border-radius: 8px;
        }}

        /* Page header */
        .page-header {{
            margin-bottom: 1.35rem;
            padding-bottom: 0.95rem;
            border-bottom: 1px solid var(--border);
        }}

        .page-header-eyebrow {{
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: var(--accent-blue) !important;
            margin-bottom: 0.25rem;
        }}

        .page-header h1 {{
            font-size: 1.75rem;
            font-weight: 800;
            color: var(--text-primary) !important;
            letter-spacing: -0.025em;
            margin: 0 0 0.28rem 0;
        }}

        .page-header p {{
            font-size: 0.96rem;
            color: var(--text-secondary) !important;
            margin: 0;
            line-height: 1.5;
        }}

        /* KPI cards */
        .kpi-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-top: 3px solid var(--navy-secondary);
            border-radius: 14px;
            padding: 1.2rem 1.3rem;
            box-shadow: var(--shadow-sm);
            height: 100%;
            margin-bottom: 0.75rem;
            transition: border-color 0.16s ease, box-shadow 0.16s ease;
        }}

        .kpi-card:hover {{
            border-color: var(--border-strong);
            box-shadow: var(--shadow-md);
        }}

        .kpi-label {{
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: var(--text-secondary) !important;
            margin-bottom: 0.4rem;
        }}

        .kpi-value {{
            font-size: 1.8rem;
            font-weight: 800;
            color: var(--text-primary) !important;
            letter-spacing: -0.03em;
            line-height: 1.18;
        }}

        .kpi-sub {{
            font-size: 0.82rem;
            color: var(--text-muted) !important;
            font-weight: 500;
            margin-top: 0.3rem;
        }}

        /* Info cards */
        .info-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.35rem 1.5rem;
            box-shadow: var(--shadow-sm);
            margin-bottom: 1rem;
        }}

        .info-card h3 {{
            font-size: 1.04rem;
            font-weight: 700;
            color: var(--text-primary) !important;
            margin: 0 0 0.55rem 0;
        }}

        .info-card p {{
            font-size: 0.91rem;
            color: var(--text-secondary) !important;
            line-height: 1.6;
            margin: 0 0 0.35rem 0;
        }}

        .info-card p:last-child {{
            margin-bottom: 0;
        }}

        /* Structured spec list for About page */
        .spec-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding: 0.58rem 0;
            border-bottom: 1px solid var(--border);
            font-size: 0.89rem;
        }}

        .spec-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}

        .spec-key {{
            color: var(--text-secondary) !important;
            font-weight: 600;
        }}

        .spec-val {{
            color: var(--text-primary) !important;
            font-weight: 700;
            text-align: right;
        }}

        /* Verdict banners */
        .verdict-card {{
            border-radius: 14px;
            padding: 1.3rem 1.45rem;
            margin-bottom: 1rem;
            border: 1px solid transparent;
            box-shadow: var(--shadow-sm);
        }}

        .verdict-survived {{
            background: var(--success-bg);
            border-color: rgba(21, 128, 61, 0.32);
            border-left: 5px solid var(--success);
        }}

        .verdict-not-survived {{
            background: var(--error-bg);
            border-color: rgba(220, 38, 38, 0.3);
            border-left: 5px solid var(--error);
        }}

        .verdict-survived .verdict-label,
        .verdict-survived .verdict-title {{
            color: #14532D !important;
        }}

        .verdict-not-survived .verdict-label,
        .verdict-not-survived .verdict-title {{
            color: #7F1D1D !important;
        }}

        .verdict-label {{
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-weight: 700;
            margin-bottom: 0.28rem;
        }}

        .verdict-title {{
            font-size: 1.5rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin: 0;
        }}

        .verdict-sub {{
            font-size: 0.92rem;
            margin-top: 0.35rem;
            color: var(--text-primary) !important;
        }}

        /* Summary grid */
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.75rem;
            margin-top: 0.65rem;
        }}

        .summary-item {{
            background: var(--bg-main);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 0.75rem 0.95rem;
        }}

        .summary-key {{
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--text-secondary) !important;
        }}

        .summary-val {{
            font-size: 1rem;
            font-weight: 700;
            color: var(--text-primary) !important;
            margin-top: 0.18rem;
        }}

        /* Step badge list */
        .step-row {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.66rem 0.88rem;
            background: var(--bg-main);
            border: 1px solid var(--border);
            border-radius: 10px;
            margin-bottom: 0.5rem;
            font-size: 0.9rem;
            color: var(--text-primary) !important;
        }}

        .step-num {{
            min-width: 26px;
            height: 26px;
            border-radius: 999px;
            background: var(--navy-secondary);
            color: #FFFFFF !important;
            font-size: 0.76rem;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            justify-content: center;
        }}

        /* Feature chip */
        .feature-chip {{
            display: inline-block;
            background: var(--blue-soft);
            color: var(--navy-secondary) !important;
            border: 1px solid var(--blue-border);
            border-radius: 8px;
            padding: 0.3rem 0.7rem;
            font-size: 0.83rem;
            font-weight: 700;
            margin-right: 0.45rem;
            margin-bottom: 0.45rem;
        }}

        /* Notice banner */
        .notice-amber {{
            background: var(--warning-bg);
            border: 1px solid rgba(217, 119, 6, 0.35);
            border-left: 4px solid var(--warning);
            border-radius: 12px;
            padding: 0.95rem 1.2rem;
            font-size: 0.9rem;
            color: var(--warning-text) !important;
            line-height: 1.55;
            margin-bottom: 1rem;
        }}

        .notice-amber strong {{
            color: #78350F !important;
        }}

        .notice-amber code {{
            background: rgba(255, 255, 255, 0.75) !important;
            color: #78350F !important;
            border: 1px solid rgba(217, 119, 6, 0.3) !important;
        }}

        .app-footer {{
            margin-top: 2.5rem;
            padding-top: 1.1rem;
            border-top: 1px solid var(--border);
            text-align: center;
            color: var(--text-secondary) !important;
            font-size: 0.82rem;
            font-weight: 500;
        }}

        /* Responsive adjustments */
        @media (max-width: 768px) {{
            .main .block-container {{
                padding: 1.1rem 1rem 2rem 1rem;
            }}
            .hero-banner {{
                padding: 1.45rem 1.25rem;
            }}
            .hero-title {{
                font-size: 1.5rem;
            }}
            .kpi-value {{
                font-size: 1.45rem;
            }}
            .summary-grid {{
                grid-template-columns: 1fr;
            }}
            .spec-row {{
                flex-direction: column;
                align-items: flex-start;
                gap: 0.15rem;
            }}
            .spec-val {{
                text-align: left;
            }}
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
