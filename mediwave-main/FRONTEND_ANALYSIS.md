# MediWeave Streamlit Frontend - Comprehensive Analysis Report

**Date**: April 10, 2026  
**Frontend Type**: Streamlit Application (`app.py`)  
**Status**: Production Prototype with Issues

---

## 🔍 EXECUTIVE SUMMARY

The Streamlit frontend (`app.py`) is **functional but has multiple formatting, UX, and multilingual support issues** that need attention:

✅ **Working Well**:
- Page navigation and sidebar routing
- Form data persistence across sessions
- API integration with FastAPI backend
- Rich HTML/CSS styling for dark theme
- Multi-tab result visualization
- Responsive metrics display

❌ **Issues Identified**:
1. **Inconsistent CSS/HTML formatting** - Hardcoded styles scattered throughout
2. **Multilingual support is incomplete** - Only basic language selector, no real translation
3. **No proper i18n framework** - Missing internationalization infrastructure
4. **Form validation issues** - Minimal error handling
5. **Mobile responsiveness not tested** - Layout may break on small screens
6. **No glossary system** - Medical terms not localized per language
7. **React frontend abandoned** - Frontend folder has unused React/Vite setup
8. **No accessibility (a11y) support** - ARIA labels missing
9. **Duplicate code** - Symptom definitions hardcoded in multiple places
10. **Missing error boundaries** - UI can crash without graceful fallback

---

## 📋 DETAILED ISSUES & RECOMMENDATIONS

### 1. **Formatting & Code Quality Issues**

#### Issue 1.1: Hardcoded HTML/CSS Scattered Throughout
**Location**: Lines 102-716 in `app.py`  
**Problem**: CSS styles are hardcoded in markdown strings instead of centralized

```python
# ❌ Current (Lines 75-100):
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400...');
html,body,.stApp { background:#05080f !important; ... }
...
</style>
""", unsafe_allow_html=True)

# Repeated 50+ times throughout file:
st.markdown(card_open("Title", "🔬", badge="..."), unsafe_allow_html=True)
st.markdown(chips(items, "teal"), unsafe_allow_html=True)
```

**Impact**: Hard to maintain, theme changes require full refactor  
**Recommendation**: Move to `themes/` directory with reusable components

---

#### Issue 1.2: Inconsistent HTML/Unicode Usage
**Location**: Lines 82-88, 140-145, 300+  
**Problem**: 
- Mixed Unicode emojis and HTML entities
- Inconsistent spacing and padding
- Color codes not centralized (hardcoded hex colors everywhere)

```python
# ❌ Inconsistent:
st.markdown(f'<div style="font-size:10px;color:#f0f6ff;margin:8px 0 16px">{content}</div>', unsafe_allow_html=True)
st.markdown(f'<div style="padding:14px 16px;background:rgba(255,255,255,0.032);...">', unsafe_allow_html=True)
st.markdown(f'<div style="display:flex;align-items:center;gap:16px;padding:14px 32px;...">', unsafe_allow_html=True)
```

**Impact**: Inconsistent UI appearance, hard to debug spacing issues  
**Recommendation**: Create a centralized style system

---

#### Issue 1.3: Broken useEffect Hook
**Location**: Lines 102-104  
**Problem**: 
```python
def LoadingScreen():
    const [step, setStep] = useState(0)
    useState(() => {  # ❌ Second useState should be useEffect!
        const id = setInterval(...)
        return () => clearInterval(id)
    })
```

**Impact**: Animation may not work correctly  
**Recommendation**: Change to `useEffect` pattern (though this is in React component, not Streamlit)

---

### 2. **Multilingual Support Issues**

#### Issue 2.1: No Real i18n Framework
**Location**: Lines 329-333, entire translation logic  
**Problem**: Only language selector exists, no actual translation system

```python
# ❌ Current:
language = st.selectbox("Language", ["en","hi","es","fr","de"], 
    format_func=lambda x:{"en":"English","hi":"Hindi","es":"Spanish",...}[x])

# Backend uses google_translate (unreliable for medical terms):
# From translator.py line 195:
translator = GoogleTranslator(source='auto', target=language.strip().lower())
```

