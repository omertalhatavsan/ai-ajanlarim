import os
from datetime import datetime
import streamlit as st
from PIL import Image
from ddgs import DDGS
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Güvenli kasadan API anahtarını yükle
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Sayfa ayarları
st.set_page_config(page_title="AI İddaa Analiz Ajanı", page_icon="⚽", layout="wide")

st.title("⚽ AI Spor Oran ve Kupon Analiz Ajanı")
st.caption("Özel Python Web Arama Aracı (Function Calling) ve Görsel Kupon Okuma destekli otonom analiz sistemi")

if not api_key:
    st.error("HATA: .env dosyasında GEMINI_API_KEY bulunamadı! Lütfen dosyayı kontrol et.")
    st.stop()

# Gemini istemcisini başlat
client = genai.Client(api_key=api_key)

# ================= AJANIN ÖZEL ARACI (CUSTOM TOOL) =================
def internette_ara(sorgu: str) -> str:
    """İnternette güncel maç fikstürü, takım formu, sakat/cezalı oyuncular ve bahis oranları hakkında canlı arama yapar.

    Args:
        sorgu: Arama motorunda aranacak net Türkçe veya İngilizce anahtar kelimeler (Örn: '14 Aralık 2026 Süper Lig maçları' veya 'Galatasaray sakat cezalı listesi').
    """
    try:
        sonuclar = DDGS().text(sorgu, max_results=5)
        if not sonuclar:
            return "Arama sonucunda ilgili veri bulunamadı."
        
        formatli_metin = []
        for s in sonuclar:
            formatli_metin.append(f"Başlık: {s.get('title')}\nÖzet: {s.get('body')}\nKaynak: {s.get('href')}\n")
        return "\n---\n".join(formatli_metin)
    except Exception as e:
        return f"Arama sırasında teknik hata oluştu: {e}"

# Ajanımızın profesyonel analist kimliği
ANALYST_SYSTEM_PROMPT = """
Sen profesyonel bir spor istatistikçisi ve bahis oran/risk analistisin.
Sana verilen 'internette_ara' aracını kullanarak bugünün veya yakın tarihli GERÇEK MAÇLARI, takımların son maç formunu, kritik sakat/cezalı oyuncularını ve güncel piyasa oranlarını araştırıp kanıta dayalı kupon ve risk analizi sunmalısın.

Kuralların:
1. Kesinlikle uydurma maç veya geçmiş tarihli maç yazma. Önce 'internette_ara' fonksiyonunu çağırarak güncel bülteni ve maçları doğrula.
2. Her maçın başlığında EV SAHİBİ TAKIM - DEPLASMAN TAKIM adını tam ve eksiksiz olarak yaz; asla maç adını atlama.
3. Her maç için mutlaka:
   - Maç Tarihi ve Saati
   - Tahmin ve Yaklaşık Piyasa Oranı (varsa güncel kaynaklardan)
   - Kritik Gerekçe (Sakatlık, form, iç/dış saha performansı, motivasyon)
   - Risk Seviyesi (Düşük / Orta / Yüksek) belirt.
4. Hazır kupon yorumlarken: Kupondaki her maçı tek tek masaya yatır; hangisinin sağlam, hangisinin "kuponu yatırma ihtimali yüksek zayıf halka" olduğunu açıkça belirt, kupona 10 üzerinden bir Güven Puanı ver ve riskli maçlar için alternatif güvenli seçenek öner.
5. Spor müsabakalarında hiçbir sonucun kesin garantisi olmadığını unutma; yüksek oranlı seçimlerde bile mantıklı istatistiksel dayanak (value) ara.
6. Yanıtını düzenli, okunaklı Markdown başlıkları ve madde işaretleriyle sun.
"""

# İki ana modülümüz
col1, col2 = st.columns(2)

