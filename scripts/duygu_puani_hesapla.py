# -*- coding: utf-8 -*-
"""
duygu_puani_hesapla.py  (V3.4 - gerçek sozlukler.xlsx ile BEŞİNCİ test
turu sonrası düzeltme)

KİŞİ x BOYUT DUYGU PUANI HESAPLAMA MODÜLÜ
=======================================================================

NE İÇİN YAZILDI (ÖZET):
Bu, makalenin 3.3 bölümünde anlatılan yöntemi (Eşitlik 1-4) uygulayan,
boyut_atama.py'den ayrı yazılmış duygu puanı hesaplama modülüdür. Basit
sözlük (+1/-1/0) yöntemini uygular.

    Eşitlik 2: Bir boyuta ait metin parçasındaki TÜM eşleşen değerlerin
               toplamı = o boyutun HAM duygu skoru.
    Eşitlik 3: HAM skor / o boyuttaki TOPLAM kelime sayısı = NORMALİZE
               edilmiş boyut skoru.
    Eşitlik 4: 7 boyutun ham skorlarının toplamı / 7 boyutun toplam
               kelime sayısı = kişi düzeyinde GENEL duygu skoru.
    (Not: makaledeki değişken adları ile bu koddaki n_d/N_d adlandırması
    birebir örtüşmeyebilir - gerçek sembol için makalenin kendi
    Eşitlik 2-3 notasyonuna bakılmalı, bu koddaki adlar sadece işlevsel
    isimlerdir.)

=======================================================================
V2 -> V3 DEĞİŞİKLİKLERİ (gerçek sozlukler.xlsx üzerinde yapılan İKİNCİ
test turu sonrası - "Madde" numaraları, kullanıcının size ilettiği
eleştiri listesindeki numaralarla aynıdır):

  MADDE 4 (ozne sayfası kutup sütunu yanlıştı):
     "ozne" sayfasının gerçek polarite sütunu "Kutup" DEĞİL "Kategori"
     imiş (Pozitif/Negatif metin değeri taşıyor). DUYGU_TASIYAN_SAYFALAR
     içinde ozne'nin "kutup" alanı ["Kategori","kategori"] olarak
     düzeltildi.

  MADDE 3 (Değişken/Sabit ek sütun ayrımı GEREĞİNDEN FAZLA sütunu
     atlıyordu):
     V2'de bir satır "Değişken" ise TÜM ek sütunlar (A2Ozellik,
     A3Ozellik, A4Ozellik dahil) atlanıyordu. Oysa SADECE "alternatif" /
     "alternatif 2" (ve ozne sayfasındaki AK1/AK2) sütunları, Değişken
     satırda ALTERNATİF BOYUT ADI taşır; A2Ozellik/A3Ozellik/A4Ozellik
     gibi diğer ek sütunlar HER ZAMAN gerçek alternatif YAZIMDIR (örnek:
     "çizik" Değişken bir satır olsa bile A2Ozellik'teki "çizikti",
     A3Ozellik'teki "çiziktiler" alternatif yazım olarak sayılmalı).
     Yeni EK_SUTUN_BOYUT_ADI_TASIYABILIR kümesi SADECE bu isimdeki
     sütunları Değişken satırda atlar; diğer ek sütunlar artık Sabit/
     Değişken ayrımından bağımsız olarak HER ZAMAN eklenir.

  MADDE 1 (kural mekanizması - en kapsamlı değişiklik):
     a) PENCERE: Kural eşleştirmesi artık TÜM boyut metninde değil,
        kullanıcı kararıyla (bkz. AskUserQuestion yanıtı: "Aynı alt
        cümle (Önerilen)") SADECE AYNI ALT CÜMLE (kloz) içinde yapılıyor.
        Bu yüzden mimari TAMAMEN DEĞİŞTİ: metin önce _klozlara_ayir() ile
        klozlara bölünüyor (virgül, noktalı virgül, "|" VE bağlaçlar -
        ama/fakat/ancak/ve/ile/veya - hepsi kloz sınırı), sonra HER KLOZ
        kendi içinde bağımsız olarak puanlanıyor (_kloz_puanla). "oda çok
        sıcak ama yemek güzel" artık doğru şekilde SADECE oda+sıcak'ı
        tetikliyor; "yemek güzel | oda sıcak" da aynı şekilde SADECE
        oda+sıcak'ı tetikliyor (test edildi, aşağıya bakın).
     b) NEGASYON KURALLARA DA UYGULANIYOR: Kural eşleşmeleri artık
        doğrudan ham_puan'a eklenmiyor; genel sözlük eşleşmeleriyle AYNI
        eslesme_pozisyonlari listesine (özellik kelimesinin pozisyonunda)
        kaydediliyor - böylece mevcut negasyon mekanizması bunları da
        yakalayıp ters çevirebiliyor. "yemek sıcak değildi" artık doğru
        şekilde -1 veriyor (eskiden +1 veriyordu).
     c) TEKRARLI ATEŞLEME: Her kural artık bir klozda BİRDEN FAZLA kez
        ateşlenebiliyor - özne/özellik çifti tüketilmeyen bir eşleşme
        kalmayana kadar while-döngüsüyle aranıyor. "yemek sıcak yemek
        sıcak" artık doğru şekilde 2 eşleşme veriyor (eskiden 1).
     d) KURAL SAYISI GÜNCELLENDİ: Kullanıcıdan gelen TAM liste (15 kural
        - 9 çift + 6 "not halinde" - başta tahmin edilen 9 DEĞİL) artık
        KURAL_LISTESI'ne eklendi (toplam 17 özne+özellik çifti, + ayrıca
        "ücretli" için ayrı bir varsayılan-değer-ve-istisna mekanizması -
        aşağıya bakın). Ayrıca kural listesi artık çok kelimeli özne/
        özellik ifadelerini de destekliyor (örn. "aç kalmak").
     e) "ücretli" ÖZEL DURUMU: "ücretli" + {spa, masaj, transfer} ->
        kullanıcı kararı: 0 (nötr); "ücretli" + DİĞER HER ŞEY -> negatif.
        Bu, sabit bir (özne,özellik) listesine SIĞMIYOR çünkü "diğerleri"
        açık uçlu bir varsayılan. Bunun için ayrı bir yapı eklendi:
        KURAL_VARSAYILAN_OZELLIK - "ücretli" kelimesi bir klozda
        geçtiğinde önce {spa,masaj,transfer} ile eşleşip eşleşmediğine
        bakılır (eşleşirse 0 uygulanır), eşleşmezse VARSAYILAN değer
        (-1) uygulanır. (Not: Bu, "ücretli" kelimesinin sizin gerçek
        sifat/duygu sayfanızda AYRICA bir Negatif satır olarak
        tanımlanmasına GEREK BIRAKMAZ - script bunu kendi içinde
        çözüyor; isterseniz yine de hakemler için dokümante etmek adına
        kuralı sözlüğe de ekleyebilirsiniz, iki taraf çakışmaz çünkü
        script zaten "ücretli" kelimesini tüketilmiş (tuketildi)
        işaretliyor.)

  MADDE 9 ("|" kloz sınırı değildi):
     Artık _klozlara_ayir() virgül/noktalı virgül İLE BİRLİKTE "|"
     işaretini de kloz sınırı sayıyor (bkz. _KLOZ_AYIRICI regex'i).
     Bu aynı zamanda madde-1a'nın (kural penceresi) doğal bir parçası.

  MADDE 11a (lemma yedeği davranisniyet/yuklem'e de bulaşıyordu):
     Artık her sözlük girdisinin HANGİ SAYFADAN geldiği izleniyor
     (DUYGU_TASIYAN_SAYFALAR'daki yeni "lemma_kullan" bayrağı - ozne/
     sifat/duygu = True, davranisniyet/yuklem = False, boyut_atama.py'nin
     kendi SOZLUK_SAYFA_SEMASI ilkesiyle birebir tutarlı). Genel sözlük
     taramasındaki lemma YEDEĞİ artık SADECE lemma_uygun_kelimeler
     kümesindeki (yani ozne/sifat/duygu kökenli) kelimelere
     çözülebiliyor; davranisniyet/yuklem kökenli bir kelimeye lemma
     üzerinden ASLA ulaşılamıyor. KURAL_LISTESI'ndeki fiil/eylem
     içerikli kurallar (istedim/getirmedi/verdi, eğlenmek/imkânsız/
     mümkün/sıkılmak/aç kalmak) için de aynı temkinli yaklaşımla
     "lemma_uygun": False işaretlendi (aşağıdaki MADDE 11b'deki riskten
     dolayı).

  MADDE 11b (Zeyrek "-mA" olumsuzluk eki riski) - HÂLÂ AÇIK, DÜZELTİLMEDİ:
     Kullanıcının kendisi bunun "Zeyrek kurulu bir ortamda" test
     edilmesi gerektiğini belirtti; bu ortamda Zeyrek kurulu değil, bu
     yüzden güvenilir biçimde doğrulanamayan bir sezgisel "düzeltme"
     EKLEMEDİM (yanlış bir ek-tanıma kuralı, gerçek riski gizleyip YANLIŞ
     bir güven duygusu yaratabilir). Yukarıdaki MADDE 11a'daki sayfa-
     bazlı kısıtlama bu riski bir miktar azaltıyor (davranisniyet/yuklem
     zaten lemma'ya hiç girmiyor) ama sifat/duygu sayfasındaki olumsuz
     çekimli bir YÜKLEM-gibi kelime (ör. "beğenmedim" bir sifat/duygu
     girdisi olsaydı) için risk teorik olarak hâlâ sürüyor. Zeyrek kurulu
     bir ortamda gerçek veriyle test edilmesi gerekiyor.

  MADDE 13 (Nötr kayıtlar yanlışlıkla "eşleşme" sayılıyordu):
     "Kutupsuz kelime puan almaz" ilkesine göre artık Kutup/Kategori
     değeri 0 (Nötr) olan sözlük kayıtları kutup_sozlugu'na HİÇ
     EKLENMİYOR (sözlükte hiç yokmuş gibi davranılıyor). Böylece bu tür
     kelimeler ne ham puana 0 katkısı yapıyor NE DE "eslesen" sayısını
     şişiriyor; ilgili boyutta BAŞKA hiçbir eşleşme yoksa o boyutun ham/
     ortalama değeri (eskisi gibi) BOŞ (None) kalıyor.

  MADDE 15 (girdi dosyası/satır sayısı izlenmiyordu):
     "Özet" sayfasına artık kullanılan girdi dosyasının adı ve okunan
     kişi (satır) sayısı da ekleniyor.

  MADDE 2 (pembe/başlıksız varyant sütunları) - V3.2'DE KARAR DEĞİŞTİ:
     Kullanıcı ikinci turda "gerek yok" demişti; üçüncü turda bu tekrar
     işaretlenince AskUserQuestion ile yeniden soruldu ve kullanıcı
     kararını DEĞİŞTİRDİ: "başlıksız olanları yapalım ama ak1 ve ak2 ile
     karıştırmayalım". Artık başlığı BOŞ olan (hiç isim taşımayan) her
     ek sütun da alternatif yazım adayı sayılıyor - TEK koşul başlığın
     boş olması; AK1/AK2 gibi İSİMLİ sütunlar bundan ETKİLENMEZ (onlar
     hâlâ sadece EK_SUTUN_BOYUT_ADI_TASIYABILIR üzerinden, Sabit/
     Değişken ayrımına göre ele alınıyor - bkz. madde 3).

  EK BULGU (kullanıcının eleştiri listesinde YOKTU - bu sürüm
     geliştirilirken/test edilirken ortaya çıktı, ayrıca bildiriliyor):
     boyut_atama.py'nin tokenlara_ayir'ı Türkçe "düzeltme işaretli"
     (circumflex) ünlüleri (â/î/û) kelime karakteri saymıyor - "imkânsız"
     gibi bir kelime "imk"+"nsız" diye İKİYE bölünüyor. KURAL_LISTESI'
     ndeki "imkânsız" kuralları bu yüzden hiç tetiklenmiyordu; bu script
     kendi _tokenlara_ayir_genisletilmis() sarmalayıcısıyla bunu
     DÜZELTTİ (boyut_atama.py'ye DOKUNULMADI). Ama bu, aynı sorunun
     boyut_atama.py'nin KENDİSİNDE de (gerçek yorumlarda "imkân",
     "rüzgâr", "kâğıt", "hâlâ" vb. geçtiğinde, dimension atama
     aşamasında) var olabileceği anlamına gelir - bu script'in kapsamı
     dışında, AYRICA incelenmesi gereken bir bulgu.

  Kullanıcının AskUserQuestion ile verdiği 3 karar (bu sürüme işlendi):
     - Kural penceresi: "Aynı alt cümle" (madde 1a yukarıda)
     - "ücretli"+{spa,masaj,transfer} değeri: 0 (nötr) (madde 1e yukarıda)
     - Negasyon kapsamı: "Sadece en yakın öncekini çevir" (MEVCUT
       davranış korundu - NEGASYON_PENCERESI=1 değişmedi, sadece artık
       klöz-bazlı mimaride çalışıyor).

=======================================================================
V3 -> V3.1 DEĞİŞİKLİKLERİ (gerçek sozlukler.xlsx üzerinde yapılan
ÜÇÜNCÜ test turu sonrası):

  BULGU 1 (şapkalı/şapkasız yazım birleşmiyordu):
     "imkânsız" (â) ile "imkansız" (a, yorumlarda yaygın yazım) iki ayrı
     kelime sayılıyordu. Yeni _anahtar() fonksiyonu (ba.key() + â/î/û ->
     a/i/u çevirisi) artık HEM sözlük yüklenirken HEM metin taranırken
     kullanılıyor - tek bir kural tanımı (örn. "imkânsız") artık her iki
     yazımı da otomatik yakalıyor. (Kullanıcı notu: aynı normalizasyon
     boyut_atama.py'de de gerekli - bu script'in kapsamı dışında.)

  BULGU 2 ("ücretli"+0 yanlışlıkla "eşleşme" sayılıyordu):
     Madde 13'teki "kutupsuz kelime puan almaz" ilkesiyle çelişiyordu -
     "spa ücretli" (değer=0) eslesen=1 üretiyordu. Artık HEM
     KURAL_LISTESI'ndeki HEM KURAL_VARSAYILAN_OZELLIK'teki değeri 0 olan
     hiçbir eşleşme eslesme_pozisyonlari'na eklenmiyor (sayaç artık
     doğru - başka eşleşme yoksa ham/ortalama BOŞ kalıyor).

  BULGU 3 (fiilli kurallar çekim/eş anlam eksikliğinden tetiklenmiyordu):
     "havlu istedim getirmediler" ve "eğlenmenin imkânı yok" gibi gerçek
     yorum cümleleri kaçıyordu. Kullanıcının açık kararı: lemma AÇILMAZ
     (risk nedeniyle), bunun yerine çekimli/eş anlamlı biçimler ELLE
     eklenir. "ozne"/"ozellik" alanları artık tek string YERİNE bir
     ALTERNATİF YAZIM LİSTESİ de olabilir (bkz. KURAL_LISTESI'ndeki
     istedim/eğlenmek/imkânsız kuralları - "getirmediler", "imkânı yok"
     gibi biçimler eklendi).

  "oda" biçimleri: Kullanıcının "diğer oturuma verilecek düzeltmeler"
     listesine açıkça dahil ettiği bir madde - "oda" 3 harfli olduğu
     için MIN_LEMMA_UZUNLUGU=5 eşiğinin altında kalıp lemma'ya hiç
     girmiyordu ("odada çok sıcaktı" kaçıyordu). _OZNE_ODA_BICIMLERI
     listesiyle (odada/odanın/odası/odasında/odamız/odalar/...) elle
     çözüldü.

  Küçük düzeltme: Özet sayfasında "Toplam kişi sayısı" artık yalnızca
     bir kez yazılıyor (önceki sürümde satır sayısı iki ayrı satırda
     tekrarlanıyordu).

  Kullanıcının bu turda verdiği kararlar:
     - "wifi ücretli değil" -> +1 (negasyonun "ücretli" varsayılanını
       çevirmesi KABUL EDİLDİ - kod zaten bunu üretiyordu, değişiklik
       gerekmedi).
     - "spa ve masaj ücretli" (bağlaç "ve" iki özel özneyi ayrı kloza
       düşürüyor, sonuç değişmiyor ama belirtildi) - bilgi notu, kod
       değişikliği gerektirmiyor.
     - Madde 2 (pembe/başlıksız varyant sütunları): AskUserQuestion ile
       soruldu, kullanıcı kararını DEĞİŞTİRDİ -> "başlıksız olanları
       yapalım ama AK1/AK2 ile karıştırmayalım". V3.2'de UYGULANDI (bkz.
       aşağıdaki V3.1 -> V3.2 bölümü).

=======================================================================
V3.1 -> V3.2 DEĞİŞİKLİĞİ (kullanıcının Madde 2 için verdiği YENİ karar):

  Başlığı BOŞ olan ("pembe varyant") her ek sütun artık alternatif
  yazım adayı sayılıyor - tek koşul başlık hücresinin boş olması.
  AK1/AK2 gibi İSİMLİ sütunlar bundan etkilenmiyor; onlar hâlâ SADECE
  EK_SUTUN_BOYUT_ADI_TASIYABILIR üzerinden, Sabit/Değişken ayrımına göre
  (madde 3) ayrı ele alınıyor - yani başlıksız bir sütun HER ZAMAN
  alternatif yazımdır, ama "alternatif"/"alternatif 2"/"ak1"/"ak2" İSİMLİ
  bir sütun Değişken bir satırda hâlâ alternatif BOYUT ADI sayılıp
  atlanabilir. (Uygulama: sozluk_kutuplarini_yukle'deki ek_sutun_idx
  artık boş başlıklı sütunları da (ATLANACAK_ORTAK_BASLIKLAR kontrolünden
  bağımsız olarak) dahil ediyor.)

=======================================================================
V3.2 -> V3.3 DEĞİŞİKLİKLERİ (gerçek sozlukler.xlsx üzerinde yapılan
DÖRDÜNCÜ test turu sonrası):

  MADDE 1 (ZORUNLU DÜZELTME - V3.2'nin "başlıksız sütun = alternatif
     yazım" kuralının yan etkisi): yuklem sayfasının F sütunu (0-bazlı
     indeks 5) başlıksız ama İÇİNDE ALT BOYUT ADI taşıyor ("Oda
     Konforu", "otelgenel" gibi) - AK1/AK2'nin yuklem sayfasındaki
     karşılığı, ama isimsiz. V3.2'nin genel "başlıksız = alternatif
     yazım" kuralı bunu ayıramadı, "kalmadı"/"kalmadık"/"rahat ettik"
     satırları yanlışlıkla "oda konforu"/"otelgenel" kelimelerini (kendi
     Kutup değerleriyle) sözlüğe sokuyordu. DÜZELTME: her sayfa şemasına
     artık "haric_sutun_indeksleri" alanı eklenebiliyor; SADECE yuklem
     sayfasında, SADECE indeks 5 (F sütunu) açıkça hariç tutuluyor -
     diğer sayfalardaki başlıksız sütunlar V3.2'deki gibi okunmaya
     devam ediyor (kullanıcı testinde yalnızca bu sayfada bu sorun
     bulundu).

  MADDE 2 ("imkânsız" kurallarında özne çekimleri eksikti): "sıkılmanız
     imkansız"/"aç kalmanız imkansız" gibi yorumlarda GERÇEKTE kullanılan
     biçimler kurala hiç dahil değildi (sadece çıplak "sıkılmak"/"aç
     kalmak" aranıyordu) - bu yüzden "imkansız" kurala hiç takılmadan
     genel sözlükteki kendi varsayılan NEGATİF kutbuyla yanlışlıkla
     eşleşiyordu (sonuç ters çıkıyordu). Özne listeleri genişletildi:
     sıkılmak/sıkılmanız/sıkılmanın/sıkılmayı; aç kalmak/aç kalmanız/
     aç kalmanın/aç kalmayı.

  MADDE 3 (sıcak/soğuk kuralları Zeyrek'e bağımlıydı): "sıcaktı",
     "soğuktu" gibi çekimler SADECE lemma üzerinden "sıcak"/"soğuk"a
     bağlanıyordu - Zeyrek kurulu olmayan bir ortamda (ya da "sıcacık"
     gibi lemmanın güvenilir çözemeyebileceği türetilmiş biçimlerde) hiç
     eşleşmiyordu. Kullanıcının önerisiyle özellik listelerine manuel
     biçimler eklendi: _OZELLIK_SICAK_BICIMLERI = [sıcak, sıcaktı,
     sıcacık, sıcaktır, sıcakmış], _OZELLIK_SOGUK_BICIMLERI = [soğuk,
     soğuktu, soğumuştu, soğuktur, soğukmuş] - artık Zeyrek olmadan da
     çalışıyor (Zeyrek varsa ek bir güvenlik ağı olarak hâlâ devrede).

  MADDE 4 ("oda" listesinde eksik biçimler): odamızın, odalarımız,
     odamızda, odaya eklendi.

  HÂLÂ AÇIK (değiştirilmedi - kullanıcının kendi ortamında test etmesi
  gerekiyor):
     - Madde 11b: Zeyrek'in "-mA" olumsuzluk ekini silme riski. Kullanıcı
       kendi ortamında "beğenmedik"/"temizlenmemiş" İLE BİRLİKTE artık
       "odada çok sıcaktı" gibi bir cümleyi de test etmeli (lemma hâlâ
       ek bir yol olarak devrede, Zeyrek varsa devreye girer).
     - boyut_atama.py'deki şapka (â/î/û) + kelime bölme sorunu: Bu
       script'in kapsamı DIŞINDA - boyut atamasını (K_d'yi) etkiliyor,
       kullanıcının ayrıca karar vermesi/değerlendirmesi gerekiyor.

=======================================================================
V3.3 -> V3.4 DEĞİŞİKLİĞİ (gerçek sozlukler.xlsx üzerinde yapılan BEŞİNCİ
test turu sonrası):

  "hava" ÖZNESİ: "oda" ile AYNI sorun - "hava" 4 harfli olduğu için
  MIN_LEMMA_UZUNLUGU=5 eşiğinin altında kalıp lemma'ya hiç girmiyor
  (kullanıcı testinde doğrulandı: Zeyrek kurulu olsa BİLE "havası çok
  sıcaktı" tetiklenmiyordu). _OZNE_HAVA_BICIMLERI eklendi: hava/havası/
  havalar/havaları/havasında/havanın/havada. (Not: yemek/çorba/kahve/
  ortam/havuz/içecek 5+ harfli olduğu için bu sorunu YAŞAMIYOR - kullanıcı
  kararı: onlar için ek biçim listesi EKLEMEK ZORUNLU DEĞİL, Zeyrek kurulu
  bir ortamda lemma yeterli olmalı; istenirse ileride aynı yöntemle
  genişletilebilir.)

  GÜVENLİK NOTU EKLENDİ (kullanıcının uyarısı): yuklem sayfasının F
  sütununun (haric_sutun_indeksleri=[5]) "başlıksız" olduğu varsayımı
  SIRA NUMARASINA dayanıyor - sözlüğe yeni bir sütun eklenirse bu numara
  kayabilir. sozluk_kutuplarini_yukle artık her okumada bu pozisyonun
  HÂLÂ başlıksız olup olmadığını kontrol ediyor; eğer artık bir başlık
  taşıyorsa (dosya yapısı değişmiş demektir) bir UYARI basıyor - bu
  varsayım sessizce bayatlayıp fark edilmeden yanlış sonuç üretmesin diye.

  KOD DIŞI, KULLANICININ KENDİSİNİN YAPACAĞI/KARAR VERECEĞİ (bu script
  bunlara DOKUNMADI - makale/metodoloji kararları):
     - Zeyrek testi: "beğenmedik"/"temizlenmemiş"/"beğenmediler" (-mA
       riski) + "yemekler soğuktu"/"havuzu soğuktu" (lemma'nın 5+ harfli
       öznelerde çalıştığını doğrulamak için) - kullanıcının kendi
       Zeyrek kurulu ortamında test edilmeli.
     - boyut_atama.py'deki şapka/kelime-bölme sorunu: ayrı bir karar -
       düzeltilip dimension-atama yeniden mi çalıştırılsın, yoksa
       makalede bir sınırlılık olarak mı belirtilsin.
     - Makale 3.3 (yöntem) bölümüne eklenecekler: kural penceresi (aynı
       alt cümle; virgül/"|"/bağlaçlarla ayrılıyor), tersleyicinin
       yalnızca en yakın öncekini çevirmesi, nötr kelimelerin
       sayılmaması, "ücretli" kuralı, "her şey" tarzı dağıtılan
       cümlelerin Eşitlik 4'te 7 kez sayılması, kural tablosunun eke
       yapıştırılması - BUNLARIN HEPSİ YAZIM/SUNUM KARARLARI, bu script
       tarafından üretilmiyor.

GİRDİ:
    kisi_birlestirme.py çıktısı (sheet "KisiBazinda") + sozlukler.xlsx.

ÇIKTI:
    kisi_boyut_duygu_puanlari.xlsx ile aynı sütun şemasında xlsx
    ("Puanlar" sayfası) + "Özet" + "Değişken Açıklamaları".

KULLANIM:
    python duygu_puani_hesapla.py <kisi_bazinda.xlsx> <sozlukler.xlsx> <cikti.xlsx>

GEREKSİNİM:
    boyut_atama.py AYNI klasörde olmalı.
"""
import re
import sys

