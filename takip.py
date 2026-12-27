"""Google Play yıldızlarını günde bir kaydeder, silinenleri yakalar, listeye uygulama ekler.

Yorum metni ve kullanıcı adı kaydedilmez. Elle çalıştırmak için: python takip.py
"""
import csv
import hashlib
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

KOK = Path(__file__).parent
LISTE = KOK / "uygulamalar.txt"
KELIMELER = KOK / "kelimeler.txt"
VERI = KOK / "veri"
README = KOK / "README.md"

EN_FAZLA_UYGULAMA = 50     # otomatik ekleme bu sayıda durur
EN_AZ_OY = 100_000         # otomatik eklenecek uygulamanın en az dünya oyu
OY_SINIRI = 100_000        # uygulama başına en fazla bu kadar yıldız taranır
GUNLUK_SINIR = 20_000      # günlük taramada uygulama başına üst sınır (çok büyükler için)
GUNLUK_PENCERE = 30        # her gün son 30 günün yıldızları çekilir
TAM_TARAMA_GUN = 7         # eski yıldızlardan silinen var mı diye 7 günde bir hepsi taranır
SILINDI_ESIGI = 2          # üst üste bu kadar taramada görünmeyen yıldız silinmiş sayılır

GUNLUK_ALAN = ["tarih", "paket", "ad", "puan", "dunya_oy", "y5", "y4", "y3", "y2", "y1",
              "toplanan", "esit_ortalama", "yeni", "tarama"]
OY_ALAN = ["id", "yildiz", "tarih", "ilk_gorulme", "kayip"]


def bugun():
    return datetime.now(timezone(timedelta(hours=3))).date()


def oku(yol):
    if not yol.exists():
        return []
    with yol.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def yaz(yol, alanlar, satirlar):
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(".tmp")
    with gecici.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, alanlar, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)
    gecici.replace(yol)


def satirlar(yol):
    metin = yol.read_text(encoding="utf-8") if yol.exists() else ""
    return [s for s in (h.split("#")[0].strip() for h in metin.splitlines()) if s]


def liste_oku():
    """Takip edilenler ve '-' ile başlayan, asla eklenmeyecek olanlar."""
    hepsi = [s for s in satirlar(LISTE) if not s.startswith("?")]
    takip = list(dict.fromkeys(s for s in hepsi if not s.startswith("-")))
    yasak = {s[1:].strip() for s in hepsi if s.startswith("-")}
    return [p for p in takip if p not in yasak], yasak


def adlari_coz():
    """'? Exxen' gibi adla yazılmış satırları Google Play'de arayıp paket adına çevirir."""
    from google_play_scraper import search

    kayitli, yeni = set(liste_oku()[0]), []
    for satir in LISTE.read_text(encoding="utf-8").splitlines():
        if satir.strip().startswith("?"):
            ad = satir.strip()[1:].split("#")[0].strip()
            bulunan = None
            for sorgu in (ad, f"{ad} uygulaması", f"{ad} izle"):
                try:
                    sonuclar = search(sorgu, lang="tr", country="tr", n_hits=10)
                except Exception as hata:
                    print(f"{ad}: aranamadı: {hata}")
                    break
                bulunan = next((x for x in sonuclar if x.get("appId") and re.match(
                    rf"{re.escape(ad)}(?!\w)", x["title"], re.IGNORECASE)), None)
                if bulunan:
                    break
                time.sleep(0.5)
            if not bulunan:
                print(f"{ad}: Google Play'de bulunamadı")
            else:
                print(f"{ad}: {bulunan['title']} ({bulunan['appId']}, {bulunan.get('developer')})")
                if bulunan["appId"] in kayitli:
                    continue
                kayitli.add(bulunan["appId"])
                satir = f"{bulunan['appId']}  # {re.sub('#', ' ', bulunan['title'])}"
        yeni.append(satir)
    LISTE.write_text("\n".join(yeni) + "\n", encoding="utf-8")


