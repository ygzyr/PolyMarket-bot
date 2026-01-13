# Proje Yapısı

Bu proje bir Polymarket Ticaret Botu ve onun kontrol panelini içerir.

## Dizinler

- **`bot/`**: Python tabanlı ticaret botunun ana kodları.
  - `engine.py`: Botun ana mantığı ve stratejisi.
  - `config.py`: Konfigürasyon yönetimi.
  - `polymarket_client.py`: Polymarket API entegrasyonu.
  - `logger.py`: Loglama sistemi.

- **`frontend/`**: React ile yazılmış arayüz kodları.
  - `src/`: Arayüz kaynak kodları (`App.tsx` vb.).
  - `dist/`: Derlenmiş (build edilmiş) statik dosyalar.

- **`ui/`**: Flask tabanlı web sunucusu.
  - `app.py`: Frontend'i sunan ve Bot API'sini sağlayan sunucu.

## Nasıl Çalıştırılır?

1. Bağımlılıkları yükleyin: `pip install -r requirements.txt`
2. `.env` dosyasını ayarlayın.
3. Botu başlatın: `python run.py`

Bot **http://localhost:5000** adresinde çalışacaktır.