from openpyxl import Workbook, load_workbook

try:
    import boyut_atama as ba
except ImportError:
    raise SystemExit(
        "HATA: boyut_atama.py bu script ile AYNI klasörde bulunamadı.\n"
        "Bu script, tokenizasyon/normalizasyon tutarlılığı için "
        "boyut_atama.py'deki yardımcı fonksiyonları kullanıyor."
    )


# =====================================================================
# SABİTLER
# =====================================================================

BOYUT_ESLEME = [
    ("temizlik", "temizlik"),
    ("ücret", "ucret"),
    ("odakonforu", "odakonforu"),
    ("rekreasyon", "rekreasyon"),
    ("Personel", "personel"),
    ("yiyecek içecek", "yiyecekicecek"),
    ("otel genel", "otelgenel"),
]

KISI_SABIT_SUTUNLARI = ["bolge", "op", "sezon", "yil", "mp"]

VARSAYILAN_TERSLEYICILER = {
    "değil", "degil", "yok", "hayır", "hayir", "asla", "hiç", "hic",
    "ne", "olmadı", "olmadi", "kalmadı", "kalmadi", "yoktu", "değildi",
    "degildi",
}

NEGASYON_PENCERESI = 1

# V3 madde 1a/9: Klozlara (alt cümlelere) bölme sınırları. Virgül/
# noktalı virgül/"|" regex ile; bağlaçlar tokenizasyon SONRASI kelime
# bazında kontrol edilir (bkz. _klozlara_ayir).
_KLOZ_AYIRICI = re.compile(r"[,;]|\|")
KAPSAM_SINIRI_BAGLAÇLAR = {"ama", "fakat", "ancak", "ve", "ile", "veya"}