**Missing**:
- ✗ Glossary system for medical terms in different languages
- ✗ Culture-specific UI adjustments (RTL for Arabic, spacing for CJK)
- ✗ Proper i18n library (like `i18next` or `gettext`)
- ✗ Localization of UI strings (labels, buttons, messages)
- ✗ Language-specific formatting (dates, numbers, measurements)
- ✗ No Hindi, Tamil, Telugu, Bengali support (mentioned in ps.txt requirements)

---

#### Issue 2.2: Incomplete Language Support
**Requirement** (from ps.txt):
> Structured care plans in multiple Indian languages (English, Hindi, Tamil, Telugu, Bengali, Marathi)

**Current** (app.py line 331):
```python
["en","hi","es","fr","de"]  # ❌ Missing: ta, te, bn, mr
```

**Impact**: Project doesn't meet requirements for Indian languages  
**Recommendation**: Add complete Indian language support with proper localization

---

#### Issue 2.3: No Glossary for Medical Terms
**Example Issue**:
- "fever" → different meanings in Hindi (बुखार), Tamil (காய்ச்சல்), Telugu (జ్వరం)
- Current system just translates to Google's generic translation
- Medical glossary mentioned in ps.txt (7.3) but not implemented

**Recommendation**: Create multilingual medical glossary JSON file

---

### 3. **Missing Features**

#### Issue 3.1: No Error Boundaries
**Problem**: If API fails or returns malformed data, UI crashes  
**Example**: Line 485-520 accesses nested dictionaries without safe navigation

```python
# ❌ Unsafe:
risk_level = str(triage.get("risk_level","routine")).lower()
confidence = triage.get("confidence", 0)  # What if None?
translated = data.get("translated_output", "")  # What if None?

# Later used without checks:
translated_html = translated.replace('\n', '<br>')  # AttributeError if None
```

**Recommendation**: Add try-except blocks and fallback UI

---

#### Issue 3.2: No Loading State for Slow APIs
**Problem**: User clicks button, nothing happens for 60 seconds (line 420: `timeout=60`)

```python
with st.spinner("Processing clinical data…"):
    resp = requests.post(...)  # User waits with no feedback
```

**Recommendation**: Add progress bar or step-by-step status updates

---

#### Issue 3.3: No Result Export/Download
**Missing**: Users can't export results as PDF or download for offline viewing

---

#### Issue 3.4: No Dark/Light Mode Toggle
**Problem**: App is hardcoded to dark theme, no option to switch

---

#### Issue 3.5: No Help/Documentation Tooltips
**Problem**: Users don't understand what each field means

**Example**: "Modality Preferences" - patients won't know this means system of medicine

---

#### Issue 3.6: No Accessibility Features
**Missing**:
- ✗ ARIA labels for screen readers
- ✗ Keyboard navigation support
- ✗ High contrast mode
- ✗ Font size adjustment

---

### 4. **React Frontend Redundancy**

**Problem**: There's a complete React/Vite frontend (`frontend/` folder) that is unused:

```
frontend/
├── src/App.jsx          (996 lines! Duplicate of Streamlit)
├── src/App.css
├── package.json         (React dependencies)
├── vite.config.js
└── ... (unused)
```

**Impact**: Confusing project structure, maintenance burden  
**Recommendation**: Remove React frontend since we're using Streamlit only

---

### 5. **Session State & Data Persistence Issues**

#### Issue 5.1: No Persistent Storage
**Problem**: Session data lost when browser refreshes (line 59-62)

```python
if k not in st.session_state:
    st.session_state[k] = v  # ✗ Lost on page reload!
```

**Recommendation**: Add `streamlit-persistent-session` or SQLite backend

---

#### Issue 5.2: No User Authentication
**Problem**: No way to track which user submitted which case  
**Impact**: Can't implement clinician feedback loop or audit trail

---

### 6. **Symptom Definition Issues**

#### Issue 6.1: Hardcoded Symptom Lists
**Location**: Lines 23-38 (app.py) and frontend/src/App.jsx (duplicate)

```python
SYMPTOMS = [
    ("fever", "🌡️", "Fever"),
    ("cough", "😷", "Cough"),
    ...  # 15 symptoms hardcoded
]
```

**Problems**:
- Hardcoded in 3 places (app.py, React App.jsx, main.py)
- Not easily translatable
- Limited to 15 symptoms (why not all ICD-10 codes?)
- No hierarchical relationships