# ================= MODÜL 1: GÜNLÜK KUPON ÜRETİCİ =================
with col1:
    st.subheader("🎯 Modül 1: Günlük Kupon Üretici")
    
    lig_secimi = st.selectbox(
        "Hangi Ligler / Bülten Taransın?",
        ["Günün Tüm Öne Çıkan Maçları", "Süper Lig (Türkiye)", "Premier League", "La Liga", "Serie A", "Bundesliga", "Şampiyonlar Ligi / Avrupa Kupaları", "NBA Basketbol"]
    )
    
    risk_seviyesi = st.radio(
        "Risk ve Oran Stratejisi:",
        ["Düşük Risk (Banko Odaklı)", "Orta Risk (Dengeli Değer / Value)", "Yüksek Oran (Sürpriz ve Yüksek Kazanç Odaklı)"],
        index=1
    )
    
    mac_sayisi = st.slider("Kuponda Kaç Maç Olsun?", min_value=2, max_value=6, value=3)
    
    ek_not = st.text_input("Özel İsteğin (Opsiyonel):", placeholder="Örn: Sadece 2.5 Üst seçenekleri olsun veya derbiyi ekleme")

    if st.button("🚀 Canlı Bülteni Tara ve Kupon Oluştur", type="primary", use_container_width=True):
        bugun = datetime.now().strftime("%d %B %Y, %A")
        
        kullanici_istegi = f"""
        Bugünün tarihi: {bugun}.
        Lütfen 'internette_ara' aracını kullanarak bugün ve önümüzdeki 48 saat içindeki güncel maç bültenini tara.
        - Odak Alanı: {lig_secimi}
        - Strateji: {risk_seviyesi}
        - İstenen Maç Sayısı: {mac_sayisi} maç (Tüm {mac_sayisi} maçın da Ev Sahibi - Deplasman isimlerini tam yaz)
        - Ek Kullanıcı Notu: {ek_not if ek_not else 'Yok'}
        
        Bu kriterlere uygun, sakat/cezalı durumları ve güncel form grafikleri kontrol edilmiş {mac_sayisi} maçlık bir kupon oluştur. 
        En sonda toplam tahmini oranı ve kuponun genel risk değerlendirmesini ekle.
        """
        
        with st.spinner("Ajan kendi arama aracını kullanarak güncel bülteni ve sakatlıkları tarıyor..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=kullanici_istegi,
                    config=types.GenerateContentConfig(
                        system_instruction=ANALYST_SYSTEM_PROMPT,
                        tools=[internette_ara],
                        temperature=0.4,
                    )
                )
                st.success("Canlı analiz tamamlandı!")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Bir hata oluştu: {e}")

# ================= MODÜL 2: HAZIR KUPON YORUMLAYICI =================
with col2:
    st.subheader("🔍 Modül 2: Hazır Kupon Yorumlayıcı")
    st.write("Kendi yaptığın kuponun ekran görüntüsünü yükle veya maçları aşağıya yaz; ajan sakatlık ve oran risklerini denetlesin.")
    
    yuklenen_gorsel = st.file_uploader(
        "Kupon Ekran Görüntüsü Yükle (PNG, JPG, JPEG):",
        type=["png", "jpg", "jpeg"]
    )
    
    gorsel_nesnesi = None
    if yuklenen_gorsel is not None:
        gorsel_nesnesi = Image.open(yuklenen_gorsel)
        st.image(gorsel_nesnesi, caption="Yüklenen Kupon Görseli", use_container_width=True)
    
    kupon_metni = st.text_area(
        "Veya Kupondaki Maçları / Tahminleri Yaz (Görsele ek not da düşebilirsin):",
        height=130,
        placeholder="Örn:\n1) Galatasaray - Trabzonspor: MS 1 (1.55)\n2) Arsenal - Chelsea: 2.5 Üst (1.72)\n3) Real Madrid - Sevilla: KG Var (1.80)"
    )
    
    if st.button("🕵️‍♂️ Kuponu Denetle ve Riskleri Analiz Et", type="primary", use_container_width=True):
        if not gorsel_nesnesi and not kupon_metni.strip():
            st.warning("Lütfen analiz için önce bir kupon fotoğrafı yükle veya maçları metin kutusuna yaz!")
        else:
            bugun = datetime.now().strftime("%d %B %Y, %A")
            denetim_istegi = f"""
            Bugünün tarihi: {bugun}.
            Kullanıcı sana kendi hazırladığı bir kuponu (görsel ve/veya metin olarak) gönderdi.
            
            Adım 1: Eğer görsel varsa görseldeki tüm maçları, seçilen tahminleri ve oranları eksiksiz oku ve listele.
            Adım 2: 'internette_ara' aracını kullanarak bu maçların her biri için GÜNCEL sakat/cezalı oyuncu listesini, son maç formlarını, hava/saha koşullarını ve güncel oran hareketlerini tara.
            Adım 3: Kupondaki her maçı ayrı ayrı eleştir. Özellikle "kuponu yatırma ihtimali en yüksek zayıf halkayı" açıkça tespit et.
            Adım 4: Kupona 10 üzerinden bir Güven Puanı ver ve riskli bulduğun maçlar için daha mantıklı alternatif tercihler öner.
            
            Kullanıcının eklediği metin / not:
            {kupon_metni if kupon_metni.strip() else "Metin girilmedi, sadece yüklenen kupon görselini analiz et."}
            """
            
            icerikler = [denetim_istegi]
            if gorsel_nesnesi is not None:
                icerikler.append(gorsel_nesnesi)
                
            with st.spinner("Ajan kuponu okuyor, takımların son dakika haberlerini ve sakatlıklarını tarıyor..."):
                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=icerikler,
                        config=types.GenerateContentConfig(
                            system_instruction=ANALYST_SYSTEM_PROMPT,
                            tools=[internette_ara],
                            temperature=0.3,
                        )
                    )
                    st.success("Kupon denetimi tamamlandı!")
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"Denetim sırasında bir hata oluştu: {e}")