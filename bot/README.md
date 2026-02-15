# 🎮 Eğlence Merkezi - Telegram Oyun Botu

Profesyonel Telegram oyun botu. 6 farklı eğlenceli oyun içerir.

## 🎯 Özellikler

- 6 farklı oyun modu
- Seviye ve XP sistemi
- Oylama sistemi
- Ban sistemi (geçici ve kalıcı)
- İstatistik takibi
- Grup uyumlu
- Async yapı

## 🎮 Oyunlar

1. **Mini RPG** - Sıra tabanlı RPG savaşı
2. **Kimim Ben** - Tahmin oyunu
3. **Emoji ile Anlat** - Emoji bulmacası
4. **Bombayı Pasla** - Zamanlı kelime oyunu
5. **Kelime Avı** - Harf toplama
6. **Hızlı Yaz** - Yazma hızı testi

## 📝 Komutlar

### Oyuncu Komutları
- `/bismillah` - Oyun başlat
- `/hakkinda` - Bot hakkında bilgi
- `/gorusum` - İstatistiklerinizi görün
- `/iptal` - Oyun bitirme oylaması
- `/hazir` - Erken başlama için hazır ol
- `/tekme @kullanici` - Oyuncu atma oylaması
- `/cikis` - Oyundan ayrıl

### Yönetici Komutları (Sadece @JACKMACOTG)
- `/yetkiliiptal` - Oyunu direkt bitir
- `/yetkilitekme @kullanici` - Oyuncuyu direkt at
- `/sokus @kullanici` - 5 oyun ban ver
- `/sonsuzsokus @kullanici` - Kalıcı ban ver
- `/kaldir @kullanici` - Banı kaldır

## 🚀 Kurulum

1. Gereksinimleri yükle:
```bash
cd /app/bot
pip install -r requirements.txt
```

2. Botu çalıştır:
```bash
python main.py
```

## 🗄️ Veritabanı

SQLite veritabanı otomatik oluşturulur: `/app/bot/game_bot.db`

## 🛠️ Teknik Detaylar

- Python 3.11+
- python-telegram-bot v20+ (async)
- SQLite veritabanı
- OOP mimari
- Modüler yapı

## 👨‍💻 Geliştirici

@JACKMACOTG

## 📄 Lisans

Bu proje özel bir proje olup, tüm hakları saklıdır.