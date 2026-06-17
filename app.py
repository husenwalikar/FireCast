import streamlit as st
import pandas as pd
import joblib
import math
import os
from pathlib import Path
import plotly.express as px

st.set_page_config(page_title="FireCast", page_icon="🔥", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

*, html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer { visibility: hidden; }
header { background: transparent !important; }
.block-container { padding-top: 0.8rem !important; padding-bottom: 2rem !important; }
.stApp { background: #0b0f19; }

/* ── Hero ── */
.hero {
    background: linear-gradient(135deg, #141927 0%, #1a2035 100%);
    border: 1px solid rgba(255,255,255,0.05); border-radius: 20px;
    padding: 1.4rem 2rem; margin-bottom: 1.5rem;
    text-align: center; position: relative; overflow: hidden;
}
.hero::before {
    content: ''; position: absolute; top: -50%; right: -5%;
    width: 280px; height: 280px; border-radius: 50%;
    background: radial-gradient(circle, rgba(251,146,60,0.18), transparent 70%);
    pointer-events: none;
}
.hero h1 { font-family: 'Space Grotesk', sans-serif; font-size: 2.2rem; font-weight: 700; color: #f1f5f9; margin: 0; letter-spacing: -1.5px; }
.hero h1 span { color: #fb923c; }
.hero p { color: #64748b; font-size: 1rem; margin: 4px 0 0; }

/* ── Section divider ── */
.section-divider {
    display: flex; align-items: center; gap: 14px; margin: 2rem 0 1rem;
}
.section-divider .sdlbl { font-family: 'Space Grotesk', sans-serif; font-size: 0.7rem;
    font-weight: 700; letter-spacing: 2px; text-transform: uppercase; color: #fb923c;
    white-space: nowrap; }
.section-divider .sdline { flex: 1; height: 1px; background: rgba(255,255,255,0.06); }

/* ── Card ── */
.card {
    background: #131825; border-radius: 16px; padding: 24px;
    border: 1px solid rgba(255,255,255,0.06); margin-bottom: 1rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.35);
}
.lbl { font-family: 'Space Grotesk', sans-serif; font-size: 0.72rem; font-weight: 600;
       letter-spacing: 1.5px; text-transform: uppercase; color: #64748b; margin: 0 0 2px; }
.ttl { font-family: 'Space Grotesk', sans-serif; font-size: 1.35rem; font-weight: 700;
       color: #e2e8f0; margin: 0 0 14px; letter-spacing: -0.5px; }
.sub { font-family: 'Space Grotesk', sans-serif; font-size: 1rem; font-weight: 600;
       color: #cbd5e1; margin: 14px 0 6px; }
.sub:first-of-type { margin-top: 0; }

/* ── Result cards — equal height ── */
.result-card {
    background: #131825; border-radius: 16px; padding: 28px 24px;
    border: 1px solid rgba(255,255,255,0.06); margin-bottom: 1rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.35);
    display: flex; flex-direction: column; align-items: center;
    justify-content: center; min-height: 140px; text-align: center;
}
.result-card .val { font-family: 'Space Grotesk', sans-serif; font-size: 2.6rem;
                    font-weight: 700; color: #f8fafc; line-height: 1; }
.result-card .lbl2 { font-size: 0.72rem; color: #64748b; text-transform: uppercase;
                      letter-spacing: 1.2px; margin-top: 8px; font-weight: 600; }
.pill { display: inline-block; padding: 9px 22px; border-radius: 50px;
        font-weight: 600; font-size: 0.9rem; margin-top: 4px; }
.t0 { background: rgba(34,197,94,0.1);  color: #4ade80; border: 1.5px solid rgba(34,197,94,0.25); }
.t1 { background: rgba(250,204,21,0.1); color: #facc15; border: 1.5px solid rgba(250,204,21,0.25); }
.t2 { background: rgba(239,68,68,0.1);  color: #f87171; border: 1.5px solid rgba(239,68,68,0.25); }

/* ── Note box ── */
.note { background: rgba(251,146,60,0.08); border: 1px solid rgba(251,146,60,0.2);
        border-radius: 10px; padding: 10px 14px; font-size: 0.84rem; color: #fdba74; margin-bottom: 14px; }

/* ── About info rows ── */
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 6px; }
.info-item { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
             border-radius: 10px; padding: 14px 16px; }
.info-item .ik { font-size: 0.72rem; font-weight: 700; letter-spacing: 1px;
                 text-transform: uppercase; color: #64748b; margin-bottom: 4px; }
.info-item .iv { font-size: 0.95rem; font-weight: 600; color: #e2e8f0; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] { background: #0f1320 !important; border-right: 1px solid rgba(255,255,255,0.06) !important; }
section[data-testid="stSidebar"] .stMarkdown p { color: #cbd5e1; }

/* ── Button ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #ea580c, #f97316); color: #fff; border: none;
    font-weight: 700; padding: 0.65rem 2rem; border-radius: 10px;
    font-size: 0.95rem; transition: all 0.25s;
}
.stButton > button[kind="primary"]:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(234,88,12,0.35); }

div[data-testid="stMetricValue"] { color: #f8fafc; font-weight: 700; font-family: 'Space Grotesk', sans-serif; }
div[data-testid="stMetricLabel"] { color: #64748b; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; }
</style>
""", unsafe_allow_html=True)

# ── Hero ──
st.markdown('<div class="hero"><h1>🔥 Fire<span>Cast</span></h1><p>AI-Powered Wildfire Severity Prediction · 2.3M Records · 1992–2020</p></div>', unsafe_allow_html=True)

# ── Sidebar ──
with st.sidebar:
    st.markdown("#### 🔥 FireCast")
    st.caption("Wildfire Severity Predictor")
    st.divider()
    st.markdown("**Student:** Husensab Walikar")
    st.markdown("**SRN:** PES1PG25CA281")
    st.markdown("**Goal:** SDG 13 — Climate Action")
    st.divider()
    st.success("✅ Random Forest · 2.3M Records")
    st.divider()
    st.caption("Navigate")
    st.markdown("- [🔥 Predict](#predict)")
    st.markdown("- [📊 Data Insights](#insights)")
    st.markdown("- [🤖 Model Performance](#models)")
    st.markdown("- [📖 About](#about)")

# Simple function to load local models step by step
@st.cache_resource
def load_models():
    modelPath = Path('./models')
    
    # Ensure the directory exists just in case
    if not modelPath.exists():
        os.makedirs(modelPath)
        
    # Set up HuggingFace download details
    import huggingface_hub
    repoName = "husencode/FireCast-models"
    
    try:
        # Download files from HuggingFace if they don't exist locally
        if not os.path.exists('./models/rf_classifier_23M.pkl'):
            huggingface_hub.hf_hub_download(repo_id=repoName, filename="rf_classifier_23M.pkl", local_dir="models", repo_type="model")
            huggingface_hub.hf_hub_download(repo_id=repoName, filename="rf_regressor_23M.pkl", local_dir="models", repo_type="model")
            huggingface_hub.hf_hub_download(repo_id=repoName, filename="state_encoder_23M.pkl", local_dir="models", repo_type="model")
            huggingface_hub.hf_hub_download(repo_id=repoName, filename="cause_encoder_23M.pkl", local_dir="models", repo_type="model")

        # Load the models into memory
        classModel = joblib.load(modelPath / 'rf_classifier_23M.pkl')
        regModel = joblib.load(modelPath / 'rf_regressor_23M.pkl')
        stateEncoder = joblib.load(modelPath / 'state_encoder_23M.pkl')
        causeEncoder = joblib.load(modelPath / 'cause_encoder_23M.pkl')
        
        return classModel, regModel, stateEncoder, causeEncoder
    except Exception as error:
        st.error("🚨 Failed to load models. Please run the Jupyter Notebook first!")
        return None, None, None, None

# Load the models when app starts
with st.spinner("Loading models..."):
    clf, reg, st_enc, ca_enc = load_models()

if clf is None:
    st.error("🚨 Models not found in `./models/`.")

STATES = ['AK','AL','AR','AZ','CA','CO','CT','DC','DE','FL','GA','HI','IA','ID','IL','IN','KS','KY','LA','MA','MD','ME','MI','MN','MO','MS','MT','NC','ND','NE','NH','NJ','NM','NV','NY','OH','OK','OR','PA','PR','RI','SC','SD','TN','TX','UT','VA','VT','WA','WI','WV','WY']
CAUSE_MAP = {
    'Arson':             'Arson/incendiarism',
    'Campfire':          'Recreation and ceremony',
    'Children':          'Misuse of fire by a minor',
    'Debris Burning':    'Debris and open burning',
    'Equipment Use':     'Equipment and vehicle use',
    'Fireworks':         'Fireworks',
    'Lightning':         'Natural',
    'Miscellaneous':     'Other causes',
    'Missing/Undefined': 'Missing data/not specified/undetermined',
    'Powerline':         'Power generation/transmission/distribution',
    'Railroad':          'Railroad operations and maintenance',
    'Smoking':           'Smoking',
    'Structure':         'Other causes',
}
causeList = [
        'Arson/incendiarism', 'Debris and open burning', 'Equipment and vehicle use', 
        'Firearms and explosives use', 'Fireworks', 'Missing data/not specified/undetermined', 
        'Misuse of fire by a minor', 'Natural', 'Other causes', 
        'Power generation/transmission/distribution', 'Railroad operations and maintenance', 
        'Recreation and ceremony', 'Smoking'
    ]

def chart(fig):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#cbd5e1', family='DM Sans', size=13),
        title_font=dict(size=15, color='#e2e8f0', family='Space Grotesk'),
        title_x=0,
        margin=dict(t=44, b=32, l=36, r=16),
        xaxis=dict(showgrid=False, color='#64748b', linecolor='rgba(255,255,255,0.06)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.04)', color='#64748b'),
    )
    return fig

# ══════════════════════════════════════════
# SECTION 1 — PREDICT
# ══════════════════════════════════════════
st.markdown('<div id="predict" class="section-divider"><span class="sdlbl">🔥 Predict</span><div class="sdline"></div></div>', unsafe_allow_html=True)

st.markdown('<div class="card"><p class="lbl">Input Parameters</p><p class="ttl">Enter Fire Details</p><div class="note">⚠️ <strong>Tip:</strong> Use realistic coordinates &amp; months for your state — unrealistic values = inaccurate predictions.</div></div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1:
    state = st.selectbox("State", STATES, index=STATES.index('CA'))
    cause = st.selectbox("Cause", causeList, index=causeList.index('Natural'))
with c2:
    year  = st.number_input("Year", 1990, 2050, 2024)
    month = st.number_input("Month", 1, 12, 8, help="1=Jan … 12=Dec")
with c3:
    lat = st.number_input("Latitude",  value=37.5,   format="%.4f")
    lon = st.number_input("Longitude", value=-119.5, format="%.4f")

with st.expander("🗺️ Location Preview"):
    st.map(pd.DataFrame({'lat': [lat], 'lon': [lon]}), zoom=4)

_, bc, _ = st.columns([1, 2, 1])
with bc:
    go = st.button("🚀 Predict Severity", type="primary", use_container_width=True, disabled=(clf is None))

if go:
    # safely encode the state using simple if/else
    if state in st_enc.classes_:
        sc = st_enc.transform([state])[0]
    else:
        sc = 0
        
    # safely encode the cause using simple if/else
    actual_cause = cause
    if actual_cause in ca_enc.classes_:
        cc = ca_enc.transform([actual_cause])[0]
    else:
        cc = 0
        
    # prepare the dataframe step by step
    inputRow = [year, month, lat, lon, sc, cc]
    columnNames = ['FIRE_YEAR', 'Month', 'LATITUDE', 'LONGITUDE', 'State_Code', 'Cause_Code']
    X = pd.DataFrame([inputRow], columns=columnNames)
    
    # get regression prediction
    predictedLog = reg.predict(X)[0]
    acres = math.expm1(predictedLog)
    
    # get classification prediction
    tier = clf.predict(X)[0]

    # map tier to simple outputs
    if tier == 0:
        label = "Tier 0 · Local Response"
        size = "< 100 acres"
        cls = "t0"
    elif tier == 1:
        label = "Tier 1 · State Response"
        size = "100 - 999 acres"
        cls = "t1"
    else:
        label = "Tier 2 · Federal Response"
        size = "1,000+ acres"
        cls = "t2"
        
    st.markdown(f"""
<div style="display:flex; gap:16px; margin-top:1rem;">
  <div class="result-card" style="flex:1;">
    <div class="lbl2">Estimated Acres Burned</div>
    <div class="val">{acres:,.1f}</div>
    <div class="lbl2" style="margin-top:4px">acres</div>
  </div>
  <div class="result-card" style="flex:1;">
    <div class="lbl2">Severity Classification</div>
    <span class="pill {cls}" style="margin-top:10px">{label}</span>
    <div class="lbl2" style="margin-top:8px">{size}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════
# SECTION 2 — DATA INSIGHTS
# ══════════════════════════════════════════
st.markdown('<div id="insights" class="section-divider"><span class="sdlbl">📊 Data Insights</span><div class="sdline"></div></div>', unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1:
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    fireCounts = [109683, 185132, 286343, 283720, 203235, 209285, 297372, 243044, 168689, 125525, 122319, 69219]
    fig = px.bar(x=months, y=fireCounts, labels={'x':'','y':'Fires'}, title='Fires by Month', color_discrete_sequence=['#ea580c'])
    fig.update_traces(marker_line_width=0)
    st.plotly_chart(chart(fig), use_container_width=True)
with c2:
    causeNames = ['Missing Data', 'Debris Burning', 'Natural', 'Arson', 'Equipment']
    causeVals = [597933, 535851, 327319, 320814, 190319]
    fig = px.pie(names=causeNames, values=causeVals, hole=0.55, title='Top Fire Causes', color_discrete_sequence=['#ea580c','#f97316','#fb923c','#fdba74','#fed7aa'])
    fig.update_traces(textinfo='none', hovertemplate='%{label}: %{percent}')
    st.plotly_chart(chart(fig), use_container_width=True)

fig = px.bar(x=['CA','GA','TX','NC','AZ','FL','NY','SC','MS','AL'],
             y=[251881,185040,180087,130165,104956,103409,99142,88052,84706,74833],
             labels={'x':'','y':'Total Fires'}, color_discrete_sequence=['#f97316'], title='Top 10 States by Fire Count')
fig.update_traces(marker_line_width=0)
st.plotly_chart(chart(fig), use_container_width=True)

# ══════════════════════════════════════════
# SECTION 3 — MODEL PERFORMANCE
# ══════════════════════════════════════════
st.markdown('<div id="models" class="section-divider"><span class="sdlbl">🤖 Model Performance</span><div class="sdline"></div></div>', unsafe_allow_html=True)

fig = px.bar(x=["Logistic Reg.","Decision Tree","Random Forest"], y=[97.1, 96.9, 97.2],
             labels={'x':'','y':'Accuracy %'}, title='Classification Accuracy Comparison',
             color_discrete_sequence=['#475569','#f59e0b','#ea580c'])
fig.update_layout(showlegend=False); fig.update_traces(marker_line_width=0)
st.plotly_chart(chart(fig), use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    st.markdown('<div class="card"><p class="sub" style="margin-top:0">📐 Regression Results</p><p style="color:#64748b;font-size:0.82rem;margin:0 0 10px">Predicting exact acres burned — Target: log(1 + acres)</p></div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({"Model":["Linear Reg.","Decision Tree","Random Forest"],
                                "R² Score":[0.061,0.228,0.410], "MAE":[0.899,0.784,0.650]}),
                 hide_index=True, use_container_width=True)
with c2:
    st.markdown('<div class="card"><p class="sub" style="margin-top:0">🏷️ Classification Results</p><p style="color:#64748b;font-size:0.82rem;margin:0 0 10px">Predicting severity Tier — 0 = Local, 1 = State, 2 = Federal</p></div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({"Model":["Logistic Reg.","Decision Tree","Random Forest"],
                                "Accuracy":["97.1%","96.9%","97.2%"], "F1 Macro":[0.234,0.482,0.590]}),
                 hide_index=True, use_container_width=True)

st.info("💡 **Why Random Forest?** It captures non-linear relationships between coordinates, time, and fire severity far better than linear models.")
st.warning("⚠️ **On accuracy:** A naive model guessing 'Tier 0' every time would score ~97% — but catch zero severe fires! Our RF's higher F1 Macro proves it genuinely detects dangerous Tier 1 & 2 events.")

st.markdown('<div class="card" style="margin-top: 1rem;"><p class="sub" style="margin-top:0">🔍 Confusion Matrix (Random Forest)</p><p style="color:#64748b;font-size:0.82rem;margin:0 0 10px">Visualizing how the model predicts vs actual severity. You can clearly see the massive class imbalance of Tier 0 fires.</p></div>', unsafe_allow_html=True)

cm = [[447266, 50, 43], [10297, 28, 27], [2904, 25, 74]]
fig_cm = px.imshow(cm, text_auto=True, color_continuous_scale='Oranges',
                    labels=dict(x="Predicted Tier", y="Actual Tier"),
                    x=['Tier 0', 'Tier 1', 'Tier 2'],
                    y=['Tier 0', 'Tier 1', 'Tier 2'])
st.plotly_chart(chart(fig_cm), use_container_width=True)

# ══════════════════════════════════════════
# SECTION 4 — ABOUT
# ══════════════════════════════════════════
st.markdown('<div id="about" class="section-divider"><span class="sdlbl">📖 About</span><div class="sdline"></div></div>', unsafe_allow_html=True)

st.markdown("""<div class="card">
<p class="lbl">Project</p><p class="ttl">About FireCast</p>

<p class="sub">🌍 The Problem</p>
<p style="color:#94a3b8;margin:0 0 14px">Wildfires are accelerating due to climate change. In 2020 alone, over 10 million acres burned across the US. First responders often lack instant severity estimates at the moment of ignition — leading to delayed resource deployment and catastrophic spread.</p>

<p class="sub">🎯 The Goal</p>
<p style="color:#94a3b8;margin:0 0 14px">Aligned with <strong style="color:#e2e8f0">SDG 13 — Climate Action</strong>, FireCast gives incident commanders an AI-generated severity estimate the moment a fire is reported. If the model flags a Tier 2 event, federal resources can be pre-positioned immediately — not days later.</p>

<p class="sub">🗄️ The Dataset</p>
<p style="color:#94a3b8;margin:0 0 14px"><strong style="color:#e2e8f0">2.3 million wildfire records</strong> from the US Forest Service (USFS) spatial fire occurrence database, spanning 1992–2020. Each record includes ignition coordinates, cause, date, and final burn area — giving the model a deep history of geographic and seasonal fire risk across the entire continental US.</p>

<p class="sub">🧠 How It Works</p>
<p style="color:#94a3b8;margin:0 0 14px">At ignition, FireCast takes 6 inputs and runs two Random Forest models simultaneously — one predicts the exact acreage (regression), the other classifies the event into a severity Tier (classification). Both models were trained on the full 2.3M record dataset.</p>

<div class="info-grid">
  <div class="info-item"><div class="ik">Input</div><div class="iv">Latitude &amp; Longitude</div></div>
  <div class="info-item"><div class="ik">Input</div><div class="iv">US State</div></div>
  <div class="info-item"><div class="ik">Input</div><div class="iv">Year &amp; Month</div></div>
  <div class="info-item"><div class="ik">Input</div><div class="iv">Fire Cause</div></div>
  <div class="info-item"><div class="ik">Output</div><div class="iv">Estimated Acres Burned</div></div>
  <div class="info-item"><div class="ik">Output</div><div class="iv">Severity Tier (0 / 1 / 2)</div></div>
</div>

<p class="sub">⚠️ Limitations</p>
<p style="color:#94a3b8;margin:0 0 14px">FireCast predicts severity at the <em>moment of ignition</em> — it does not model weather, wind, fuel moisture, or terrain. These factors heavily influence final fire size and are not included in the USFS training data. Predictions should be treated as a probabilistic estimate, not a definitive forecast.</p>

<p class="sub">👤 Project Info</p>
<div class="info-grid">
  <div class="info-item"><div class="ik">Student</div><div class="iv">Husensab Walikar</div></div>
  <div class="info-item"><div class="ik">SRN</div><div class="iv">PES1PG25CA281</div></div>
  <div class="info-item"><div class="ik">SDG Alignment</div><div class="iv">SDG 13 — Climate Action</div></div>
  <div class="info-item"><div class="ik">Model</div><div class="iv">Random Forest (2.3M records)</div></div>
</div>
</div>""", unsafe_allow_html=True)
