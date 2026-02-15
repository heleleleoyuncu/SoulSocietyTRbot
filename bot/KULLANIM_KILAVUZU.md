# 📖 Kullanım Kılavuzu - Eğlence Merkezi Bot

## 🚀 Hızlı Başlangıç

### 1. Telegram'da Botu Bulun
- Bot token'ınızı kullanarak bot ile konuşun
- Botu bir gruba ekleyin

### 2. İlk Oyun
1. Grupta `/bismillah` yazın
2. Oyun listesinden birini seçin
3. `/katil` ile oyuna katılın
4. `/hazir` ile hazır olduğunuzu belirtin
5. `/baslat` ile oyunu başlatın

---

## 🎮 Oyun Detayları

### 1. Mini RPG 🛡️
**Açıklama:** Sıra tabanlı RPG savaşı

**Nasıl Oynanır:**
1. Karakter seçin (1: Savaşçı, 2: Büyücü, 3: Okçu)
2. Sırayla canavar ordusuna saldırın
3. `Saldır`, `Savun` veya `Yetenek` yazın
4. Tüm canavarları yenin!

**Karakterler:**
- ⚔️ Savaşçı: HP 150, Saldırı 25, Savunma 15
- 🧙 Büyücü: HP 100, Saldırı 40, Savunma 5
- 🏹 Okçu: HP 120, Saldırı 30, Savunma 10

**Yetenekler:**
- Savaşçı: Alan hasarlı saldırı
- Büyücü: Güçlü büyü (2x hasar)
- Okçu: Üçlü ok

---

### 2. Kimim Ben 🤔
**Açıklama:** Tahmin oyunu

**Nasıl Oynanır:**
1. Bot ipucu verir
2. Kelimeyi tahmin edin
3. İlk doğru tahmin eden kazanır!

**Puanlama:**
- 1. ipucu: 100 puan
- 2. ipucu: 60 puan
- 3. ipucu: 30 puan

---

### 3. Emoji ile Anlat 🎭
**Açıklama:** Emoji bulmacası

**Nasıl Oynanır:**
1. Bot emoji kombinasyonu gösterir
2. Ne anlattığını tahmin et
3. 5 tur oynanır
4. Her tur 20 saniye

**Puanlama:**
- Doğru tahmin: +50 puan

---

### 4. Bombayı Pasla 💣
**Açıklama:** Zamanlı kelime oyunu

**Nasıl Oynanır:**
1. Bot bir kategori verir
2. O kategoriden kelime yaz
3. Doğru kelime yazarsan bomba geçer
4. Yanlış veya süre dolunca bomba patlar!

**Kategoriler:**
- Şehirler, Hayvanlar, Meyveler, Renkler, Meslekler

**Süre:** Her tur 15 saniye

---

### 5. Kelime Avı 🎯
**Açıklama:** Harf toplama oyunu

**Nasıl Oynanır:**
1. Bot bir harf verir
2. O harfle başlayan kelimeler yaz
3. 30 saniye içinde en çok kelime yazan kazanır!

**Kurallar:**
- Minimum 3 harfli kelime
- Tekrar eden kelimeler geçersiz
- Her kelime +10 puan
- 10+ kelime bonus: +50 puan

---

### 6. Hızlı Yaz ⌨️
**Açıklama:** Yazma hızı testi

**Nasıl Oynanır:**
1. Bot bir metin gösterir
2. Aynısını hızlıca yaz
3. 5 tur oynanır
4. İlk doğru yazan o turu kazanır!

**Puanlama:**
- Tur kazanma: +100 puan
- <5 saniye bonusu: +50 puan

---

## 📊 İstatistik Sistemi

### Seviye ve XP
- Oyun başına XP kazanın
- Seviye atlayın
- Seviye başına gereken XP: 500 × seviye

### XP Kazanımı
- Katılım: +30 XP
- Galibiyet: +100 XP
- Mağlubiyet: +20 XP

### İstatistikler
`/gorusum` komutu ile:
- Seviye
- XP (mevcut/gerekli)
- Galibiyet sayısı
- Mağlubiyet sayısı
- Toplam puan
- Ban durumu

---

## 🗳️ Oylama Sistemi

### Oyun İptal Oylaması (`/iptal`)
- %60 çoğunluk gerekli
- 30 saniye süre
- Tüm oyuncular oy kullanabilir

### Oyuncu Atma Oylaması (`/tekme @kullanici`)
- Atmak istediğiniz kullanıcının mesajını yanıtlayın
- %60 çoğunluk gerekli
- 30 saniye süre

---

## 🚫 Ban Sistemi

### Geçici Ban (`/sokus`)
- Sadece @JACKMACOTG kullanabilir
- 5 oyun boyunca ban
- Her oyun bitince sayaç azalır

### Kalıcı Ban (`/sonsuzsokus`)
- Sadece @JACKMACOTG kullanabilir
- Kalıcı olarak banlanır
- `/kaldir` ile kaldırılabilir

### Ban Kaldırma (`/kaldir`)
- Sadece @JACKMACOTG kullanabilir
- Tüm ban türlerini kaldırır

---

## 👨‍💻 Yönetici Komutları

**Not:** Aşağıdaki komutlar sadece @JACKMACOTG tarafından kullanılabilir

### `/yetkiliiptal`
Oylamasız direkt oyunu bitirir

### `/yetkilitekme @kullanici`
Oylamasız direkt oyuncuyu atar

### `/sokus @kullanici`
5 oyun boyunca banlar

### `/sonsuzsokus @kullanici`
Kalıcı olarak banlar

### `/kaldir @kullanici`
Banı kaldırır

---

## 💡 İpuçları

### Oyun Başlatma
1. En az 2 oyuncu gerekli
2. Maksimum 10 oyuncu
3. Oyuncuların %70'i hazır olursa erken başlar
4. 60 saniye içinde başlamazsa iptal olur

### Oyun Sırasında
- Oyundan ayrılmak için `/cikis`
- Oyun iptal oylaması için `/iptal`
- Bannlı oyuncular oyuna katılamaz

### Genel
- Her mesajda developer tag: @JACKMACOTG
- Bot sadece belirtilen komutları destekler
- Grup içi oyun için tasarlanmıştır

---

## 🐛 Sorun Giderme

### Bot yanıt vermiyor?
1. Botun grupta olduğundan emin olun
2. Bot'a mesaj gönderme izni verin
3. Komutu doğru yazdığınızdan emin olun

### Oyun başlamıyor?
1. Minimum 2 oyuncu olmalı
2. Oyun seçilmiş olmalı
3. Aktif başka oyun olmamalı

### Ban sorunu?
- Bannlıysanız, admin (@JACKMACOTG) ile iletişime geçin
- Ban durumunuzu `/gorusum` ile kontrol edin

---

## 📞 İletişim

**Geliştirici:** @JACKMACOTG

Sorularınız, önerileriniz veya sorunlarınız için geliştiriciye ulaşın.

---

## 🎉 İyi Oyunlar!

Eğlence Merkezi botu ile keyifli vakit geçirin! 🎮
