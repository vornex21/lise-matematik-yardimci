import streamlit as st
from google import genai
from google.genai import types
import os
from datetime import date
import time
from PIL import Image
from pypdf import PdfReader
import io
import requests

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
    "uploaded_file": None,
    "selected_ai": "Gemini 3.8 Flash"
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

today = date.today()

# ====================== API KEYS ======================
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY")

if GEMINI_API_KEY and "gemini_client" not in st.session_state:
    st.session_state.gemini_client = genai.Client(api_key=GEMINI_API_KEY)

# ====================== TEMA ======================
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
    h1, h2, h3 { background: linear-gradient(90deg, #ff00ff, #00ffff); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #12002b; border-right: 2px solid #ff00ff; }
    .stButton > button { background: linear-gradient(90deg, #ff00ff, #00ffff); color: black; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """,
    "Rose Gold": """
    <style>
    .stApp { background: linear-gradient(135deg, #1a1214 0%, #2a1f22 50%, #1a1214 100%); color: #f8e1e7; }
    h1, h2, h3 { background: linear-gradient(90deg, #e8b4b8, #f6d4d8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #1f1618; border-right: 2px solid #e8b4b8; }
    .stButton > button { background: linear-gradient(90deg, #e8b4b8, #f6d4d8); color: #2a1f22; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """,
    "Forest": """
    <style>
    .stApp { background: linear-gradient(135deg, #0b1a12 0%, #12261c 50%, #0b1a12 100%); color: #d8f3dc; }
    h1, h2, h3 { background: linear-gradient(90deg, #95d5b2, #52b788); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    [data-testid="stSidebar"] { background: #0f1f16; border-right: 2px solid #52b788; }
    .stButton > button { background: linear-gradient(90deg, #52b788, #95d5b2); color: #0b1a12; border-radius: 12px; font-weight: bold; border: none; }
    </style>
    """
}
st.markdown(themes[st.session_state.theme], unsafe_allow_html=True)

# ====================== MÜFREDAT ======================
CURRICULUM = {
    "9. Sınıf": {
        "Matematik": [
            "Mantık (Önermeler)",
            "Kümeler",
            "Denklem ve Eşitsizlikler",
            "Üçgenler (Açı, Eşlik, Benzerlik)",
            "Üçgenlerde Alan ve Yardımcı Elemanlar",
            "Veri ve İstatistik"
        ],
        "Fizik": [
            "Fizik Bilimine Giriş",
            "Madde ve Özellikleri",
            "Hareket ve Kuvvet",
            "İş, Güç ve Enerji",
            "Isı ve Sıcaklık",
            "Elektrostatik"
        ],
        "Kimya": [
            "Kimya Bilimi",
            "Atom ve Periyodik Sistem",
            "Kimyasal Türler Arası Etkileşimler",
            "Maddenin Halleri",
            "Doğa ve Kimya"
        ],
        "Biyoloji": [
            "Canlıların Temel Bileşenleri",
            "Hücre",
            "Canlılar Dünyası ve Sınıflandırma"
        ],
        "Türk Dili ve Edebiyatı": [
            "Hikaye",
            "Şiir",
            "Masal ve Fabl",
            "Roman",
            "Tiyatro",
            "Biyografi / Otobiyografi"
        ],
        "Tarih": [
            "Tarih ve Zaman",
            "İnsanlığın İlk Dönemleri",
            "Orta Çağ'da Dünya",
            "İlk Türk Devletleri",
            "İslam Medeniyetinin Doğuşu",
            "Türklerin İslamiyet'i Kabulü"
        ],
        "Coğrafya": [
            "Doğal Sistemler",
            "Dünya'nın Şekli ve Hareketleri",
            "İklim Bilgisi",
            "Beşeri Sistemler",
            "Çevre ve Toplum"
        ]
    },
    "10. Sınıf": {
        "Matematik": [
            "Sayma ve Olasılık",
            "Fonksiyonlar",
            "Polinomlar",
            "İkinci Dereceden Denklemler",
            "Dörtgenler ve Çokgenler",
            "Uzay Geometri"
        ],
        "Fizik": [
            "Elektrik ve Manyetizma",
            "Basınç ve Kaldırma Kuvveti",
            "Dalgalar",
            "Optik"
        ],
        "Kimya": [
            "Kimyanın Temel Kanunları ve Mol",
            "Kimyasal Tepkimeler ve Hesaplamalar",
            "Karışımlar",
            "Asitler, Bazlar ve Tuzlar",
            "Kimya Her Yerde"
        ],
        "Biyoloji": [
            "Hücre Bölünmeleri (Mitoz - Mayoz)",
            "Kalıtım",
            "Ekosistem Ekolojisi"
        ],
        "Türk Dili ve Edebiyatı": [
            "Hikaye",
            "Şiir (Divan ve Halk)",
            "Destan ve Efsane",
            "Roman",
            "Tiyatro"
        ],
        "Tarih": [
            "Selçuklu Dönemi",
            "Beylikten Devlete Osmanlı",
            "Osmanlı Devleti'nin Yükselmesi",
            "Osmanlı Merkez ve Taşra Teşkilatı"
        ],
        "Coğrafya": [
            "Dünya'nın Tektonik Oluşumu",
            "İç ve Dış Kuvvetler",
            "Türkiye'de Yer Şekilleri",
            "Nüfus ve Yerleşme",
            "Afetler"
        ]
    },
    "11. Sınıf": {
        "Matematik": [
            "Trigonometri",
            "Analitik Geometri",
            "Fonksiyonlarda Uygulamalar",
            "Çember ve Daire",
            "Olasılık",
            "İkinci Dereceden Eşitsizlikler"
        ],
        "Fizik": [
            "Vektörler ve Bağıl Hareket",
            "Newton'ın Hareket Yasaları",
            "İş, Enerji ve Momentum",
            "Elektriksel Kuvvet ve Alan",
            "Manyetizma ve İndüksiyon"
        ],
        "Kimya": [
            "Modern Atom Teorisi",
            "Gazlar",
            "Sıvı Çözeltiler",
            "Kimyasal Tepkimelerde Enerji",
            "Tepkime Hızları ve Denge",
            "Asit-Baz Dengesi"
        ],
        "Biyoloji": [
            "Sinir Sistemi",
            "Endokrin Sistem",
            "Duyu Organları",
            "Destek ve Hareket",
            "Sindirim, Dolaşım, Solunum, Boşaltım",
            "Üreme Sistemi"
        ],
        "Türk Dili ve Edebiyatı": [
            "Cumhuriyet Dönemi Hikaye",
            "Şiir Akımları",
            "Roman",
            "Tiyatro",
            "Deneme ve Eleştiri"
        ],
        "Tarih": [
            "17. ve 18. Yüzyıl Osmanlı",
            "Devrimler Çağı",
            "19. Yüzyıl Osmanlı ve Dünya",
            "I. Dünya Savaşı öncesi gelişmeler"
        ],
        "Coğrafya": [
            "Türkiye'nin Beşeri ve Ekonomik Coğrafyası",
            "Küresel Ortam: Bölgeler ve Ülkeler",
            "Çevre ve Toplum"
        ]
    },
    "12. Sınıf / YKS": {
        "Matematik": [
            "Üstel ve Logaritmik Fonksiyonlar",
            "Diziler",
            "Trigonometri (İleri)",
            "Limit ve Süreklilik",
            "Türev",
            "İntegral",
            "Çemberin Analitik İncelemesi"
        ],
        "Fizik": [
            "Çembersel Hareket",
            "Kütle Çekim ve Kepler Yasaları",
            "Basit Harmonik Hareket",
            "Dalga Mekaniği",
            "Elektromanyetik Dalgalar",
            "Atom Fiziği ve Radyoaktivite",
            "Modern Fizik"
        ],
        "Kimya": [
            "Redoks Tepkimeleri",
            "Elektrokimya (Piller ve Elektroliz)",
            "Organik Kimyaya Giriş",
            "Hidrokarbonlar",
            "Fonksiyonel Gruplar (Alkol, Eter, Aldehit, Keton, Asit, Ester)"
        ],
        "Biyoloji": [
            "Nükleik Asitler (DNA - RNA)",
            "Genetik Şifre ve Protein Sentezi",
            "Canlılarda Enerji Dönüşümleri",
            "Fotosentez ve Kemosentez",
            "Hücresel Solunum",
            "Bitki Biyolojisi"
        ],
        "Türk Dili ve Edebiyatı": [
            "Cumhuriyet Dönemi Şiir",
            "Cumhuriyet Dönemi Roman",
            "Tiyatro",
            "Deneme ve Söylev"
        ],
        "Tarih": [
            "Milli Mücadele",
            "Atatürkçülük ve İnkılaplar",
            "İki Dünya Savaşı Arası Dönem",
            "II. Dünya Savaşı ve Sonrası",
            "Soğuk Savaş ve Yumuşama"
        ]
    }
}
# ====================== AI FONKSİYONLARI ======================
def ask_gemini(prompt_text, model_name="gemini-3.8-flash"):
    if "gemini_client" not in st.session_state:
        return "⚠️ Gemini API anahtarı bulunamadı."

    sys_instruction = (
        f"Sen uzman bir öğretmensin. Seviye: {selected_grade}, Ders: {selected_subject}, Konu: {selected_topic}. "
        f"MEB müfredatına uygun, açık ve adım adım Türkçe anlat."
    )

    contents = []

    # Yüklenen dosya varsa ekle
    if st.session_state.uploaded_file is not None:
        uploaded = st.session_state.uploaded_file
        uploaded.seek(0)
        file_bytes = uploaded.read()
        uploaded.seek(0)

        if uploaded.type == "application/pdf":
            try:
                reader = PdfReader(io.BytesIO(file_bytes))
                pdf_text = "\n".join([page.extract_text() or "" for page in reader.pages])
                contents.append(types.Content(role="user", parts=[types.Part(text=f"PDF İçeriği:\n{pdf_text[:12000]}")]))
            except:
                pass
        else:
            try:
                contents.append(types.Content(
                    role="user",
                    parts=[types.Part.from_bytes(data=file_bytes, mime_type=uploaded.type)]
                ))
            except:
                pass

    # Geçmiş
    for msg in st.session_state.messages[-5:]:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))

    contents.append(types.Content(role="user", parts=[types.Part(text=prompt_text)]))

    try:
        response = st.session_state.gemini_client.models.generate_content(
            model=model_name,
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=sys_instruction, temperature=0.4)
        )
        return response.text
    except Exception as e:
        return f"⚠️ Gemini Hatası: {str(e)}"


