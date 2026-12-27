# Gerçek Puan

Google Play'de uygulamaların **Türkiye puanını** ve yıldız dağılımını her gün kaydeder, sonradan silinen yıldızları yakalar. Google geçmiş puanları göstermiyor, bu repo gösterir.

<!-- TABLO -->
| Uygulama | Türkiye puanı | Değişim | 5★ | 4★ | 3★ | 2★ | 1★ | Toplanan yıldız | Bugün yeni | Toplananların ortalaması | Silinen 5★ | Silinen 1★ | Son kayıt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Netflix | **4.73** | - | %85.7 | %8.0 | %2.6 | %0.7 | %2.9 | 52.801 | +52801 | **3.58** | 0 (%0.0) | 0 (%0.0) | 2026-12-27 |
| Pegasus - En Uygun Uçak Bileti | **4.53** | - | %78.8 | %9.9 | %3.3 | %1.4 | %6.6 | 15.299 | +15299 | **3.31** | 0 (%0.0) | 0 (%0.0) | 2026-12-27 |
| Disney+ | **3.79** | - | %52.1 | %20.2 | %3.7 | %2.7 | %21.4 | 14.204 | +14204 | **2.73** | 0 (%0.0) | 0 (%0.0) | 2026-12-27 |
<!-- /TABLO -->

## Tablo nasıl okunur

- **Türkiye puanı ve yüzdeler:** Google'ın Türkiye'de gösterdiği puan. Google yeni oylara daha çok ağırlık verir, yani bütün oyların eşit ortalaması değildir.
- **Toplananların ortalaması:** Yorumla birlikte verilmiş Türkçe yıldızların, silinenler dahil, eşit ağırlıklı ortalaması. Yorum yazanlar genelde daha kızgın olduğu için Google'ın puanından düşük çıkar.
- **Fark:** Google'ın Türkiye puanı eksi toplananların ortalaması. Yorumsuz yıldızlar, yeni oylara verilen ağırlık ve silinen oylar bu farkı açabilir. Tek başına silme kanıtı değildir.
- **Silinen 5★ / 1★:** Yorumla birlikte verilmiş Türkçe yıldızlardan artık görünmeyenlerin sayısı ve oranı. Yorumsuz yıldızları Google tek tek göstermediği için onlar burada sayılamaz.
- Bir yıldız üst üste iki taramada görünmezse silinmiş sayılır. Google silmiş de olabilir, oyu veren kişi de. Tek tek kayıplar normaldir, aynı gün toplu kayıp dikkat çekicidir.

## Ne kaydediliyor

Yıldız, tarih ve karıştırılmış bir kayıt numarası. **Yorum metni ve kullanıcı adı kaydedilmez.**

- `veri/gunluk.csv`: her uygulamanın günlük puanı, yüzdeleri ve dünya toplam oyu
- `veri/yildizlar/`: uygulama başına toplanan Türkçe yıldızlar (en fazla en yeni 100.000)

## Nasıl çalışır

1. **İlk gün:** Uygulamanın bütün Türkçe yıldızları çekilir.
2. **Her gün:** Yalnızca son 30 günün yıldızları çekilir, yeniler toplamın üstüne eklenir, ortalama güncellenir.
3. **Haftada bir:** Eskilerden silinen var mı diye hepsi yeniden taranır.

## Uygulama ekleme

- **Elle:** `uygulamalar.txt` dosyasına paket adını yaz. Paket adını bilmiyorsan `? Exxen` gibi başına soru işareti koyup adını yaz, sistem kendisi bulur.
- **Otomatik:** Her gün `kelimeler.txt` içindeki sıradaki kelime aranır ve en az 100.000 oyu olan yeni bir uygulama eklenir. Liste 50 uygulamada durur.

Veriler Google Play'in herkese açık sayfalarından, resmî olmayan `google-play-scraper` kütüphanesiyle alınır. Google ile bağlantısı yoktur.
