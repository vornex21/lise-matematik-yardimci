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
        border: none;
    }
    </style>
    """,

    "Altın & Beyaz": """
    <style>
    .stApp {
        background: linear-gradient(145deg, #0f0e0d 0%, #1a1714 40%, #12100e 100%);
        color: #f5e8c7;
    }
    h1, h2, h3 {
        background: linear-gradient(90deg, #f6e27a, #d4af37, #f9e79f, #c9a227);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        text-shadow: 0 0 20px rgba(212, 175, 55, 0.3);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #141210 0%, #1c1915 100%);
        border-right: 2px solid #d4af37;
        box-shadow: 4px 0 20px rgba(212, 175, 55, 0.15);
    }
    .stButton > button {
        background: linear-gradient(135deg, #d4af37, #f6e27a, #c9a227);
        color: #1a1510;
        border-radius: 12px;
        font-weight: 700;
        border: none;
        box-shadow: 0 4px 15px rgba(212, 175, 55, 0.4);
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #f6e27a, #ffec8b, #d4af37);
        box-shadow: 0 6px 20px rgba(212, 175, 55, 0.6);
        transform: translateY(-1px);
    }
    [data-testid="stMetric"] {
        background: rgba(212, 175, 55, 0.08);
        border: 1px solid rgba(212, 175, 55, 0.3);
        border-radius: 12px;
    }
    </style>
    """,

    "Midnight": """
    <style>
    .stApp {
        background: linear-gradient(135deg, #050505 0%, #0f0f0f 50%, #080808 100%);
        color: #e0e0e0;
    }
    h1, h2, h3 {
        color: #ffffff !important;
        text-shadow: 0 0 15px rgba(255,255,255,0.25);
    }
    [data-testid="stSidebar"] {
        background: #0a0a0a;
        border-right: 1px solid #222;
    }
    .stButton > button {
        background: #1a1a1a;
        color: white;
        border: 1px solid #333;
        border-radius: 10px;
    }
    .stButton > button:hover {
        background: #252525;
        border-color: #555;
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
        background: linear-gradient(90deg, #64ffda, #00b4d8, #48cae4);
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
        border: none;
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

    # Tema seçimi (selectbox ile)
    theme_options = list(themes.keys())
    selected_theme = st.selectbox(
        "🎨 Tema",
        options=theme_options,
        index=theme_options.index(st.session_state.theme)
    )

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
st.caption(f"Aktif Tema → **{st.session_state.theme}**")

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
        response = f"**{selected_topic}** konusuyla ilgili sorunuzu aldım.\n\nTema seçimini soldan selectbox ile değiştirebilirsin."
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