def ask_groq(prompt_text, model_name="llama-3.3-70b-versatile"):
    if not GROQ_API_KEY:
        return "⚠️ Groq API anahtarı bulunamadı. Secrets'a GROQ_API_KEY ekleyin."

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    system_msg = (
        f"Sen uzman bir öğretmensin. Seviye: {selected_grade}, Ders: {selected_subject}, Konu: {selected_topic}. "
        f"MEB'e uygun, açık ve adım adım Türkçe anlat."
    )

    messages = [{"role": "system", "content": system_msg}]

    # Geçmiş
    for msg in st.session_state.messages[-5:]:
        messages.append({"role": msg["role"] if msg["role"] != "assistant" else "assistant", "content": msg["content"]})

    # Dosya varsa metin olarak ekle (Groq multimodal değil)
    if st.session_state.uploaded_file and st.session_state.uploaded_file.type == "application/pdf":
        try:
            uploaded = st.session_state.uploaded_file
            uploaded.seek(0)
            reader = PdfReader(uploaded)
            pdf_text = "\n".join([p.extract_text() or "" for p in reader.pages])
            messages.append({"role": "user", "content": f"PDF İçeriği:\n{pdf_text[:8000]}\n\n{prompt_text}"})
        except:
            messages.append({"role": "user", "content": prompt_text})
    else:
        messages.append({"role": "user", "content": prompt_text})

    data = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 2048
    }

    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data, timeout=30)
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ Groq Hatası: {str(e)}"