def yeni_uygulama_ekle(gun):
    """Günün kelimesini Google Play'de arar, listede olmayan ilk büyük uygulamayı ekler."""
    from google_play_scraper import app, search

    takip, yasak = liste_oku()
    kelimeler = satirlar(KELIMELER)
    if len(takip) >= EN_FAZLA_UYGULAMA or not kelimeler:
        return None
    kelime = kelimeler[gun.toordinal() % len(kelimeler)]
    for sonuc in search(kelime, lang="tr", country="tr", n_hits=20):
        paket = sonuc.get("appId")
        if not paket or paket in takip or paket in yasak:
            continue
        time.sleep(0.5)
        try:
            bilgi = app(paket, lang="tr", country="tr")
        except Exception:
            continue
        if (bilgi.get("ratings") or 0) >= EN_AZ_OY:
            metin = LISTE.read_text(encoding="utf-8").rstrip("\n")
            ad = re.sub(r"[\r\n#]", " ", bilgi["title"])
            LISTE.write_text(f"{metin}\n{paket}  # {ad}, {gun} otomatik eklendi\n", encoding="utf-8")
            return bilgi["title"]
    return None


def durulacak_gun(gecmis, gun):
    """İlk kurulumda ve haftada bir "" (hepsi), diğer günler durulacak tarih."""
    tam = [r["tarih"] for r in gecmis if r["tarama"] == "tam"]
    if not tam or (gun - datetime.fromisoformat(tam[-1]).date()).days >= TAM_TARAMA_GUN:
        return ""
    son = [r["tarih"] for r in gecmis if r["tarama"] != "yarım"][-1]
    # Araya çalışmayan günler girdiyse son sağlam kaydın öncesine kadar inilir.
    return min((gun - timedelta(days=GUNLUK_PENCERE)).isoformat(),
               (datetime.fromisoformat(son).date() - timedelta(days=2)).isoformat())


def yildizlari_cek(paket, dur):
    """Yeniden eskiye çeker, dur tarihine varınca bırakır.

    {kimlik: (yıldız, tarih)} ve taramanın kapsadığı en eski günü döner (kesilirse None).
    """
    from google_play_scraper import Sort, reviews

    oylar, imlec = {}, None
    while True:
        for deneme in range(3):
            try:
                sayfa, imlec_yeni = reviews(paket, lang="tr", country="tr", sort=Sort.NEWEST,
                                            count=1000, continuation_token=imlec)
                break
            except Exception as hata:
                son_hata = hata
                time.sleep(5 * (deneme + 1))
        else:
            print(f"  tarama yarım kaldı: {son_hata}")
            return oylar, None
        for r in sayfa:
            if r["score"] and r["at"]:
                kimlik = hashlib.sha256(r["reviewId"].encode()).hexdigest()[:16]
                oylar.setdefault(kimlik, (r["score"], r["at"].date().isoformat()))
        imlec = imlec_yeni
        if imlec.token is None:
            return oylar, "" if oylar else None
        en_eski = min((t for _, t in oylar.values()), default="9999")
        if len(oylar) >= (GUNLUK_SINIR if dur else OY_SINIRI) or en_eski < dur:
            return oylar, en_eski
        time.sleep(0.5)


def oylari_isle(paket, oylar, kapsam, gun):
    yol = VERI / "yildizlar" / f"{paket}.csv"
    kayit = {r["id"]: r for r in oku(yol)}
    onceki = len(kayit)
    for kimlik, (yildiz, tarih) in oylar.items():
        ilk = kayit.get(kimlik, {}).get("ilk_gorulme", gun)
        kayit[kimlik] = dict(id=kimlik, yildiz=yildiz, tarih=tarih, ilk_gorulme=ilk, kayip=0)
    if kapsam is not None:
        for kimlik, r in kayit.items():
            # O gün taramaya girmeyen eski yıldızlar silinmiş sayılmaz.
            if kimlik not in oylar and r["tarih"] > kapsam:
                r["kayip"] = min(int(r["kayip"]) + 1, SILINDI_ESIGI)
    if kayit:
        yaz(yol, OY_ALAN, [kayit[k] for k in sorted(kayit)])
    ortalama = sum(int(r["yildiz"]) for r in kayit.values()) / len(kayit) if kayit else 0
    return len(kayit), ortalama, len(kayit) - onceki


