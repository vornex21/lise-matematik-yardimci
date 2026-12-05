import streamlit as st
from datetime import date

# ====================== SAYFA AYARI ======================
st.set_page_config(
    page_title="Ders Yardımcım",
    layout="centered",
    page_icon="🎓"
)

# ====================== SESSION STATE ======================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "streak" not in st.session_state:
    st.session_state.streak = 0
if "theme" not in st.session_state:
    st.session_state.theme = "Neon Dark"

# ====================== TEMA CSS'LERİ ======================
themes = {
    "Neon Dark": """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 40%, #0f1a2e 100%);
        color: #e0f7ff;
    }
    h1, h2, h3 {
        background: linear-gradient(90deg, #00f5ff, #ff00ff, #00ff88);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d0d1f, #1a0d2e);
        border-right: 2px solid #00f5ff;
    }
    .stButton > button {
        background: linear-gradient(90deg, #00f5ff, #ff00aa);
        color: black;
        border-radius: 12px;
        font-weight: bold;
    }
    </style>
    """,

    "Altın & Beyaz": """
    <style>
    .stApp {
        background: linear-gradient(135deg, #fffdf5 0%, #fdf6e3 50%, #fff8e7 100%);
        color: #3d2b1f;
    }
    h1, h2, h3 {
        background: linear-gradient(90deg, #b8860b, #daa520, #ffd700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #fffaf0, #f5e6c8);
        border-right: 3px solid #daa520;
    }
    .stButton > button {
        background: linear-gradient(90deg, #daa520, #ffd700);
        color: #3d2b1f;
        border-radius: 12px;
        font-weight: bold;
        border: 1px solid #b8860b;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #ffd700, #ffec8b);
    }
    </style>
    """,

    "Midnight": """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 50%, #0f0f0f 100%);
        color: #e0e0e0;
    }
    h1, h2, h3 {
        color: #ffffff !important;
        text-shadow: 0 0 10px rgba(255,255,255,0.3);
    }
    [data-testid="stSidebar"] {
        background: #111111;
        border-right: 1px solid #333;
    }
    .stButton > button {
        background: #222;
        color: white;
        border: 1px solid #444;
        border-radius: 10px;
    }
    .stButton > button:hover {
        background: #333;
        border-color: #666;
    }
    </style>
    """,

    "Ocean Blue": """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0a192f 0%, #112240 50%, #0a192f 100%);
        color: #ccd6f6;
    }
    h1, h2, h3 {
        background: linear-gradient(90deg, #64ffda, #00b4d8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    [data-testid="stSidebar"] {
        background: #0a192f;
        border-right: 2px solid #64ffda;
    }
    .stButton > button {
        background: linear-gradient(90deg, #00b4d8, #0077b6);
        color: white;
        border-radius: 12px;
        font-weight: bold;
    }
    </style>
    """
}

# Seçilen temayı uygula
st.markdown(themes[st.session_state.theme], unsafe_allow_html=True)

# ====================== BASİT MÜFREDAT ======================
CURRICULUM = {
    "9. Sınıf": {
        "Matematik": ["Kümeler", "Denklemler", "Üçgenler"],
        "Fizik": ["Hareket", "Kuvvet", "Enerji"]
    },
    "10. Sınıf": {
        "Matematik": ["Fonksiyonlar", "Polinomlar"],
        "Fizik": ["Elektrik", "Dalgalar"]
    },
    "11. Sınıf": {
        "Matematik": ["Trigonometri", "Analitik Geometri"],
        "Fizik": ["Newton Yasaları", "Momentum"]
    },
    "12. Sınıf / YKS": {
        "Matematik": ["Limit", "Türev", "İntegral"],
        "Fizik": ["Çembersel Hareket", "Modern Fizik"]
    }
}

# ====================== SIDEBAR ======================
with st.sidebar:
    st.title("🎓 Ders Yardımcım")
    
    st.markdown("### 🎨 Tema Seçimi")
    selected_theme = st.radio(
        "Tema",
        options=list(themes.keys()),
        index=list(themes.keys()).index(st.session_state.theme),
        label_visibility="collapsed"
    )
    
    # Tema değiştiyse güncelle ve yeniden çalıştır
    if selected_theme != st.session_state.theme:
        st.session_state.theme = selected_theme
        st.rerun()
    
    st.markdown("---")
    
    selected_grade = st.selectbox("🏫 Sınıf", list(CURRICULUM.keys()))
    selected_subject = st.selectbox("📚 Ders", list(CURRICULUM[selected_grade].keys()))
    selected_topic = st.selectbox("📖 Konu", CURRICULUM[selected_grade][selected_subject])
    
    st.markdown("---")
    st.metric("🔥 Streak", f"{st.session_state.streak} Gün")

# ====================== ANA EKRAN ======================
st.title("📚 Ders Yardımcım")
st.caption(f"Aktif Tema: **{st.session_state.theme}**")

st.info(f"**Seçilen:** {selected_grade} → {selected_subject} → {selected_topic}")

# Sohbet geçmişi
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Sohbet girişi
if prompt := st.chat_input("Sorunuzu yazın..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = f"**{selected_topic}** konusuyla ilgili sorunuzu aldım.\n\nŞu an tema testi modundayız. İstediğin temayı soldan seçebilirsin!"
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
