# =================================================================
# COMANDA DE PORNIRE:
# py -m streamlit run app.py
# =================================================================

import streamlit as st
import google.generativeai as genai
import re

# --- CONFIGURARE AI ---
API_KEY = "AIzaSyAgXF-mcM-6Zhy-dVTENqJ83418RNScqBI"
genai.configure(api_key=API_KEY)

st.set_page_config(page_title="Buyback Pro v8.6", layout="wide")

# --- FUNCȚIE DE AUTODETECȚIE MODEL ---
@st.cache_resource
def ia_model_activ():
    try:
        # Scanăm modelele disponibile în contul tău
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                # Prioritizăm versiunile Flash (rapide și ieftine)
                if 'gemini-1.5-flash' in m.name:
                    return genai.GenerativeModel(m.name)
        # Dacă nu găsește Flash, ia primul model disponibil
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        return genai.GenerativeModel(models[0]) if models else None
    except Exception as e:
        st.error(f"Eroare la scanarea modelelor: {e}")
        return None

model_ai = ia_model_activ()

st.title("🚗 Evaluator Auto Expert - Brașov")
if model_ai:
    st.caption(f"Motor activ: {model_ai.model_name} | Aggressive Dealer Mode: -10%")
else:
    st.error("Nu s-a găsit niciun model AI compatibil. Verifică API Key-ul.")

# --- FORMULAR DATE ---
with st.container():
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📌 Identitate")
        marca = st.text_input("Marca", "BMW")
        model_auto = st.text_input("Model", "Seria 3")
        an = st.number_input("An Fabricație", 1990, 2026, 2019)
        caroserie = st.selectbox("Caroserie", ["Sedan", "Break", "SUV", "Hatchback", "Coupe"])

    with col2:
        st.subheader("⚙️ Specificații")
        combustibil = st.selectbox("Combustibil", ["Diesel", "Benzină", "Hibrid", "GPL", "Electric"])
        motor = st.text_input("Motor", "2.0d")
        putere = st.number_input("Putere (CP)", value=190)
        km = st.number_input("Kilometraj (km)", value=150000, step=5000)

    with col3:
        st.subheader("💰 Business")
        marja = st.number_input("Marja Ta (€)", value=2000)
        reparatii = st.number_input("Reparații (€)", value=0)
        negociere = st.number_input("Negociere (€)", value=300)

st.divider()
detalii = st.text_area("Defecte/Detalii (ex: volan tocit, aripă zgâriată)")

if st.button("🚀 GENEREAZĂ EVALUARE", use_container_width=True):
    if model_ai:
        with st.spinner("AI-ul caută prețul minim de piață..."):
            prompt = f"""
            Estimează prețul de vânzare în Euro (piața din România) pentru:
            {marca} {model_auto}, {an}, {motor}, {putere}CP, {km}km.
            Defecte: {detalii if detalii else "Fără defecte"}.
            Răspunde DOAR cu cifra.
            """
            
            try:
                response = model_ai.generate_content(prompt)
                numere = re.findall(r'\d+', response.text.replace('.', '').replace(',', ''))
                
                if numere:
                    pret_piata = int(numere[0])
                    # --- AGGRESSIVE DEALER MODE: -10% ---
                    # Aplicăm deducerea de siguranță cerută de tine
                    pret_sigur = int(pret_piata * 0.90)
                    oferta_finala = pret_sigur - marja - reparatii - negociere
                    
                    st.divider()
                    c1, c2 = st.columns(2)
                    with c1:
                        st.metric("PREȚ VÂNZARE ESTIMAT", f"{pret_piata} €")
                        st.metric("VALOARE PIAȚĂ SIGURĂ", f"{pret_sigur} €", "-10%")
                    with c2:
                        st.error(f"### OFERTĂ ACHIZIȚIE\n## {oferta_finala} €")
                        st.write(f"Profitul tău de {marja} € este protejat.")
                else:
                    st.error("AI-ul nu a returnat o cifră validă.")
            except Exception as e:
                st.error(f"Eroare la generare: {e}")