def uygulama_kaydet(paket, gun, gecmis):
    from google_play_scraper import app

    bilgi = app(paket, lang="tr", country="tr")
    dagilim = bilgi.get("histogram") or []
    toplam = sum(dagilim)
    if not toplam:
        raise ValueError("yıldız dağılımı gelmedi")
    yuzde = {f"y{i}": f"{x / toplam * 100:.2f}" for i, x in enumerate(dagilim, 1)}
    dur = durulacak_gun(gecmis, datetime.fromisoformat(gun).date())
    oylar, kapsam = yildizlari_cek(paket, dur)
    toplanan, ortalama, yeni = oylari_isle(paket, oylar, kapsam, gun)
    tarama = "yarım" if kapsam is None else "günlük" if dur else "tam"
    print(f"  {bilgi['title']}: Google {bilgi['score']:.2f}, eşit ortalama {ortalama:.2f}, "
          f"{toplanan} yıldız (+{yeni}), {tarama} tarama")
    return dict(tarih=gun, paket=paket, ad=bilgi["title"], puan=f"{bilgi['score']:.3f}",
                dunya_oy=bilgi.get("ratings") or 0, **yuzde,
                toplanan=toplanan, esit_ortalama=f"{ortalama:.3f}", yeni=yeni, tarama=tarama)


def sayi(n):
    return f"{int(n):,}".replace(",", ".")


def silinen_orani(paket, yildiz):
    ilgili = [int(r["kayip"]) >= SILINDI_ESIGI for r in oku(VERI / "yildizlar" / f"{paket}.csv")
              if int(r["yildiz"]) == yildiz]
    return f"{sum(ilgili)} (%{sum(ilgili) / len(ilgili) * 100:.1f})" if ilgili else "-"


def readme_guncelle(gunluk):
    gecmis = {}
    for r in gunluk:
        gecmis.setdefault(r["paket"], []).append(r)
    t = ["| Uygulama | Türkiye puanı | Değişim | 5★ | 4★ | 3★ | 2★ | 1★ | Toplanan yıldız | Bugün yeni | Toplananların ortalaması | Fark | Silinen 5★ | Silinen 1★ | Son kayıt |",
         "|" + "---|" * 15]
    for paket, k in sorted(gecmis.items(), key=lambda x: -float(x[1][-1]["puan"])):
        son = k[-1]
        fark = f"{float(son['puan']) - float(k[-2]['puan']):+.2f}" if len(k) > 1 else "-"
        yuzde = " | ".join(f"%{float(son[f'y{i}']):.1f}" for i in range(5, 0, -1))
        t.append(f"| {son['ad'].replace('|', '/')} | **{float(son['puan']):.2f}** | {fark} | {yuzde} | "
                 f"{sayi(son['toplanan'])} | +{sayi(son['yeni'])} | **{float(son['esit_ortalama']):.2f}** | "
                 f"{float(son['puan']) - float(son['esit_ortalama']):.2f} | "
                 f"{silinen_orani(paket, 5)} | {silinen_orani(paket, 1)} | {son['tarih']} |")
    bas, son = "<!-- TABLO -->", "<!-- /TABLO -->"
    metin = README.read_text(encoding="utf-8")
    once, _, kalan = metin.partition(bas)
    _, _, sonra = kalan.partition(son)
    README.write_text(f"{once}{bas}\n" + "\n".join(t) + f"\n{son}{sonra}", encoding="utf-8")


def main():
    tarih = bugun()
    gun = tarih.isoformat()
    gunluk = oku(VERI / "gunluk.csv")
    yapilan = {r["paket"] for r in gunluk if r["tarih"] == gun}

    if not yapilan:  # günde en fazla bir uygulama eklenir
        try:
            eklenen = yeni_uygulama_ekle(tarih)
            print(f"Yeni uygulama: {eklenen or 'yok'}")
        except Exception as hata:
            print(f"Yeni uygulama aranamadı: {hata}")

    adlari_coz()
    hatali = 0
    sira = [p for p in liste_oku()[0] if p not in yapilan]
    for paket in sira:
        print(paket)
        try:
            gunluk.append(uygulama_kaydet(paket, gun, [r for r in gunluk if r["paket"] == paket]))
            yaz(VERI / "gunluk.csv", GUNLUK_ALAN, gunluk)
        except Exception as hata:
            hatali += 1
            print(f"  alınamadı: {hata}")
        time.sleep(1)
    if gunluk:
        readme_guncelle(gunluk)
    if sira and hatali == len(sira):
        sys.exit("Hiçbir uygulama alınamadı.")


if __name__ == "__main__":
    main()
