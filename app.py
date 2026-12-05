import streamlit as st
from google import genai
from google.genai import types
import os
from datetime import date

# ====================== SAYFA AYARI ======================
st.set_page_config(
    page_title="Ders Yardımcım",
    layout="centered",
    page_icon="🎓"
)

# ====================== TEMA ======================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 50%, #0a1a1a 100%);
    color: #e0f7ff;
}
h1, h2, h3 {
    background: linear-gradient(90deg, #00f5ff, #ff00ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
</style>
""", unsafe_allow_html=True)

# ====================== SESSION STATE ======================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "streak" not in st.session_state:
    st.session_state.streak = 0

# ====================== BASİT MÜFREDAT (Geçici) ======================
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
    
    selected_grade = st.selectbox("Sınıf", list(CURRICULUM.keys()))
    selected_subject = st.selectbox("Ders", list(CURRICULUM[selected_grade].keys()))
    selected_topic = st.selectbox("Konu", CURRICULUM[selected_grade][selected_subject])
    
    st.metric("🔥 Streak", f"{st.session_state.streak} Gün")

# ====================== ANA EKRAN ======================
st.title("📚 Ders Yardımcım")
st.success("Uygulama başarıyla yüklendi!")

st.info(f"**Seçilen:** {selected_grade} → {selected_subject} → {selected_topic}")

# Basit sohbet
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Sorunuzu yazın..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = f"**{selected_topic}** konusuyla ilgili sorunuzu aldım.\n\nŞu an test modundayız. API bağlantısını sonra ekleyeceğiz."
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
