"""
MediWeave Streamlit - Centralized Configuration & Styles
Consolidates all hardcoded styles and configuration
"""

# ─────────────────────────────────────────────────────────
# Color Palette - Single Source of Truth
# ─────────────────────────────────────────────────────────
COLORS = {
    "bg_primary": "#05080f",
    "bg_secondary": "#080e18",
    "bg_card": "rgba(255,255,255,0.032)",
    "bg_card_dark": "rgba(255,255,255,0.02)",
    
    "text_primary": "#f0f6ff",
    "text_secondary": "#8ea5bf",
    "text_tertiary": "#4d6680",
    
    "teal": "#60d3bf",
    "teal_light": "rgba(96,211,191,0.12)",
    "teal_dim": "rgba(96,211,191,0.06)",
    "teal_border": "rgba(96,211,191,0.25)",
    "teal_focus": "rgba(96,211,191,0.45)",
    
    "red": "#f87171",
    "red_light": "rgba(248,113,113,0.1)",
    "red_border": "rgba(248,113,113,0.3)",
    
    "orange": "#fb923c",
    "orange_light": "rgba(251,146,60,0.1)",
    "orange_border": "rgba(251,146,60,0.28)",
    
    "purple": "#c084fc",
    "purple_light": "rgba(192,132,252,0.1)",
    "purple_border": "rgba(192,132,252,0.28)",
    
    "yellow": "#facc15",
    "yellow_light": "rgba(250,204,21,0.06)",
    "yellow_border": "rgba(250,204,21,0.28)",
    
    "green": "#4ade80",
    "green_light": "rgba(74,222,128,0.06)",
    "green_border": "rgba(74,222,128,0.25)",
    
    "border_light": "rgba(255,255,255,0.07)",
    "border_lighter": "rgba(255,255,255,0.06)",
    "border_lightest": "rgba(255,255,255,0.05)",
    "border_minimal": "rgba(255,255,255,0.035)",
}

RISK_COLORS = {
    "emergency": (COLORS["red"], COLORS["red_light"], COLORS["red_border"]),
    "emergent": (COLORS["red"], COLORS["red_light"], COLORS["red_border"]),
    "urgent": (COLORS["orange"], COLORS["orange_light"], COLORS["orange_border"]),
    "monitor": (COLORS["yellow"], COLORS["yellow_light"], COLORS["yellow_border"]),
    "routine": (COLORS["green"], COLORS["green_light"], COLORS["green_border"]),
    "self-care": (COLORS["teal"], COLORS["teal_dim"], COLORS["teal_border"]),
}

SEVERITY_COLORS = {
    "high": (COLORS["red"], COLORS["red_light"], COLORS["red_border"]),
    "medium": (COLORS["orange"], COLORS["orange_light"], COLORS["orange_border"]),
    "low": (COLORS["yellow"], COLORS["yellow_light"], COLORS["yellow_border"]),
}

# ─────────────────────────────────────────────────────────
# Typography
# ─────────────────────────────────────────────────────────
FONTS = {
    "family": "'Inter', sans-serif",
    "mono": "'JetBrains Mono', monospace",
}

FONT_SIZES = {
    "xs": "9px",
    "sm": "10px",
    "base": "12px",
    "md": "13px",
    "lg": "14px",
    "xl": "16px",
    "2xl": "18px",
    "3xl": "20px",
    "4xl": "24px",
    "5xl": "26px",
}

FONT_WEIGHTS = {
    "normal": 400,
    "medium": 500,
    "semibold": 600,
    "bold": 700,
    "extrabold": 800,
    "black": 900,
}

# ─────────────────────────────────────────────────────────
# Spacing
# ─────────────────────────────────────────────────────────
SPACING = {
    "xs": "2px",
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "xl": "16px",
    "2xl": "20px",
    "3xl": "24px",
    "4xl": "28px",
    "5xl": "32px",
}

BORDER_RADIUS = {
    "sm": "8px",
    "md": "10px",
    "lg": "12px",
    "xl": "14px",
    "full": "9999px",
}

