import streamlit as st
import pandas as pd
import numpy as np
import pickle
from datetime import datetime
import plotly.graph_objects as go
import os
import mysql.connector
from dotenv import load_dotenv
import base64
from teams_mapping import convert_team_name

load_dotenv()

st.set_page_config(
    page_title="FootPredict | La Liga AI",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# IMAGES
# ─────────────────────────────────────────────
def get_base64_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

bg_image = get_base64_image("assets/camp.jpg")
logo_image = get_base64_image("assets/logo.png")

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

    * {{ font-family: 'Inter', sans-serif; }}

    .stApp {{
        background-image: url("data:image/jpg;base64,{bg_image}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    .stApp::before {{
        content: '';
        position: fixed;
        top: 0; left: 0;
        width: 100%; height: 100%;
        background: rgba(5, 5, 20, 0.75);
        z-index: 0;
    }}

    .block-container {{
        padding-top: 1rem;
        padding-bottom: 2rem;
        max-width: 1200px;
        position: relative;
        z-index: 1;
    }}

    .header-container {{
        text-align: center;
        padding: 2rem 0 2.5rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.15);
        margin-bottom: 2.5rem;
    }}

    .logo-img {{
        width: 80px;
        margin-bottom: 1rem;
    }}

    .main-title {{
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #f0c040 0%, #e8860a 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        letter-spacing: -0.02em;
    }}

    .subtitle {{
        color: #cbd5e1;
        font-size: 1.1rem;
        margin-top: 0.5rem;
        font-weight: 400;
    }}

    .section-title {{
        color: #f0c040;
        font-size: 1.3rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}

    .match-card {{
        background: rgba(255, 255, 255, 0.07);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        height: 180px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        align-items: center;
    }}

    .match-teams {{
        color: #f1f5f9;
        font-size: 0.8rem;
        font-weight: 700;
        text-align: center;
        line-height: 1.2;
        margin-top: 0.4rem;
    }}

    .match-vs {{
        color: #f0c040;
        font-size: 1.3rem;
        font-weight: 800;
        text-align: center;
        margin: 0 0.5rem;
    }}

    .match-date {{
        color: #94a3b8;
        font-size: 0.82rem;
        text-align: center;
        margin-top: 0.5rem;
    }}

    .stButton > button {{
        background: linear-gradient(135deg, #f0c040 0%, #e8860a 100%) !important;
        color: #0f0f23 !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.5rem !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        box-shadow: 0 6px 20px rgba(240, 192, 64, 0.3) !important;
    }}

    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 30px rgba(240, 192, 64, 0.4) !important;
    }}

    .modal-overlay {{
        position: fixed;
        top: 0; left: 0;
        width: 100%; height: 100%;
        background: rgba(0, 0, 0, 0.75);
        z-index: 9998;
    }}

    .modal-card {{
        position: fixed;
        top: 50%; left: 50%;
        transform: translate(-50%, -50%);
        width: 750px;
        max-width: 90vw;
        max-height: 85vh;
        overflow-y: auto;
        background: rgba(15, 20, 40, 0.97);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(240, 192, 64, 0.4);
        border-radius: 24px;
        padding: 2rem;
        z-index: 9999;
        box-shadow: 0 25px 60px rgba(0, 0, 0, 0.6);
    }}

    .modal-header {{
        text-align: center;
        margin-bottom: 1.5rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid rgba(255,255,255,0.1);
    }}

    .modal-title {{
        color: #f0c040;
        font-size: 1.2rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}

    .modal-subtitle {{
        color: #94a3b8;
        font-size: 0.9rem;
        margin-top: 0.3rem;
    }}

    .modal-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }}

    .modal-section {{
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 16px;
        padding: 1.2rem;
    }}

    .modal-section-title {{
        color: #f0c040;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 1rem;
        text-align: center;
    }}

    .stat-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.4rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
    }}

    .stat-label {{
        color: #94a3b8;
        font-size: 0.85rem;
    }}

    .stat-value {{
        color: #f1f5f9;
        font-weight: 700;
        font-size: 1rem;
    }}

    .stat-caption {{
        color: #64748b;
        font-size: 0.75rem;
        text-align: center;
        margin-top: 0.8rem;
    }}

    .close-btn {{
        display: block;
        width: fit-content;
        margin: 0 auto;
        background: linear-gradient(135deg, #f0c040 0%, #e8860a 100%);
        color: #0f0f23;
        font-weight: 700;
        font-size: 0.95rem;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 2.5rem;
        text-decoration: none;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        cursor: pointer;
    }}

    .close-btn:hover {{ opacity: 0.9; }}

    .pred-result {{
        text-align: center;
        margin: 1.5rem 0;
    }}

    .pred-label {{
        font-size: 0.85rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.5rem;
    }}

    .pred-value {{
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #f0c040 0%, #e8860a 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .pred-confidence {{
        color: #cbd5e1;
        font-size: 1rem;
        margin-top: 0.5rem;
    }}

    .pred-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 1rem;
        margin: 1.5rem 0;
    }}

    .pred-cell {{
        background: rgba(255,255,255,0.05);
        border-radius: 16px;
        padding: 1rem;
        text-align: center;
    }}

    .pred-cell-label {{
        color: #94a3b8;
        font-size: 0.8rem;
        text-transform: uppercase;
        margin-top: 0.5rem;
    }}

    .pred-cell-value {{
        color: #f0c040;
        font-size: 1.5rem;
        font-weight: 800;
    }}

    .pred-warning {{
        background: rgba(240,192,64,0.1);
        border: 1px solid rgba(240,192,64,0.2);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        color: #94a3b8;
        font-size: 0.8rem;
        text-align: center;
    }}

    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    @media (max-width: 768px) {{
        .main-title {{ font-size: 2.5rem; }}
        .modal-grid {{ grid-template-columns: 1fr; }}
        .pred-grid {{ grid-template-columns: 1fr; }}
    }}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CHARGEMENT DES DONNÉES