# ---------------------------------------------------------------------
# V3.1 (ÜÇÜNCÜ test turu): ŞAPKALI/ŞAPKASIZ YAZIM BİRLEŞTİRME
# Kullanıcı testinde bulundu: "imkânsız" (â) ile "imkansız" (a) ba.key()
# tarafından İKİ AYRI kelime sayılıyordu - yorumlarda çoğunlukla şapkasız
# yazıldığı için kural hiç tetiklenmiyordu. _anahtar(), ba.key()'in
# üzerine Türkçe "düzeltme işaretli" (circumflex) ünlüleri (â/î/û)
# şapkasız karşılıklarına (a/i/u) çeviren bir adım daha ekliyor. Bu
# normalizasyon SADECE BU SCRIPT İÇİN uygulanıyor (boyut_atama.py'ye
# DOKUNULMADI - aynı sorun onda da olabilir, kullanıcıya ayrıca
# bildirildi). NOT: Teorik olarak "adet"/"âdet" gibi SADECE şapka ile
# ayrışan nadir kelime çiftlerini de birleştirir - kullanıcı bu riski
# kabul ederek bu normalizasyonu açıkça istedi.
_SAPKA_CEVIRI = str.maketrans("âÂîÎûÛ", "aAiIuU")


def _anahtar(deger):
    """ba.key() + şapkalı/şapkasız ünlü birleştirme (yukarıya bakın)."""
    k = ba.key(deger)
    if not k:
        return k
    return k.translate(_SAPKA_CEVIRI)