**Recommendation**: Move to `symptoms.json` with multilingual support

---

### 7. **API Integration Issues**

#### Issue 7.1: No Connection Health Check
**Location**: Line 321 (sidebar)
```python
# Shows "API Online" but doesn't verify connection
<span style="...">🟢 API Online</span>
```

**Issue**: Never checks if API is actually running  
**Recommendation**: Add periodic health check

---

#### Issue 7.2: Timeout Too Long
**Location**: Line 420
```python
resp = requests.post(f"{API_URL}/analyze", json=payload, timeout=60)
```

**Issue**: 60 second timeout is too long, user will think it's frozen  
**Recommendation**: Use streaming or reduce to 30 seconds with progress updates

---

### 8. **CSS & Styling Issues**

#### Issue 8.1: Color Palette Not Centralized
**Problem**: Colors repeated everywhere (example: `#60d3bf` appears 50+ times)

```python
# Line 100, 163, 200, 230, 350, ... (repeated everywhere)
"color:#60d3bf"
"border:1px solid rgba(96,211,191,..."
"background:rgba(96,211,191,0.1)..."
```

**Recommendation**: Create CSS variables at top of file

---

#### Issue 8.2: Sidebar Width Not Responsive
**Location**: Line 80

```python
[data-testid="stSidebar"] { 
    min-width:230px !important; 
    max-width:230px !important;  # ❌ Fixed width, breaks on mobile
}
```

---

#### Issue 8.3: Font Size Hardcoded
**Problem**: No font size scaling for accessibility

---

### 9. **Form Validation Issues**

#### Issue 9.1: Weak Input Validation
**Location**: Lines 420-430

```python
can_submit = bool(selected_symptoms) and (age is not None) and (duration_days is not None)

# But what about:
# - Age = 0 (should reject)
# - Age = 200 (unrealistic)
# - Symptoms contradictory (e.g., dead but fever)
# - Empty medical history accepted without warning
```

---

#### Issue 9.2: No Rate Limiting
**Problem**: User could spam "RUN CLINICAL EVALUATION" button  
**Recommendation**: Add button debounce

---

### 10. **Text Display Issues**

#### Issue 10.1: No Text Wrapping
**Location**: Various card displays

```python
# Content may overflow without wrapping in some cards
st.markdown(f'<div style="...overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{text}</div>')
```

**Impact**: Long medical terms cut off  
**Recommendation**: Use `word-break: break-word;` or `word-wrap: break-word;`

---

## 📊 FEATURE CHECKLIST

| Feature | Status | Required | Notes |
|---------|--------|----------|-------|
| Patient intake form | ✅ Done | Yes | Works but weak validation |
| Symptom selection UI | ✅ Done | Yes | 15 symptoms only |
| Language selector | ✅ Done | Yes | 5 languages, no real translation |
| API integration | ✅ Done | Yes | Works but no health check |
| Result visualization | ✅ Done | Yes | 8 tabs, good layout |
| Multilingual UI | ❌ Missing | Yes | Only backend translation |
| Multilingual glossary | ❌ Missing | Yes | Required for medical terms |
| Error handling | ⚠️ Partial | Yes | No error boundaries |
| Loading indicators | ⚠️ Partial | No | Basic spinner, no progress |
| Mobile responsive | ⚠️ Partial | No | Fixed sidebar breaks |
| Accessibility (a11y) | ❌ Missing | No | No ARIA labels |
| Data export | ❌ Missing | No | Users can't download results |
| Dark/Light mode | ❌ Missing | No | Hardcoded dark only |
| User authentication | ❌ Missing | No | No way to track users |
| Session persistence | ❌ Missing | No | Data lost on reload |
| Database integration | ❌ Missing | No | No audit trail |
| Help/Documentation | ❌ Missing | No | No tooltips or guide |
| Clinician feedback loop | ❌ Missing | No | Can't collect feedback |

---

## 🛠️ RECOMMENDED IMPROVEMENTS (Priority Order)

### 🔴 **CRITICAL** (Must Fix)
1. **Add proper multilingual support** with i18next or similar
2. **Implement medical glossary** for Indian languages (Hindi, Tamil, Telugu, Bengali)
3. **Add error boundaries** to prevent UI crashes
4. **Centralize all styles** (CSS variables + reusable components)
5. **Fix form validation** (age, symptom logic)
6. **Remove React frontend** (if not using)

