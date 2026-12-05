import streamlit as st
from PIL import Image
from google import genai
from google.genai import types
import os
from datetime import date
from pypdf import PdfReader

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

# ====================== TEMA VE SAYFA ======================
st.set_page_config(page_title="Ders Yardımcım - Akıllı Eğitim Asistanı", layout="centered", page_icon="🎓")

# Neon Canlı Tema CSS
neon_css = """
<style>
/* Genel arka plan - neon gradient */
.stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #1a0a2e 30%, #0f1a2e 70%, #0a1a1a 100%);
    color: #e0f7ff;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

/* Başlıklar neon efekti */
h1, h2, h3 {
    background: linear-gradient(90deg, #00f5ff, #ff00ff, #00ff88);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 10px rgba(0, 245, 255, 0.5);
    font-weight: 700;
}

/* Sidebar neon */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d0d1f 0%, #1a0d2e 100%);
    border-right: 2px solid #00f5ff;
    box-shadow: 5px 0 20px rgba(0, 245, 255, 0.3);
}

/* Butonlar neon glow */
.stButton > button {
    background: linear-gradient(90deg, #00f5ff, #ff00aa);
    color: #000;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.2rem;
    font-weight: bold;
    box-shadow: 0 0 15px rgba(0, 245, 255, 0.6), 0 0 30px rgba(255, 0, 170, 0.4);
    transition: all 0.3s ease;
}
.stButton > button:hover {
    transform: scale(1.05);
    box-shadow: 0 0 25px rgba(0, 245, 255, 0.9), 0 0 50px rgba(255, 0, 170, 0.6);
}

/* Metrik ve info kutuları */
[data-testid="stMetric"] {
    background: rgba(0, 245, 255, 0.1);
    border: 1px solid #00f5ff;
    border-radius: 12px;
    padding: 10px;
    box-shadow: 0 0 10px rgba(0, 245, 255, 0.3);
}

.stAlert, .stInfo, .stWarning, .stSuccess, .stError {
    border-radius: 12px;
    border-left: 4px solid #00ff88;
    background: rgba(0, 255, 136, 0.1);
}

/* Chat mesajları */
[data-testid="stChatMessage"] {
    border-radius: 16px;
    padding: 12px;
    margin: 8px 0;
    box-shadow: 0 0 15px rgba(255, 0, 255, 0.2);
}

/* Expander */
.streamlit-expanderHeader {
    background: linear-gradient(90deg, #ff00aa, #00f5ff);
    color: white !important;
    border-radius: 10px;
    font-weight: bold;
}

/* Selectbox ve inputlar */
.stSelectbox, .stTextInput, .stFileUploader {
    background: rgba(10, 10, 30, 0.7);
    border-radius: 10px;
    border: 1px solid #00f5ff;
}

/* Scrollbar neon */
::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-track {
    background: #0a0a1a;
}
::-webkit-scrollbar-thumb {
    background: linear-gradient(#00f5ff, #ff00ff);
    border-radius: 10px;
}
</style>
"""

if st.session_state.dark_mode:
    st.markdown(neon_css, unsafe_allow_html=True)