# "oda" için elle eklenmiş çekimli biçimler (V3.1 - kullanıcı kararı:
# lemma yerine çekimli biçimler elle listelenir; "oda" 3 harfli olduğu
# için zaten MIN_LEMMA_UZUNLUGU=5 eşiğinin altında kalıp lemma'ya hiç
# girmiyordu). V3.3: dördüncü test turunda eksik bulunan odamızın/
# odalarımız/odamızda/odaya eklendi.
_OZNE_ODA_BICIMLERI = [
    "oda", "odada", "odanın", "odası", "odasında", "odamız", "odamızda",
    "odalar", "odaların", "odalarda", "odamızın", "odalarımız", "odaya",
]

# V3.3: "sıcak"/"soğuk" özellik biçimleri elle eklendi - kullanıcının
# üçüncü test turundaki açık kararı: "sıcaktı"/"soğuktu" gibi çekimler
# Zeyrek kurulu olmayan bir ortamda (ya da "sıcacık" gibi lemma'nın
# güvenilir biçimde çözemeyebileceği türetilmiş biçimlerde) kaçıyordu;
# çözüm lemmaya güvenmek değil, yaygın biçimleri elle listelemek.
_OZELLIK_SICAK_BICIMLERI = ["sıcak", "sıcaktı", "sıcacık", "sıcacıktı",
                            "sıcaktır", "sıcakmış"]
_OZELLIK_SOGUK_BICIMLERI = ["soğuk", "soğuktu", "soğumuştu", "soğuktur",
                            "soğukmuş"]

# V3.4: "hava" için elle eklenmiş çekimli biçimler - "oda" ile AYNI
# sorun: "hava" 4 harfli olduğu için MIN_LEMMA_UZUNLUGU=5 eşiğinin
# altında kalıp lemma'ya hiç girmiyor (Zeyrek kurulu olsa BİLE
# "havası çok sıcaktı" kuralı tetiklemiyordu - kullanıcı testinde
# bulundu). Diğer tek-kelimelik özneler (yemek/çorba/kahve/ortam/
# havuz/içecek) 5+ harfli olduğu için bu sorunu YAŞAMIYOR - onlar için
# Zeyrek kurulu bir ortamda lemma yeterli olmalı (kullanıcı kararı:
# bu script'te ZORUNLU bir ek değil, yalnızca "hava" için gerekliydi).
_OZNE_HAVA_BICIMLERI = ["hava", "havası", "havalar", "havaları",
                        "havasında", "havanın", "havada"]

# ---------------------------------------------------------------------
# V3 MADDE 1: ÖZNE+ÖZELLİK KURAL TABLOSU (koddan okunuyor - kullanıcı
# kararı; ileride hakemler için makaleye/eke doğrudan yapıştırılacak).
# Her kural: AYNI ALT CÜMLE (kloz) içinde "ozne" VE "ozellik" kelimeleri
# (sırası/bitişikliği önemsiz, tek ya da çok kelimeli olabilir - örn.
# "aç kalmak") birlikte geçiyorsa "deger" uygulanır. Bir kloz içinde
# tüketilmemiş bir çift kaldığı sürece kural TEKRAR TEKRAR ateşlenir.
# Değeri 0 olan bir eşleşme (bkz. "ücretli" aşağıda) eslesme_pozisyonlari
# listesine HİÇ eklenmez (V3.1 madde 13 ile tutarlılık - "kutupsuz
# kelime puan almaz" ilkesi kural eşleşmeleri için de geçerli).
# "lemma_uygun": False olan kurallar fiil/eylem içerir (istedim/
# getirmedi/eğlenmek/imkânsız vb.) - MADDE 11a/11b'deki "-mA" olumsuzluk
# eki riskinden dolayı bu kurallarda zeyrek lemma yedeği KULLANILMAZ,
# sadece yüzey (tam) eşleşme aranır. BUNUN YERİNE (V3.1 - üçüncü test
# turunda kullanıcının isteği: "çözüm lemmayı açmak olmamalı, çekimli
# biçimler kurala elle eklenmeli") "ozne"/"ozellik" alanları artık TEK
# BİR STRING YERİNE bir ALTERNATİF YAZIM LİSTESİ de olabilir (örn.
# ["istedim","istedik",...]) - _herhangi_birini_bul() bu listedeki
# alternatiflerden klozda ilk bulunanı kullanır.
# ---------------------------------------------------------------------
KURAL_LISTESI = [
    # --- V1'den beri bilinen 2 örnek ("oda" artık _OZNE_ODA_BICIMLERI,
    # "sıcak" artık _OZELLIK_SICAK_BICIMLERI - V3.3) ---
    {"ozne": "yemek", "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": 1},
    {"ozne": _OZNE_ODA_BICIMLERI, "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": -1},

    # --- "sıcak" grubu (kullanıcıdan gelen tam liste) ---
    {"ozne": "çorba", "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": 1},
    {"ozne": "kahve", "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": 1},
    {"ozne": "karşılama", "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": 1},
    {"ozne": "ortam", "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": 1},
    {"ozne": _OZNE_HAVA_BICIMLERI, "ozellik": _OZELLIK_SICAK_BICIMLERI, "deger": -1},

    # --- "soğuk" grubu ---
    {"ozne": _OZNE_ODA_BICIMLERI, "ozellik": _OZELLIK_SOGUK_BICIMLERI, "deger": -1},
    {"ozne": "yemek", "ozellik": _OZELLIK_SOGUK_BICIMLERI, "deger": -1},
    {"ozne": "havuz", "ozellik": _OZELLIK_SOGUK_BICIMLERI, "deger": -1},
    {"ozne": "içecek", "ozellik": _OZELLIK_SOGUK_BICIMLERI, "deger": 1},

    # --- "istedim" + fiil (MADDE 11a: lemma KAPALI; V3.1: çekimli
    # biçimler elle eklendi - "getirmediler" kullanıcı testinde kaçıyordu) ---
    {"ozne": ["istedim", "istedik", "istemiştim", "istemiştik"],
     "ozellik": ["getirmedi", "getirmediler", "getirilmedi"],
     "deger": -1, "lemma_uygun": False},
    {"ozne": ["istedim", "istedik", "istemiştim", "istemiştik"],
     "ozellik": ["verdi", "verdiler", "getirdi", "getirdiler"],
     "deger": 1, "lemma_uygun": False},

    # --- "eğlenmek" + imkânsız/mümkün (lemma KAPALI; V3.1: "imkânı yok"/
    # "imkân yok" eş anlamlı kalıpları + "eğlenmenin" eklendi - kullanıcı
    # testinde "eğlenmenin imkânı yok" yakalanamıyordu) ---
    {"ozne": ["eğlenmek", "eğlenmenin", "eğlenme"],
     "ozellik": ["imkânsız", "imkânı yok", "imkân yok"],
     "deger": -1, "lemma_uygun": False},
    {"ozne": ["eğlenmek", "eğlenmenin", "eğlenme"],
     "ozellik": "mümkün", "deger": 1, "lemma_uygun": False},

    # --- "imkânsız" + sıkılmak/aç kalmak (olumsuzun olumsuzu = olumlu;
    #     lemma KAPALI, "aç kalmak" iki kelimelik bir öbek). V3.3: özne
    #     çekimleri elle genişletildi - kullanıcı testinde "sıkılmanız
    #     imkansız"/"aç kalmanız imkansız" yakalanamıyordu (yalnızca bare
    #     "sıkılmak"/"aç kalmak" aranıyordu, bu yorumlarda neredeyse hiç
    #     kullanılmıyor), bu yüzden "imkansız" kurala takılmadan genel
    #     sözlükteki kendi (varsayılan negatif) kutbuyla yanlışlıkla
    #     eşleşiyordu. ---
    {"ozne": ["sıkılmak", "sıkılmanız", "sıkılmanın", "sıkılmayı"],
     "ozellik": ["imkânsız", "imkânı yok", "imkân yok"],
     "deger": 1, "lemma_uygun": False},
    {"ozne": ["aç kalmak", "aç kalmanız", "aç kalmanın", "aç kalmayı"],
     "ozellik": ["imkânsız", "imkânı yok", "imkân yok"],
     "deger": 1, "lemma_uygun": False},
]

# V3 madde 1e: "ücretli" açık-uçlu varsayılan+istisna kuralı - normal
# (özne,özellik,değer) üçlüsüne SIĞMIYOR çünkü "diğerleri" (spa/masaj/
# transfer DIŞINDAKİ her şey) açık uçlu bir küme. Her girdi: "ozellik"
# bir klozda geçtiğinde önce "ozel_ozneler" ile eşleşip eşleşmediğine
# bakılır (eşleşirse o özel değer uygulanır), eşleşmezse "varsayilan_
# deger" uygulanır.
KURAL_VARSAYILAN_OZELLIK = [
    dict(
        ozellik="ücretli",
        varsayilan_deger=-1,  # diğer öznelerle (örn. "wifi ücretli"): negatif
        ozel_ozneler={"spa": 0, "masaj": 0, "transfer": 0},  # kullanıcı kararı: 0 (nötr)
        lemma_uygun=True,
    ),
]


