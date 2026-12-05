import streamlit as st
from PIL import Image
from google import genai
from google.genai import types
import os
from datetime import date
from pypdf import PdfReader
import io

# ====================== GEMINI CLIENT ======================
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

if api_key:
    if "gemini_client" not in st.session_state:
        st.session_state.gemini_client = genai.Client(api_key=api_key)
else:
    st.error("🔑 API Anahtarı bulunamadı! Lütfen Streamlit Secrets alanına 'GEMINI_API_KEY' anahtarını ekleyin.")

# ====================== SESSION STATE ======================
if "streak" not in st.session_state:
    st.session_state.streak = 0
if "last_used_date" not in st.session_state:
    st.session_state.last_used_date = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "uploaded_file" not in st.session_state:
    st.session_state.uploaded_file = None
if "current_summary" not in st.session_state:
    st.session_state.current_summary = None

today = date.today()

# ====================== TEMA ======================
st.set_page_config(page_title="Ders Yardımcım - Akıllı Eğitim Asistanı", layout="centered", page_icon="🎓")

# (CSS kısmını aynı bırakabilirsiniz – uzun olduğu için buraya tekrar yazmadım)

# ====================== MÜFREDAT ======================
# CURRICULUM sözlüğünü aynen koruyabilirsiniz.

# ====================== SIDEBAR ======================
with st.sidebar:
    st.title("🎓 Ders Yardımcım")

    # Güncel model listesi (Aralık 2026)
    model_options = {
        "gemini-3.8-flash": "Gemini 3.8 Flash (Hızlı & Ucuz)",
        "gemini-3.1-pro-preview": "Gemini 3.1 Pro Preview (Daha Güçlü)",
        "gemini-4-hydrogen": "Gemini 4 Hydrogen (Güncel Dengeli)",
    }
    selected_model = st.selectbox(
        "🤖 Yapay Zekâ Modeli",
        options=list(model_options.keys()),
        format_func=lambda x: model_options[x],
        index=0
    )

    st.markdown("---")

    grade_options = ["-- Önce Sınıf Seçiniz --"] + list(CURRICULUM.keys())
    selected_grade = st.selectbox("🏫 Sınıf Düzeyi", grade_options, index=0)

    if selected_grade == "-- Önce Sınıf Seçiniz --":
        selected_subject = st.selectbox("📚 Ders", ["-- Önce sınıf seçiniz --"], disabled=True)
        selected_topic = st.selectbox("📖 Konu / Ünite", ["-- Önce ders seçiniz --"], disabled=True)
    else:
        subject_options = ["-- Önce Ders Seçiniz --"] + list(CURRICULUM[selected_grade].keys())
        selected_subject = st.selectbox("📚 Ders", subject_options, index=0)

        if selected_subject == "-- Önce Ders Seçiniz --":
            selected_topic = st.selectbox("📖 Konu / Ünite", ["-- Önce ders seçiniz --"], disabled=True)
        else:
            topic_options = CURRICULUM[selected_grade][selected_subject]
            selected_topic = st.selectbox("📖 Konu / Ünite", topic_options, index=0)

    st.markdown("---")
    st.metric("🔥 Streak", f"{st.session_state.streak} Gün",
              delta="bugün aktif" if st.session_state.last_used_date == today else None)

# ====================== ANA EKRAN ======================
col1, col2 = st.columns([4, 1])
with col1:
    st.title("📚 Ders Yardımcım")
with col2:
    if st.button("🌙" if st.session_state.dark_mode else "☀️", key="theme_btn"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

is_selection_complete = (
    selected_grade != "-- Önce Sınıf Seçiniz --" and
    selected_subject != "-- Önce Ders Seçiniz --" and
    selected_topic not in ["-- Önce ders seçiniz --", "-- Önce sınıf seçiniz --"]
)

# ====================== GEMINI FONKSİYONU (GÜNCELLENDİ) ======================
def ask_gemini(prompt_text: str, include_history: bool = True):
    if "gemini_client" not in st.session_state:
        return "⚠️ API bağlantısı kurulamadı. Lütfen API anahtarınızı kontrol edin."

    sys_instruction = (
        f"Sen 'Ders Yardımcım' platformunda görevli uzman bir öğretmen ve eğitim koçusun. "
        f"Öğrencinin okuduğu seviye: '{selected_grade}'. Ders: '{selected_subject}'. Konu: '{selected_topic}'. "
        f"Anlatım dilini, kavram seviyesini ve çözümlerini Türkiye Yüzyılı Maarif Modeli ve MEB güncel müfredat esaslarına tam uyumlu yap. "
        f"Soruları ve özetleri adım adım, açık, motive edici ve anlaşılır bir dille anlat. "
        f"Türkçe cevap ver."
    )

    contents = []

    # --- Geçmiş mesajları ekle (son 6 mesaj) ---
    if include_history and st.session_state.messages:
        for msg in st.session_state.messages[-6:]:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))

    # --- Yüklenen dosya (varsa) ---
    if st.session_state.uploaded_file is not None:
        uploaded = st.session_state.uploaded_file
        uploaded.seek(0)
        file_bytes = uploaded.read()
        uploaded.seek(0)

        if uploaded.type == "application/pdf":
            try:
                reader = PdfReader(io.BytesIO(file_bytes))
                pdf_text = "\n".join([page.extract_text() or "" for page in reader.pages])
                if pdf_text.strip():
                    contents.append(types.Content(
                        role="user",
                        parts=[types.Part(text=f"Yüklenen PDF İçeriği:\n{pdf_text[:15000]}")]  # token koruması
                    ))
            except Exception as e:
                contents.append(types.Content(role="user", parts=[types.Part(text=f"PDF okunamadı: {e}")]))
        else:
            # Image
            try:
                contents.append(types.Content(
                    role="user",
                    parts=[types.Part.from_bytes(data=file_bytes, mime_type=uploaded.type)]
                ))
            except Exception:
                pass

    # --- Asıl kullanıcı prompt'u ---
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt_text)]))

    try:
        response = st.session_state.gemini_client.models.generate_content(
            model=selected_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=sys_instruction,
                temperature=0.4,
            )
        )
        return response.text
    except Exception as e:
        return f"⚠️ Gemini API İsteği Başarısız Oldu:\n```\n{str(e)}\n```"

