import requests
import time

TELEGRAM_TOKEN = '8254087269:AAFSfAvMiGNZDK3pkTutcxAWDC0KvhOBpXE'
CHAT_ID = '-5148920876' 

PAZAR_JSON_URL = 'https://metin2alerts.com/store/public/data/431.json?v=1771878043353&r=143164'

# BURAYA İKİNİZİN DE OYUN İÇİ PAZAR İSİMLERİNİ YAZIYORSUNUZ
TAKIP_EDILECEK_HESAPLAR = ['haredas', 'luffygear5', 'jewelrybonny']

def veri_cek_ve_filtrele():
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    try:
        response = requests.get(PAZAR_JSON_URL, headers=headers)
        
        if response.status_code != 200:
            print(f"Siteye ulaşılamadı. Hata: {response.status_code}")
            return None

        pazar_verisi = response.json()
        
        if isinstance(pazar_verisi, list):
            liste = pazar_verisi
        elif isinstance(pazar_verisi, dict):
            liste = pazar_verisi.get('data', pazar_verisi.get('items', pazar_verisi.get('list', [])))
        else:
            liste = []

        # Her iki karakterin eşyalarını ayrı ayrı tutmak için bir sözlük (dictionary) oluşturuyoruz
        hesap_itemleri = {isim: [] for isim in TAKIP_EDILECEK_HESAPLAR}

        for item in liste:
            # Satırı metne çevirip arama yapıyoruz
            item_str = str(item).lower()
            
            # Listemizdeki her bir isim için kontrol ediyoruz
            for isim in TAKIP_EDILECEK_HESAPLAR:
                if isim.lower() in item_str:
                    if isinstance(item, dict):
                        item_adi = item.get('name', item.get('item_name', str(item)))
                    else:
                        item_adi = str(item)
                        
                    hesap_itemleri[isim].append(item_adi)
                    
        return hesap_itemleri
        
    except Exception as e:
        print(f"Veri çekilirken hata: {e}")
        return None

def bildirim_gonder(mesaj):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": mesaj}
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print("Bildirim gönderilemedi.")

def ana_program():
    print("Sistem başlatılıyor...")
    mevcut_pazar = veri_cek_ve_filtrele()
    
    # Hata olursa boş liste oluştur ki program çökmesin
    if mevcut_pazar is None:
        mevcut_pazar = {isim: [] for isim in TAKIP_EDILECEK_HESAPLAR}
    
    # Başlangıçta her iki karakter için de gruba ayrı ayrı mesaj atıyoruz
    for isim in TAKIP_EDILECEK_HESAPLAR:
        baslangic_mesaji = f"🚀 Bot Başlatıldı: {isim}\nToplam {len(mevcut_pazar[isim])} eşya bulundu.\n"
        print(baslangic_mesaji)
        bildirim_gonder(baslangic_mesaji)
    
    print("1 dakikalık döngü başladı...")
    
    while True:
        time.sleep(60)
        yeni_pazar = veri_cek_ve_filtrele()
        
        if not yeni_pazar:
            continue
            
        # Her iki karakterin listelerini ayrı ayrı kontrol edip satışları buluyoruz
        for isim in TAKIP_EDILECEK_HESAPLAR:
            eski_liste = mevcut_pazar[isim]
            yeni_liste = yeni_pazar[isim]
            
            satilan_itemler = [item for item in eski_liste if item not in yeni_liste]
            
            for satilan in satilan_itemler:
                print(f"Satış ({isim}): {satilan}")
                bildirim_gonder(f"💰 Satış Gerçekleşti ({isim}): {satilan}")
                
        mevcut_pazar = yeni_pazar

if __name__ == "__main__":
    ana_program()