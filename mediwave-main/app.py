"""
MediWeave — AI-Powered Multilingual Telehealth Decision Engine
Streamlit Multi-Page Sidebar Navigation App
"""

import streamlit as st
import requests
import uuid

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="MediWeave",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = "http://localhost:8000"

SYMPTOMS = [
    ("fever",               "🌡️", "Fever"),
    ("cough",               "😷", "Cough"),
    ("headache",            "🤕", "Headache"),
    ("fatigue",             "😴", "Fatigue"),
    ("nausea",              "🤢", "Nausea"),
    ("vomiting",            "🤮", "Vomiting"),
    ("diarrhea",            "💧", "Diarrhea"),
    ("chest pain",          "💔", "Chest Pain"),
    ("shortness of breath", "😮‍💨", "Shortness of Breath"),
    ("dizziness",           "😵", "Dizziness"),
    ("sore throat",         "🤒", "Sore Throat"),
    ("runny nose",          "🤧", "Runny Nose"),
    ("body ache",           "🦴", "Body Ache"),
    ("rash",                "🔴", "Rash"),
    ("loss of smell",       "👃", "Loss of Smell"),
]

NAV_PAGES = [
    ("home",       "🏠", "Dashboard"),
    ("intake",     "👤", "Patient Intake"),
    ("summary",    "📋", "Summary"),
    ("triage",     "⚖️",  "Triage"),
    ("safety",     "🛡️",  "Safety"),
    ("treatment",  "💊", "Treatment"),
    ("patterns",   "🔬", "Patterns"),
    ("intel",      "📊", "Intelligence"),
    ("followup",   "❓", "Follow-up"),
    ("trace",      "🔩", "Trace"),
]

RESULT_PAGES = {"summary","triage","safety","treatment","patterns","intel","followup","trace"}

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("page","intake"), ("result",None), ("error",None)]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');

