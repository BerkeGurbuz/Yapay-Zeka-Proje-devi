Akıllı Finansal Yapay Zeka Ajanı (AI Agent)
Bu proje, LangGraph ve Google Gemini altyapısını kullanarak kullanıcıların finansal sorularına cevap veren, internette güncel borsa araştırması yapan ve kişisel harcama dosyalarını (CSV) analiz eden çok adımlı (ReAct mimarisi) otonom bir yapay zeka ajanıdır.

Kurulum ve Çalıştırma Rehberi
1. Demo Videosu
Projemizin çalışma mantığını ve ReAct (Düşünme ve Eyleme Geçme) döngüsünü uygulamalı olarak gösteren demo videomuzun linki, proje raporunun ilk sayfasında yer almaktadır.

2. Gerekli Kütüphanelerin Kurulumu
Projeyi kendi bilgisayarınızda çalıştırmak için terminal (veya komut satırı) üzerinden aşağıdaki komutu çalıştırarak gerekli bağımlılıkları yükleyin:

pip install streamlit yfinance langchain-google-genai langchain-community duckduckgo-search langgraph pandas python-dotenv

3. API Anahtarı Ayarları (ÖNEMLİ)
Açık kaynak güvenliği (Open Source Security) prensipleri gereği API anahtarımız kod içerisine doğrudan (hardcoded) entegre edilmemiştir. Projeyi bilgisayarınızda çalıştırabilmek için:

Proje ana dizininde (kodların bulunduğu klasörde) .env adında yeni bir dosya oluşturun.

İçerisine kendi Google Gemini API anahtarınızı tırnak işareti kullanmadan aşağıdaki formatta yapıştırın ve kaydedin:

GOOGLE_API_KEY=sizin_api_anahtarınız

4. Uygulamayı Başlatma
Tüm kurulumlar tamamlandıktan sonra, terminal üzerinden proje ana klasörüne gidin ve arayüzü başlatmak için aşağıdaki komutu çalıştırın:

streamlit run app.py