import requests
from datetime import datetime
import pytz

# Türkiye saat dilimine göre anlık tarih ve saat
tz = pytz.timezone('Europe/Istanbul')
simdi = datetime.now(tz).strftime("%d.%m.%Y %H:%M")

# 1. Güncel USD/TRY Kurunu Çek
try:
    kur_res = requests.get("https://api.frankfurter.app/latest?from=USD&to=TRY", timeout=10)
    kur_data = kur_res.json()
    usd_try = f"{kur_data['rates']['TRY']:.2f} TL"
except Exception:
    usd_try = "Veri alınamadı"

# 2. İzmir Hava Durumunu Santigrat (°C) Olarak Çek (&m parametresi ile)
try:
    hava_res = requests.get("https://wttr.in/Izmir?format=%c+%t+(Hissedilen:+%f)+-+%w&m", timeout=10)
    hava_durumu = hava_res.text.strip()
except Exception:
    hava_durumu = "Veri alınamadı"

# 3. Markdown Formatında Çıktı Oluştur ve README.md Dosyasına Yaz
icerik = f"""# Günlük Otomatik Piyasa ve Hava Durumu Panosu

Son Güncelleme: **{simdi}** (TSİ)

| Gösterge | Güncel Değer |
| :--- | :--- |
| **USD / TRY** | {usd_try} |
| **İzmir Hava Durumu** | {hava_durumu} |

---
*Bu dosya GitHub Actions tarafından her gün otomatik olarak güncellenmektedir.*
"""

with open("README.md", "w", encoding="utf-8") as f:
    f.write(icerik)

print("Güncelleme tamamlandı!")