html,body,.stApp { background:#05080f !important; color:#f0f6ff !important; font-family:'Inter',sans-serif !important; }

/* hide default sidebar content padding */
[data-testid="stSidebar"] { background:#080e18 !important; border-right:1px solid rgba(255,255,255,0.07) !important; min-width:230px !important; max-width:230px !important; }
[data-testid="stSidebar"] > div:first-child { padding:0 !important; }

/* remove all default padding in main */
.main .block-container { padding:0 !important; max-width:100% !important; }
section[data-testid="stMain"] > div { padding-top:0 !important; }

/* Global inputs */
.stTextInput input,.stNumberInput input,.stTextArea textarea,.stSelectbox>div>div {
  background:rgba(255,255,255,0.04) !important; border:1px solid rgba(255,255,255,0.09) !important;
  border-radius:9px !important; color:#f0f6ff !important; font-family:'Inter',sans-serif !important; font-size:13px !important;
}
.stTextInput input::placeholder,.stNumberInput input::placeholder,.stTextArea textarea::placeholder {
  color:#8ea5bf !important;
}
/* Force text visibility in ALL input fields - BLACK text for entered values */
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea > div > div > textarea,
input[type="text"],
input[type="number"],
textarea {
  color:#000000 !important;
}
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus {
  border-color:rgba(96,211,191,0.45) !important; box-shadow:0 0 0 3px rgba(96,211,191,0.08) !important;
}
label,.stLabel,.stCheckbox label,.stRadio label { color:#8ea5bf !important; font-size:11px !important; font-weight:600 !important; }

/* stButton */
.stButton>button { background:linear-gradient(135deg,#60d3bf,#38bdf8) !important; color:#05080f !important;
  font-weight:800 !important; border:none !important; border-radius:10px !important;
  padding:11px 0 !important; font-size:13px !important; transition:all .2s !important; font-family:'Inter',sans-serif !important; }
.stButton>button:hover { box-shadow:0 8px 28px rgba(96,211,191,0.35) !important; transform:translateY(-1px) !important; }
.stButton>button:disabled { opacity:.4 !important; transform:none !important; }

/* secondary button */
.stButton.secondary>button { background:rgba(255,255,255,0.05) !important; color:#8ea5bf !important; font-weight:600 !important; border:1px solid rgba(255,255,255,0.09) !important; }
.stButton.secondary>button:hover { background:rgba(255,255,255,0.09) !important; color:#f0f6ff !important; }

/* Metrics */
[data-testid="stMetric"] { background:rgba(255,255,255,0.035) !important; border:1px solid rgba(255,255,255,0.07) !important;
  border-radius:14px !important; padding:16px !important; }
[data-testid="stMetric"] label { color:#4d6680 !important; font-size:10px !important;
  text-transform:uppercase !important; letter-spacing:1.2px !important; font-weight:700 !important; }
[data-testid="stMetricValue"] { color:#60d3bf !important; font-weight:800 !important; font-size:26px !important; }

/* Expanders */
.streamlit-expanderHeader { background:rgba(255,255,255,0.035) !important; border:1px solid rgba(255,255,255,0.07) !important;
  border-radius:12px !important; color:#f0f6ff !important; font-weight:700 !important; font-size:13px !important; }
details[open] .streamlit-expanderHeader { border-radius:12px 12px 0 0 !important; }
.streamlit-expanderContent { background:rgba(255,255,255,0.02) !important; border:1px solid rgba(255,255,255,0.05) !important;
  border-top:none !important; border-radius:0 0 12px 12px !important; }

hr { border-color:rgba(255,255,255,0.06) !important; margin:8px 0 !important; }
::placeholder { color:#4d6680 !important; }
::-webkit-scrollbar { width:4px; }
::-webkit-scrollbar-thumb { background:rgba(96,211,191,0.25); border-radius:2px; }

</style>
""", unsafe_allow_html=True)

# ── Utility functions ──────────────────────────────────────────────────────────
def pct(v):
    try: return round(float(v) * 100)
    except: return 0

def chip(text, color="teal"):
    P = {
        "teal":   ("rgba(96,211,191,0.12)",  "rgba(96,211,191,0.28)",  "#60d3bf"),
        "red":    ("rgba(248,113,113,0.1)",   "rgba(248,113,113,0.3)",  "#f87171"),
        "orange": ("rgba(251,146,60,0.1)",    "rgba(251,146,60,0.28)",  "#fb923c"),
        "purple": ("rgba(192,132,252,0.1)",   "rgba(192,132,252,0.28)", "#c084fc"),
        "yellow": ("rgba(250,204,21,0.08)",   "rgba(250,204,21,0.28)",  "#facc15"),
        "green":  ("rgba(74,222,128,0.08)",   "rgba(74,222,128,0.25)",  "#4ade80"),
    }
    bg,bdr,clr = P.get(color, P["teal"])
    return f'<span style="display:inline-flex;font-size:11px;font-weight:600;padding:3px 10px;border-radius:9999px;background:{bg};border:1px solid {bdr};color:{clr};margin:2px">{text}</span>'

def chips(items, color="teal"):
    if not items: return '<span style="color:#4d6680;font-size:12px">—</span>'
    return "".join(chip(str(i).replace("_"," "), color) for i in items)

def card_open(title, icon, badge=None, badge_col="teal"):
    P = {"teal":("rgba(96,211,191,0.12)","rgba(96,211,191,0.28)","#60d3bf"),
         "red":("rgba(248,113,113,0.1)","rgba(248,113,113,0.28)","#f87171"),
         "orange":("rgba(251,146,60,0.1)","rgba(251,146,60,0.28)","#fb923c"),
         "purple":("rgba(192,132,252,0.1)","rgba(192,132,252,0.28)","#c084fc"),
         "green":("rgba(74,222,128,0.08)","rgba(74,222,128,0.25)","#4ade80")}
    bg,bdr,clr = P.get(badge_col, P["teal"])
    badge_html = f'<span style="margin-left:auto;font-size:10px;font-weight:700;padding:2px 10px;background:{bg};border:1px solid {bdr};border-radius:9999px;color:{clr}">{badge}</span>' if badge else ""
    return f'<div style="background:rgba(255,255,255,0.032);border:1px solid rgba(255,255,255,0.07);border-radius:16px;margin-bottom:14px;overflow:hidden"><div style="display:flex;align-items:center;gap:10px;padding:13px 18px;border-bottom:1px solid rgba(255,255,255,0.06)"><span style="font-size:17px">{icon}</span><span style="font-size:13px;font-weight:700;color:#f0f6ff">{title}</span>{badge_html}</div><div style="padding:16px 18px">'

CARD_CLOSE = "</div></div>"

def risk_palette(risk):
    m = {
        "emergency": ("#f87171","rgba(248,113,113,0.1)","rgba(248,113,113,0.35)"),
        "emergent":  ("#f87171","rgba(248,113,113,0.1)","rgba(248,113,113,0.35)"),
        "urgent":    ("#fb923c","rgba(251,146,60,0.08)","rgba(251,146,60,0.35)"),
        "monitor":   ("#facc15","rgba(250,204,21,0.06)","rgba(250,204,21,0.3)"),
        "routine":   ("#4ade80","rgba(74,222,128,0.06)","rgba(74,222,128,0.28)"),
        "self-care": ("#60d3bf","rgba(96,211,191,0.06)","rgba(96,211,191,0.25)"),
    }
    return m.get(risk.lower().replace(" ","-"), m["routine"])

def parse_list(s):
    return [x.strip() for x in s.split(",") if x.strip()] if s else []

def go(page):
    st.session_state.page = page
    st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR — Navigation
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    # Logo
    st.markdown("""
    <div style="padding:24px 20px 16px">
      <div style="display:flex;align-items:center;gap:11px;margin-bottom:20px">
        <div style="width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#60d3bf,#38bdf8);display:flex;align-items:center;justify-content:center;font-size:19px;flex-shrink:0">🩺</div>
        <div>
          <div style="font-size:18px;font-weight:900;background:linear-gradient(135deg,#60d3bf,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1">MediWeave</div>
          <div style="font-size:10px;color:#4d6680;font-weight:500;margin-top:1px">AI Telehealth Engine</div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:7px;padding:7px 12px;background:rgba(74,222,128,0.07);border:1px solid rgba(74,222,128,0.18);border-radius:9999px;font-size:12px;color:#4ade80;font-weight:600;width:fit-content">
        <span style="width:7px;height:7px;border-radius:50%;background:#4ade80"></span> API Online
      </div>
    </div>
    <div style="height:1px;background:rgba(255,255,255,0.06);margin:0 12px 12px"></div>
    """, unsafe_allow_html=True)

    has_result = st.session_state.result is not None

    # Style modifications to make radio buttons look like a menu
    st.markdown("""
    <style>
    /* Radio menu styling */
    [data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-child { display: none !important; } /* Hide radio circles */
    [data-testid="stSidebar"] [data-testid="stRadio"] .st-ea { background: transparent !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 10px 14px; margin-bottom: 2px;
        background: transparent; border-radius: 8px; border: 1px solid transparent;
        cursor: pointer; transition: all 0.2s ease;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.05); color: #f0f6ff;
    }
    [data-testid="stSidebar"] [aria-checked="true"] {
        background: rgba(96,211,191,0.1) !important;
        border: 1px solid rgba(96,211,191,0.25) !important;
    }
    [data-testid="stSidebar"] [aria-checked="true"] p {
        color: #60d3bf !important; font-weight: 700 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    nav_options = []
    
    # Base options
    nav_options.append(("home", "🏠 Dashboard"))
    nav_options.append(("intake", "👤 Patient Intake"))
    
    if has_result:
        data = st.session_state.result or {}
        
        # Add badge info directly into text labels
        badges = {}
        saf_alerts = len((data.get("safety") or {}).get("alerts", []))
        pat_alerts = len((data.get("patterns") or {}).get("patterns", []))
        q_alerts = len((data.get("followup") or {}).get("questions", []))
        
        if saf_alerts: badges["safety"] = f" ({saf_alerts})"
        if pat_alerts: badges["patterns"] = f" ({pat_alerts})"
        if q_alerts: badges["followup"] = f" ({q_alerts})"
        
        nav_options.extend([
            ("summary",    "📋 Summary"),
            ("triage",     "⚖️ Triage"),
            ("safety",     f"🛡️ Safety{badges.get('safety', '')}"),
            ("treatment",  "💊 Treatment"),
            ("patterns",   f"🔬 Patterns{badges.get('patterns', '')}"),
            ("intel",      "📊 Intelligence"),
            ("followup",   f"❓ Follow-up{badges.get('followup', '')}"),
            ("trace",      "🔩 Trace")
        ])

    st.markdown('<div style="padding:4px 20px 6px"><span style="font-size:9px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:#4d6680">Navigation</span></div>', unsafe_allow_html=True)

    # Use radio for routing - improved clickability
    nav_map = {key: label for key, label in nav_options}
    current_key = st.session_state.page
    
    # If the current page isn't in options (e.g. results cleared), default to intake
    if current_key not in nav_map:
        current_key = "intake"
    
    try:
        selected_label = st.radio(
            "Navigation",
            options=list(nav_map.values()),
            index=list(nav_map.values()).index(nav_map[current_key]),
            label_visibility="collapsed",
            key="nav_radio"
        )

        # Update session state based on reverse lookup
        for key, label in nav_map.items():
            if label == selected_label:
                st.session_state.page = key
                break
    except (ValueError, KeyError):
        st.session_state.page = "intake"

    # Footer
    st.markdown("""
    <div style="position:absolute;bottom:0;left:0;right:0;padding:14px 20px;border-top:1px solid rgba(255,255,255,0.06)">
      <div style="font-size:10px;color:#4d6680;line-height:1.6">⚕ MediWeave v3.0<br><span style="opacity:.6">Research prototype · Not for clinical use</span></div>
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE FOR FORM PERSISTENCE
# ══════════════════════════════════════════════════════════════════════════════
if "form_data" not in st.session_state:
    st.session_state.form_data = {
        "patient_name": "", "age": None, "gender": "male", "duration_days": None, "language": "en",
        "severity": "medium", "symptoms": [], "raw_text": "",
        "conditions_raw": "", "medications_raw": "", "allergies_raw": "",
        "modality_preferences": ["allopathy", "ayurveda"]
    }

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE HEADER (shown on all pages)
# ══════════════════════════════════════════════════════════════════════════════
current = st.session_state.page
page_meta = {p[0]: (p[1], p[2]) for p in NAV_PAGES}
p_icon, p_label = page_meta.get(current, ("🩺","MediWeave Clinical Engine"))

# Professional Clinical Header (Non-flashy AI style)
st.markdown(f"""
<div style="display:flex;align-items:center;gap:14px;padding:16px 32px;border-bottom:1px solid rgba(255,255,255,0.07);background:rgba(8,14,24,0.95)">
  <span style="font-size:20px;color:#8ea5bf">{p_icon}</span>
  <span style="font-size:16px;font-weight:600;color:#f0f6ff;letter-spacing:0.5px;text-transform:uppercase">{p_label}</span>
  <span style="flex:1"></span>
  <span style="font-size:11px;color:#4d6680;font-weight:500;letter-spacing:0.5px">MEDIWEAVE · CLINICAL DECISION SUPPORT SYSTEM</span>
</div>
""", unsafe_allow_html=True)

pad = '<div style="padding:28px 32px">'
end = "</div>"

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: PATIENT INTAKE
# ══════════════════════════════════════════════════════════════════════════════
if current == "intake":
    fd = st.session_state.form_data
    
    st.markdown(pad, unsafe_allow_html=True)
    st.markdown('<div style="font-size:14px;color:#8ea5bf;margin-bottom:28px;font-weight:500">Please enter patient clinical data below to initiate the triage evaluation pipeline.</div>', unsafe_allow_html=True)

    # ── Demographics ─────────────────────────────────────────────────────────
    st.markdown(card_open("Demographics", "👤"), unsafe_allow_html=True)
    
    # First row: Patient Name
    st.markdown('<div style="margin-bottom:12px"><label style="color:#8ea5bf;font-size:11px;font-weight:600;">Patient Name *</label></div>', unsafe_allow_html=True)
    patient_name = st.text_input("patient_name_input", value=fd["patient_name"], placeholder="e.g. John Doe", label_visibility="collapsed")
    
    # Second row: Age, Gender, Duration
    age_col, gender_col, duration_col = st.columns(3)
    with age_col:
        age = st.number_input("Age *", 0, 120, value=fd["age"], placeholder="e.g. 45")
    with gender_col:
        gender = st.selectbox("Gender *", ["male","female","other"], index=["male","female","other"].index(fd["gender"]))
    with duration_col:
        duration_days = st.number_input("Duration (days) *", 0, 3650, value=fd["duration_days"], placeholder="e.g. 3")
    
    # Third row: Language
    language = st.selectbox("Language", ["en","hi","es","fr","de"], index=["en","hi","es","fr","de"].index(fd["language"]),
         format_func=lambda x:{"en":"English","hi":"Hindi","es":"Spanish","fr":"French","de":"German"}[x])
    st.markdown(CARD_CLOSE, unsafe_allow_html=True)

    # ── Severity ──────────────────────────────────────────────────────────────
    st.markdown(card_open("Severity Level", "🎚️"), unsafe_allow_html=True)
    severity = st.radio("Severity", ["low","medium","high"], index=["low","medium","high"].index(fd["severity"]), horizontal=True,
        format_func=lambda x:{"low":"🟢 Low","medium":"🟡 Medium","high":"🔴 High"}[x],
        label_visibility="collapsed")
    st.markdown(CARD_CLOSE, unsafe_allow_html=True)

    # ── Symptoms ──────────────────────────────────────────────────────────────
    selected_symptoms = []
    st.markdown('<div style="background:rgba(255,255,255,0.032);border:1px solid rgba(255,255,255,0.07);border-radius:16px;margin-bottom:14px;overflow:hidden"><div style="display:flex;align-items:center;gap:10px;padding:13px 18px;border-bottom:1px solid rgba(255,255,255,0.06)"><span style="font-size:17px;color:#8ea5bf">🩹</span><span style="font-size:13px;font-weight:700;color:#f0f6ff">Symptoms</span></div><div style="padding:16px 18px">', unsafe_allow_html=True)
    sym_cols = st.columns(5)
    for i, (sid, icon, label) in enumerate(SYMPTOMS):
        with sym_cols[i % 5]:
            is_checked = sid in fd["symptoms"]
            if st.checkbox(f"{label}", value=is_checked, key=f"sym_{sid}"):
                selected_symptoms.append(sid)
    st.markdown(CARD_CLOSE, unsafe_allow_html=True)
    sel_count = len(selected_symptoms)
    st.markdown(f'<div style="font-size:12px;color:{"#60d3bf" if sel_count>0 else "#4d6680"};margin:-10px 0 14px;font-weight:600">{"✓ " + str(sel_count) + " symptom(s) selected" if sel_count else "⚠ Select at least 1 symptom"}</div>', unsafe_allow_html=True)

    # ── Free-text ─────────────────────────────────────────────────────────────
    st.markdown(card_open("Clinical Notes", "💬", badge="Optional"), unsafe_allow_html=True)
    raw_text = st.text_area("Notes", value=fd["raw_text"], placeholder="Enter additional clinical notes or symptoms description...", height=100, label_visibility="collapsed")
    st.markdown(CARD_CLOSE, unsafe_allow_html=True)

    # ── Medical History ───────────────────────────────────────────────────────
    st.markdown(card_open("Medical History", "📋", badge="Optional"), unsafe_allow_html=True)
    mh1, mh2, mh3 = st.columns(3)
    with mh1:
        conditions_raw = st.text_input("Existing Conditions", value=fd["conditions_raw"], placeholder="e.g. hypertension, diabetes")
    with mh2:
        medications_raw = st.text_input("Current Medications", value=fd["medications_raw"], placeholder="e.g. aspirin, metformin")
    with mh3:
        allergies_raw = st.text_input("Known Allergies", value=fd["allergies_raw"], placeholder="e.g. penicillin, sulfa")
    st.markdown(CARD_CLOSE, unsafe_allow_html=True)

    # ── Integrative Modality Preferences ──────────────────────────────────────
    st.markdown(card_open("Integrative Modality Preferences", "🌐"), unsafe_allow_html=True)
    modality_opts = ["allopathy", "ayurveda", "homeopathy", "home-remedial"]
    modality_preferences = st.multiselect("Requested Systems of Medicine *", modality_opts, default=fd.get("modality_preferences", ["allopathy"]), format_func=lambda x: x.replace("-"," ").title())
    st.markdown(CARD_CLOSE, unsafe_allow_html=True)

    # Update session state with current values
    st.session_state.form_data = {
        "patient_name": patient_name, "age": age, "gender": gender, "duration_days": duration_days, "language": language,
        "severity": severity, "symptoms": selected_symptoms, "raw_text": raw_text,
        "conditions_raw": conditions_raw, "medications_raw": medications_raw, "allergies_raw": allergies_raw,
        "modality_preferences": modality_preferences
    }

    existing_conditions = parse_list(conditions_raw)
    medications         = parse_list(medications_raw)
    allergies_list      = parse_list(allergies_raw)
    can_submit = bool(selected_symptoms) and patient_name.strip() and (age is not None) and (duration_days is not None)

    # ── Submit ────────────────────────────────────────────────────────────────
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    if not can_submit:
        st.markdown('<div style="padding:10px 16px;background:rgba(250,204,21,0.06);border:1px solid rgba(250,204,21,0.18);border-radius:10px;font-size:12px;color:#facc15;margin-bottom:14px;font-weight:600">⚠ Validation: Please fill in Patient Name, Age, Duration, and select at least 1 symptom to proceed.</div>', unsafe_allow_html=True)

    btn_col, _, _ = st.columns([2, 5, 1])
    with btn_col:
        analyze_clicked = st.button("RUN CLINICAL EVALUATION", disabled=not can_submit, use_container_width=True)

    if analyze_clicked and can_submit:
        patient_hash = f"p_{uuid.uuid4().hex[:5]}"
        payload = {
            "patient_hash": patient_hash,
            "age": int(age), "gender": gender,
            "symptoms": [s.replace("_"," ") for s in selected_symptoms],
            "duration_days": int(duration_days), "severity": severity,
            "existing_conditions": existing_conditions,
            "medications": medications, "allergies": allergies_list,
            "modality_preferences": modality_preferences,
            "language": language,
        }
        if raw_text.strip():
            payload["raw_text"] = raw_text.strip()

        with st.spinner("Processing clinical data…"):
            try:
                resp = requests.post(f"{API_URL}/analyze", json=payload, timeout=60)
                resp.raise_for_status()
                st.session_state.result = resp.json()
                st.session_state.error  = None
                go("summary")
            except requests.exceptions.ConnectionError:
                st.session_state.error  = "Cannot connect to clinical service (API unreachable)."
                st.session_state.result = None
            except Exception as e:
                st.session_state.error  = str(e)
                st.session_state.result = None

    if st.session_state.error:
        st.error(f"⚠ System Error: {st.session_state.error}")

    st.markdown(end, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  RESULT PAGES
# ══════════════════════════════════════════════════════════════════════════════
elif current in RESULT_PAGES:
    if not st.session_state.result:
        st.markdown(pad, unsafe_allow_html=True)
        st.warning("No analysis results yet — go to **Patient Intake** and run an analysis first.")
        if st.button("👤 Go to Patient Intake"):
            go("intake")
        st.markdown(end, unsafe_allow_html=True)
    else:
        data       = st.session_state.result
        triage     = data.get("triage", {}) or {}
        treatments = data.get("treatments")
        safety     = data.get("safety") or {}
        patterns   = data.get("patterns", {}) or {}
        uncertainty= data.get("uncertainty", {}) or {}
        fusion     = data.get("fusion", {}) or {}
        followup   = data.get("followup")
        trace      = data.get("trace", {}) or {}
        firewall   = data.get("firewall", {}) or {}
        translated = data.get("translated_output", "")
        reasoning  = triage.get("reasoning", {}) or {}

        risk_level = str(triage.get("risk_level","routine")).lower().replace(" ","-")
        confidence = triage.get("confidence", 0)
        clr, bg, bdr = risk_palette(risk_level)
        conf_pct = pct(confidence)
        triage_text = (reasoning.get("triage_reasoning") or ["Triage complete"])[0]

        # Risk banner (shown on all result pages)
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:16px;padding:14px 32px;border-bottom:1px solid rgba(255,255,255,0.06);background:{bg}">
          <span style="padding:5px 14px;border-radius:9999px;font-size:11px;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;color:{clr};border:1px solid {bdr};background:rgba(0,0,0,0.2)">{risk_level.replace("-"," ")}</span>
          <div style="flex:1;font-size:13px;color:#8ea5bf;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{triage_text}</div>
          <div style="text-align:right;flex-shrink:0">
            <div style="font-size:10px;color:#4d6680;font-weight:600;text-transform:uppercase;letter-spacing:1px">Confidence</div>
            <div style="font-size:24px;font-weight:900;color:{clr};line-height:1">{conf_pct}%</div>
          </div>
        </div>""", unsafe_allow_html=True)

        st.markdown(pad, unsafe_allow_html=True)

        # ════ SUMMARY ═════════════════════════════════════════════════════════
        if current == "summary":
            if safety:
                n = len(safety.get("alerts",[]))
                if safety.get("is_safe"): st.success("✓ Safety validation passed — no conflicts detected")
                else: st.error(f"⚠ {n} safety issue(s) detected — see Safety page in sidebar")

            st.markdown(card_open("Clinical Summary", "📋", badge=(triage.get("normalized",{}) or {}).get("language","en").upper()), unsafe_allow_html=True)
            translated_html = translated.replace('\n', '<br>')
            st.markdown(f'<div style="font-size:13px;line-height:1.7;color:#8ea5bf;">{translated_html}</div>', unsafe_allow_html=True)
            st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            norm_syms = (triage.get("normalized") or {}).get("symptom_names", [])
            if norm_syms:
                sym_names = []
                for s in norm_syms:
                    match = next((lbl for sid,_,lbl in SYMPTOMS if sid==s), s.replace("_"," "))
                    sym_names.append(match)
                st.markdown(card_open("Detected Symptoms", "🎯", badge=str(len(norm_syms))), unsafe_allow_html=True)
                st.markdown(chips(norm_syms, "teal"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            diffs = triage.get("differentials") or {}
            if diffs.get("diagnoses"):
                st.markdown(card_open("Differential Diagnoses", "🧬", badge=str(len(diffs["diagnoses"])), badge_col="purple"), unsafe_allow_html=True)
                for i, d in enumerate(diffs["diagnoses"]):
                    pv = pct(d.get("prob",0))
                    bar = ["#60d3bf","#c084fc","#4d6680"][min(i,2)]
                    st.markdown(f'<div style="margin-bottom:10px"><div style="display:flex;justify-content:space-between;font-size:13px;font-weight:600;margin-bottom:4px"><span style="color:#f0f6ff">{i+1}. {d.get("name","")}</span><span style="color:{bar}">{pv}%</span></div><div style="height:4px;background:rgba(255,255,255,0.06);border-radius:2px"><div style="height:100%;width:{pv}%;background:{bar};border-radius:2px"></div></div></div>', unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

        # ════ TRIAGE ══════════════════════════════════════════════════════════
        elif current == "triage":
            c1,c2,c3 = st.columns(3)
            c1.metric("Ensemble Score", f"{pct(reasoning.get('ensemble_score',0))}%")
            c2.metric("Uncertainty",    f"{pct(reasoning.get('uncertainty_score', uncertainty.get('uncertainty_score',0)))}%")
            c3.metric("Completeness",   f"{pct(reasoning.get('data_completeness', uncertainty.get('data_completeness',0)))}%")
            st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)

            feats = reasoning.get("features_detected",[])
            if feats:
                st.markdown(card_open("Features Detected","🔍",badge=str(len(feats))), unsafe_allow_html=True)
                st.markdown(chips(feats,"teal"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            rules = reasoning.get("rules_triggered",[])
            if rules:
                st.markdown(card_open("Rules Triggered","⚡",badge=str(len(rules)),badge_col="red"), unsafe_allow_html=True)
                st.markdown(chips(rules,"red"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            domains = reasoning.get("risk_domains",[])
            if domains:
                st.markdown(card_open("Risk Domains","🏥"), unsafe_allow_html=True)
                st.markdown(chips(domains,"orange"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            sr = reasoning.get("safety_rules_triggered",[])
            if sr:
                st.markdown(card_open("Safety Rules Triggered","🛡️",badge_col="red"), unsafe_allow_html=True)
                st.markdown(chips(sr,"red"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            tr_lines = reasoning.get("triage_reasoning",[])
            if tr_lines:
                st.markdown(card_open("Triage Reasoning","🗒️"), unsafe_allow_html=True)
                for i,line in enumerate(tr_lines):
                    st.markdown(f'<div style="display:flex;gap:8px;font-size:13px;color:#8ea5bf;line-height:1.5;margin-bottom:7px"><span style="color:#60d3bf;font-weight:700;flex-shrink:0">{i+1}.</span><span>{line}</span></div>', unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            ml = reasoning.get("ml_signal",{})
            if ml:
                st.markdown(card_open("ML Signal","🤖"), unsafe_allow_html=True)
                mc = st.columns(min(len(ml),4))
                for idx,(k,v) in enumerate(ml.items()):
                    mc[idx%4].metric(k.replace("_"," ").title(), f"{round(float(v)*100,1)}%" if isinstance(v,(int,float)) else str(v))
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

        # ════ SAFETY ══════════════════════════════════════════════════════════
        elif current == "safety":
            if safety.get("is_safe"):
                st.success("✓ All safety checks passed — no drug/herb conflicts detected")
            else:
                alerts = safety.get("alerts",[])
                st.error(f"⚠ {len(alerts)} safety alert(s) detected")
                SEV = {"high":("#f87171","rgba(248,113,113,0.07)","rgba(248,113,113,0.2)"),
                       "medium":("#fb923c","rgba(251,146,60,0.07)","rgba(251,146,60,0.2)"),
                       "low":("#facc15","rgba(250,204,21,0.05)","rgba(250,204,21,0.15)")}
                for alert in alerts:
                    sev = alert.get("severity","medium")
                    aclr,abg,abdr = SEV.get(sev,SEV["medium"])
                    aff = alert.get("affected_systems",[])
                    aff_h = "".join(f'<span style="font-size:10px;padding:1px 7px;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);border-radius:9999px;color:#8ea5bf;margin:2px">{s}</span>' for s in aff)
                    st.markdown(f'<div style="padding:14px 16px;border-radius:14px;background:{abg};border:1px solid {abdr};margin-bottom:10px"><div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.8px;color:{aclr};margin-bottom:5px">{sev} severity</div><div style="font-size:14px;font-weight:700;color:#f0f6ff;margin-bottom:6px">{alert.get("issue","")}</div>{"<div>Affects: "+aff_h+"</div>" if aff else ""}</div>', unsafe_allow_html=True)

            if firewall:
                fw_ok = firewall.get("cleared",False)
                fw2_html = ""
                ev = firewall.get("rules_evaluated",[])
                if ev:
                    fw2_html = '<div style="font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#4d6680;margin:10px 0 6px">Rules Evaluated</div>' + "".join(chip(r,"teal" if fw_ok else "red") for r in ev)
                rule_h = f'<div style="font-size:12px;color:#4d6680;margin:8px 0">Rule: <strong style="color:#8ea5bf">{firewall.get("rule_triggered","")}</strong></div>' if firewall.get("rule_triggered") else ""
                ts = f'<div style="font-size:11px;color:#4d6680;margin-top:8px">{firewall.get("timestamp","")}</div>' if firewall.get("timestamp") else ""
                body = f'<p style="font-size:13px;color:#8ea5bf;line-height:1.7;margin-bottom:8px">{firewall.get("message","")}</p>{rule_h}{fw2_html}{ts}'
                st.markdown(card_open("Safety Firewall","🔒",badge=firewall.get("action",""),badge_col="green" if fw_ok else "red"), unsafe_allow_html=True)
                st.markdown(body, unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

        # ════ TREATMENT ═══════════════════════════════════════════════════════
        elif current == "treatment":
            if not treatments:
                st.warning("No treatment data — firewall redirected this case for emergency care.")
            else:
                tx_tabs = st.tabs(["💊 Allopathy","🌿 Ayurveda","⚗️ Homeopathy"])
                for tx_tab, key in zip(tx_tabs,["allopathy","ayurveda","homeopathy"]):
                    with tx_tab:
                        plan = treatments.get(key,{}) or {}
                        if not plan: st.caption("No plan available."); continue
                        st.markdown(f'<div style="font-size:16px;font-weight:700;color:#f0f6ff;margin:10px 0 16px">{plan.get("diagnosis","")}</div>', unsafe_allow_html=True)
                        for section, items, clr_override in [("Recommendations",plan.get("recommendations",[]),None),("Precautions",plan.get("precautions",[]),None)]:
                            if items:
                                st.markdown(f'<div style="font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#4d6680;margin:12px 0 6px">{section}</div>', unsafe_allow_html=True)
                                for item in items:
                                    st.markdown(f'<div style="display:flex;gap:8px;font-size:12px;color:#8ea5bf;padding:9px 11px;background:rgba(255,255,255,0.025);border:1px solid rgba(255,255,255,0.07);border-radius:8px;line-height:1.5;margin-bottom:5px"><span style="color:#60d3bf;flex-shrink:0">→</span><span>{item}</span></div>', unsafe_allow_html=True)
                        warns = plan.get("warnings",[])
                        if warns:
                            st.markdown('<div style="font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#fb923c;margin:12px 0 6px">⚠ Warnings</div>', unsafe_allow_html=True)
                            for w in warns:
                                st.markdown(f'<div style="display:flex;gap:8px;font-size:12px;color:#fb923c;padding:9px 11px;background:rgba(251,146,60,0.06);border:1px solid rgba(251,146,60,0.18);border-radius:8px;margin-bottom:5px"><span>→</span><span>{w}</span></div>', unsafe_allow_html=True)
                        evs = plan.get("evidence_links",[])
                        if evs:
                            st.markdown('<div style="font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#4d6680;margin:12px 0 6px">📚 Evidence</div>', unsafe_allow_html=True)
                            for ev in evs:
                                mf = chips(ev.get("matched_features",[]),"teal") if ev.get("matched_features") else ""
                                st.markdown(f'<div style="padding:10px 14px;background:rgba(96,211,191,0.05);border:1px solid rgba(96,211,191,0.15);border-radius:12px;margin-bottom:7px"><div style="font-size:12px;font-weight:700;color:#60d3bf;margin-bottom:5px">{ev.get("guideline","")}</div><div style="font-size:11px;color:#4d6680;margin-bottom:6px">Confidence: <strong style="color:#8ea5bf">{round(float(ev.get("confidence",0))*100)}%</strong></div>{mf}</div>', unsafe_allow_html=True)
                        srcs = plan.get("sources",[])
                        if srcs:
                            st.markdown('<div style="font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#4d6680;margin:12px 0 6px">Sources</div>', unsafe_allow_html=True)
                            st.markdown(chips(srcs), unsafe_allow_html=True)

        # ════ PATTERNS ════════════════════════════════════════════════════════
        elif current == "patterns":
            dom = patterns.get("dominant_pattern")
            hsw = float(patterns.get("highest_severity_weight",0))
            if dom or hsw:
                pc1,pc2 = st.columns(2)
                if dom: pc1.markdown(f'<div style="padding:14px 16px;background:rgba(192,132,252,0.08);border:1px solid rgba(192,132,252,0.2);border-radius:14px;margin-bottom:16px"><div style="font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:1.5px;color:#c084fc;margin-bottom:4px">Dominant Pattern</div><div style="font-size:16px;font-weight:700;color:#f0f6ff">{dom}</div></div>', unsafe_allow_html=True)
                if hsw: pc2.markdown(f'<div style="padding:14px 16px;background:rgba(248,113,113,0.07);border:1px solid rgba(248,113,113,0.18);border-radius:14px;margin-bottom:16px"><div style="font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:1.5px;color:#f87171;margin-bottom:4px">Highest Severity</div><div style="font-size:16px;font-weight:700;color:#f87171">{round(hsw*100)}%</div></div>', unsafe_allow_html=True)

            if patterns.get("has_red_flag"): st.error("⚠ Red flag detected — immediate clinical attention required")

            pat_list = patterns.get("patterns",[])
            if pat_list:
                for p in pat_list:
                    sw = float(p.get("severity_weight",0)); is_rf = sw>0.7
                    bg2 = "rgba(248,113,113,0.06)" if is_rf else "rgba(192,132,252,0.05)"
                    bdr2 = "rgba(248,113,113,0.2)" if is_rf else "rgba(192,132,252,0.15)"
                    bar2 = "#f87171" if is_rf else "#60d3bf"
                    sp = round(sw*100)
                    ms_h = chips(p.get("matched_symptoms",[]), "red" if is_rf else "purple")
                    st.markdown(f'<div style="padding:14px 16px;background:{bg2};border:1px solid {bdr2};border-radius:14px;margin-bottom:12px"><div style="font-size:14px;font-weight:700;color:#f0f6ff;margin-bottom:4px">{p.get("name","")}</div><div style="font-size:12px;color:#8ea5bf;margin-bottom:10px;line-height:1.6">{p.get("clinical_note","")}</div><div style="display:flex;justify-content:space-between;font-size:11px;color:#4d6680;margin-bottom:5px"><span>Severity weight</span><span style="font-weight:700;color:{bar2}">{sp}%</span></div><div style="height:4px;background:rgba(255,255,255,0.06);border-radius:2px;overflow:hidden;margin-bottom:10px"><div style="height:100%;width:{sp}%;background:{bar2};border-radius:2px"></div></div>{ms_h}</div>', unsafe_allow_html=True)
            else:
                st.caption("No clinical patterns detected.")

        # ════ INTELLIGENCE ════════════════════════════════════════════════════
        elif current == "intel":
            row1 = st.columns(4)
            row1[0].metric("Uncertainty",  f"{pct(uncertainty.get('uncertainty_score',0))}%")
            row1[1].metric("Completeness", f"{pct(uncertainty.get('data_completeness',0))}%")
            row1[2].metric("Fused Score",  f"{pct(fusion.get('fused_score',0))}%")
            row1[3].metric("RAG Signal",   f"{pct(fusion.get('rag_score',0))}%")
            st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
            row2 = st.columns(3)
            row2[0].metric("Rule Score", f"{pct(fusion.get('rule_score',0))}%")
            row2[1].metric("ML Score",   f"{pct(fusion.get('ml_score',0))}%")
            row2[2].metric("Dominant",   str(fusion.get("dominant_signal","—")))
            st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)

            if fusion.get("fusion_reasoning"):
                st.markdown(card_open("Fusion Reasoning","⚡"), unsafe_allow_html=True)
                st.markdown(f'<p style="font-size:13px;color:#8ea5bf;line-height:1.7">{fusion["fusion_reasoning"]}</p>', unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            uf = uncertainty.get("uncertainty_factors",[])
            if uf:
                st.markdown(card_open("Uncertainty Factors","📉"), unsafe_allow_html=True)
                st.markdown(chips(uf,"yellow"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            cf = uncertainty.get("completeness_factors",[])
            if cf:
                st.markdown(card_open("Completeness Factors","📈"), unsafe_allow_html=True)
                st.markdown(chips(cf,"green"), unsafe_allow_html=True)
                st.markdown(CARD_CLOSE, unsafe_allow_html=True)

            allowed = uncertainty.get("diagnosis_allowed",True)
            st.markdown(f'<div style="padding:12px 16px;background:{"rgba(74,222,128,0.06)" if allowed else "rgba(248,113,113,0.06)"};border:1px solid {"rgba(74,222,128,0.2)" if allowed else "rgba(248,113,113,0.2)"};border-radius:12px;font-size:13px;font-weight:700;color:{"#4ade80" if allowed else "#f87171"}">{"✓ Diagnosis Allowed by Pipeline" if allowed else "✗ Diagnosis Blocked by Pipeline"}</div>', unsafe_allow_html=True)

        # ════ FOLLOW-UP ═══════════════════════════════════════════════════════
        elif current == "followup":
            if followup:
                pri = followup.get("priority","")
                if pri: st.markdown(chip(pri,"purple"), unsafe_allow_html=True)
                if followup.get("reason"):
                    st.markdown(f'<div style="font-size:12px;color:#4d6680;margin:8px 0 16px">{followup["reason"]}</div>', unsafe_allow_html=True)
                for i, q in enumerate(followup.get("questions",[])):
                    st.markdown(f'<div style="display:flex;align-items:flex-start;gap:12px;font-size:14px;color:#8ea5bf;line-height:1.6;padding:14px 16px;background:rgba(255,255,255,0.028);border:1px solid rgba(255,255,255,0.07);border-radius:12px;margin-bottom:8px"><span style="width:26px;height:26px;background:rgba(96,211,191,0.12);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;color:#60d3bf;flex-shrink:0">{i+1}</span><span>{q}</span></div>', unsafe_allow_html=True)
            else:
                st.caption("No follow-up questions — sufficient data provided for complete diagnosis.")

        # ════ TRACE ═══════════════════════════════════════════════════════════
        elif current == "trace":
            if trace:
                items = list(trace.items())
                for i in range(0, len(items), 2):
                    rc = st.columns(2)
                    for j in range(2):
                        if i+j < len(items):
                            k,v = items[i+j]
                            rc[j].markdown(f'<div style="padding:12px 14px;background:rgba(255,255,255,0.025);border:1px solid rgba(255,255,255,0.07);border-radius:12px;margin-bottom:8px"><div style="font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:1.2px;color:#4d6680;margin-bottom:5px">{k.replace("step_","").replace("_"," ")}</div><div style="font-size:12px;color:#8ea5bf;font-family:JetBrains Mono,monospace;word-break:break-all;line-height:1.5">{v}</div></div>', unsafe_allow_html=True)
            else:
                st.caption("No trace data available.")

        st.markdown(end, unsafe_allow_html=True)