# ====================== SEÇİM DURUMU + HIZLI ARAÇLAR ======================
generate_quiz = False
if is_selection_complete:
    st.info(f"🎯 **Sınıf:** `{selected_grade}` | **Ders:** `{selected_subject}` | **Konu:** `{selected_topic}` | **Model:** `{selected_model}`")

    col_btn1, col_btn2, col_btn3 = st.columns(3)
    with col_btn1:
        if st.button("📝 Konu Özeti Çıkar", use_container_width=True):
            with st.spinner("Güncel MEB müfredatına göre özet hazırlanıyor..."):
                summary_prompt = (
                    f"Bana '{selected_topic}' konusuyla ilgili {selected_grade} seviyesinde "
                    f"Türkiye Yüzyılı Maarif Modeli esaslarına uygun şu 3 başlıktan oluşan akılda kalıcı bir ders özeti çıkar:\n"
                    f"1. 📌 Temel Kavramlar ve Formüller / Tanımlar\n"
                    f"2. ⚠️ Sınavda En Çok Yapılan Hatalar ve Tuzaklar\n"
                    f"3. 💡 Altın İpuçları ve Pratik Taktikler"
                )
                st.session_state.current_summary = ask_gemini(summary_prompt, include_history=False)

    with col_btn2:
        generate_quiz = st.button("🧪 Mini Test Oluştur (3 Soru)", use_container_width=True)

    with col_btn3:
        if st.button("🗑️ Dosyayı Temizle", use_container_width=True):
            st.session_state.uploaded_file = None
            st.success("Yüklenen dosya temizlendi.")
            st.rerun()
else:
    st.warning("⚠️ Lütfen sağ menüden **Sınıf**, **Ders** ve **Konu** seçimi yapınız.")

# ====================== ÖZET ALANI ======================
if st.session_state.current_summary and is_selection_complete:
    with st.expander(f"📌 {selected_topic} - Konu Özeti Kartı", expanded=True):
        st.markdown(st.session_state.current_summary)
        st.download_button(
            label="📥 Özeti Not Olarak İndir (.txt)",
            data=st.session_state.current_summary,
            file_name=f"{selected_subject}_{selected_topic}_Ozeti.txt",
            mime="text/plain"
        )

# ====================== SOHBET GEÇMİŞİ ======================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ====================== PROMPT İŞLEME ======================
prompt_to_send = None
if generate_quiz:
    prompt_to_send = (
        f"Bana '{selected_topic}' konusuyla ilgili {selected_grade} seviyesine uygun "
        f"güncel müfredata göre 3 adet çoktan seçmeli soru hazırla. "
        f"Cevap anahtarını ve detaylı çözümleri en alta ekle."
    )
elif user_input := st.chat_input("Sorunuzu buraya yazın..."):
    if not is_selection_complete:
        st.error("Lütfen önce sağ menüden seçim yapın!")
    else:
        prompt_to_send = user_input

if prompt_to_send:
    st.session_state.messages.append({"role": "user", "content": prompt_to_send})
    with st.chat_message("user"):
        st.markdown(prompt_to_send)

    with st.spinner("Ders Yardımcım yanıtlıyor..."):
        answer = ask_gemini(prompt_to_send)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)

        if st.session_state.last_used_date != today and "⚠️" not in answer:
            st.session_state.streak += 1
            st.session_state.last_used_date = today
            st.toast("🔥 Streak'in arttı!", icon="🔥")

# ====================== 
