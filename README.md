# Gerçek Puan

Google Play'de uygulamaların **Türkiye puanını** ve yıldız dağılımını her gün kaydeder, sonradan silinen yıldızları yakalar. Google geçmiş puanları göstermiyor, bu repo gösterir.

<!-- TABLO -->
Henüz kayıt yok. İlk çalışmadan sonra tablo burada görünür.
<!-- /TABLO -->

## Tablo nasıl okunur

- **Türkiye puanı ve yüzdeler:** Google'ın Türkiye'de gösterdiği puan. Google yeni oylara daha çok ağırlık verir, yani bütün oyların eşit ortalaması değildir.
- **Toplananların ortalaması:** Yorumla birlikte verilmiş Türkçe yıldızların, silinenler dahil, eşit ağırlıklı ortalaması. Yorum yazanlar genelde daha kızgın olduğu için Google'ın puanından düşük çıkar.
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

- **Elle:** `uygulamalar.txt` dosyasına paket adını yaz.
- **Otomatik:** Her gün `kelimeler.txt` içindeki sıradaki kelime aranır ve en az 100.000 oyu olan yeni bir uygulama eklenir. Liste 50 uygulamada durur.

Veriler Google Play'in herkese açık sayfalarından, resmî olmayan `google-play-scraper` kütüphanesiyle alınır. Google ile bağlantısı yoktur.
