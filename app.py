import streamlit as st
from google import genai
from google.genai import types
import os
from datetime import date
import time

# ====================== SAYFA AYARI ======================
st.set_page_config(
    page_title="Ders Yardımcım",
    layout="centered",
    page_icon="🎓",
    initial_sidebar_state="expanded"
)

# ====================== SESSION STATE ======================
defaults = {
    "messages": [],
    "streak": 0,
    "theme": "Neon Dark",
    "pomodoro_end_time": None,
    "pomodoro_mode": "work",
    "last_used_date": None,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

today = date.today()

# ====================== GEMINI CLIENT ======================
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

if api_key and "gemini_client" not in st.session_state:
    st.session_state.gemini_client = genai.Client(api_key=api_key)

# ====================== TEMA CSS ======================
themes = {
    "Neon Dark": """
    <style>
    .stApp { background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 40%, #0f1a2e 100%); color: #e0f7ff; }
    h1, h2, h3 { background: linear-gradient(90deg, #00f5ff, #ff00ff, #00ff88); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #0d0d1f, #1a0d2e); border-right: 2px solid #00f5ff; }
    .stButton > button { background: linear-gradient(90deg, #00f5ff, #ff00aa); color: black; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """,
    "Altın & Beyaz": """
    <style>
    .stApp { background: linear-gradient(145deg, #0f0e0d 0%, #1a1714 40%, #12100e 100%); color: #f5e8c7; }
    h1, h2, h3 { background: linear-gradient(90deg, #f6e27a, #d4af37, #f9e79f); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #141210, #1c1915); border-right: 2px solid #d4af37; }
    .stButton > button { background: linear-gradient(135deg, #d4af37, #f6e27a); color: #1a1510; border-radius: 12px; font-weight: 700; border: none; }
    </style>
    """,
    "Midnight": """
    <style>
    .stApp { background: linear-gradient(135deg, #050505 0%, #0f0f0f 50%, #080808 100%); color: #e0e0e0; }
    h1, h2, h3 { color: #ffffff !important; }
    [data-testid="stSidebar"] { background: #0a0a0a; border-right: 1px solid #222; }
    .stButton > button { background: #1a1a1a; color: white; border: 1px solid #333; border-radius: 10px; }
    </style>
    """,
    "Ocean Blue": """
    <style>
    .stApp { background: linear-gradient(135deg, #0a192f 0%, #112240 50%, #0a192f 100%); color: #ccd6f6; }
    h1, h2, h3 { background: linear-gradient(90deg, #64ffda, #00b4d8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #0a192f; border-right: 2px solid #64ffda; }
    .stButton > button { background: linear-gradient(90deg, #00b4d8, #0077b6); color: white; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """,
    "Cyberpunk": """
    <style>
    .stApp { background: linear-gradient(135deg, #0d0221 0%, #1a0533 50%, #0d0221 100%); color: #f0e6ff; }
    h1, h2, h3 { background: linear-gradient(90deg, #ff00ff, #00ffff, #ff00aa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #12002b; border-right: 2px solid #ff00ff; }
    .stButton > button { background: linear-gradient(90deg, #ff00ff, #00ffff); color: black; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """,
    "Rose Gold": """
    <style>
    .stApp { background: linear-gradient(135deg, #1a1214 0%, #2a1f22 50%, #1a1214 100%); color: #f8e1e7; }
    h1, h2, h3 { background: linear-gradient(90deg, #e8b4b8, #f6d4d8, #d4a5a5); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #1f1618; border-right: 2px solid #e8b4b8; }
    .stButton > button { background: linear-gradient(90deg, #e8b4b8, #f6d4d8); color: #2a1f22; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """,
    "Forest": """
    <style>
    .stApp { background: linear-gradient(135deg, #0b1a12 0%, #12261c 50%, #0b1a12 100%); color: #d8f3dc; }
    h1, h2, h3 { background: linear-gradient(90deg, #95d5b2, #52b788, #40916c); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #0f1f16; border-right: 2px solid #52b788; }
    .stButton > button { background: linear-gradient(90deg, #52b788, #95d5b2); color: #0b1a12; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """
}

st.markdown(themes[st.session_state.theme], unsafe_allow_html=True)

# ====================== MÜFREDAT ======================
CURRICULUM = {
    "9. Sınıf": {
        "Matematik": ["Mantık", "Kümeler", "Denklem ve Eşitsizlikler", "Üçgenler"],
        "Fizik": ["Hareket ve Kuvvet", "İş Güç Enerji", "Madde"],
        "Kimya": ["Atom", "Periyodik Sistem", "Maddenin Halleri"],
        "Biyoloji": ["Hücre", "Canlıların Yapısı"],
        "Türk Dili ve Edebiyatı": ["Hikaye", "Şiir", "Roman"],
        "Tarih": ["İlk Çağ", "Türk İslam Tarihi"],
        "Coğrafya": ["Doğal Sistemler", "İklim"]
    },
    "10. Sınıf": {
        "Matematik": ["Fonksiyonlar", "Polinomlar", "Olasılık"],
        "Fizik": ["Elektrik", "Dalgalar", "Optik"],
        "Kimya": ["Mol", "Asit Baz", "Tepkimeler"],
        "Biyoloji": ["Kalıtım", "Ekosistem"],
        "Türk Dili ve Edebiyatı": ["Hikaye", "Şiir"],
        "Tarih": ["Osmanlı"],
        "Coğrafya": ["Nüfus", "Yer Şekilleri"]
    },
    "11. Sınıf": {
        "Matematik": ["Trigonometri", "Analitik Geometri", "Olasılık"],
        "Fizik": ["Newton", "Momentum", "Manyetizma"],
        "Kimya": ["Gazlar", "Denge"],
        "Biyoloji": ["Sistemler", "Dolaşım", "Solunum"],
        "Türk Dili ve Edebiyatı": ["Cumhuriyet Dönemi"],
        "Tarih": ["Yakın Çağ"]
    },
    "12. Sınıf / YKS": {
        "Matematik": ["Limit", "Türev", "İntegral", "Diziler"],
        "Fizik": ["Çembersel Hareket", "Modern Fizik"],
        "Kimya": ["Organik", "Elektrokimya"],
        "Biyoloji": ["DNA", "Fotosentez", "Solunum"],
        "Türk Dili ve Edebiyatı": ["Roman", "Şiir", "Deneme"],
        "Tarih": ["Milli Mücadele", "Atatürkçülük"]
    }
}

# ====================== GEMINI ======================
def ask_gemini(prompt_text: str):
    if "gemini_client" not in st.session_state:
        return "⚠️ API anahtarı yok. Secrets'a `GEMINI_API_KEY` ekleyin."

    sys_instruction = (
        f"Sen uzman bir öğretmensin. Seviye: {selected_grade}, Ders: {selected_subject}, Konu: {selected_topic}. "
        f"MEB'e uygun, açık, adım adım ve motive edici Türkçe anlat."
    )

    contents = []
    for msg in st.session_state.messages[-6:]:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt_text)]))

    try:
        response = st.session_state.gemini_client.models.generate_content(
            model="gemini-3.8-flash",
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=sys_instruction, temperature=0.4)
        )
        return response.text
    except Exception as e:
        return f"⚠️ Hata: {str(e)}"