# ─────────────────────────────────────────────
@st.cache_data(ttl=3600)
def get_fixtures_from_db():
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            port=int(os.getenv('DB_PORT')),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME')
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM fixtures ORDER BY date ASC")
        matches = cursor.fetchall()
        cursor.close()
        conn.close()
        return matches
    except Exception as e:
        st.error(f"❌ Erreur MySQL : {e}")
        return []


@st.cache_data
def load_features():
    return pd.read_csv('data/processed/laliga_features.csv')


@st.cache_resource
def load_model():
    with open('models/lr_model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('models/label_encoder.pkl', 'rb') as f:
        le = pickle.load(f)
    return model, le


def get_team_stats(df, team_csv):
    tous = df[
        (df['equipe_domicile'] == team_csv) |
        (df['equipe_exterieur'] == team_csv)
    ].tail(5)

    victoires = nuls = defaites = 0
    for _, row in tous.iterrows():
        if row['equipe_domicile'] == team_csv:
            if row['resultat'] == 'H': victoires += 1
            elif row['resultat'] == 'D': nuls += 1
            else: defaites += 1
        else:
            if row['resultat'] == 'A': victoires += 1
            elif row['resultat'] == 'D': nuls += 1
            else: defaites += 1

    dom = df[df['equipe_domicile'] == team_csv].tail(5)
    ext = df[df['equipe_exterieur'] == team_csv].tail(5)
    buts_dom = dom['buts_domicile'].mean() if len(dom) > 0 else 0
    buts_ext = ext['buts_exterieur'].mean() if len(ext) > 0 else 0
    buts_moy = round((buts_dom + buts_ext) / 2, 2)

    return {
        'victoires': victoires,
        'nuls': nuls,
        'defaites': defaites,
        'buts_moy': buts_moy
    }


def get_h2h(df, home_csv, away_csv):
    h2h = df[
        ((df['equipe_domicile'] == home_csv) & (df['equipe_exterieur'] == away_csv)) |
        ((df['equipe_domicile'] == away_csv) & (df['equipe_exterieur'] == home_csv))
    ].tail(10)

    if len(h2h) == 0:
        return None

    v_home = nuls = v_away = 0
    for _, row in h2h.iterrows():
        if row['equipe_domicile'] == home_csv:
            if row['resultat'] == 'H': v_home += 1
            elif row['resultat'] == 'D': nuls += 1
            else: v_away += 1
        else:
            if row['resultat'] == 'A': v_home += 1
            elif row['resultat'] == 'D': nuls += 1
            else: v_away += 1

    return {'v_home': v_home, 'nuls': nuls, 'v_away': v_away, 'total': len(h2h)}


def construire_features(df, home_csv, away_csv):
    dom = df[df['equipe_domicile'] == home_csv].tail(10)
    ext = df[df['equipe_exterieur'] == away_csv].tail(10)

    tous_dom = df[
        (df['equipe_domicile'] == home_csv) |
        (df['equipe_exterieur'] == home_csv)
    ].tail(10)

    tous_ext = df[
        (df['equipe_domicile'] == away_csv) |
        (df['equipe_exterieur'] == away_csv)
    ].tail(10)

    h2h = df[
        ((df['equipe_domicile'] == home_csv) & (df['equipe_exterieur'] == away_csv)) |
        ((df['equipe_domicile'] == away_csv) & (df['equipe_exterieur'] == home_csv))
    ].tail(5)

    h2h_v_dom = ((h2h['equipe_domicile'] == home_csv) & (h2h['resultat'] == 'H')).sum() + \
                ((h2h['equipe_exterieur'] == home_csv) & (h2h['resultat'] == 'A')).sum()
    h2h_nuls  = (h2h['resultat'] == 'D').sum()
    h2h_v_ext = ((h2h['equipe_domicile'] == away_csv) & (h2h['resultat'] == 'H')).sum() + \
                ((h2h['equipe_exterieur'] == away_csv) & (h2h['resultat'] == 'A')).sum()

    forme_dom = tous_dom.tail(5)
    forme_v_dom = forme_nuls_dom = forme_d_dom = 0
    for _, row in forme_dom.iterrows():
        if row['equipe_domicile'] == home_csv:
            if row['resultat'] == 'H': forme_v_dom += 1
            elif row['resultat'] == 'D': forme_nuls_dom += 1
            else: forme_d_dom += 1
        else:
            if row['resultat'] == 'A': forme_v_dom += 1
            elif row['resultat'] == 'D': forme_nuls_dom += 1
            else: forme_d_dom += 1

    forme_ext = tous_ext.tail(5)
    forme_v_ext = forme_nuls_ext = forme_d_ext = 0
    for _, row in forme_ext.iterrows():
        if row['equipe_domicile'] == away_csv:
            if row['resultat'] == 'H': forme_v_ext += 1
            elif row['resultat'] == 'D': forme_nuls_ext += 1
            else: forme_d_ext += 1
        else:
            if row['resultat'] == 'A': forme_v_ext += 1
            elif row['resultat'] == 'D': forme_nuls_ext += 1
            else: forme_d_ext += 1

    features = {
        'tirs_domicile':                  dom['tirs_domicile'].mean() if len(dom) > 0 else 0,
        'tirs_exterieur':                 ext['tirs_exterieur'].mean() if len(ext) > 0 else 0,
        'tirs_cadres_domicile':           dom['tirs_cadres_domicile'].mean() if len(dom) > 0 else 0,
        'tirs_cadres_exterieur':          ext['tirs_cadres_exterieur'].mean() if len(ext) > 0 else 0,
        'corners_domicile':               dom['corners_domicile'].mean() if len(dom) > 0 else 0,
        'corners_exterieur':              ext['corners_exterieur'].mean() if len(ext) > 0 else 0,
        'fautes_domicile':                dom['fautes_domicile'].mean() if len(dom) > 0 else 0,
        'fautes_exterieur':               ext['fautes_exterieur'].mean() if len(ext) > 0 else 0,
        'forme_victoires_domicile':       forme_v_dom,
        'forme_nuls_domicile':            forme_nuls_dom,
        'forme_defaites_domicile':        forme_d_dom,
        'forme_buts_marques_domicile':    dom['buts_domicile'].mean() if len(dom) > 0 else 0,
        'forme_buts_encaisses_domicile':  dom['buts_exterieur'].mean() if len(dom) > 0 else 0,
        'forme_victoires_exterieur':      forme_v_ext,
        'forme_nuls_exterieur':           forme_nuls_ext,
        'forme_defaites_exterieur':       forme_d_ext,
        'forme_buts_marques_exterieur':   ext['buts_exterieur'].mean() if len(ext) > 0 else 0,
        'forme_buts_encaisses_exterieur': ext['buts_domicile'].mean() if len(ext) > 0 else 0,
        'ratio_victoires_domicile':       len(dom[dom['resultat'] == 'H']) / len(dom) if len(dom) > 0 else 0,
        'buts_marques_moy_domicile':      dom['buts_domicile'].mean() if len(dom) > 0 else 0,
        'buts_encaisses_moy_domicile':    dom['buts_exterieur'].mean() if len(dom) > 0 else 0,
        'ratio_victoires_exterieur':      len(ext[ext['resultat'] == 'A']) / len(ext) if len(ext) > 0 else 0,
        'buts_marques_moy_exterieur':     ext['buts_exterieur'].mean() if len(ext) > 0 else 0,
        'buts_encaisses_moy_exterieur':   ext['buts_domicile'].mean() if len(ext) > 0 else 0,
        'h2h_victoires_domicile':         int(h2h_v_dom),
        'h2h_nuls':                       int(h2h_nuls),
        'h2h_victoires_exterieur':        int(h2h_v_ext),
    }

    return pd.DataFrame([features])


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="header-container">
    <img src="data:image/png;base64,{logo_image}" class="logo-img"><br>
    <h1 class="main-title">FOOTPREDICT</h1>
    <p class="subtitle">Prédiction de matchs La Liga par Intelligence Artificielle</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# LISTE DES MATCHS
# ─────────────────────────────────────────────
st.markdown('<p class="section-title">📅 Prochains Matchs La Liga</p>', unsafe_allow_html=True)

matches = get_fixtures_from_db()
df_features = load_features()

if not matches:
    st.warning("⚠️ Aucun match disponible. Lancez d'abord get_fixtures.py.")
else:
    cols = st.columns(3)
    for i, match in enumerate(matches):
        with cols[i % 3]:
            date_formatee = match['date'].strftime("%d/%m/%Y à %Hh%M")
            st.markdown(f"""
            <div class="match-card">
                <div style="display:flex;justify-content:space-around;align-items:center;width:100%;">
                    <div style="text-align:center;width:40%;">
                        <img src="{match['home_crest']}" style="width:45px;height:45px;object-fit:contain;">
                        <div class="match-teams">{match['home_team']}</div>
                    </div>
                    <div class="match-vs">VS</div>
                    <div style="text-align:center;width:40%;">
                        <img src="{match['away_crest']}" style="width:45px;height:45px;object-fit:contain;">
                        <div class="match-teams">{match['away_team']}</div>
                    </div>
                </div>
                <div class="match-date">📅 {date_formatee}</div>
            </div>
            """, unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("📊 Stats", key=f"stats_{match['fixture_id']}"):
                    st.session_state['stats_match'] = match
                    st.session_state['pred_match'] = None
            with col_b:
                if st.button("🔮 Prédire", key=f"pred_{match['fixture_id']}"):
                    st.session_state['pred_match'] = match
                    st.session_state['stats_match'] = None


# ─────────────────────────────────────────────
# MODALE STATS
# ─────────────────────────────────────────────
if st.session_state.get('stats_match'):
    match = st.session_state['stats_match']
    home_csv = convert_team_name(match['home_team'])
    away_csv = convert_team_name(match['away_team'])

    if home_csv is None or away_csv is None:
        st.warning("⚠️ Statistiques non disponibles pour une de ces équipes.")
        st.session_state['stats_match'] = None
    else:
        stats_home = get_team_stats(df_features, home_csv)
        stats_away = get_team_stats(df_features, away_csv)
        h2h = get_h2h(df_features, home_csv, away_csv)

        h2h_v_home  = h2h['v_home'] if h2h else '-'
        h2h_nuls    = h2h['nuls'] if h2h else '-'
        h2h_v_away  = h2h['v_away'] if h2h else '-'
        h2h_caption = f"Sur les {h2h['total']} dernières confrontations" if h2h else "Aucune confrontation dans le dataset"

        html_stats = (
            '<div class="modal-overlay"></div>'
            '<div class="modal-card">'
                '<div class="modal-header">'
                    '<div style="display:flex;justify-content:center;align-items:center;gap:1rem;margin-bottom:0.5rem;">'
                        f'<img src="{match["home_crest"]}" style="width:40px;height:40px;object-fit:contain;">'
                        '<div class="modal-title">📊 Statistiques du match</div>'
                        f'<img src="{match["away_crest"]}" style="width:40px;height:40px;object-fit:contain;">'
                    '</div>'
                    f'<div class="modal-subtitle">{match["home_team"]} vs {match["away_team"]}</div>'
                '</div>'
                '<div class="modal-grid">'
                    '<div class="modal-section">'
                        f'<div style="text-align:center;margin-bottom:0.5rem;"><img src="{match["home_crest"]}" style="width:35px;height:35px;object-fit:contain;"></div>'
                        f'<div class="modal-section-title">🏠 {match["home_team"]}</div>'
                        f'<div class="stat-row"><span class="stat-label">Victoires</span><span class="stat-value">{stats_home["victoires"]}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">Nuls</span><span class="stat-value">{stats_home["nuls"]}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">Défaites</span><span class="stat-value">{stats_home["defaites"]}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">Buts / match</span><span class="stat-value">{stats_home["buts_moy"]}</span></div>'
                    '</div>'
                    '<div class="modal-section">'
                        '<div class="modal-section-title">⚔️ Face à Face</div>'
                        f'<div class="stat-row"><span class="stat-label">🏠 Victoires {match["home_team"]}</span><span class="stat-value">{h2h_v_home}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">🤝 Nuls</span><span class="stat-value">{h2h_nuls}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">✈️ Victoires {match["away_team"]}</span><span class="stat-value">{h2h_v_away}</span></div>'
                        f'<div class="stat-caption">{h2h_caption}</div>'
                    '</div>'
                    '<div class="modal-section">'
                        f'<div style="text-align:center;margin-bottom:0.5rem;"><img src="{match["away_crest"]}" style="width:35px;height:35px;object-fit:contain;"></div>'
                        f'<div class="modal-section-title">✈️ {match["away_team"]}</div>'
                        f'<div class="stat-row"><span class="stat-label">Victoires</span><span class="stat-value">{stats_away["victoires"]}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">Nuls</span><span class="stat-value">{stats_away["nuls"]}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">Défaites</span><span class="stat-value">{stats_away["defaites"]}</span></div>'
                        f'<div class="stat-row"><span class="stat-label">Buts / match</span><span class="stat-value">{stats_away["buts_moy"]}</span></div>'
                    '</div>'
                '</div>'
                '<div style="text-align:center;margin-top:1rem;">'
                    '<a href="/" target="_self" class="close-btn">❌ Fermer</a>'
                '</div>'
            '</div>'
        )
        st.markdown(html_stats, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MODALE PRÉDICTION
# ─────────────────────────────────────────────
if st.session_state.get('pred_match'):
    match = st.session_state['pred_match']
    home_csv = convert_team_name(match['home_team'])
    away_csv = convert_team_name(match['away_team'])

    if home_csv is None or away_csv is None:
        st.warning("⚠️ Prédiction non disponible pour une de ces équipes.")
        st.session_state['pred_match'] = None
    else:
        model, le = load_model()
        X = construire_features(df_features, home_csv, away_csv)
        proba = model.predict_proba(X)[0]
        classes = le.classes_

        prob_A = round(proba[list(classes).index('A')] * 100, 1)
        prob_D = round(proba[list(classes).index('D')] * 100, 1)
        prob_H = round(proba[list(classes).index('H')] * 100, 1)
        confiance = round(float(proba.max()) * 100, 1)

        pred = classes[proba.argmax()]
        labels = {
            'H': f'🏆 Victoire {match["home_team"]}',
            'D': '🤝 Match Nul',
            'A': f'✈️ Victoire {match["away_team"]}'
        }
        pred_label = labels[pred]

        html_pred = (
            '<div class="modal-overlay"></div>'
            '<div class="modal-card">'
                '<div class="modal-header">'
                    '<div style="display:flex;justify-content:center;align-items:center;gap:1rem;margin-bottom:0.5rem;">'
                        f'<img src="{match["home_crest"]}" style="width:40px;height:40px;object-fit:contain;">'
                        '<div class="modal-title">🔮 Prédiction</div>'
                        f'<img src="{match["away_crest"]}" style="width:40px;height:40px;object-fit:contain;">'
                    '</div>'
                    f'<div class="modal-subtitle">{match["home_team"]} vs {match["away_team"]}</div>'
                '</div>'
                '<div class="pred-result">'
                    '<div class="pred-label">Résultat prédit</div>'
                    f'<div class="pred-value">{pred_label}</div>'
                    f'<div class="pred-confidence">Confiance : {confiance}%</div>'
                '</div>'
                '<div class="pred-grid">'
                    '<div class="pred-cell">'
                        f'<img src="{match["home_crest"]}" style="width:30px;height:30px;object-fit:contain;">'
                        f'<div class="pred-cell-label">Victoire {match["home_team"]}</div>'
                        f'<div class="pred-cell-value">{prob_H}%</div>'
                    '</div>'
                    '<div class="pred-cell">'
                        '<div style="font-size:1.5rem;">🤝</div>'
                        '<div class="pred-cell-label">Match Nul</div>'
                        f'<div class="pred-cell-value">{prob_D}%</div>'
                    '</div>'
                    '<div class="pred-cell">'
                        f'<img src="{match["away_crest"]}" style="width:30px;height:30px;object-fit:contain;">'
                        f'<div class="pred-cell-label">Victoire {match["away_team"]}</div>'
                        f'<div class="pred-cell-value">{prob_A}%</div>'
                    '</div>'
                '</div>'
                '<div class="pred-warning">'
                    '⚠️ Prédiction basée sur des données historiques. Ne garantit pas l\'issue réelle du match.'
                '</div>'
                '<div style="text-align:center;">'
                    '<a href="/" target="_self" class="close-btn">❌ Fermer</a>'
                '</div>'
            '</div>'
        )
        st.markdown(html_pred, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align:center;color:#94a3b8;font-size:0.85rem;padding:2rem 0;'>
    FootPredict © 2026 • ECE Bordeaux B3 Data/IA<br>
    RHARBI Younes • BENMANSOUR Akram • WALID Tamairt
</div>
""", unsafe_allow_html=True)