# ─────────────────────────────────────────────────────────
# Reusable Style Snippets
# ─────────────────────────────────────────────────────────
def card_style(bg_color=None, border_color=None, padding="16px 18px", margin="0 0 14px 0"):
    """Generate card container style"""
    bg = bg_color or COLORS["bg_card"]
    border = border_color or COLORS["border_light"]
    return (
        f"background:{bg};"
        f"border:1px solid {border};"
        f"border-radius:{BORDER_RADIUS['xl']};"
        f"padding:{padding};"
        f"margin:{margin}"
    )

def chip_style(bg_color, border_color, text_color, padding="3px 10px"):
    """Generate chip badge style"""
    return (
        f"display:inline-flex;"
        f"font-size:{FONT_SIZES['sm']};"
        f"font-weight:{FONT_WEIGHTS['semibold']};"
        f"padding:{padding};"
        f"border-radius:{BORDER_RADIUS['full']};"
        f"background:{bg_color};"
        f"border:1px solid {border_color};"
        f"color:{text_color};"
        f"margin:{SPACING['sm']}"
    )

def button_style(bg_color=None, text_color=None, hover_shadow=True):
    """Generate button style"""
    bg = bg_color or f"linear-gradient(135deg,{COLORS['teal']},{COLORS['teal']})"
    text = text_color or COLORS["bg_primary"]
    shadow = f"; box-shadow:0 8px 28px rgba(96,211,191,0.35)" if hover_shadow else ""
    return (
        f"background:{bg};"
        f"color:{text};"
        f"font-weight:{FONT_WEIGHTS['extrabold']};"
        f"border:none;"
        f"border-radius:{BORDER_RADIUS['md']};"
        f"padding:11px 0;"
        f"font-size:{FONT_SIZES['md']};"
        f"transition:all 0.2s;"
        f"font-family:{FONTS['family']}{shadow}"
    )

def input_style(focus_color=COLORS["teal_focus"]):
    """Generate input field style"""
    return (
        f"background:{COLORS['bg_card']};"
        f"border:1px solid {COLORS['border_light']};"
        f"border-radius:{BORDER_RADIUS['sm']};"
        f"color:{COLORS['text_primary']};"
        f"font-family:{FONTS['family']};"
        f"font-size:{FONT_SIZES['md']}"
    )

def text_style(size="md", color="primary", weight="normal", align="left"):
    """Generate text style"""
    font_size = FONT_SIZES.get(size, FONT_SIZES["md"])
    text_color = COLORS[f"text_{color}"] if color in ["primary", "secondary", "tertiary"] else color
    font_weight = FONT_WEIGHTS.get(weight, FONT_WEIGHTS["normal"])
    return (
        f"font-size:{font_size};"
        f"color:{text_color};"
        f"font-weight:{font_weight};"
        f"text-align:{align};"
        f"font-family:{FONTS['family']}"
    )

# ─────────────────────────────────────────────────────────
# Supported Languages
# ─────────────────────────────────────────────────────────
LANGUAGES = {
    "en": {"name": "English", "native": "English", "icon": "🇬🇧"},
    "hi": {"name": "Hindi", "native": "हिन्दी", "icon": "🇮🇳"},
    "ta": {"name": "Tamil", "native": "தமிழ்", "icon": "🇮🇳"},
    "te": {"name": "Telugu", "native": "తెలుగు", "icon": "🇮🇳"},
    "bn": {"name": "Bengali", "native": "বাংলা", "icon": "🇧🇩"},
    "mr": {"name": "Marathi", "native": "मराठी", "icon": "🇮🇳"},
    "es": {"name": "Spanish", "native": "Español", "icon": "🇪🇸"},
    "fr": {"name": "French", "native": "Français", "icon": "🇫🇷"},
    "de": {"name": "German", "native": "Deutsch", "icon": "🇩🇪"},
}

# ─────────────────────────────────────────────────────────
# Global CSS Stylesheet
# ─────────────────────────────────────────────────────────
GLOBAL_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, .stApp {{
    background:{COLORS['bg_primary']} !important;
    color:{COLORS['text_primary']} !important;
    font-family:{FONTS['family']} !important;
}}

