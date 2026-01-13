# 🚀 Hızlı Başlangıç Kılavuzu

## 1️⃣ İlk Kurulum (Bir Kez)

```bash
# 1. Sanal ortam oluştur (ZORUNLU - macOS)
python3 -m venv venv
source venv/bin/activate

# 2. Bağımlılıkları yükle
pip install -r requirements.txt

# 3. Konfigürasyon dosyasını oluştur
cp .env.example .env

# 4. .env dosyasını düzenle
# PRIVATE KEY ve MARKET ID'yi ekle
nano .env  # veya tercih ettiğin editör
```

### `.env` Dosyasında Değiştir:
```bash
POLYMARKET_PRIVATE_KEY=0x...    # Senin private key'in
MARKET_ID=...                   # İşlem yapacağın market ID
SIDE=Yes                        # Yes veya No
ENTRY_PRICE=0.45                # Alış fiyatı
EXIT_PRICE=0.55                 # Satış fiyatı
STOP_LOSS_PRICE=0.35            # Zarar durdur
MAX_BET=0.1                     # Max işlem (USD)
MAX_DAILY_LOSS=0.3              # Günlük max zarar
```

---

## 2️⃣ Bot'u Başlat

```bash
# Önerilen yöntem
python run.py

# Veya direkt Flask
python ui/app.py
```

Çıktı:
```
🌐 Dashboard: http://localhost:5000
```

---

## 3️⃣ Kontrol Paneli

Tarayıcında aç: **http://localhost:5000**

### Butonlar:
- **▶️ Başlat** → Botu çalıştır
- **⏸️ Duraklat** → İşlemleri duraklat (pozisyonları korur)
- **▶️ Devam Et** → Duraklatılan botu devam ettir
- **⏹️ Durdur** → Botu tamamen durdur
- **🚨 ACİL DURDUR** → Her şeyi kapat ve durdur

### Canlı Veri:
- Bakiye
- Güncel fiyat
- Açık pozisyon
- Günlük zarar
- Bot durumu

### Parametreleri Değiştir:
- Taraf (Yes/No)
- Giriş/Çıkış fiyatları
- Stop-loss
- Max işlem tutarı
- **Kaydet** → Anında geçerli olur (restart gerekmez!)

---

## 4️⃣ Bot'u Durdur

### Web UI'dan:
- "⏹️ Durdur" veya "🚨 Acil Durdur" butonuna tıkla

### Terminal'den:
- `Ctrl+C` tuşlarına bas

---

## ⚠️ ÖNEMLİ HATIRLATMALAR

🔴 **İlk Test**: 0.05 - 0.1 USD gibi çok küçük tutarla başla  
🔴 **Private Key**: Asla paylaşma, sadece `.env`'de sakla  
🔴 **Günlük Limit**: Günlük zarar limitine ulaşınca bot otomatik durur  
🔴 **Tek Pozisyon**: Aynı anda sadece 1 açık pozisyon olur  

---

## 🆘 Sorun Giderme

### "Private key bulunamadı" hatası:
```bash
# .env dosyasını düzenle
nano .env
# POLYMARKET_PRIVATE_KEY= satırına key'ini ekle
```

### "Market ID gerekli" hatası:
```bash
# Polymarket.com'dan market ID'yi kopyala
# .env dosyasına ekle
```

### Bot çalışmıyor:
```bash
# Logları kontrol et
cat bot.log

# Veya web UI'da "İşlem Logları" bölümüne bak
```

### Dependencies hatası:
```bash
pip install -r requirements.txt
```

---

## 📋 Hızlı Komutlar

```bash
# Başlat
python run.py

# Durdur
Ctrl+C

# Logları gör
cat bot.log
tail -f bot.log  # Canlı log izle

# Yapılandırmayı kontrol et
cat .env
```

---

## 📖 Daha Fazla Bilgi

Detaylı dokümantasyon için:
- [README.md](file:///Users/yagiz/Desktop/Polymarket%20bot/README.md) - Tam kılavuz
- [walkthrough.md](file:///Users/yagiz/.gemini/antigravity/brain/60e19b2a-22c9-4e40-84fb-695a9acc8924/walkthrough.md) - Teknik detaylar

---

**İyi işlemler! 🚀**
