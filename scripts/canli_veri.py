import requests
from datetime import datetime
import pytz

# Türkiye saat dilimi
tz = pytz.timezone('Europe/Istanbul')
simdi = datetime.now(tz).strftime("%d.%m.%Y %H:%M")

# 1. PİYASA VERİLERİ (USD, EUR, BTC, GRAM ALTIN)
usd_try, eur_try, btc_usd, gram_altin = "Veri yok", "Veri yok", "Veri yok", "Veri yok"
try:
    # USD ve EUR kurları (Frankfurter API)
    kur_res = requests.get("https://api.frankfurter.app/latest?from=USD&to=TRY,EUR", timeout=10).json()
    usd_val = kur_res['rates']['TRY']
    eur_val = usd_val / kur_res['rates']['EUR']
    usd_try = f"{usd_val:.2f} ₺"
    eur_try = f"{eur_val:.2f} ₺"

    # ABD IP engeline takılmayan CoinGecko API üzerinden BTC ve Ons Altın (PAXG)
    cg_url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,pax-gold&vs_currencies=usd"
    cg_res = requests.get(cg_url, timeout=10).json()

    btc_val = cg_res['bitcoin']['usd']
    btc_usd = f"${btc_val:,.0f}"

    ons_usd = cg_res['pax-gold']['usd']
    # 1 Ons = 31.1034768 Gram
    gram_val = (ons_usd / 31.1034768) * usd_val
    gram_altin = f"{gram_val:,.2f} ₺"
except Exception as e:
    print("Piyasa hatası:", e)

# 2. İZMİR HAVA DURUMU VE HAVA KALİTESİ (Open-Meteo API)
hava_ozet, hava_kalitesi = "Veri yok", "Veri yok"
try:
    meteo_url = "https://api.open-meteo.com/v1/forecast?latitude=38.4237&longitude=27.1428&current=temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m"
    m_res = requests.get(meteo_url, timeout=10).json()['current']
    hava_ozet = f"{m_res['temperature_2m']}°C (Hissedilen: {m_res['apparent_temperature']}°C) | Nem: %{m_res['relative_humidity_2m']} | Rüzgar: {m_res['wind_speed_10m']} km/s"

    aqi_url = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=38.4237&longitude=27.1428&current=european_aqi,pm10,pm2_5,uv_index"
    a_res = requests.get(aqi_url, timeout=10).json()['current']
    hava_kalitesi = f"AQI: {a_res['european_aqi']} | PM2.5: {a_res['pm2_5']} | UV İndeksi: {a_res['uv_index']}"
except Exception as e:
    print("Hava durumu hatası:", e)

# 3. TÜRKİYE SON 5 DEPREM (Kandilli Canlı Veri)
deprem_satirlari = ""
try:
    dep_res = requests.get("https://api.orhanaydogdu.com.tr/deprem/kandilli/live?limit=5", timeout=10).json()
    for d in dep_res.get('result', [])[:5]:
        # API güncellemesi sonrası tarih alanı 'date_time' olarak dönmektedir
        tarih = d.get('date_time') or d.get('date') or '-'
        yer = d.get('title', 'Bilinmiyor')
        buyukluk = d.get('mag', '-')
        derinlik = d.get('depth', '-')
        deprem_satirlari += f"| {tarih} | **{buyukluk}** | {derinlik} km | {yer} |\n"
except Exception as e:
    deprem_satirlari = "| Veri alınamadı | - | - | - |\n"

# 4. ULUSLARARASI UZAY İSTASYONU (ISS) ANLIK KONUMU
iss_konum = "Veri yok"
try:
    iss_res = requests.get("http://api.open-notify.org/iss-now.json", timeout=10).json()
    lat = iss_res['iss_position']['latitude']
    lon = iss_res['iss_position']['longitude']
    iss_konum = f"Enlem: `{lat}` | Boylam: `{lon}` ([Haritada Gör](https://www.google.com/maps?q={lat},{lon}))"
except Exception as e:
    print("ISS hatası:", e)

# ÇIKTIYI OLUŞTUR VE YAZ
icerik = f"""# 📡 Canlı Veri ve Takip Sistemi

> Son Güncelleme: **{simdi}** (TSİ) — *Her saat başı otomatik güncellenir.*

### 💰 Piyasa ve Emtia
| Gösterge | Güncel Değer |
| :--- | :--- |
| **USD / TRY** | {usd_try} |
| **EUR / TRY** | {eur_try} |
| **Gram Altın** | {gram_altin} |
| **Bitcoin (BTC)** | {btc_usd} |

### 🌤️ İzmir Hava ve Çevre Durumu
* **Hava Durumu:** {hava_ozet}
* **Hava Kalitesi:** {hava_kalitesi}

### 🌍 Türkiye Son 5 Deprem (Kandilli)
| Tarih / Saat | Büyüklük | Derinlik | Bölge |
| :--- | :---: | :---: | :--- |
{deprem_satirlari}
### 🛰️ Uluslararası Uzay İstasyonu (ISS)
* **Anlık Konum:** {iss_konum}
"""

with open("CANLI_TAKIP.md", "w", encoding="utf-8") as f:
    f.write(icerik)

print("CANLI_TAKIP.md başarıyla güncellendi.")