def ask_ai(prompt_text):
    ai = st.session_state.selected_ai

    if ai == "Gemini 3.8 Flash":
        return ask_gemini(prompt_text, "gemini-3.8-flash")
    elif ai == "Gemini 3.1 Pro":
        return ask_gemini(prompt_text, "gemini-3.1-pro-preview")
    elif ai == "Groq Llama 3.3 70B":
        return ask_groq(prompt_text, "llama-3.3-70b-versatile")
    elif ai == "Groq Mixtral":
        return ask_groq(prompt_text, "mixtral-8x7b-32768")
    elif ai == "Groq Gemma2 9B":
        return ask_groq(prompt_text, "gemma2-9b-it")
    else:
        return ask_gemini(prompt_text)


# ====================== SIDEBAR ======================
with st.sidebar:
    st.title("🎓 Ders Yardımcım")

    # Tema
    selected_theme = st.selectbox("🎨 Tema", list(themes.keys()), 
                                  index=list(themes.keys()).index(st.session_state.theme), key="theme_sel")
    if selected_theme != st.session_state.theme:
        st.session_state.theme = selected_theme
        st.rerun()

    st.markdown("---")

    # Yapay Zeka Seçimi
    ai_options = [
        "Gemini 3.8 Flash",
        "Gemini 3.1 Pro",
        "Groq Llama 3.3 70B",
        "Groq Mixtral",
        "Groq Gemma2 9B"
    ]
    st.session_state.selected_ai = st.selectbox("🤖 Yapay Zeka", ai_options, 
                                                index=ai_options.index(st.session_state.selected_ai), key="ai_sel")

    st.markdown("---")

    selected_grade = st.selectbox("🏫 Sınıf", list(CURRICULUM.keys()), key="grade")
    selected_subject = st.selectbox("📚 Ders", list(CURRICULUM[selected_grade].keys()), key="subject")
    selected_topic = st.selectbox("📖 Konu", CURRICULUM[selected_grade][selected_subject], key="topic")

    st.markdown("---")

    # Pomodoro
    st.subheader("⏱️ Pomodoro")
    now = time.time()
    if st.session_state.pomodoro_end_time and now < st.session_state.pomodoro_end_time:
        remaining = int(st.session_state.pomodoro_end_time - now)
        mins, secs = divmod(remaining, 60)
        mode = "Çalışma" if st.session_state.pomodoro_mode == "work" else "Mola"
        st.success(f"**{mode}** → {mins:02d}:{secs:02d}")
    else:
        if st.session_state.pomodoro_end_time:
            st.info("Süre bitti!")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("▶ 25 dk", use_container_width=True):
            st.session_state.pomodoro_end_time = time.time() + 25*60
            st.session_state.pomodoro_mode = "work"
            st.rerun()
    with c2:
        if st.button("☕ 5 dk", use_container_width=True):
            st.session_state.pomodoro_end_time = time.time() + 5*60
            st.session_state.pomodoro_mode = "break"
            st.rerun()

    if st.button("⏹ Sıfırla", use_container_width=True):
        st.session_state.pomodoro_end_time = None
        st.rerun()

    st.markdown("---")
    st.metric("🔥 Streak", f"{st.session_state.streak} Gün")