else:
    # Açık mod için daha yumuşak neon
    st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #f0f8ff 0%, #e6f7ff 100%); color: #1a1a2e; }
    h1, h2, h3 { color: #0066cc; }
    .stButton > button { background: linear-gradient(90deg, #00ccff, #ff66cc); color: white; border-radius: 12px; }
    </style>
    """, unsafe_allow_html=True)


# ====================== TAM MÜFREDAT VERİ YAPISI ======================
CURRICULUM = {
    "İlkokul (1-4. Sınıf)": {
        "Matematik": [
            "Doğal Sayılar ve Toplama-Çıkarma",
            "Çarpma ve Bölme İşlemleri",
            "Kesirler ve Zaman Ölçme",
            "Geometrik Cisimler ve Şekiller",
            "Uzunluk, Tartma ve Sıvı Ölçme",
            "Veri Toplama ve Değerlendirme"
        ],
        "Türkçe": [
            "Okuduğunu Anlama ve Yorumlama",
            "Sözcükte ve Cümlede Anlam",
            "Yazım Kuralları ve Noktalama İşaretleri",
            "Metin Türleri ve Şiir",
            "Görsel Okuma ve Grafikler"
        ],
        "Fen Bilimleri": [
            "Yer Kabuğu ve Dünyamızın Yapısı",
            "Canlılar Dünyasına Yolculuk",
            "Kuvvetin Etkileri ve Hareket",
            "Maddenin Özellikleri ve Halleri",
            "Aydınlatma ve Ses Teknolojileri",
            "İnsan ve Çevre İlişkisi",
            "Basit Elektrik Devreleri"
        ],
        "Sosyal Bilgiler": [
            "Birey ve Toplum (Herkesin Bir Öyküsü Var)",
            "Kültür ve Miras (Ailem, Geçmişim)",
            "İnsanlar, Yerler ve Çevreler (Yaşadığımız Yer)",
            "Üretim, Tüketim ve Dağıtım",
            "Etkin Vatandaşlık ve Haklarımız",
            "Küresel Bağlantılar"
        ]
    },
    "Ortaokul (5-7. Sınıf)": {
        "Matematik": [
            "Doğal Sayılar ve Kesirlerle İşlemler",
            "Ondalık Gösterim ve Yüzdeler",
            "Tam Sayılar ve Cebirsel İfadeler",
            "Oran ve Orantı",
            "Doğrular, Açılar ve Çokgenler",
            "Çember, Daire ve Alan Ölçme",
            "Veri Analizi ve Veri İşleme"
        ],
        "Türkçe": [
            "Sözcükte, Cümlede ve Paragrafta Anlam",
            "Fiiller, Ek Fiil ve Fiilde Yapı",
            "Söz Sanatları ve Metin Türleri",
            "Yazım Kuralları ve Noktalama İşaretleri",
            "Sözel Mantık ve Görsel Okuma"
        ],
        "Fen Bilimleri": [
            "Güneş, Dünya ve Ay Sistemi",
            "Hücre, Büyüme ve Bölünmeler",
            "Kuvvet, İş ve Enerji Dönüşümleri",
            "Maddenin Tanecikli Yapısı ve Isı",
            "Işığın Yayılması, Yansıması ve Soğurulması",
            "Canlılarda Üreme, Büyüme ve Gelişme",
            "Elektrik Devreleri"
        ],
        "Sosyal Bilgiler": [
            "Birey ve Toplum (Sosyal Rollerin Değişimi)",
            "Kültür ve Miras (Tarihe Yolculuk)",
            "İnsanlar, Yerler ve Çevreler (Türkiye Coğrafyası)",
            "Bilim, Teknoloji ve Toplum",
            "Üretim, Dağıtım ve Tüketim",
            "Etkin Vatandaşlık (Yönetim Şekilleri)",
            "Küresel Bağlantılar"
        ],
        "İngilizce": [
            "Appearance and Personality",
            "Sports and Daily Routines",
            "Biographies and Past Events",
            "Wild Animals and Nature",
            "Television, Media and Environment",
            "Parties, Celebrations and Holidays"
        ]
    },
    "8. Sınıf (LGS)": {
        "Matematik": [
            "Çarpanlar ve Katlar (EBOB-EKOK)",
            "Üslü İfadeler ve Bilimsel Gösterim",
            "Kareköklü İfadeler",
            "Veri Analizi (Grafik Türleri)",
            "Basit Olayların Olma Olasılığı",
            "Cebirsel İfadeler ve Özdeşlikler",
            "Doğrusal Denklemler ve Eğim",
            "Eşitsizlikler",
            "Üçgenler ve Eşlik-Benzerlik",
            "Dönüşüm Geometrisi ve Geometrik Cisimler"
        ],
        "Türkçe": [
            "Fiilimsiler (Eylemsiler)",
            "Sözcükte, Cümlede ve Paragrafta Anlam",
            "Cümlenin Ögeleri",
            "Fiilde Çatı",
            "Cümle Türleri",
            "Yazım Kuralları ve Noktalama İşaretleri",
            "Metin Türleri ve Söz Sanatları",
            "Sözel Mantık ve Muhakeme"
        ],
        "Fen Bilimleri": [
            "Mevsimler ve İklim",
            "DNA ve Genetik Kod",
            "Basınç (Katı, Sıvı, Gaz)",
            "Madde ve Endüstri (Periyodik Sistem, Tepkimeler)",
            "Basit Makineler",
            "Enerji Dönüşümleri ve Çevre Bilimi",
            "Elektrik Yükleri ve Elektrik Enerjisi"
        ],
        "T.C. İnkılap Tarihi": [
            "Bir Kahraman Doğuyor (Atatürk'ün Hayatı)",
            "Milli Uyanış: Bağımsızlık Yolunda Atılan Adımlar",
            "Milli Bir Destan: Ya İstiklal Ya Ölüm!",
            "Atatürkçülük ve Çağdaşlaşan Türkiye",
            "Demokratikleşme Çabaları",
            "Atatürk Dönemi Türk Dış Politikası",
            "Atatürk'ün Ölümü ve Sonrası"
        ],
        "İngilizce": [
            "Unit 1: Friendship",
            "Unit 2: Teen Life",
            "Unit 3: In the Kitchen",
            "Unit 4: On the Phone",
            "Unit 5: The Internet",
            "Unit 6: Adventures",
            "Unit 7: Tourism",
            "Unit 8: Chores",
            "Unit 9: Science",
            "Unit 10: Natural Forces"
        ]
    },
    "9. Sınıf": {
        "Matematik": [
            "Mantık (Önermeler ve Bileşik Önermeler)",
            "Kümeler ve Küme İşlemleri",
            "Denklem ve Eşitsizlikler",
            "Üçgenlerde Açı, Eşlik ve Benzerlik",
            "Üçgenlerin Yardımcı Elemanları ve Dik Üçgen",
            "Üçgenin Alanı ve Trigonometriye Giriş",
            "Veri (Merkezi Eğilim ve Yayılım Ölçüleri)"
        ],
        "Fizik": [
            "Fizik Bilimine Giriş",
            "Madde ve Özellikleri (Özkütle, Dayanıklılık)",
            "Hareket ve Kuvvet (Newton Yasaları)",
            "İş, Güç ve Enerji",
            "Isı ve Sıcaklık (Genleşme)",
            "Elektrostatik"
        ],
        "Kimya": [
            "Kimya Bilimi ve Simyadan Kimyaya",
            "Atom ve Periyodik Sistem",
            "Kimyasal Türler Arası Etkileşimler",
            "Maddenin Halleri (Gazlar, Sıvılar, Katılar)",
            "Doğa ve Kimya"
        ],
        "Biyoloji": [
            "Yaşam Bilimi Biyoloji (Canlıların Temel Bileşenleri)",
            "Hücre (Hücre Zarı, Organeller ve Taşıma)",
            "Canlılar Dünyası ve Sınıflandırma"
        ],
        "Türk Dili ve Edebiyatı": [
            "Giriş (Edebiyatın Sanatla ve Bilimle İlişkisi)",
            "Hikaye (Olay ve Durum Hikayesi)",
            "Şiir (Nazım Hikmet, Ahenk Unsurları)",
            "Masal ve Fabl",
            "Roman",
            "Tiyatro",
            "Biyografi / Otobiyografi"
        ],
        "Tarih": [
            "Tarih ve Zaman",
            "İnsanlığın İlk Dönemleri",
            "Orta Çağ'da Dünya",
            "İlk ve Orta Çağlarda Türk Dünyası",
            "İslam Medeniyetinin Doğuşu",
            "Türklerin İslamiyet'i Kabulü ve İlk Türk İslam Devletleri"
        ],
        "Coğrafya": [
            "Doğal Sistemler (Doğa, İnsan, Harita Bilgisi)",
            "Dünya'nın Şekli ve Hareketleri",
            "İklim Bilgisi (Sıcaklık, Basınç, Rüzgarlar, Nem)",
            "Beşeri Sistemler (Yerleşme)",
            "Bölgeler ve Ülkeler",
            "Çevre ve Toplum"
        ]
    },
    "10. Sınıf": {
        "Matematik": [
            "Sayma ve Olasılık (Permütasyon, Kombinasyon, Binom)",
            "Fonksiyonlar ve Fonksiyon Grafikleri",
            "Polinomlar ve Çarpanlara Ayırma",
            "İkinci Dereceden Denklemler ve Karmaşık Sayılar",
            "Dörtgenler ve Çokgenler",
            "Uzay Geometri (Prizmalar ve Piramitler)"
        ],
        "Fizik": [
            "Elektrik ve Manyetizma (Devreler, Mıknatıs)",
            "Basınç ve Kaldırma Kuvveti",
            "Dalgalar (Yay, Su, Ses ve Işık Dalgaları)",
            "Optik (Aydınlanma, Aynalar, Kırılma, Mercekler)"
        ],
        "Kimya": [
            "Kimyanın Temel Kanunları ve Mol Kavramı",
            "Tepkime Türleri ve Kimyasal Hesaplamalar",
            "Karışımlar ve Çözeltiler",
            "Asitler, Bazlar ve Tuzlar",
            "Kimya Her Yerde"
        ],
        "Biyoloji": [
            "Hücre Bölünmeleri (Mitoz ve Mayoz)",
            "Eşeyli ve Eşeysiz Üreme",
            "Kalıtımın Genel İlkeleri (Mendel Genetiği)",
            "Ekosistem Ekolojisi ve Güncel Çevre Sorunları"
        ],
        "Türk Dili ve Edebiyatı": [
            "Giriş ve Türk Edebiyatının Dönemleri",
            "Hikaye (Dede Korkut, Halk Hikayesi, Tanzimat)",
            "Şiir (İslamiyet Öncesi, Divan, Halk Şiiri)",
            "Destan ve Efsane",
            "Roman (Tanzimat, Servet-i Fünun, Milli Edebiyat)",
            "Tiyatro",
            "Anı (Hatıra) ve Haber Metinleri"
        ],
        "Tarih": [
            "Yerleşme ve Devletleşme Sürecinde Selçuklu",
            "Beylikten Devlete Osmanlı Siyaseti",
            "Devletleşme Sürecinde Savaşçılar ve Askerler",
            "Beylikten Devlete Osmanlı Medeniyeti",
            "Dünya Gücü Osmanlı (1453-1595)",
            "Sultan ve Osmanlı Merkez Teşkilatı"
        ],
        "Coğrafya": [
            "Dünya'nın Tektonik Oluşumu ve Kayaçlar",
            "İç ve Dış Kuvvetler",
            "Türkiye'de Yer Şekilleri ve Su / Toprak / Bitki Varlığı",
            "Nüfusun Gelişimi, Dağılışı ve Piramitler",
            "Küresel Hatlar ve Ulaşım Yolları",
            "Afetler"
        ]
    },
    "11. Sınıf": {
        "Matematik": [
            "Trigonometri (Yönlü Açılar, Fonksiyonlar, Teoremler)",
            "Analitik Geometri (Nokta ve Doğrunun Analitiği)",
            "Fonksiyonlarda Uygulamalar ve Dönüşümler",
            "İkinci Dereceden İki Bilinmeyenli Denklem ve Eşitsizlik Sistemleri",
            "Çember ve Daire (Açı, Teğet, Dairenin Alanı)",
            "Uzay Geometri (Silindir, Konu, Küre)",
            "Olasılık (Koşullu Olasılık ve Deneysel/Teorik Olasılık)"
        ],
        "Fizik": [
            "Vektörler ve Bağıl Hareket",
            "Newton'ın Hareket Yasaları ve Tork/Denge",
            "Bir ve İki Boyutta Sabit İvmeli Hareket (Atışlar)",
            "İş, Güç, Enerji ve İtme-Momentum",
            "Elektriksel Kuvvet, Potansiyel ve Paralel Levhalar",
            "Manyetizma ve Elektromanyetik İndüksiyon",
            "Alternatif Akım ve Transformatörler"
        ],
        "Kimya": [
            "Modern Atom Teorisi ve Kuantum Sayıları",
            "Periyodik Sistem ve Özellikleri",
            "Gazlar (Gaz Yasaları ve İdeal Gaz)",
            "Sıvı Çözeltiler ve Derişim Birimleri",
            "Kimyasal Tepkimelerde Enerji (Entalpi)",
            "Tepkime Hızları ve Kimyasal Denge",
            "Asit-Baz Dengesi ve Çözünürlük Dengesi (KÇÇ)"
        ],
        "Biyoloji": [
            "Denetleyici ve Düzenleyici Sistemler (Sinir ve Endokrin)",
            "Duyu Organları",
            "Destek ve Hareket Sistemi",
            "Sindirim Sistemi",
            "Dolaşım ve Lenf Sistemi (Bağışıklık)",
            "Solunum Sistemi",
            "Üriner (Boşaltım) Sistem ve Üreme Sistemi",
            "Komünite ve Popülasyon Ekolojisi"
        ],
        "Türk Dili ve Edebiyatı": [
            "Giriş (Edebiyat ve Toplum İlişkisi)",
            "Hikaye (Cumhuriyet Dönemi Hikayesi)",
            "Şiir (Tanzimat'tan Cumhuriyet'e Şiir Akımları)",
            "Makale, Sohbet ve Fıkra",
            "Roman (Milli Edebiyat ve Cumhuriyet İlk Yılları)",
            "Tiyatro",
            "Eleştiri ve Mülakat/Röportaj"
        ],
        "Tarih": [
            "17. Yüzyılda Değişen Dünya ve Osmanlı",
            "18. Yüzyılda Uluslararası İlişkilerde Denge Stratejisi",
            "Devrimler Çağında Değişen Devlet-Toplum İlişkileri",
            "19. Yüzyıl Sermaye ve Emek",
            "19. ve 20. Yüzyılda Toplumsal Hayattaki Değişimler"
        ]
    },
    "12. Sınıf / YKS": {
        "Matematik": [
            "Üstel ve Logaritmik Fonksiyonlar",
            "Gerçek Sayı Dizileri (Aritmetik ve Geometrik Dizi)",
            "Trigonometri (Toplam-Fark ve Yarım Açı Formülleri)",
            "Dönüşümler Geometrisi",
            "Fonksiyonlarda Limit ve Süreklilik",
            "Türev (Türev Alma Kuralları, Teğet ve Maks-Min Problemleri)",
            "İntegral (Belirsiz-Belirli İntegral ve Alan Hesabı)",
            "Çemberin Analitik İncelemesi"
        ],
        "Fizik": [
            "Düzgün Çembersel Hareket ve Açısal Momentum",
            "Kütle Çekim Yasaları ve Kepler Yasaları",
            "Basit Harmonik Hareket",
            "Dalga Mekaniği (Kırınım, Girişim ve Doppler)",
            "Elektromanyetik Dalgalar",
            "Atom Fiziğine Giriş ve Radyoaktivite",
            "Modern Fizik (Rölativite, Fotoelektrik, Compton)",
            "Modern Fiziğin Teknolojideki Uygulamaları"
        ],
        "Kimya": [
            "Kimya ve Elektrik (Redoks, İndirgenme-Yükseltgenme)",
            "Elektrotlar ve Elektrokimyasal Piller (Galvanik/Elektroliz)",
            "Karbon Kimyasına Giriş (Hibritleşme ve Molekül Geometrisi)",
            "Organik Bileşikler: Hidrokarbonlar (Alkan, Alken, Alkin)",
            "Organik Bileşikler: Fonksiyonel Gruplar (Alkol, Eter, Aldehit, Keton, Karboksilik Asit, Ester)"
        ],
        "Biyoloji": [
            "Nükleik Asitler (DNA ve RNA'nın Yapısı)",
            "Genetik Şifre ve Protein Sentezi",
            "Canlılarda Enerji Dönüşümleri (Fotosentez ve Kemosentez)",
            "Hücresel Solunum (Oksijenli ve Oksijensiz Solunum, Fermentasyon)",
            "Bitki Biyolojisi (Bitkisel Dokular, Organlar, Taşıma ve Üreme)",
            "Canlılar ve Çevre"
        ],
        "Türk Dili ve Edebiyatı": [
            "Giriş (Edebiyat ve Felsefe/Psikoloji)",
            "Hikaye (1980 Sonrası Türk Hikayesi)",
            "Şiir (Cumhuriyet Dönemi Saf Şiir, Toplumcu Şiir, Garip, İkinci Yeni vb.)",
            "Roman (Cumhuriyet Dönemi Romanı - Bireyin İç Dünyası, Toplumcu, Modernist)",
            "Tiyatro (Cumhuriyet Dönemi Tiyatrosu)",
            "Deneme ve Söylev (Nutuk)"
        ],
        "Tarih": [
            "20. Yüzyıl Başlarında Osmanlı Devleti ve Dünya",
            "Milli Mücadele (Hazırlık, Cepheler ve Antlaşmalar)",
            "Atatürkçülük ve Türk İnkılabı",
            "İki Dünya Savaşı Arasındaki Dönemde Türkiye ve Dünya",
            "II. Dünya Savaşı Sürecinde ve Sonrasında Türkiye",
            "Soğuk Savaş Dönemi ve Toplumsal Değişmeler",
            "Yumuşama Dönemi ve Küreselleşen Dünya"
        ]
    },
    "Üniversite": {
        "Matematik / Kalkülüs": [
            "Limit, Süreklilik ve Türev Kuralları",
            "Türev Uygulamaları (Grafik Çizimi, L'Hopital, Optimizasyon)",
            "İntegral Teknikleri (Değişken Değiştirme, Kısmi İntegral, Basit Kesirler)",
            "Belirli İntegral Uygulamaları (Alan, Hacim, Yay Uzunluğu)",
            "Sonsuz Diziler ve Seriler (Kriter Testleri, Taylor/Maclaurin)",
            "Çok Değişkenli Fonksiyonlar ve Kısmi Türev",
            "Çift ve Üçlü İntegraller"
        ],
        "Lineer Cebir": [
            "Lineer Denklem Sistemleri ve Gauss Eleme Yöntemi",
            "Matrisler, İşlemler ve Matris Tersi",
            "Determinant Özellikleri ve Cramer Kuralı",
            "Vektör Uzayları ve Alt Uzaylar",
            "Lineer Bağımsızlık, Taban (Baz) ve Boyut",
            "Özdeğerler, Özvektörler ve Köşegenleştirme"
        ],
        "Fizik (Mekanik / Elektrik)": [
            "Vektörler ve 1D/2D Kinematik Hareket",
            "Newton Hareket Yasaları ve Sürtünme",
            "İş, Kinetik/Potansiyel Enerji ve Korunum",
            "Çizgisel Momentum ve Çarpışmalar",
            "Coulomb Yasası ve Elektrik Alanı",
            "Gauss Yasası ve Elektriksel Potansiyel",
            "Kapasitans, Direnç ve DC Devreleri"
        ],
        "Programlama / Yazılım": [
            "Algoritma Mantığı ve Değişkenler",
            "Koşullu İfadeler (If-Else) ve Döngüler (For-While)",
            "Fonksiyonlar ve Parametre Aktarımı",
            "Diziler (Arrays) ve Metin İşlemleri (Strings)",
            "Temel Veri Yapıları (Listeler, Sözlükler/Maps)",
            "Nesne Yönelimli Programlama (OOP - Sınıf, Kalıtım)"
        ]
    }
}

# ====================== SAĞ MENÜ / SIDEBAR ======================
with st.sidebar:
    st.title("🎓 Ders Yardımcım")

    # 1. MODEL SEÇİMİ
    model_options = ["gemini-3.8-flash", "gemini-2.5-pro"]
    selected_model = st.selectbox("🤖 Yapay Zekâ Modeli", model_options, index=0)

    st.markdown("---")

    # 2. SINIF SEÇİMİ
    grade_options = ["-- Önce Sınıf Seçiniz --"] + list(CURRICULUM.keys())
    selected_grade = st.selectbox("🏫 Sınıf Düzeyi", grade_options, index=0)

    # 3. DERS SEÇİMİ
    if selected_grade == "-- Önce Sınıf Seçiniz --":
        selected_subject = st.selectbox("📚 Ders", ["-- Önce sınıf seçiniz --"], disabled=True)
        selected_topic = st.selectbox("📖 Konu / Ünite", ["-- Önce ders seçiniz --"], disabled=True)
    else:
        subject_options = ["-- Önce Ders Seçiniz --"] + list(CURRICULUM[selected_grade].keys())
        selected_subject = st.selectbox("📚 Ders", subject_options, index=0)

        # 4. KONU SEÇİMİ
        if selected_subject == "-- Önce Ders Seçiniz --":
            selected_topic = st.selectbox("📖 Konu / Ünite", ["-- Önce ders seçiniz --"], disabled=True)
        else:
            topic_options = CURRICULUM[selected_grade][selected_subject]
            selected_topic = st.selectbox("📖 Konu / Ünite", topic_options, index=0)

    st.markdown("---")
    st.metric("🔥 Streak", f"{st.session_state.streak} Gün", delta="bugün aktif" if st.session_state.last_used_date == today else None)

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
    selected_subject != "-- Önce Ders Seçiniz --"
)

# AI Sorgu Fonksiyonu
def ask_gemini(prompt_text):
    if "gemini_client" not in st.session_state:
        return "⚠️ API bağlantısı kurulamadı. Lütfen API anahtarınızı kontrol edin."

    sys_instruction = (
        f"Sen 'Ders Yardımcım' platformunda görevli uzman bir öğretmen ve eğitim koçusun. "
        f"Öğrencinin okuduğu seviye: '{selected_grade}'. Ders: '{selected_subject}'. Konu: '{selected_topic}'. "
        f"Anlatım dilini, kavram seviyesini ve çözümlerini Türkiye Yüzyılı Maarif Modeli ve MEB güncel müfredat esaslarına tam uyumlu yap. "
        f"Soruları ve özetleri adım adım, açık, motive edici ve anlaşılır bir dille anlat."
    )
    
    contents = []
    if st.session_state.uploaded_file:
        uploaded = st.session_state.uploaded_file
        uploaded.seek(0)  # Stream'in başa alınması
        if uploaded.type == "application/pdf":
            reader = PdfReader(uploaded)
            pdf_text = "".join([page.extract_text() or "" for page in reader.pages])
            contents.append(f"Yüklenen Doküman İçeriği:\n{pdf_text}")
        else:
            img = Image.open(uploaded)
            contents.append(img)

    contents.append(prompt_text)

    try:
        response = st.session_state.gemini_client.models.generate_content(
            model=selected_model,
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=sys_instruction)
        )
        return response.text
    except Exception as e:
        return f"⚠️ Gemini API İsteği Başarısız Oldu: {str(e)}"

# Seçim Durumu ve Hızlı Araçlar
generate_quiz = False
if is_selection_complete:
    st.info(f"🎯 **Sınıf:** `{selected_grade}` | **Ders:** `{selected_subject}` | **Konu:** `{selected_topic}` | **Model:** `{selected_model}`")
    
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("📝 Konu Özeti Çıkar"):
            with st.spinner("Güncel MEB müfredatına göre özet hazırlanıyor..."):
                summary_prompt = (
                    f"Bana '{selected_topic}' konusuyla ilgili {selected_grade} seviyesinde "
                    f"Türkiye Yüzyılı Maarif Modeli esaslarına uygun şu 3 başlıktan oluşan akılda kalıcı bir ders özeti çıkar:\n"
                    f"1. 📌 Temel Kavramlar ve Formüller / Tanımlar\n"
                    f"2. ⚠️ Sınavda En Çok Yapılan Hatalar ve Tuzaklar\n"
                    f"3. 💡 Altın İpuçları ve Pratik Taktikler"
                )
                st.session_state.current_summary = ask_gemini(summary_prompt)

    with col_btn2:
        generate_quiz = st.button("🧪 Mini Test Oluştur (3 Soru)")

else:
    st.warning("⚠️ Lütfen sağ menüden **Sınıf**, **Ders** ve **Konu** seçimi yapınız.")

# ====================== AÇILIR-KAPANIR ÖZET ALANI ======================
if st.session_state.current_summary and is_selection_complete:
    with st.expander(f"📌 {selected_topic} - Konu Özeti Kartı (Okumak/Kapatmak İçin Tıklayın)", expanded=True):
        st.markdown(st.session_state.current_summary)
        
        # İndirme Butonu
        st.download_button(
            label="📥 Özeti Not Olarak İndir (.txt)",
            data=st.session_state.current_summary,
            file_name=f"{selected_subject}_{selected_topic}_Ozeti.txt",
            mime="text/plain"
        )

# Geçmiş Mesajlar
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Soru veya Test İşleme
prompt_to_send = None
if generate_quiz:
    prompt_to_send = f"Bana '{selected_topic}' konusuyla ilgili {selected_grade} seviyesine uygun güncel müfredata göre 3 adet çoktan seçmeli soru hazırla. Cevap anahtarını ve detaylı çözümleri en alta ekle."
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
            st.success("🔥 Streak'in arttı!")

# Dosya Yükleme ve Temizleme
with st.expander("📄 Soru Fotoğrafı veya PDF Yükle"):
    uploaded_file = st.file_uploader("Dosya Seçin", type=["png", "jpg", "jpeg", "pdf"])
    if uploaded_file:
        st.session_state.uploaded_file = uploaded_file
        st.success("✅ Dosya eklendi")

if st.button("🗑️ Sohbeti Temizle"):
    st.session_state.messages = []
    st.session_state.uploaded_file = None
    st.session_state.current_summary = None
    st.rerun()
