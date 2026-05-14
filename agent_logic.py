import os
import pandas as pd
from dotenv import load_dotenv
import yfinance as yf
import streamlit as st

# Yapay zeka modeli ve LangChain araç entegrasyonları için gerekli kütüphaneler
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import Tool
from langchain_community.tools import DuckDuckGoSearchRun

# LangChain'in durum odaklı (stateful) ajan mimarisi LangGraph modülü
from langgraph.prebuilt import create_react_agent

# .env dosyasındaki ortam değişkenlerini (varsa) yükler
load_dotenv()

# --- ARAÇLAR (TOOLS) TANIMLAMALARI ---
# Ajanın dış dünyayla etkileşime girmesini sağlayan fonksiyonlar

def get_stock_price(symbol):
    """
    Verilen hisse senedi sembolünün anlık fiyatını Yahoo Finance üzerinden çeker.
    """
    try:
        ticker = yf.Ticker(symbol)
        # fast_info, büyük veri setlerini indirmeden sadece son fiyatı hızlıca almak için kullanılır
        price = ticker.fast_info['last_price']
        return f"{symbol} güncel fiyatı: {price:.2f} USD/TL"
    except:
        return "Fiyat bilgisi çekilemedi. Sembolün doğru olduğundan emin olun."

# NOT: LangChain Tool yapısının sorunsuz çalışması için yapay zekanın string bir argüman 
# göndermesi gerekir. Bu yüzden boş bir 'query' parametresi varsayılan olarak tanımlanmıştır.
def analyze_expenses(query=""):
    """
    Sistemde kayıtlı olan harcama dosyasını okuyup ajana analiz edebileceği metin formatında sunar.
    """
    try:
        # Fiziksel olarak kaydedilmiş dosyanın varlığı kontrol edilir (Hafıza kaybını önlemek için)
        if os.path.exists("Harcamalar.csv"):
            df = pd.read_csv("Harcamalar.csv")
            # Pandas DataFrame'i ajanın okuyabilmesi için indeksleri gizleyerek string'e dönüştürülür
            return f"Kullanıcının harcama tablosunun tüm içeriği şudur:\n{df.to_string(index=False)}"
        return "Sistemde yüklü bir harcama dosyası (CSV) bulunamadı."
    except Exception as e:
        return f"Dosya analizi sırasında hata oluştu: {str(e)}"

# --- TOOL (ARAÇ) YAPILANDIRMALARI ---
# Fonksiyonların ajana tanıtıldığı ve ne zaman kullanılacağının (Prompt) öğretildiği kısımdır.

stock_tool = Tool(
    name="get_stock_price",
    func=get_stock_price,
    # Description kısmı ajan için bir komut (Prompt) niteliğindedir. 
    # Borsa İstanbul (BİST) hisselerini doğru aratabilmesi için Prompt Engineering uygulanmıştır.
    description="Hisse senedi sembolü (örn: AAPL) vererek güncel borsa fiyatını öğrenmek için kullanılır. ÖNEMLİ KURAL: Eğer kullanıcı Türk şirketlerini veya Borsa İstanbul hisselerini sorarsa, sembolü bulduktan sonra sonuna KESİNLİKLE '.IS' uzantısı ekleyerek arama yapmalısın (Örn: THYAO.IS, ASELS.IS, SASA.IS)."
)

expense_tool = Tool(
    name="analyze_expenses",
    func=analyze_expenses,
    # Ajanın halüsinasyon görüp "dosyayı göremiyorum" demesini engellemek için kesin talimat verilmiştir.
    description="Kullanıcı yüklediği harcama dosyasını, tablosunu veya dökümünü sorduğunda KESİNLİKLE bu aracı kullan. Girdi olarak sadece 'oku' yazman yeterlidir."
)

# DuckDuckGo üzerinden canlı internet araması yapmak için hazır araç entegrasyonu
search_tool = DuckDuckGoSearchRun(
    name="internet_search",
    description="Hisse senetleri, piyasalar veya şirketler hakkında güncel internet haberlerini aramak için kullanılır."
)

# Ajanın erişimine sunulan tüm araçların listesi
tools = [stock_tool, search_tool, expense_tool]

# --- YENİ NESİL AJAN (AGENT) KURULUMU ---
def get_financial_agent():
    """
    Gemini 2.5 Flash modelini başlatır ve araçlarla (tools) birleştirerek
    ReAct (Reasoning and Acting) mimarisinde çalışan otonom bir ajan döndürür.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        google_api_key=os.getenv("GOOGLE_API_KEY"), 
        # temperature=0 ayarı, modelin yaratıcı olmasını engeller ve finansal verilerde
        # daha stabil, tutarlı ve halüsinasyonsuz (deterministik) cevaplar vermesini sağlar.
        temperature=0
    )

    # create_react_agent: Modelin tek seferde cevap vermek yerine, 
    # "Düşün -> Aracı Çalıştır -> Gözlemle -> Tekrar Düşün" döngüsünü kurmasını sağlayan graf yapısı.
    agent_executor = create_react_agent(llm, tools)
    
    return agent_executor