### 🟠 **HIGH** (Should Fix)
7. Add accessibility (ARIA labels, keyboard nav)
8. Add progress indicators during API calls
9. Implement session persistence (database or encrypted cookie)
10. Create centralized symptom definitions file
11. Add result export functionality
12. Add user authentication

### 🟡 **MEDIUM** (Nice to Have)
13. Dark/Light mode toggle
14. Mobile responsiveness improvements
15. Help tooltips and documentation
16. Rate limiting on buttons
17. Health check for API connection
18. Streaming progress updates

---

## 📁 SUGGESTED FILE STRUCTURE REFACTOR

```
mediweave/
├── app.py                          (existing Streamlit app)
├── config/
│   ├── styles.py                   (centralized CSS variables)
│   ├── symbols.json                (all symptoms with metadata)
│   ├── languages.json              (supported languages)
│   └── theme.json                  (color palette)
├── components/
│   ├── __init__.py
│   ├── cards.py                    (reusable card components)
│   ├── inputs.py                   (form inputs)
│   ├── metrics.py                  (metrics display)
│   └── errors.py                   (error boundaries)
├── locales/
│   ├── en.json                     (English strings)
│   ├── hi.json                     (Hindi)
│   ├── ta.json                     (Tamil)
│   ├── te.json                     (Telugu)
│   ├── bn.json                     (Bengali)
│   ├── mr.json                     (Marathi)
│   └── glossary_medical.json       (medical terms by language)
├── utils/
│   ├── i18n.py                     (translation engine)
│   ├── validators.py               (form validation)
│   ├── api_client.py               (API helper)
│   └── cache.py                    (session persistence)
├── pages/
│   ├── home.py
│   ├── intake.py
│   ├── results.py
│   └── settings.py
└── frontend/                       (❌ DELETE - React not used)
```

---

## 🚀 QUICK START IMPROVEMENTS

### Step 1: Centralize Styles (30 min)
Create `config/styles.py`:
```python
COLORS = {
    "teal": "#60d3bf",
    "teal_light": "rgba(96,211,191,0.1)",
    "teal_border": "rgba(96,211,191,0.25)",
    "red": "#f87171",
    "orange": "#fb923c",
    # ... etc
}

def get_card_style(bg_color, border_color):
    return f"background:{bg_color};border:1px solid {border_color};border-radius:16px;..."
```

### Step 2: Create i18n System (1 hour)
```python
# config/i18n.py
import json
from typing import Dict

class I18n:
    def __init__(self):
        self.strings = {}
        self.glossary = {}
    
    def load_language(self, lang_code: str):
        with open(f"locales/{lang_code}.json") as f:
            self.strings = json.load(f)
        with open("locales/glossary_medical.json") as f:
            self.glossary = json.load(f)
    
    def t(self, key: str, **kwargs) -> str:
        text = self.strings.get(key, key)
        return text.format(**kwargs) if kwargs else text
    
    def term(self, medical_term: str, lang: str) -> str:
        """Translate medical term"""
        return self.glossary.get(lang, {}).get(medical_term, medical_term)
```

### Step 3: Remove React Frontend (5 min)
```bash
cd /Users/pardhu/infosys_hysea/mediweave
rm -rf frontend/
```

### Step 4: Create locales (2 hours)
```json
// locales/en.json
{
  "nav.dashboard": "Dashboard",
  "nav.intake": "Patient Intake",
  "form.age": "Age *",
  "form.gender": "Gender *",
  "form.symptoms": "Symptoms",
  "form.language": "Language",
  "btn.analyze": "RUN CLINICAL EVALUATION",
  "msg.validation": "Please fill in all required fields",
  ...
}

// locales/hi.json
{
  "nav.dashboard": "डैशबोर्ड",
  "nav.intake": "रोगी सेवन",
  "form.age": "आयु *",
  ...
}
```

---

## 📞 CONTACT & NEXT STEPS

**Questions?** Review the issues above and prioritize based on project timeline.

**Recommended Action Plan**:
1. Fix critical issues (multilingual, glossary, error handling)
2. Implement medium-priority improvements (components, validation)
3. Remove unused React frontend
4. Deploy to production with monitoring

---

*Report Generated: April 10, 2026 | MediWeave v3.0*
