"""Local, presentation-only styling for the existing Streamlit workbench.

Manus-style light design system: warm off-white canvas, white bordered cards,
restrained 1px lines, compact tabular typography, near-black primary actions
and a single financial-blue accent for links and active states. The stylesheet
uses semantic Streamlit test IDs and explicit container keys. It does not alter
widget visibility, positioning, state, or application behavior.
"""
from __future__ import annotations

from html import escape
from typing import Mapping

import streamlit as st

WORKBENCH_CSS = """
<style>
:root {
  --wb-canvas: #f7f7f8;
  --wb-surface: #ffffff;
  --wb-surface-inset: #fafafa;
  --wb-ink: #18181b;
  --wb-body: #3f3f46;
  --wb-muted: #71717a;
  --wb-subtle: #a1a1aa;
  --wb-line: #e4e4e7;
  --wb-line-strong: #d4d4d8;
  --wb-accent: #2563eb;
  --wb-accent-soft: #eff6ff;
  --wb-accent-line: #bfdbfe;
  --wb-a1: #eff6ff;
  --wb-a2: #2563eb;
  --wb-a3: #1d4ed8;
  --wb-primary: #18181b;
  --wb-primary-hover: #27272a;
  --wb-success: #15803d;
  --wb-amber: #b45309;
  --wb-rose: #b91c1c;
  --wb-lime: #15803d;
  --wb-shadow: 0 1px 2px rgba(24, 24, 27, .05);
  --wb-shadow-pop: 0 4px 14px rgba(24, 24, 27, .08);
  --wb-font-sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", Roboto, "Helvetica Neue", Arial, sans-serif;
  --wb-font-mono: ui-monospace, "SF Mono", "JetBrains Mono", "Cascadia Code", Consolas, monospace;
}

/* ── Canvas, header, sidebar ─────────────────────────────────────── */
.stApp {
  background:
    radial-gradient(52% 38% at 18% 100%, rgba(191, 219, 254, .26), transparent 70%),
    radial-gradient(46% 34% at 82% 100%, rgba(251, 207, 232, .24), transparent 70%),
    var(--wb-canvas);
  color: var(--wb-ink);
  font-family: var(--wb-font-sans);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
[data-testid="stHeader"] {
  background: transparent;
  border-bottom: 1px solid var(--wb-line);
}
[data-testid="stMainBlockContainer"] {
  max-width: 1120px;
  padding: 1.9rem 2.2rem 4.5rem;
}
[data-testid="stSidebar"] {
  background: var(--wb-canvas);
  border-right: 1px solid var(--wb-line);
}
.stSidebar [data-testid="stButton"] button,
.stSidebar [data-testid="stDownloadButton"] button {
  justify-content: flex-start;
  text-align: left;
  background: transparent;
  border-color: transparent;
  box-shadow: none;
  color: var(--wb-body);
  border-radius: 10px;
  min-height: 2.3rem;
  font-weight: 500;
}
.stSidebar [data-testid="stButton"] button:hover:not(:disabled) {
  background: #ececee;
  border-color: transparent;
  color: var(--wb-ink);
}
.stSidebar [data-testid="stButton"] button[kind="primary"] {
  background: var(--wb-surface);
  border-color: var(--wb-line);
  box-shadow: var(--wb-shadow);
  color: var(--wb-ink);
  font-weight: 600;
}
.stSidebar [data-testid="stCaptionContainer"] { color: var(--wb-subtle); }

/* ── Typography ──────────────────────────────────────────────────── */
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  color: var(--wb-ink);
  font-weight: 650;
  letter-spacing: -.02em;
}
.stApp h1 { font-size: 1.7rem; line-height: 1.3; }
.stApp h2 { font-size: 1.28rem; line-height: 1.38; }
.stApp h3 { font-size: 1.05rem; line-height: 1.48; }
[data-testid="stCaptionContainer"] {
  color: var(--wb-muted);
  line-height: 1.65;
  font-size: .82rem;
}
[data-testid="stMarkdownContainer"] p {
  color: var(--wb-body);
  line-height: 1.72;
}
[data-testid="stMarkdownContainer"] strong { color: var(--wb-ink); }
[data-testid="stMarkdownContainer"] a {
  color: var(--wb-accent);
  text-decoration-color: rgba(37, 99, 235, .35);
  text-underline-offset: 3px;
}
[data-testid="stMarkdownContainer"] a:hover { color: var(--wb-a3); }
[data-testid="stWidgetLabel"], .stApp label { color: var(--wb-ink); font-weight: 500; }
[data-testid="stText"] {
  color: var(--wb-body);
  font-family: var(--wb-font-sans);
  line-height: 1.7;
}
hr, [data-testid="stDivider"] { border-color: var(--wb-line); }

/* ── Inputs & selectors ──────────────────────────────────────────── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input { color: var(--wb-ink); }
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder { color: var(--wb-subtle); }
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stTextArea"] [data-baseweb="textarea"],
[data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  background: var(--wb-surface);
  border-color: var(--wb-line);
  border-radius: 10px;
  transition: border-color .15s ease, box-shadow .15s ease;
}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within,
[data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
  border-color: var(--wb-accent-line);
  box-shadow: 0 0 0 3px rgba(37, 99, 235, .12);
}

/* ── Buttons: white secondary, near-black primary ────────────────── */
[data-testid="stButton"] button,
[data-testid="stDownloadButton"] button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stLinkButton"] a {
  border-radius: 10px;
  border: 1px solid var(--wb-line);
  background: var(--wb-surface);
  color: var(--wb-ink);
  min-height: 2.5rem;
  padding: 0 1rem;
  font-weight: 500;
  font-size: .9rem;
  box-shadow: var(--wb-shadow);
  transition: background .15s ease, border-color .15s ease, color .15s ease;
}
[data-testid="stButton"] button:hover:not(:disabled),
[data-testid="stDownloadButton"] button:hover:not(:disabled),
[data-testid="stFormSubmitButton"] button:hover:not(:disabled),
[data-testid="stLinkButton"] a:hover {
  background: #f4f4f5;
  border-color: var(--wb-line-strong);
  color: var(--wb-ink);
}
[data-testid="stButton"] button[kind="primary"],
[data-testid="stDownloadButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stLinkButton"] a[kind="primary"] {
  background: var(--wb-primary);
  border-color: var(--wb-primary);
  color: #ffffff;
}
[data-testid="stButton"] button[kind="primary"] *,
[data-testid="stDownloadButton"] button[kind="primary"] *,
[data-testid="stFormSubmitButton"] button[kind="primary"] *,
[data-testid="stLinkButton"] a[kind="primary"] * { color: #ffffff !important; }
[data-testid="stButton"] button[kind="primary"]:hover:not(:disabled),
[data-testid="stDownloadButton"] button[kind="primary"]:hover:not(:disabled),
[data-testid="stFormSubmitButton"] button[kind="primary"]:hover:not(:disabled) {
  background: var(--wb-primary-hover);
  border-color: var(--wb-primary-hover);
}
.stApp button:focus-visible, .stApp a:focus-visible {
  outline: 2px solid var(--wb-accent);
  outline-offset: 2px;
}
.stApp button:disabled { opacity: .45; box-shadow: none; }

/* ── Segmented view switcher ─────────────────────────────────────── */
.st-key-wb-browser-nav {
  padding: 4px;
  margin: .2rem 0 1.1rem;
  background: #ececee;
  border-radius: 12px;
}
.st-key-wb-browser-nav [data-testid="stButton"] button {
  min-height: 2.4rem;
  border-radius: 9px;
  background: transparent;
  border-color: transparent;
  box-shadow: none;
  color: var(--wb-muted);
  font-size: .89rem;
}
.st-key-wb-browser-nav [data-testid="stButton"] button:hover:not(:disabled) {
  background: rgba(255, 255, 255, .65);
  border-color: transparent;
  color: var(--wb-ink);
}
.st-key-wb-browser-nav [data-testid="stButton"] button[kind="primary"] {
  background: var(--wb-surface);
  border-color: transparent;
  box-shadow: var(--wb-shadow);
  color: var(--wb-ink);
  font-weight: 600;
}

/* ── Mode selector pills ─────────────────────────────────────────── */
.st-key-workflow-mode {
  padding: 1rem 1.1rem;
  background: var(--wb-surface);
  border: 1px solid var(--wb-line);
  border-radius: 14px;
  box-shadow: var(--wb-shadow);
}
.st-key-workflow-mode [role="radiogroup"] { gap: .5rem; flex-wrap: wrap; }
.st-key-workflow-mode label {
  padding: .42rem .95rem;
  border-radius: 999px;
  border: 1px solid var(--wb-line);
  background: var(--wb-surface);
  color: var(--wb-body);
  min-height: 2.3rem;
  font-size: .88rem;
  transition: color .15s ease, background .15s ease, border-color .15s ease;
}
.st-key-workflow-mode label:hover {
  border-color: var(--wb-line-strong);
  color: var(--wb-ink);
}
.st-key-workflow-mode label:has(input:checked) {
  background: var(--wb-accent-soft);
  border-color: var(--wb-accent-line);
  color: var(--wb-accent);
  font-weight: 600;
}
[data-testid="stRadio"] [role="radiogroup"] { row-gap: .55rem; }

/* ── Cards, tabs, expanders, metrics ─────────────────────────────── */
.st-key-wb-top, .st-key-wb-mode, .st-key-wb-downloads, .st-key-wb-results, .st-key-wb-panel {
  padding: 1.15rem 1.25rem;
  background: var(--wb-surface);
  border: 1px solid var(--wb-line);
  border-radius: 14px;
  box-shadow: var(--wb-shadow);
}
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--wb-surface);
  border-color: var(--wb-line);
  border-radius: 14px;
  box-shadow: var(--wb-shadow);
}
[data-testid="stTabs"] [role="tablist"] {
  gap: .25rem;
  border-bottom: 1px solid var(--wb-line);
}
[data-testid="stTabs"] [role="tab"] {
  color: var(--wb-muted);
  padding: .55rem .9rem;
  min-height: 2.6rem;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color: var(--wb-ink);
  font-weight: 600;
  box-shadow: inset 0 -2px 0 var(--wb-primary);
}
[data-testid="stExpander"] details {
  background: var(--wb-surface);
  border: 1px solid var(--wb-line);
  border-radius: 12px;
  box-shadow: var(--wb-shadow);
  transition: border-color .15s ease;
}
[data-testid="stExpander"] details:hover { border-color: var(--wb-line-strong); }
[data-testid="stExpander"] summary {
  color: var(--wb-ink);
  padding: .78rem 1rem;
  font-weight: 600;
  font-size: .92rem;
}
[data-testid="stFileUploaderDropzone"] {
  background: var(--wb-surface-inset);
  border: 1px dashed var(--wb-line-strong);
  border-radius: 12px;
  padding: 1.3rem;
  transition: border-color .15s ease, background-color .15s ease;
}
[data-testid="stFileUploaderDropzone"]:hover {
  border-color: var(--wb-accent-line);
  background: var(--wb-accent-soft);
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--wb-line);
  border-radius: 10px;
  overflow: hidden;
}
[data-testid="stMetric"] {
  padding: .95rem 1.1rem;
  background: var(--wb-surface);
  border: 1px solid var(--wb-line);
  border-radius: 12px;
  box-shadow: var(--wb-shadow);
}
[data-testid="stMetricLabel"] { color: var(--wb-muted); font-size: .78rem; font-weight: 500; }
[data-testid="stMetricValue"] {
  color: var(--wb-ink);
  font-size: 1.55rem;
  font-weight: 650;
  font-variant-numeric: tabular-nums;
  letter-spacing: -.02em;
}
[data-testid="stMetricDelta"] [data-testid="stMetricDeltaValue"] { font-variant-numeric: tabular-nums; }
[data-testid="stProgress"] > div > div > div > div { background: var(--wb-primary); }
[data-testid="stAlert"] {
  border-radius: 10px;
  border: 1px solid var(--wb-line);
  background: var(--wb-surface-inset);
}

/* ── Entry lockup: step dashes, centered question, composer bar ──── */
.wb-hero {
  padding: clamp(40px, 7vh, 84px) 1rem 6px;
  text-align: center;
}
.dc-dashes {
  display: flex;
  justify-content: center;
  gap: 6px;
  margin-bottom: 1.5rem;
}
.dc-dashes i {
  width: 22px;
  height: 4px;
  border-radius: 999px;
  background: var(--wb-line-strong);
}
.dc-dashes i.on { background: var(--wb-primary); }
.dc-wordmark {
  margin: 0;
  color: var(--wb-ink);
  font-size: clamp(26px, 3vw, 34px);
  font-weight: 700;
  letter-spacing: -.025em;
  line-height: 1.25;
}
.dc-tagline {
  margin: .7rem 0 0;
  color: var(--wb-muted);
  font-size: .9rem;
  font-weight: 400;
}
.st-key-wb-landing-search {
  max-width: 640px;
  margin: clamp(18px, 3.2vh, 36px) auto 0;
  padding: 0;
  background: transparent;
  border: 0;
  border-radius: 0;
  box-shadow: none;
}
.st-key-wb-landing-search [data-testid="stForm"] {
  display: block;
  background: var(--wb-surface);
  border: 1px solid #e8e8ec;
  border-radius: 14px;
  padding: 6px 6px 6px 18px;
  box-shadow: 0 1px 2px rgba(24, 24, 27, .04), 0 14px 34px rgba(24, 24, 27, .07);
  transition: border-color .15s ease, box-shadow .15s ease;
}
.st-key-wb-landing-search [data-testid="stForm"]:focus-within {
  border-color: var(--wb-accent-line);
  box-shadow: 0 0 0 3px rgba(37, 99, 235, .10), 0 14px 34px rgba(24, 24, 27, .07);
}
.st-key-wb-landing-search [data-testid="stWidgetLabel"] {
  position: absolute;
  width: 1px;
  height: 1px;
  margin: -1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
  border: 0;
}
.st-key-wb-landing-search [data-testid="stColumns"] { gap: 0; align-items: center; }
.st-key-wb-landing-search [data-testid="stTextInput"] [data-baseweb="input"] {
  border: 0;
  background: transparent;
  box-shadow: none;
  border-radius: 0;
  padding: 0;
}
.st-key-wb-landing-search [data-testid="stTextInput"] input {
  min-height: 2.7rem;
  font-size: .95rem;
}
.st-key-wb-landing-search [data-testid="stFormSubmitButton"] { width: 44px; }
.st-key-wb-landing-search [data-testid="stFormSubmitButton"] button {
  width: 44px;
  min-height: 44px;
  padding: 0;
  border-radius: 11px;
  background: var(--wb-primary);
  border-color: var(--wb-primary);
  color: transparent;
}
.st-key-wb-landing-search [data-testid="stFormSubmitButton"] button * { display: none; }
.st-key-wb-landing-search [data-testid="stFormSubmitButton"] button::after {
  content: "→";
  color: #ffffff;
  font-size: 1.15rem;
  line-height: 1;
}
.st-key-wb-landing-search [data-testid="stFormSubmitButton"] button:hover:not(:disabled) {
  background: var(--wb-primary-hover);
  border-color: var(--wb-primary-hover);
}

/* ── Workflow stepper strip ──────────────────────────────────────── */
.wb-steps {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: .5rem;
  padding: 0;
  margin: .4rem 0 1rem;
  list-style: none;
}
.wb-steps li {
  display: flex;
  align-items: center;
  gap: .55rem;
  padding: .55rem .8rem;
  color: var(--wb-muted);
  border: 1px solid transparent;
  border-radius: 10px;
  font-size: .84rem;
  overflow-wrap: anywhere;
  transition: border-color .15s ease, background-color .15s ease, color .15s ease;
}
.wb-step-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 1.45rem;
  height: 1.45rem;
  flex: 0 0 1.45rem;
  border-radius: 50%;
  background: var(--wb-surface);
  border: 1px solid var(--wb-line-strong);
  color: var(--wb-muted);
  font-family: var(--wb-font-mono);
  font-size: .68rem;
  font-weight: 700;
}
.wb-steps li[aria-current="step"] {
  background: var(--wb-surface);
  color: var(--wb-ink);
  border-color: var(--wb-line);
  font-weight: 600;
  box-shadow: var(--wb-shadow);
}
.wb-steps li[aria-current="step"] .wb-step-index {
  background: var(--wb-primary);
  border-color: var(--wb-primary);
  color: #ffffff;
}

/* ── Section heading ─────────────────────────────────────────────── */
.wb-section {
  margin: .4rem 0 1rem;
  padding-bottom: .7rem;
  border-bottom: 1px solid var(--wb-line);
}
.wb-section-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 20px;
  padding: 0 8px;
  margin-bottom: 8px;
  border-radius: 999px;
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: .08em;
  text-transform: uppercase;
  color: var(--wb-accent);
  background: var(--wb-accent-soft);
  box-shadow: inset 0 0 0 1px var(--wb-accent-line);
}
.wb-section-kicker i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--wb-accent);
}
.wb-section h2 { font-size: 1.28rem; padding: 0; margin: 0; color: var(--wb-ink); }
.wb-section p { margin: .32rem 0 0; font-size: .87rem; color: var(--wb-muted); }

/* ── Responsive ──────────────────────────────────────────────────── */
@media (max-width: 820px) {
  [data-testid="stMainBlockContainer"] { padding: 1.1rem 1rem 3rem; }
  .wb-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .wb-steps li { font-size: .8rem; padding: .5rem .65rem; }
  .st-key-wb-downloads, .st-key-wb-results, .st-key-wb-panel,
  .st-key-wb-top, .st-key-wb-mode { padding: .95rem; }
  .st-key-workflow-mode { padding: .85rem; }
}

/* ── Reduced motion ──────────────────────────────────────────────── */
@media (prefers-reduced-motion: reduce) {
  [data-testid="stButton"] button,
  [data-testid="stDownloadButton"] button,
  [data-testid="stFormSubmitButton"] button,
  [data-testid="stExpander"] details,
  .wb-steps li,
  .st-key-workflow-mode label { transition: none; }
}

/* ── Print readability override ──────────────────────────────────── */
@media print {
  .stApp { background: #ffffff !important; color: #111827 !important; }
  [data-testid="stMainBlockContainer"] { max-width: none; padding: 0; }
  .st-key-wb-top, .st-key-wb-mode, .st-key-wb-downloads, .st-key-wb-results, .st-key-wb-panel,
  [data-testid="stMetric"], [data-testid="stVerticalBlockBorderWrapper"],
  [data-testid="stExpander"] details {
    background: #ffffff !important;
    border-color: #d1d5db !important;
    box-shadow: none !important;
  }
  [data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] {
    color: #374151 !important;
  }
}
</style>
"""