# ====================== SIDEBAR ======================
with st.sidebar:
    st.title("🎓 Ders Yardımcım")

    # Tema (sadece bir tane)
    selected_theme = st.selectbox(
        "🎨 Tema",
        options=list(themes.keys()),
        index=list(themes.keys()).index(st.session_state.theme),
        key="theme_selector"
    )
    if selected_theme != st.session_state.theme:
        st.session_state.theme = selected_theme
        st.rerun()

    st.markdown("---")

    selected_grade = st.selectbox("🏫 Sınıf", list(CURRICULUM.keys()), key="grade")
    selected_subject = st.selectbox("📚 Ders", list(CURRICULUM[selected_grade].keys()), key="subject")
    selected_topic = st.selectbox("📖 Konu", CURRICULUM[selected_grade][selected_subject], key="topic")

    st.markdown("---")

    # ========== STABİL POMODORO ==========
    st.subheader("⏱️ Pomodoro")

    now = time.time()
    if st.session_state.pomodoro_end_time and now < st.session_state.pomodoro_end_time:
        remaining = int(st.session_state.pomodoro_end_time - now)
        mins, secs = divmod(remaining, 60)
        mode = "Çalışma" if st.session_state.pomodoro_mode == "work" else "Mola"
        st.success(f"**{mode}**  →  {mins:02d}:{secs:02d}")
        st.caption("Süre bitince butona tekrar basarak yeni tur başlatabilirsin.")
    else:
        if st.session_state.pomodoro_end_time:
            st.info("Süre bitti!")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶ 25 dk", use_container_width=True, key="start_work"):
            st.session_state.pomodoro_end_time = time.time() + 25 * 60
            st.session_state.pomodoro_mode = "work"
            st.rerun()
    with col2:
        if st.button("☕ 5 dk", use_container_width=True, key="start_break"):
            st.session_state.pomodoro_end_time = time.time() + 5 * 60
            st.session_state.pomodoro_mode = "break"
            st.rerun()

    if st.button("⏹ Sıfırla", use_container_width=True, key="reset_pomo"):
        st.session_state.pomodoro_end_time = None
        st.rerun()

    st.markdown("---")
    st.metric("🔥 Streak", f"{st.session_state.streak} Gün")

# ====================== ANA EKRAN ======================
st.title("📚 Ders Yardımcım")
st.caption(f"{selected_grade} → {selected_subject} → **{selected_topic}**")

# Butonlar
c1, c2, c3 = st.columns(3)
with c1:
    if st.button("📝 Konu Özeti", use_container_width=True):
        prompt = f"{selected_topic} konusunu {selected_grade} seviyesinde özetle. Temel kavramlar ve önemli noktaları yaz."
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()
with c2:
    if st.button("🧪 Mini Test", use_container_width=True):
        prompt = f"{selected_topic} ile ilgili 3 çoktan seçmeli soru yaz. Cevapları en sonda göster."
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()
with c3:
    if st.button("🗑️ Temizle", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Mesajlar
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Eğer son mesaj kullanıcıdan geldiyse Gemini'ye sor
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    with st.chat_message("assistant"):
        with st.spinner("Cevap hazırlanıyor..."):
            answer = ask_gemini(st.session_state.messages[-1]["content"])
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

        if st.session_state.last_used_date != today and "⚠️" not in answer:
            st.session_state.streak += 1
            st.session_state.last_used_date = today
            st.toast("Streak arttı! 🔥")

# Chat input
if prompt := st.chat_input("Sorunuzu yazın..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.rerun()