/* Sidebar */
[data-testid="stSidebar"] {{
    background:{COLORS['bg_secondary']} !important;
    border-right:1px solid {COLORS['border_light']} !important;
}}

[data-testid="stSidebar"] > div:first-child {{
    padding:0 !important;
}}

[data-testid="stSidebarNav"] {{
    display:none !important;
}}

/* Main container */
.main .block-container {{
    padding:0 !important;
    max-width:100% !important;
}}

section[data-testid="stMain"] > div {{
    padding-top:0 !important;
}}

/* Input fields */
.stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox>div>div {{
    background:{COLORS['bg_card']} !important;
    border:1px solid {COLORS['border_light']} !important;
    border-radius:{BORDER_RADIUS['sm']} !important;
    color:{COLORS['text_primary']} !important;
    font-family:{FONTS['family']} !important;
    font-size:{FONT_SIZES['md']} !important;
}}

.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
    border-color:{COLORS['teal_focus']} !important;
    box-shadow:0 0 0 3px {COLORS['teal_focus']} !important;
}}

/* Labels */
label, .stLabel, .stCheckbox label, .stRadio label {{
    color:{COLORS['text_secondary']} !important;
    font-size:{FONT_SIZES['sm']} !important;
    font-weight:{FONT_WEIGHTS['semibold']} !important;
}}

/* Buttons */
.stButton>button {{
    background:linear-gradient(135deg,{COLORS['teal']},{COLORS['teal']}) !important;
    color:{COLORS['bg_primary']} !important;
    font-weight:{FONT_WEIGHTS['extrabold']} !important;
    border:none !important;
    border-radius:{BORDER_RADIUS['md']} !important;
    padding:11px 0 !important;
    font-size:{FONT_SIZES['md']} !important;
    transition:all 0.2s !important;
    font-family:{FONTS['family']} !important;
}}

.stButton>button:hover {{
    box-shadow:0 8px 28px rgba(96,211,191,0.35) !important;
    transform:translateY(-1px) !important;
}}

.stButton>button:disabled {{
    opacity:0.4 !important;
    transform:none !important;
}}

/* Metrics */
[data-testid="stMetric"] {{
    background:{COLORS['bg_card']} !important;
    border:1px solid {COLORS['border_light']} !important;
    border-radius:{BORDER_RADIUS['lg']} !important;
    padding:16px !important;
}}

[data-testid="stMetric"] label {{
    color:{COLORS['text_tertiary']} !important;
    font-size:{FONT_SIZES['xs']} !important;
    text-transform:uppercase !important;
    letter-spacing:1.2px !important;
    font-weight:{FONT_WEIGHTS['bold']} !important;
}}

[data-testid="stMetricValue"] {{
    color:{COLORS['teal']} !important;
    font-weight:{FONT_WEIGHTS['black']} !important;
    font-size:{FONT_SIZES['4xl']} !important;
}}

/* Expanders */
.streamlit-expanderHeader {{
    background:{COLORS['bg_card']} !important;
    border:1px solid {COLORS['border_light']} !important;
    border-radius:{BORDER_RADIUS['md']} !important;
    color:{COLORS['text_primary']} !important;
    font-weight:{FONT_WEIGHTS['bold']} !important;
    font-size:{FONT_SIZES['md']} !important;
}}

details[open] .streamlit-expanderHeader {{
    border-radius:{BORDER_RADIUS['md']} {BORDER_RADIUS['md']} 0 0 !important;
}}

.streamlit-expanderContent {{
    background:{COLORS['bg_card_dark']} !important;
    border:1px solid {COLORS['border_lightest']} !important;
    border-top:none !important;
    border-radius:0 0 {BORDER_RADIUS['md']} {BORDER_RADIUS['md']} !important;
}}

/* Misc */
hr {{
    border-color:{COLORS['border_light']} !important;
    margin:8px 0 !important;
}}

::placeholder {{
    color:{COLORS['text_tertiary']} !important;
}}

::-webkit-scrollbar {{
    width:4px;
}}

::-webkit-scrollbar-thumb {{
    background:rgba(96,211,191,0.25);
    border-radius:2px;
}}
</style>
"""