# =====================================================================
# SÖZLÜK YÜKLEME (Kutup değerleri)
# =====================================================================

# V3 madde 4: ozne sayfasının "kutup" alanı artık ["Kategori","kategori"]
# (gerçek sütun adı "Kutup" DEĞİLMİŞ). V3 madde 11a: her sayfaya
# "lemma_kullan" eklendi (boyut_atama.py'nin SOZLUK_SAYFA_SEMASI'ndaki
# ozne/sifat/duygu=True, davranisniyet/yuklem=False ilkesiyle tutarlı).
DUYGU_TASIYAN_SAYFALAR = [
    dict(
        sayfa=["ozne", "Ozne"],
        kelime=["Ozne", "ozne", "Kelime", "kelime"],
        kutup=["Kategori", "kategori"],
        baglam=["Bağlam", "baglam", "Baglam"],
        lemma_kullan=True,
    ),
    dict(
        sayfa=["sifat", "Sifat"],
        kelime=["Sifat", "sifat", "Kelime", "kelime"],
        kutup=["Kutup", "kutup"],
        baglam=["Tur", "tur", "Tür", "tür"],
        lemma_kullan=True,
    ),
    dict(
        sayfa=["duygu", "Duygu"],
        kelime=["Sozcuk", "Sözcük", "sozcuk", "Kelime", "kelime"],
        kutup=["Kutup", "kutup"],
        baglam=["Tur", "tur", "Tür", "tür"],
        lemma_kullan=True,
    ),
    dict(
        sayfa=["davranisniyet", "Davranisniyet", "davranışniyet", "DavranisNiyet"],
        kelime=["kelimeler", "Kelimeler", "kelime", "Kelime"],
        kutup=["kutup", "Kutup"],
        baglam=None,
        lemma_kullan=False,
    ),
    dict(
        sayfa=["yuklem", "Yuklem"],
        kelime=["kelime", "Kelime"],
        kutup=["kutup", "Kutup"],
        baglam=["boylam", "Boylam", "bağlam", "Bağlam"],
        lemma_kullan=False,
        # V3.3 madde 1: kullanıcı testinde bulundu - yuklem sayfasının F
        # sütunu (0-bazlı indeks 5) BAŞLIKSIZ ama içinde ALT BOYUT ADI
        # taşıyor ("Oda Konforu", "otelgenel" gibi - AK1/AK2'nin yuklem
        # sayfasındaki karşılığı, ama isimsiz). V3.2'deki "başlıksız
        # sütun = alternatif yazım" genel kuralı bu sütunu YANLIŞLIKLA
        # kelime olarak okuyordu ("kalmadı" satırı "Oda Konforu" diye bir
        # kelime/kalıp olarak sözlüğe giriyordu). Bu YÜZDEN SADECE bu
        # sayfada, bu sabit sütun indeksi açıkça hariç tutuluyor.
        haric_sutun_indeksleri=[5],
    ),
]

ATLANACAK_ORTAK_BASLIKLAR = {
    "boyut", "bağlam", "baglam", "tur", "tür", "boylam", "öncelik",
    "oncelik", "kategori",
}

# "Değişken/Değişir" anlamına gelen bağlam/tur/boylam hücre değerleri
# (boyut_atama.py'deki aynı kavramla tutarlı).
DEGISKEN_DEGERLERI = {"değişken", "degisken", "değişir", "degisir"}

# V3 madde 3: SADECE bu isimdeki ek sütunlar, satır Değişken ise
# ALTERNATİF BOYUT ADI taşıyabilir ve bu durumda atlanır. Diğer TÜM ek
# sütunlar (A2Ozellik, A3Ozellik, A4Ozellik, vb.) Sabit/Değişken
# durumundan BAĞIMSIZ olarak HER ZAMAN gerçek alternatif yazım kabul
# edilir.
EK_SUTUN_BOYUT_ADI_TASIYABILIR = {"alternatif", "alternatif 2", "ak1", "ak2"}


def _satir_sabit_mi(row, baglam_col):
    """Bağlam/Tur/Boylam sütunu yoksa (baglam_col None) -> HER satır
    Sabit. Varsa: hücre boşsa veya 'değişken/değişir' DIŞINDA bir şeyse
    -> Sabit kabul edilir (boyut_atama.py'nin BOŞ hücre davranışıyla
    tutarlı); sadece hücre açıkça 'değişken/değişir' ise -> Değişken."""
    if baglam_col is None:
        return True
    if baglam_col >= len(row):
        return True
    deger = row[baglam_col]
    if not deger:
        return True
    return ba.key(deger) not in DEGISKEN_DEGERLERI


def _kutup_sayiya_cevir(ham_deger):
    """'Kutup'/'Kategori' hücresini sayıya çevirir (+1/-1/0 ya da
    Pozitif/Negatif/Nötr gibi metinsel biçimler)."""
    if ham_deger is None:
        return None
    if isinstance(ham_deger, (int, float)):
        v = float(ham_deger)
        if v > 0:
            return 1
        if v < 0:
            return -1
        return 0
    metin = ba.key(ham_deger)
    if not metin:
        return None
    if metin.startswith("olumsuz"):
        return -1
    if metin in {"1", "+1"} or metin.startswith("poz") or metin.startswith("olum"):
        return 1
    if metin in {"-1"} or metin.startswith("neg"):
        return -1
    if metin in {"0"} or metin.startswith("nötr") or metin.startswith("notr") or metin.startswith("nöt"):
        return 0
    return None


