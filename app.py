import streamlit as st
import pandas as pd

# Arka planda çalışan yapay zeka ajanını (Backend) projeye dahil ediyoruz
from agent_logic import get_financial_agent

# --- SAYFA VE ARAYÜZ KONFİGÜRASYONU ---
st.set_page_config(page_title="Finansal AI Ajanı", layout="wide")

# CSS ile Modern Görünüm (Opsiyonel): Arayüzün daha teknolojik görünmesi için
# arka plan ve yazı renklerine basit bir stil enjeksiyonu yapıyoruz.
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stTextInput > div > div > input { color: #00ff00; }
    </style>
    """, unsafe_allow_html=True)

# --- DOSYA YÜKLEME VE VERİ YÖNETİMİ (YAN MENÜ) ---
st.sidebar.header("Harcama Verisi Yükle")
uploaded_file = st.sidebar.file_uploader(
    "Excel veya CSV formatında harcama dökümünüzü yükleyin", 
    type=["csv", "xlsx"]
)

if uploaded_file is not None:
    try:
        # Dosya tipine (uzantısına) göre dinamik olarak Pandas ile okuma işlemi
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        # MÜHENDİSLİK ÇÖZÜMÜ (Durum Koruma / State Persistence): 
        # Streamlit, yapısı gereği her etkileşimde sayfayı baştan yükler (Stateless). 
        # Verinin ajan tarafından (agent_logic.py) kayıpsız okunabilmesi için 
        # bellekte tutmak yerine fiziksel bir geçici dosya (temp_harcama.csv) olarak diske kaydediyoruz.
        df.to_csv("Harcamalar.csv", index=False)
        
        st.sidebar.success(f"{uploaded_file.name} başarıyla yüklendi!")
        st.sidebar.write("Veri Önizleme:")
        st.sidebar.dataframe(df) # Kullanıcı deneyimi için verinin önizlemesini sunuyoruz
        
    except Exception as e:
        st.sidebar.error(f"Dosya okunurken hata oluştu: {e}")
    
    st.divider()
    st.info("Bu ajan piyasa verilerini analiz eder ve bütçenizi takip eder.")

# --- ANA EKRAN: SOHBET ARAYÜZÜ (CHAT UI) ---
st.title("Akıllı Finansal Analist")
st.caption("AI Agent Mimari Projesi")

# BELLEK YÖNETİMİ (Session State): Kullanıcının geçmiş sohbet geçmişini (context) 
# sayfayı yenilediğinde veya yeni mesaj attığında kaybetmemesi için session_state içinde saklıyoruz.
if "messages" not in st.session_state:
    st.session_state.messages = []

# Geçmiş mesajları ekrana sırasıyla (Kullanıcı ve Asistan rolleriyle) basıyoruz
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# KULLANICI GİRİŞİ VE AJANIN TETİKLENMESİ
if prompt := st.chat_input("Hisse fiyatı sor veya analiz iste..."):
    # Kullanıcının sorusunu hafızaya ekle ve ekranda göster
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Yapay zekanın düşünüp cevap verdiği kısım
    with st.chat_message("assistant"):
        agent_executor = get_financial_agent()
        
        # PROMPT MÜHENDİSLİĞİ (Truva Atı Yaklaşımı):
        # LangGraph kütüphanesindeki sürüm uyuşmazlıklarını ve modelin "Ben dosya göremem" 
        # şeklindeki halüsinasyonlarını aşmak için, sistem emrini doğrudan sorunun başına 
        # gizli bir bağlam (context) olarak ekliyoruz. Bu, ajanı aracı kullanmaya kesin olarak zorlar.
        gizli_emir = "SİSTEM EMRİ: Sen bir finansal veri analistisin. Birazdan sana soracağım soru harcama dosyası veya tablomla ilgiliyse, ASLA 'dosyayı göremiyorum' deme! Çözmek için DERHAL 'analyze_expenses' aracını kullan ve sadece 'oku' diyerek tabloyu çek.\n\nKullanıcının Sorusu: "
        
        tam_soru = gizli_emir + prompt
        
        # Ajanı çalıştır ve LangGraph üzerinden çok adımlı düşünme (ReAct) sürecini başlat
        response = agent_executor.invoke({"messages": [("user", tam_soru)]})
        
        # Ajanın arka planda ürettiği ham yanıtı (raw response) çekiyoruz
        raw_content = response["messages"][-1].content
        
        # ÇIKTI AYRIŞTIRMA (Output Parsing):
        # Gemini gibi modeller bazen yanıtları düz metin (string) yerine iç içe geçmiş 
        # JSON/Liste formatında ([{'type': 'text', 'text': 'cevap'}]) döndürebilir.
        # Arayüzde kod bloğu görünmemesi için bu veriyi ayrıştırıp (parse) sadece metni alıyoruz.
        if isinstance(raw_content, list) and len(raw_content) > 0 and 'text' in raw_content[0]:
            output = raw_content[0]['text']
        else:
            output = str(raw_content)
        
        # İşlenmiş temiz metni ekrana bas ve sohbet hafızasına kaydet
        st.markdown(output)
        st.session_state.messages.append({"role": "assistant", "content": output})