# ====================== ANA EKRAN ======================
st.title("📚 Ders Yardımcım")
st.caption(f"{st.session_state.selected_ai} | {selected_grade} → {selected_subject} → **{selected_topic}**")

# Dosya Yükleme
with st.expander("📄 Soru Fotoğrafı veya PDF Yükle", expanded=False):
    uploaded = st.file_uploader("Dosya seçin", type=["png", "jpg", "jpeg", "pdf"], key="file_uploader")
    if uploaded:
        st.session_state.uploaded_file = uploaded
        st.success(f"✅ Yüklendi: {uploaded.name}")
        if uploaded.type.startswith("image"):
            st.image(uploaded, width=300)
    if st.session_state.uploaded_file and st.button("🗑️ Dosyayı Kaldır"):
        st.session_state.uploaded_file = None
        st.rerun()

# Hızlı butonlar
c1, c2, c3 = st.columns(3)
with c1:
    if st.button("📝 Konu Özeti", use_container_width=True):
        st.session_state.messages.append({"role": "user", "content": f"{selected_topic} konusunu {selected_grade} seviyesinde özetle."})
        st.rerun()
with c2:
    if st.button("🧪 Mini Test", use_container_width=True):
        st.session_state.messages.append({"role": "user", "content": f"{selected_topic} ile ilgili 3 soruluk test hazırla. Cevapları sonda göster."})
        st.rerun()
with c3:
    if st.button("🗑️ Sohbeti Temizle", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Mesajlar
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# AI cevabı
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    with st.chat_message("assistant"):
        with st.spinner(f"{st.session_state.selected_ai} düşünüyor..."):
            answer = ask_ai(st.session_state.messages[-1]["content"])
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