def sozluk_kutuplarini_yukle(sozluk_dosyasi):
    """sozlukler.xlsx'teki duygu-taşıyan 5 sayfayı okuyup iki şey döner:
      1) kutup_sozlugu: {kelime/kalıp -> kutup} - Nötr (0) kayıtlar HİÇ
         EKLENMEZ (V3 madde 13: "kutupsuz kelime puan almaz").
      2) lemma_uygun_kelimeler: kutup_sozlugu anahtarlarından SADECE
         ozne/sifat/duygu sayfalarından (lemma_kullan=True) gelenlerin
         kümesi - genel sözlük taramasındaki lemma yedeği SADECE bu
         kümeye çözülebilir (V3 madde 11a).
    Ek sütunlar (alternatif yazım) V3 madde 3 kuralına göre eklenir."""
    wb = load_workbook(sozluk_dosyasi, read_only=True, data_only=True)
    kutup_sozlugu = {}
    lemma_uygun_kelimeler = set()
    bulunan_sayfa_sayisi = 0

    for sema in DUYGU_TASIYAN_SAYFALAR:
        sayfa_adi = next((s for s in sema["sayfa"] if s in wb.sheetnames), None)
        if sayfa_adi is None:
            print(f"UYARI: '{sema['sayfa'][0]}' sayfası sozlukler.xlsx'te "
                  f"bulunamadı, atlanıyor.", file=sys.stderr)
            continue
        ws = wb[sayfa_adi]
        rows = ws.iter_rows(values_only=True)
        try:
            headers = list(next(rows))
        except StopIteration:
            continue

        kelime_col = ba.find_column(headers, sema["kelime"])
        kutup_col = ba.find_column(headers, sema["kutup"])
        if kelime_col is None or kutup_col is None:
            print(f"UYARI: '{sayfa_adi}' sayfasında kelime/kutup sütunu "
                  f"bulunamadı (kutup için '{sema['kutup']}' arandı), "
                  f"atlanıyor.", file=sys.stderr)
            continue
        bulunan_sayfa_sayisi += 1

        baglam_col = (
            ba.find_column(headers, sema["baglam"]) if sema["baglam"] else None
        )

        # V3.2 madde 2 (kullanıcı kararı: "başlıksız olanları yapalım
        # ama AK1/AK2 ile karıştırmayalım"): başlıksız ("pembe varyant")
        # sütunlar artık DA alternatif yazım adayı sayılıyor - tek koşul
        # başlığın BOŞ olması (h falsy); adı ATLANACAK_ORTAK_BASLIKLAR'da
        # olan (Bağlam/Tur/Kategori/Öncelik vb.) İSİMLİ sütunlar hâlâ
        # dışlanıyor. AK1/AK2 zaten KENDİ başlıklarıyla ayrı bir isim
        # taşıdığı için (ATLANACAK_ORTAK_BASLIKLAR'da DEĞİLLER) bu
        # değişiklikten etkilenmiyor - onlar hâlâ EK_SUTUN_BOYUT_ADI_
        # TASIYABILIR üzerinden Sabit/Değişken'e göre ayrı ele alınıyor
        # (bkz. aşağıdaki döngü); başlıksız sütunlar ise Sabit/Değişken
        # AYRIMI OLMADAN her zaman alternatif yazım sayılıyor (çünkü
        # boş başlık hiçbir zaman EK_SUTUN_BOYUT_ADI_TASIYABILIR
        # kümesinde olamaz).
        haric_indeksler = set(sema.get("haric_sutun_indeksleri") or [])
        # V3.4 güvenlik notu (kullanıcının uyarısı): bu hariç tutma SIRA
        # NUMARASIYLA çalışıyor, başlıkla DEĞİL - sözlüğe yeni bir sütun
        # eklenirse bu numara kayabilir. Dosya her okunduğunda bu
        # pozisyonun hâlâ "başlıksız" olup olmadığı kontrol edilip
        # DEĞİLSE (yani artık bir başlık taşıyorsa) uyarı basılıyor ki
        # bu varsayım sessizce bayatlamasın.
        for hi in haric_indeksler:
            if hi < len(headers) and headers[hi]:
                print(f"UYARI: '{sayfa_adi}' sayfasında, daha önce "
                      f"başlıksız kabul edilip HARİÇ TUTULAN {hi + 1}. "
                      f"sütunun artık bir başlığı var ('{headers[hi]}') - "
                      f"sözlük dosyasının yapısı değişmiş olabilir, "
                      f"haric_sutun_indeksleri ayarının hâlâ doğru olup "
                      f"olmadığını kontrol edin.", file=sys.stderr)
        ek_sutun_idx = [
            i for i, h in enumerate(headers)
            if i not in (kelime_col, kutup_col)
            and i not in haric_indeksler
            and (not h or ba.key(h) not in ATLANACAK_ORTAK_BASLIKLAR)
        ]

        for row in rows:
            if row is None or kelime_col >= len(row):
                continue
            ana_kelime = row[kelime_col]
            if not ana_kelime or not str(ana_kelime).strip():
                continue
            kutup = _kutup_sayiya_cevir(row[kutup_col] if kutup_col < len(row) else None)
            # V3 madde 13: kutup None (tanımsız) VEYA 0 (Nötr) ise bu
            # kayıt sözlüğe hiç girmez.
            if kutup is None or kutup == 0:
                continue

            sabit_mi = _satir_sabit_mi(row, baglam_col)
            yuzeyler = [ana_kelime]
            # V3 madde 3: SADECE EK_SUTUN_BOYUT_ADI_TASIYABILIR içindeki
            # sütun adları, Değişken satırda atlanır (alternatif BOYUT
            # ADI taşıdıkları için). Diğer tüm ek sütunlar HER ZAMAN
            # alternatif yazım olarak eklenir.
            for i in ek_sutun_idx:
                if i >= len(row) or not row[i] or not str(row[i]).strip():
                    continue
                baslik_anahtari = ba.key(headers[i]) if headers[i] else ""
                if baslik_anahtari in EK_SUTUN_BOYUT_ADI_TASIYABILIR and not sabit_mi:
                    continue
                yuzeyler.append(row[i])

            for yuzey in yuzeyler:
                anahtar = _anahtar(yuzey)  # V3.1: şapka normalizasyonu
                if not anahtar:
                    continue
                if anahtar in kutup_sozlugu and kutup_sozlugu[anahtar] != kutup:
                    print(f"UYARI: '{anahtar}' birden fazla kutup "
                          f"değeriyle eşleşti ({kutup_sozlugu[anahtar]} "
                          f"vs {kutup}); ilk değer korunuyor.",
                          file=sys.stderr)
                    continue
                kutup_sozlugu[anahtar] = kutup
                if sema.get("lemma_kullan"):
                    lemma_uygun_kelimeler.add(anahtar)

    wb.close()
    if bulunan_sayfa_sayisi == 0:
        raise SystemExit(
            "HATA: sozlukler.xlsx'te duygu taşıyan sayfalardan HİÇBİRİ "
            "bulunamadı. Dosya yolunu kontrol edin."
        )
    print(f"Sözlük yüklendi: {len(kutup_sozlugu):,} farklı yüzey biçimi "
          f"(Nötr kayıtlar hariç), {bulunan_sayfa_sayisi}/"
          f"{len(DUYGU_TASIYAN_SAYFALAR)} sayfa okundu, "
          f"{len(lemma_uygun_kelimeler):,} tanesi lemma-yedeğine uygun "
          f"(ozne/sifat/duygu kökenli).")
    return kutup_sozlugu, lemma_uygun_kelimeler


def tersleyicileri_yukle(sozluk_dosyasi):
    wb = load_workbook(sozluk_dosyasi, read_only=True, data_only=True)
    for aday in ["tersleyici", "Tersleyici"]:
        if aday in wb.sheetnames:
            ws = wb[aday]
            rows = ws.iter_rows(values_only=True)
            next(rows, None)
            kelimeler = set()
            for row in rows:
                if row and row[0] and str(row[0]).strip():
                    kelimeler.add(ba.key(row[0]))
            wb.close()
            if kelimeler:
                print(f"'{aday}' sayfasından {len(kelimeler)} tersleyici "
                      f"okundu.")
                return kelimeler
    wb.close()
    print("UYARI: 'tersleyici' sayfası bulunamadı; VARSAYILAN_TERSLEYICILER "
          "kullanılıyor.", file=sys.stderr)
    return set(VARSAYILAN_TERSLEYICILER)


# =====================================================================
# TOKENİZASYON SARMALAYICISI - BULUNAN EK SORUN (bu script geliştirilirken
# ortaya çıktı, kullanıcıya bildirilmeli)
# =====================================================================
#
# boyut_atama.py'nin _KELIME_REGEX'i ([A-Za-zçÇğĞıİöÖşŞüÜ0-9]...) Türkçe
# "düzeltme işaretli" (circumflex) ünlüleri (â/î/û) kelime karakteri
# SAYMIYOR. Bu yüzden "imkânsız" gibi bir kelime ba.tokenlara_ayir
# tarafından "imk" + "nsız" diye İKİYE BÖLÜNÜYOR (test ederken
# yakalandı - KURAL_LISTESI'ndeki "imkânsız" kuralları bu yüzden hiç
# tetiklenmiyordu). Aynı sorun "kâğıt", "rüzgâr", "hâlâ", "âdeta" gibi
# başka kelimeler için de geçerli olmalı.
#
# boyut_atama.py'nin kendisi DEĞİŞTİRİLMEDİ (zaten çalışmış/test edilmiş
# dimension-atama sonuçlarını etkilememesi için) - bunun yerine SADECE bu
# script kendi genişletilmiş tokenizasyonunu kullanıyor. ÖNEMLİ: Bu, aynı
# bölünme sorununun boyut_atama.py'nin KENDİSİNDE de (gerçek yorum
# metinlerinde "imkân"/"rüzgâr" vb. geçtiğinde) var olabileceği anlamına
# gelir - bu, bu scriptin kapsamı dışında, AYRICA değerlendirilmesi
# gereken bir bulgu olarak kullanıcıya bildirilmelidir.
_KELIME_REGEX_GENISLETILMIS = re.compile(
    r"[A-Za-zçÇğĞıİöÖşŞüÜâÂîÎûÛ0-9]+(?:['’][A-Za-zçÇğĞıİöÖşŞüÜâÂîÎûÛ0-9]+)*"
)


def _tokenlara_ayir_genisletilmis(metin):
    """ba.tokenlara_ayir ile AYNI mantık, â/î/û dahil genişletilmiş
    karakter kümesiyle (yukarıdaki açıklamaya bakın)."""
    if not metin:
        return []
    return _KELIME_REGEX_GENISLETILMIS.findall(str(metin))


# =====================================================================
# KLOZLARA (ALT CÜMLELERE) BÖLME (V3 madde 1a/9)
# =====================================================================

def _klozlara_ayir(metin):
    """Metni klozlara (alt cümlelere) böler. Virgül, noktalı virgül,
    '|' VE bağlaçlar (ama/fakat/ancak/ve/ile/veya) hepsi kloz sınırıdır.
    Dönen değer: her biri bir klozun TOKEN LİSTESİ (orijinal yüzey
    biçimleriyle) olan bir liste. Bağlaç kelimeleri klozların İÇİNDE YER
    ALMAZ (sınır olarak tüketilir) - toplam kelime sayısı HESABI bu
    fonksiyondan BAĞIMSIZ, metnin tamamı üzerinden ayrıca yapılır (bkz.
    _fragman_puanla), o yüzden bağlaçların burada kaybolması Eşitlik
    3'ün paydasını etkilemez."""
    if not metin:
        return []
    on_parcalar = _KLOZ_AYIRICI.split(str(metin))
    klozlar = []
    for parca in on_parcalar:
        mevcut = []
        for token in _tokenlara_ayir_genisletilmis(parca):
            if ba.key(token) in KAPSAM_SINIRI_BAGLAÇLAR:
                klozlar.append(mevcut)
                mevcut = []
            else:
                mevcut.append(token)
        klozlar.append(mevcut)
    return [k for k in klozlar if k]


# =====================================================================
# KLOZ/FRAGMAN PUANLAMA (Eşitlik 1-2-3)
# =====================================================================

def _ilk_gecis(anahtarlar, tokenlar, kelime, tuketildi, lemma_cache=None):
    """Kloz içinde (henüz tüketilmemiş bir pencerede) 'kelime'nin (tek
    ya da ÇOK KELİMELİ olabilir, örn. 'aç kalmak') İLK geçtiği
    (baslangic, bitis) pozisyon ÇİFTİNİ (ikisi de dahil, kapsayıcı)
    döner; bulunamazsa None. Tek kelimelik kurallar için ayrıca zeyrek
    lemma yedeği de denenir (çekimli biçimlerin de kuralı
    tetikleyebilmesi için - örn. 'sıcaktı')."""
    parcalar = [_anahtar(p) for p in str(kelime).split()]
    n = len(parcalar)
    if n == 0:
        return None
    for i in range(len(anahtarlar) - n + 1):
        if any(tuketildi[i:i + n]):
            continue
        pencere = anahtarlar[i:i + n]
        if pencere == parcalar:
            return i, i + n - 1
        if (n == 1 and lemma_cache is not None and tokenlar[i] is not None
                and not ba.has_privative_suffix(tokenlar[i])):
            for lemma in lemma_cache.get(tokenlar[i]):
                if _anahtar(lemma) == parcalar[0] and ba.lemma_guvenilir_mi(lemma):
                    return i, i
    return None