STEPS = ("选择分析与公司", "准备并选定资料", "开始分析", "结果、复核与报告")
_MODE_LABELS = {
    "financial": "财报分析 · FINANCIAL",
    "research": "研报分析 · RESEARCH",
    "comprehensive": "综合分析 · SYNTHESIS",
}


def apply_workbench_style() -> None:
    """Apply once near the page root, after ``st.set_page_config``."""
    st.markdown(WORKBENCH_CSS, unsafe_allow_html=True)


def _hero_markup(
    company: Mapping[str, object] | None = None,
    *,
    view: str | None = None,
    mode: str | None = None,
) -> str:
    del company, view, mode
    return (
        '<section class="wb-hero" aria-label="Deep Check 投研工作台入口">'
        '<div class="dc-dashes" aria-hidden="true"><i class="on"></i><i></i><i></i><i></i></div>'
        '<h1 class="dc-wordmark" aria-label="Deep Check">你想研究哪家公司？</h1>'
        '<p class="dc-tagline">Deep Check · 投研工作台</p>'
        "</section>"
    )


def render_hero(
    company: Mapping[str, object] | None = None,
    *,
    view: str | None = None,
    mode: str | None = None,
) -> None:
    """Quiet centered lockup; all dynamic text is HTML-escaped."""
    st.markdown(_hero_markup(company, view=view, mode=mode), unsafe_allow_html=True)


def render_steps(active: int | str = 0) -> None:
    """Show the four workflow steps. Highlight indicates location, not success."""
    if isinstance(active, str):
        active = STEPS.index(active) if active in STEPS else 0
    active = min(max(active, 0), len(STEPS) - 1)
    items = []
    for index, label in enumerate(STEPS):
        current = ' aria-current="step"' if index == active else ""
        items.append(f'<li{current}><span class="wb-step-index">{index + 1:02d}</span><span>{escape(label)}</span></li>')
    st.markdown('<ol class="wb-steps" aria-label="分析流程">' + "".join(items) + "</ol>", unsafe_allow_html=True)


def render_section_heading(title: str, description: str = "") -> None:
    """Optional section heading with kicker pill for result or download panels."""
    detail = f"<p>{escape(description)}</p>" if description else ""
    st.markdown(
        '<div class="wb-section">'
        '<span class="wb-section-kicker"><i></i>Deep Check</span>'
        f"<h2>{escape(title)}</h2>{detail}</div>",
        unsafe_allow_html=True,
    )
