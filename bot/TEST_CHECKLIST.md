# 🧪 Bot Test Checklist

## ✅ Kurulum Tamamlandı
- [x] Tüm dosyalar oluşturuldu
- [x] Requirements yüklendi
- [x] Bot başlatıldı
- [x] Veritabanı oluşturuldu

## 🎮 Test Edilmesi Gerekenler

### Temel Komutlar
1. [ ] `/bismillah` - Oyun başlatma
2. [ ] `/hakkinda` - Bot bilgisi
3. [ ] `/gorusum` - Kullanıcı istatistikleri

### Oyun Akışı
1. [ ] Oyun lobby oluşturma
2. [ ] Oyuna katılma (/katil)
3. [ ] Oyun seçimi (inline buttons)
4. [ ] Hazır olma (/hazir)
5. [ ] Oyun başlatma (/baslat)
6. [ ] Oyundan ayrılma (/cikis)

### Her Oyunu Test Et
1. [ ] Mini RPG - Karakter seçimi ve savaş mekanikleri
2. [ ] Kimim Ben - Tahmin etme
3. [ ] Emoji ile Anlat - Emoji çözme
4. [ ] Bombayı Pasla - Kelime yazma
5. [ ] Kelime Avı - Harf ile kelime bulma
6. [ ] Hızlı Yaz - Metni hızlı yazma

### Oylama Sistemi
1. [ ] `/iptal` - Oyun iptal oylaması
2. [ ] `/tekme` - Oyuncu atma oylaması

### Yönetici Komutları (Sadece @JACKMACOTG)
1. [ ] `/yetkiliiptal` - Direkt oyun bitirme
2. [ ] `/yetkilitekme` - Direkt oyuncu atma
3. [ ] `/sokus` - 5 maç ban
4. [ ] `/sonsuzsokus` - Kalıcı ban
5. [ ] `/kaldir` - Ban kaldırma

### İstatistikler
1. [ ] XP kazanımı
2. [ ] Seviye atlama
3. [ ] Galibiyet/Mağlubiyet sayımı
4. [ ] Puan hesaplama

### Ban Sistemi
1. [ ] Geçici ban (5 oyun)
2. [ ] Kalıcı ban
3. [ ] Ban kontrolü
4. [ ] Ban sayacı azaltma (oyun sonunda)

## 📝 Notlar

### Bot Token
```
8421307674:AAE0A6BNm7VhtfCf6CGVIi7i0F44_b8z5jw
```

### Test Grubu
- Telegram grubunuzu kullanarak botu test edin
- Minimum 2 oyuncu ile test yapın

### Komutlar
Bot sadece belirtilen komutları destekler. Başka komut yok.

### Footer
Her mesajda otomatik olarak şu footer eklenir:
```
👨‍💻 Geliştirici: @JACKMACOTG
```

## 🔍 Debug

Eğer sorun olursa:

```bash
# Logları kontrol et
cd /app/bot
tail -f nohup.out

# Bot çalışıyor mu?
ps aux | grep "python main.py"

# Veritabanını kontrol et
sqlite3 game_bot.db "SELECT * FROM users LIMIT 5;"
```

## ✨ Özellikler

### Oyun Özellikleri
- Async yapı (hızlı ve verimli)
- Grup içi oyun desteği
- Oyuncu sayısı: 2-10
- Otomatik oyun yönetimi
- Zamanlayıcılar ve timeout'lar

### Güvenlik
- Ban sistemi (geçici/kalıcı)
- Yetki kontrolü
- Oylama sistemi (%60 çoğunluk)
- Admin kontrolü

### Performans
- SQLite veritabanı
- Hızlı sorgu işlemleri
- Hafıza dostu
- Ölçeklenebilir yapı