def _normalize_kelime_listesi(deger):
    """Bir kural alanı (özne/özellik) TEK bir string ya da ALTERNATİF
    YAZIMLARIN LİSTESİ olabilir (V3.1 - "oda biçimleri"/fiil çekimleri
    için: lemma yerine çekimli biçimler elle listelenir). Her zaman bir
    liste döner."""
    if isinstance(deger, (list, tuple, set)):
        return list(deger)
    return [deger]


def _herhangi_birini_bul(anahtarlar, tokenlar, kelime_listesi, tuketildi,
                          lemma_cache):
    """kelime_listesi'ndeki alternatif yazımlardan (örn. ['oda','odada',
    'odası']) klozda İLK bulunanın (baslangic,bitis) pozisyonunu döner;
    hiçbiri yoksa None."""
    for kelime in kelime_listesi:
        poz = _ilk_gecis(anahtarlar, tokenlar, kelime, tuketildi, lemma_cache)
        if poz is not None:
            return poz
    return None


def _kloz_puanla(tokenlar, kutup_sozlugu, tersleyiciler, lemma_cache,
                  lemma_uygun_kelimeler):
    """Tek bir KLOZU (alt cümleyi) puanlar ve (ham_puan, eslesen_sayisi)
    döner. Kelime sayısı burada DEĞİL, çağıran _fragman_puanla'da
    (metnin tamamı üzerinden) hesaplanır."""
    if not tokenlar:
        return 0.0, 0

    anahtarlar = [_anahtar(t) for t in tokenlar]  # V3.1: şapka normalizasyonu
    tuketildi = [False] * len(tokenlar)
    eslesme_pozisyonlari = []  # [(baslangic_idx, bitis_idx_dahil, kutup)]

    # --- 1) Özne+özellik KURAL LİSTESİ (V3 madde 1a/b/c; V3.1: alternatif
    # yazım LİSTELERİ destekleniyor - bkz. _herhangi_birini_bul). Aynı
    # klozda tüketilmemiş bir çift KALMAYANA kadar her kural TEKRAR TEKRAR
    # aranır (madde 1c). Eşleşme doğrudan ham_puan'a değil eslesme_
    # pozisyonlari'na eklenir ki negasyon bunu da yakalayabilsin (madde
    # 1b) - konum olarak ÖZELLİK kelimesinin son indeksi kullanılır.
    # Değeri 0 olan bir eşleşme HİÇ KAYDEDİLMEZ (V3.1 - madde 13 ile
    # tutarlılık: kutupsuz/nötr bir eşleşme "eslesen" sayılmamalı). ---
    for kural in KURAL_LISTESI:
        kural_lemma = lemma_cache if kural.get("lemma_uygun", True) else None
        ozne_listesi = _normalize_kelime_listesi(kural["ozne"])
        ozellik_listesi = _normalize_kelime_listesi(kural["ozellik"])
        while True:
            ozne_poz = _herhangi_birini_bul(anahtarlar, tokenlar,
                                             ozne_listesi, tuketildi, kural_lemma)
            ozellik_poz = _herhangi_birini_bul(anahtarlar, tokenlar,
                                                ozellik_listesi, tuketildi, kural_lemma)
            if ozne_poz is None or ozellik_poz is None:
                break
            for j in range(ozne_poz[0], ozne_poz[1] + 1):
                tuketildi[j] = True
            for j in range(ozellik_poz[0], ozellik_poz[1] + 1):
                tuketildi[j] = True
            if kural["deger"] != 0:
                eslesme_pozisyonlari.append((ozellik_poz[1], ozellik_poz[1],
                                              kural["deger"]))

    # --- 2) "ücretli" varsayılan+istisna kuralı (V3 madde 1e). V3.1:
    # değeri 0 olan sonuç (spa/masaj/transfer -> nötr) artık HİÇ
    # kaydedilmiyor (madde 13 ile tutarlılık - önceki sürümde "spa
    # ücretli" yanlışlıkla eslesen=1 üretiyordu, o boyutta BAŞKA hiçbir
    # eşleşme yoksa ham/ortalama artık doğru şekilde BOŞ kalıyor). ---
    for ozel in KURAL_VARSAYILAN_OZELLIK:
        ozel_lemma = lemma_cache if ozel.get("lemma_uygun", True) else None
        ozellik_listesi = _normalize_kelime_listesi(ozel["ozellik"])
        while True:
            ozellik_poz = _herhangi_birini_bul(anahtarlar, tokenlar,
                                                ozellik_listesi, tuketildi, ozel_lemma)
            if ozellik_poz is None:
                break
            for j in range(ozellik_poz[0], ozellik_poz[1] + 1):
                tuketildi[j] = True
            deger_atandi = False
            for ozne_kelime, ozel_deger in ozel["ozel_ozneler"].items():
                ozne_poz = _ilk_gecis(anahtarlar, tokenlar, ozne_kelime,
                                       tuketildi, ozel_lemma)
                if ozne_poz is not None:
                    for j in range(ozne_poz[0], ozne_poz[1] + 1):
                        tuketildi[j] = True
                    if ozel_deger != 0:
                        eslesme_pozisyonlari.append(
                            (ozellik_poz[1], ozellik_poz[1], ozel_deger))
                    deger_atandi = True
                    break
            if not deger_atandi and ozel["varsayilan_deger"] != 0:
                eslesme_pozisyonlari.append(
                    (ozellik_poz[1], ozellik_poz[1], ozel["varsayilan_deger"]))

    # --- 3) Genel sözlük taraması: UZUNDAN KISAYA, kurallardan arta
    # kalan (tüketilmemiş) tokenlar üzerinde. Lemma yedeği SADECE
    # lemma_uygun_kelimeler kümesine (ozne/sifat/duygu kökenli) çözülür
    # (V3 madde 11a). ---
    maks_kelime = max((len(k.split()) for k in kutup_sozlugu), default=1)
    for uzunluk in range(maks_kelime, 0, -1):
        for i in range(len(tokenlar) - uzunluk + 1):
            if any(tuketildi[i:i + uzunluk]):
                continue
            pencere_anahtar = anahtarlar[i:i + uzunluk]
            aday = " ".join(pencere_anahtar)
            kutup = kutup_sozlugu.get(aday)

            if kutup is None and uzunluk == 1 and lemma_cache is not None:
                token = tokenlar[i]
                if not ba.has_privative_suffix(token):
                    for lemma in lemma_cache.get(token):
                        lemma_n = _anahtar(lemma)  # V3.1: şapka normalizasyonu
                        if (lemma_n != anahtarlar[i]
                                and ba.lemma_guvenilir_mi(lemma)
                                and lemma_n in lemma_uygun_kelimeler):
                            kutup = kutup_sozlugu.get(lemma_n)
                            if kutup is not None:
                                break

            if kutup is not None:
                eslesme_pozisyonlari.append((i, i + uzunluk - 1, kutup))
                for j in range(i, i + uzunluk):
                    tuketildi[j] = True

    # --- 4) Negasyon: klozun TAMAMI içinde (bu artık zaten bağlaç/
    # virgül/"|" ile sınırlanmış tek bir alt cümle olduğu için AYRICA bir
    # kapsam-sınırı kontrolüne gerek yok). Kullanıcı kararı: SADECE EN
    # YAKIN ÖNCEKİ eşleşme ters çevrilir (NEGASYON_PENCERESI=1). ---
    ters_cevrilenler = set()
    for idx, anahtar in enumerate(anahtarlar):
        if anahtar not in tersleyiciler or tuketildi[idx]:
            continue
        cevrilen = 0
        for geri_idx in range(idx - 1, -1, -1):
            eslesme_bulundu = False
            for k, (bas, bit, kutup) in enumerate(eslesme_pozisyonlari):
                if bit == geri_idx and k not in ters_cevrilenler:
                    ters_cevrilenler.add(k)
                    cevrilen += 1
                    eslesme_bulundu = True
                    break
            if cevrilen >= NEGASYON_PENCERESI:
                break
            if not eslesme_bulundu:
                continue

    ham_puan = 0.0
    eslesen_sayisi = 0
    for k, (bas, bit, kutup) in enumerate(eslesme_pozisyonlari):
        deger = -kutup if k in ters_cevrilenler else kutup
        ham_puan += deger
        eslesen_sayisi += 1

    return ham_puan, eslesen_sayisi


