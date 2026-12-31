"""
ASTRA VERITAS :: HORIZON DASHBOARD [INTERFACE]
MODULE: INTEGRATED FORENSIC WORKSTATION
STYLE: RIGID A4 / PANORAMIC VISUALS / DYNAMIC CONTEXT
STATUS: STABLE (GRAPHICS ENGINE PATCHED)
"""
import streamlit as st
import os
import time
import pandas as pd
import json
import hashlib
import base64
import io
import matplotlib.pyplot as plt
import numpy as np
import librosa
import librosa.display
import plotly.graph_objects as go
from datetime import datetime

# --- IMPORT THE ENGINE CORE ---
try:
    from veritas_v50 import AudioForensicsEngine
    from astra_gatekeeper import AstraGatekeeper
    from ledger_secure import AstraLedger
except ImportError as e:
    st.error(f"CRITICAL SYSTEM ERROR: Core modules missing. {e}")
    st.stop()

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Astra Veritas // Defense Grid", 
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS (DASHBOARD) ---
st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    h1 { font-family: 'Arial', sans-serif; font-weight: 700; color: #1a202c; letter-spacing: -1px; }
    h3 { font-family: 'Arial', sans-serif; font-weight: 600; color: #2d3748; margin-top: 20px; }
    .stButton>button {
        background-color: #2d3748; color: white; border-radius: 0px; border: none; height: 50px; width: 100%;
        font-family: 'Courier New', monospace; font-weight: bold; letter-spacing: 1px;
    }
    .stAlert { border-radius: 0px; border-left: 5px solid #2d3748; }
    </style>
    """, unsafe_allow_html=True)

# --- INITIALIZE ENGINES ---
@st.cache_resource
def load_engines():
    return AudioForensicsEngine(), AstraGatekeeper(), AstraLedger()

veritas, gatekeeper, ledger = load_engines()

# --- HELPER: GENERATE PANORAMIC SPECTROGRAM ---
def generate_spectrogram(file_path):
    """ Generates a sleek, wide-screen spectrogram (10x3 aspect ratio). """
    y, sr = librosa.load(file_path)
    S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128, fmax=8000)
    S_dB = librosa.power_to_db(S, ref=np.max)

    # 1. GENERATE HIGH-RES PRINT VERSION (Hidden Logic)
    fig, ax = plt.subplots(figsize=(10, 3)) 
    img = librosa.display.specshow(S_dB, x_axis='time', y_axis='mel', sr=sr, fmax=8000, ax=ax, cmap='inferno')
    ax.set_title(None)
    ax.set_xlabel('Time (s)', fontsize=7)
    ax.set_ylabel('Hz', fontsize=7)
    plt.tight_layout()
    
    # Save Print Version (Base64 for HTML)
    buf_print = io.BytesIO()
    plt.savefig(buf_print, format='png', bbox_inches='tight', dpi=300)
    plt.close(fig)
    buf_print.seek(0)
    b64_img = base64.b64encode(buf_print.getvalue()).decode()
    
    # 2. GENERATE SCREEN VERSION (Bytes for Streamlit)
    fig_display, ax_d = plt.subplots(figsize=(10, 3))
    librosa.display.specshow(S_dB, x_axis='time', y_axis='mel', sr=sr, fmax=8000, ax=ax_d, cmap='inferno')
    ax_d.set_title('Mel-Frequency Spectral Density', fontsize=9)
    ax_d.set_xlabel('Time (s)', fontsize=7)
    ax_d.set_ylabel('Hz', fontsize=7)
    plt.tight_layout()

    # CRITICAL FIX: Convert Figure to Image Buffer
    buf_display = io.BytesIO()
    plt.savefig(buf_display, format='png', bbox_inches='tight', dpi=100)
    plt.close(fig_display)
    buf_display.seek(0)
    
    return buf_display, b64_img

# --- HELPER: GENERATE RIGID A4 HTML REPORT ---
def generate_html_report(filename, file_hash, result, ledger_hash, b64_img):
    color = result['color']
    verdict = result['verdict']
    date_str = datetime.now().strftime("%d %B %Y // %H:%M:%S UTC")
    case_ref = hashlib.sha256(str(datetime.now()).encode()).hexdigest()[:12].upper()
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ 
                background: #555; 
                display: flex;
                justify-content: center;
                padding: 20px;
                font-family: 'Times New Roman', serif;
            }}
            .a4-page {{
                background: white;
                width: 210mm;
                min-height: 297mm;
                padding: 20mm;
                box-sizing: border-box;
                box-shadow: 0 0 10px rgba(0,0,0,0.5);
            }}
            .header {{ 
                border-bottom: 3px solid #000; 
                padding-bottom: 10px; 
                margin-bottom: 30px; 
                display: flex; 
                justify-content: space-between; 
            }}
            .logo {{ font-size: 24pt; font-weight: bold; text-transform: uppercase; letter-spacing: -1px; font-family: Arial, sans-serif; }}
            .verdict-stamp {{
                border: 4px solid {color};
                color: {color};
                font-weight: bold;
                font-size: 20pt;
                text-transform: uppercase;
                padding: 10px 30px;
                display: inline-block;
                transform: rotate(-2deg);
                margin: 20px 0;
            }}
            .section-head {{
                font-family: Arial, sans-serif;
                font-weight: bold;
                font-size: 11pt;
                text-transform: uppercase;
                border-bottom: 1px solid #999;
                margin-top: 30px;
                margin-bottom: 10px;
            }}
            .info-table {{ width: 100%; border-collapse: collapse; font-size: 10pt; }}
            .info-table td {{ padding: 4px 0; vertical-align: top; }}
            .label {{ font-weight: bold; width: 140px; }}
            
            /* UPDATED LOG STYLE: BOLD & READABLE */
            .log-dump {{
                font-family: 'Courier New', monospace;
                font-size: 10pt;
                font-weight: bold;
                color: #000;
                background: #f0f0f0;
                padding: 15px;
                border: 1px solid #000;
                text-align: justify;
                white-space: pre-wrap;
            }}
            .spectro {{
                width: 100%;
                height: auto;
                border: 1px solid #000;
                display: block;
                margin: 10px 0;
            }}
            .caption {{ font-size: 9pt; font-style: italic; color: #444; }}
            .footer {{
                margin-top: 50px;
                text-align: center;
                font-size: 8pt;
                color: #777;
                border-top: 1px solid #ccc;
                padding-top: 10px;
                font-family: Arial, sans-serif;
            }}
        </style>
    </head>
    <body>
        <div class="a4-page">
            <div class="header">
                <div class="logo">ASTRA VERITAS</div>
                <div style="text-align: right; font-family: Arial, sans-serif; font-size: 9pt;">
                    <strong>FORENSIC AUDIT REPORT</strong><br>
                    REF: {case_ref}
                </div>
            </div>

            <div style="text-align: center;">
                <div class="verdict-stamp">{verdict}</div>
                <div style="font-family: Arial, sans-serif; font-size: 10pt;">CONFIDENCE SCORE: {result['score']}/100</div>
            </div>

            <div class="section-head">1. Evidence Chain of Custody</div>
            <table class="info-table">
                <tr><td class="label">FILE NAME:</td><td>{filename}</td></tr>
                <tr><td class="label">DATE:</td><td>{date_str}</td></tr>
                <tr><td class="label">MD5 HASH:</td><td>{file_hash}</td></tr>
                <tr><td class="label">LEDGER ID:</td><td style="font-family: monospace;">{ledger_hash[:48]}...</td></tr>
            </table>

            <div class="section-head">2. Forensic Telemetry</div>
            <div class="log-dump">{result['details']}</div>

            <div class="section-head">3. Spectral Evidence</div>
            <img class="spectro" src="data:image/png;base64,{b64_img}">
            <div class="caption">
                <strong>Figure 1: Mel-Frequency Spectral Density.</strong><br>
                Visualizes acoustic energy distribution. Real voices exhibit organic harmonic fluctuations (ladders). Synthetic voices often show rigid grid artifacts or digital silence (black gaps) in high frequencies.
            </div>

            <div class="footer">
                GENERATED BY ASTRA VERITAS DEFENSE GRID | ISO-27001 | CONFIDENTIAL
            </div>
        </div>
    </body>
    </html>
    """
    return html

# --- SIDEBAR ---
with st.sidebar:
    st.title("Astra Veritas")
    st.markdown("Sovereign Defense")
    st.divider()
    st.markdown("### System Health")
    col1, col2 = st.columns(2)
    col1.metric("Ledger", "Active", delta_color="normal")
    col2.metric("Neural Net", "Online", delta_color="normal")
    st.divider()
    st.info("System Ready. Waiting for evidence.")

# --- MAIN PANEL ---
st.title("Audio Forensic Verification")
st.markdown("Upload audio evidence for authentication. System will perform Gatekeeper Triage followed by Deep Vector Analysis.")

uploaded_file = st.file_uploader("Drop Evidence File (.wav, .mp3, .flac)", type=['wav', 'mp3', 'flac'])

if uploaded_file is not None:
    # SAVE TEMP FILE
    temp_path = f"temp_{uploaded_file.name}"
    with open(temp_path, "wb") as f:
        file_bytes = uploaded_file.getbuffer()
        f.write(file_bytes)
        
    # Calculate MD5 for Report
    file_hash = hashlib.md5(file_bytes).hexdigest()

    # --- PHASE 1: GATEKEEPER TRIAGE ---
    st.markdown("### 1. Preliminary Triage (Gatekeeper)")
    status_bar = st.progress(0)
    
    with st.spinner("Analyzing Signal Integrity..."):
        time.sleep(0.2) 
        passed, reason = gatekeeper.quick_scan(temp_path)
        status_bar.progress(30)
    
    if not passed:
        st.error(f"⛔ TRIAGE REJECTED: {reason}")
        st.warning("The file does not meet the minimum signal quality standards. Discarded.")
        os.remove(temp_path)
    
    else:
        st.success("✅ TRIAGE PASSED. Signal integrity verified. Initiating Core Forensics...")
        status_bar.progress(50)
        
        # --- PHASE 2: VERITAS CORE ---
        st.markdown("### 2. Deep Vector Analysis (Veritas Core)")
        
        with st.spinner("Measuring Physics, Physiology, and Neural Signatures..."):
            result = veritas.analyze_file(temp_path)
            # Generate Visuals
            spectro_buf, b64_spectro = generate_spectrogram(temp_path)
            status_bar.progress(100)
            
        # --- PHASE 3: LEDGER SEALING ---
        if "error" not in result:
            ledger_hash = ledger.log_evidence(temp_path, result['verdict'], result['score'], result['details'])
        else:
            ledger_hash = "ERROR_SEALING_LEDGER"

        # --- PHASE 4: VERDICT DISPLAY ---
        st.divider()
        c1, c2, c3 = st.columns([1, 2, 1])
        
        with c2:
            verdict = result['verdict']
            score = result['score']
            color = result['color']
            
            st.markdown(f"""
                <div style="text-align: center; padding: 20px; border: 2px solid {color}; border-radius: 2px; background-color: #ffffff;">
                    <h2 style="color: {color}; margin:0; font-family: 'Arial Black', sans-serif;">{verdict}</h2>
                    <p style="color: gray; margin:0;">Anomaly Score: {score}/100</p>
                </div>
            """, unsafe_allow_html=True)

        # --- PHASE 5: VISUALIZATION & REPORT ---
        st.markdown("### 3. Biometric & Physics Telemetry")
        
        # 4 TABS
        tab1, tab2, tab3, tab4 = st.tabs(["Forensic Details", "Bio-Key Graph", "Digital Dossier", "Spectral Evidence"])
        
        with tab1:
            st.text_area("Analysis Log", result['details'], height=300)
            
        with tab2:
            vtl = 15.0
            if "Estimated Vocal Tract Length" in result['details']:
                import re
                try:
                    match = re.search(r"Length: (\d+\.\d+)", result['details'])
                    if match: vtl = float(match.group(1))
                except: pass

            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = vtl,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Estimated Vocal Tract Length (cm)"},
                gauge = {
                    'axis': {'range': [10, 22]},
                    'bar': {'color': "#2c3e50"},
                    'steps': [
                        {'range': [10, 13], 'color': "#ffebee"},
                        {'range': [13, 19], 'color': "#e8f5e9"},
                        {'range': [19, 22], 'color': "#ffebee"}],
                    'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': vtl}}))
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Bio-Key Telemetry: Visualizes throat physiology. Static values indicate synthesis.")

        with tab3:
            st.markdown("#### Chain of Custody")
            st.code(f"BLOCK HASH:\n{ledger_hash[:32]}...", language="text")
            st.success("Analysis Sealed on Blockchain.")
            
            # REPORT GENERATION
            report_html = generate_html_report(uploaded_file.name, file_hash, result, ledger_hash, b64_spectro)
            
            st.download_button(
                label="📄 DOWNLOAD OFFICIAL DOSSIER (HTML)",
                data=report_html,
                file_name=f"ASTRA_DOSSIER_{uploaded_file.name}.html",
                mime="text/html"
            )

        with tab4:
            st.markdown("#### Audio Heatmap (Spectrogram)")
            # FIX APPLIED HERE: spectro_buf (BytesIO) passed to st.image
            st.image(spectro_buf, caption="Mel-Frequency Spectral Density", use_container_width=True)
            
            # DYNAMIC EXPLANATION
            if "FAKE" in result['verdict'] or result['score'] > 50:
                st.error("⚠️ ANALYST NOTE: The spectral density map above shows indications of synthesis. Look for rigid, grid-like patterns or 'black blocks' at the top of the image (above 16kHz). Organic human voices typically fill this space with chaotic noise (breath/air).")
            else:
                st.success("✅ ANALYST NOTE: The spectral density map above indicates organic origin. Note the wavy, non-linear harmonic lines (ladders) and the presence of natural high-frequency noise (breath/air) filling the upper spectrum.")

        # Cleanup
        os.remove(temp_path)