def _fragman_puanla(metin, kutup_sozlugu, tersleyiciler, lemma_cache=None,
                     lemma_uygun_kelimeler=None):
    """Bir metin parçasını (bir kişinin bir boyuta ait TÜM fragmanlarının
    birleşimini) tarar ve (ham_puan, kelime_sayisi, eslesen_sayisi)
    üçlüsünü döner - Eşitlik 1-2-3'ün tek metin parçasına uygulanmış
    hali. V3: metin önce klozlara bölünür (madde 1a/9), her kloz
    BAĞIMSIZ puanlanır (_kloz_puanla), sonuçlar toplanır. Kelime sayısı
    (Eşitlik 3'ün paydası) klozlamadan BAĞIMSIZ, metnin TAMAMI üzerinden
    hesaplanır (bağlaç kelimeleri de dahil - klozlama sadece eşleştirme
    mantığını etkiler, kelime sayımını değil)."""
    if not metin or not str(metin).strip():
        return 0.0, 0, 0

    kelime_sayisi = len(_tokenlara_ayir_genisletilmis(str(metin)))
    if kelime_sayisi == 0:
        return 0.0, 0, 0

    if lemma_uygun_kelimeler is None:
        lemma_uygun_kelimeler = set()

    ham_puan = 0.0
    eslesen_sayisi = 0
    for kloz_tokenlari in _klozlara_ayir(metin):
        h, e = _kloz_puanla(kloz_tokenlari, kutup_sozlugu, tersleyiciler,
                             lemma_cache, lemma_uygun_kelimeler)
        ham_puan += h
        eslesen_sayisi += e

    return ham_puan, kelime_sayisi, eslesen_sayisi


# =====================================================================
# ANA AKIŞ
# =====================================================================

def hesapla(girdi_dosyasi, sozluk_dosyasi, cikti_dosyasi,
            zeyrek_kullan=True):
    kutup_sozlugu, lemma_uygun_kelimeler = sozluk_kutuplarini_yukle(sozluk_dosyasi)
    tersleyiciler = tersleyicileri_yukle(sozluk_dosyasi)

    toplam_kural = len(KURAL_LISTESI) + len(KURAL_VARSAYILAN_OZELLIK)
    print(f"Kural listesi yüklendi: {len(KURAL_LISTESI)} özne+özellik "
          f"çifti + {len(KURAL_VARSAYILAN_OZELLIK)} varsayılan+istisna "
          f"kuralı ('ücretli') = {toplam_kural} toplam kural.")

    lemma_cache = None
    if zeyrek_kullan:
        try:
            analyzer = ba.create_analyzer()
            lemma_cache = ba.LemmaCache(analyzer)
        except Exception as e:
            print(f"UYARI: Zeyrek başlatılamadı ({e}); lemma yedeği "
                  f"OLMADAN devam ediliyor.", file=sys.stderr)

    print(f"Girdi açılıyor: {girdi_dosyasi}")
    wb = load_workbook(girdi_dosyasi, read_only=True, data_only=True)
    ws = wb["KisiBazinda"] if "KisiBazinda" in wb.sheetnames else wb[wb.sheetnames[0]]
    rows = ws.iter_rows(values_only=True)
    headers = list(next(rows))
    idx = {h: i for i, h in enumerate(headers)}

    gerekli = ["Sıra No"] + KISI_SABIT_SUTUNLARI + [g for g, _ in BOYUT_ESLEME]
    eksik = [g for g in gerekli if g not in idx]
    if eksik:
        raise SystemExit(
            f"HATA: girdi dosyasında beklenen sütun(lar) yok: {eksik}. "
            f"Bu script kisi_birlestirme.py çıktısını bekliyor."
        )

    out_wb = Workbook()
    ozet_ws = out_wb.active
    ozet_ws.title = "Özet"
    puan_ws = out_wb.create_sheet("Puanlar")
    aciklama_ws = out_wb.create_sheet("Değişken Açıklamaları")

    puan_basliklari = ["sira_no"] + KISI_SABIT_SUTUNLARI
    for _, kisa_ad in BOYUT_ESLEME:
        puan_basliklari += [f"{kisa_ad}_ham", f"{kisa_ad}_ortalama",
                             f"{kisa_ad}_kelimesayisi", f"{kisa_ad}_eslesen"]
    puan_basliklari += ["genel_ham", "genel_ortalama", "genel_kelimesayisi",
                        "genel_eslesen"]
    puan_ws.append(puan_basliklari)

    toplam_kisi = 0
    hic_eslesmeyen_kisi = 0
    ILERLEME_ARALIGI = 25_000

    for row in rows:
        if row is None or all(v is None for v in row):
            continue
        toplam_kisi += 1
        if toplam_kisi % ILERLEME_ARALIGI == 0:
            print(f"  ...{toplam_kisi:,} kişi işlendi", flush=True)

        satir = [row[idx["Sıra No"]]] + [row[idx[s]] for s in KISI_SABIT_SUTUNLARI]

        genel_ham, genel_n, genel_eslesen = 0.0, 0, 0

        for giris_adi, kisa_ad in BOYUT_ESLEME:
            metin = row[idx[giris_adi]] if idx[giris_adi] < len(row) else None
            ham, n_d, eslesen = _fragman_puanla(
                metin, kutup_sozlugu, tersleyiciler, lemma_cache,
                lemma_uygun_kelimeler)

            genel_ham += ham
            genel_n += n_d
            genel_eslesen += eslesen

            if eslesen == 0:
                satir += [None, None, n_d, eslesen]
            else:
                ortalama = ham / n_d if n_d else None
                satir += [round(ham, 4),
                          round(ortalama, 5) if ortalama is not None else None,
                          n_d, eslesen]

        if genel_eslesen == 0:
            hic_eslesmeyen_kisi += 1
            satir += [None, None, genel_n, genel_eslesen]
        else:
            genel_ortalama = genel_ham / genel_n if genel_n else None
            satir += [round(genel_ham, 4),
                       round(genel_ortalama, 5) if genel_ortalama is not None else None,
                       genel_n, genel_eslesen]

        puan_ws.append(satir)

    wb.close()

    ozet_ws.append(["KİŞİ x BOYUT DUYGU PUANLARI — ÖZET (V3.4)"])
    ozet_ws.append([])
    ozet_ws.append(["Yöntem", "Basit sözlük tabanlı (±1/-1/0), Eşitlik 1-4 "
                             "(makale 3.3) - BKZ. BU DOSYANIN BAŞINDAKİ "
                             "docstring, V2->V3, V3->V3.1, V3.1->V3.2, "
                             "V3.2->V3.3 ve V3.3->V3.4 DEĞİŞİKLİKLERİ"])
    # V3 madde 15: girdi dosyası adı izleniyor. (V3.1 küçük düzeltme:
    # "kişi/satır sayısı" tek satırda - önceki sürümde "Toplam kişi
    # sayısı" ile birlikte İKİ KEZ yazılıyordu.)
    ozet_ws.append(["Girdi dosyası (kisi_bazinda)", girdi_dosyasi])
    ozet_ws.append(["Sözlük dosyası", sozluk_dosyasi])
    ozet_ws.append(["Kural listesi (KURAL_LISTESI) uzunluğu", len(KURAL_LISTESI)])
    ozet_ws.append(["Varsayılan+istisna kural sayısı (KURAL_VARSAYILAN_OZELLIK)",
                     len(KURAL_VARSAYILAN_OZELLIK)])
    ozet_ws.append(["Toplam kişi sayısı", toplam_kisi])
    ozet_ws.append(["Hiçbir boyutta eşleşme (duygu) yakalanamayan kişi sayısı",
                     hic_eslesmeyen_kisi])

    aciklama_ws.append(["Değişken", "Açıklama"])
    aciklama_ws.append(["sira_no", "Kişi sıra numarası (girdi dosyasıyla eşleşir)"])
    aciklama_ws.append(["bolge", "Girdi dosyasındaki ham değer"])
    aciklama_ws.append(["op", "Girdi dosyasındaki ham değer (otel puanı)"])
    aciklama_ws.append(["sezon", "Girdi dosyasındaki ham değer"])
    aciklama_ws.append(["yil", "Girdi dosyasındaki ham değer (pandemi dönemi)"])
    aciklama_ws.append(["mp", "Kişinin otele verdiği puan (girdi dosyasından)"])
    aciklama_ws.append(["<boyut>_ham", "Eşitlik 2: o boyuta ait metinde eşleşen kelime/kalıpların (negasyon + özne/özellik kuralları uygulanmış) toplamı"])
    aciklama_ws.append(["<boyut>_ortalama", "Eşitlik 3: ham / o boyuttaki toplam kelime sayısı"])
    aciklama_ws.append(["<boyut>_kelimesayisi", "O boyut metnindeki toplam kelime sayısı"])
    aciklama_ws.append(["<boyut>_eslesen", "O boyut metninde eşleşen kelime/kalıp/kural sayısı (Nötr kayıtlar sayılmaz). 0 ise ham/ortalama BOŞ bırakılmıştır."])
    aciklama_ws.append(["genel_ham", "Eşitlik 4 payı: 7 boyutun ham puanlarının toplamı"])
    aciklama_ws.append(["genel_ortalama", "Eşitlik 4: genel_ham / 7 boyutun toplam kelime sayısı"])
    aciklama_ws.append(["genel_kelimesayisi", "7 boyutun toplam kelime sayısı"])
    aciklama_ws.append(["genel_eslesen", "7 boyutun toplam eşleşen sayısı. 0 ise genel_ham/genel_ortalama BOŞ bırakılmıştır."])

    print(f"Çıktı kaydediliyor: {cikti_dosyasi}")
    out_wb.save(cikti_dosyasi)
    print(f"Bitti. Toplam {toplam_kisi:,} kişi, "
          f"{hic_eslesmeyen_kisi:,} kişide hiç duygu kelimesi yakalanamadı.")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Kullanım: python duygu_puani_hesapla.py "
              "<kisi_bazinda.xlsx> <sozlukler.xlsx> <cikti.xlsx>")
        sys.exit(1)
    hesapla(sys.argv[1], sys.argv[2], sys.argv[3])
