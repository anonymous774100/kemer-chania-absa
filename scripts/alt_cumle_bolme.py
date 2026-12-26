# -*- coding: utf-8 -*-
"""
alt_cumle_bolme.py

AMAÇ
----
debug_c_13.py'nin ürettiği çıktıyı ("sonuc3" - Sıra No, Cümle No,
Orijinal Cümle, Bağlaç Alt Cümle, Alt Cümle No, Toplam Alt Cümle, ve 7
boyut sütunu başlıklarını taşıyan dosya) GİRDİ olarak alır, HENÜZ BOYUT
ATANMAMIŞ "Bağlaç Alt Cümle" fragmanlarını, boyut_atama.py'ye GEÇMEDEN
ÖNCE, ek bir "ince bölme" (segmentasyon) geçişinden geçirir.

Bu script boyut_atama.py'nin ÖNÜNE konur: debug_c_13.py -> alt_cumle_bolme.py
-> boyut_atama.py. Boyut sözlüğüyle (sozlukler.xlsx) HİÇBİR ilgisi yoktur
ve onu hiç okumaz - kullanıcının netleştirdiği ilke: "bölme işleminin
boyut sözlüğüyle hiç ilgisi olmamalı" (bkz. kod incelemesiyle doğrulanan
gerçek: boyut_atama.py'de zaten segmentasyon mantığı hiç yok, sadece
ZATEN bölünmüş "Bağlaç Alt Cümle" sütununu okuyor).

GİRİŞ YAPISI OLDUĞU GİBİ KORUNUR (kullanıcı talimatı): bu script HİÇBİR
sütunu silmez/yeniden adlandırmaz. Bir fragman bölünMEZSE, o satır
BİREBİR (hiçbir hücresi değişmeden) olduğu gibi çıktıya yazılır. Bir
fragman N parçaya bölünürse, o satırın YERİNE N satır yazılır: diğer
tüm sütunlar (Sıra No, bolge, op, sezon, yil, yr, mp, Orijinal Cümle,
7 boyut sütunu vb.) BİREBİR kopyalanır, sadece:
  - "Bağlaç Alt Cümle" -> ilgili alt parçanın metni
  - "Alt Cümle No"     -> "{Cümle No}.{parça sırası}" (örn. "2.1", "2.2")
  - "Toplam Alt Cümle" -> N
değişir. Ayrıca sona, hangi kuralın hangi güvenle bölme yaptığını
gösteren yeni bir "Bölme Notu" sütunu eklenir (boyut_atama.py'nin
"teşhis" sütunuyla AYNI felsefe - şeffaflık, kullanıcının Excel'de
filtreleyip gözden geçirebilmesi için).

KULLANICIYLA NETLEŞEN KURALLAR (bu dosyanın dayandığı kaynak, 2026-09-26)
--------------------------------------------------------------------------
Kapsam kullanıcı tarafından bilinçli olarak SINIRLANDI: "sadece 1 ve 2'yi
ele alalım" - yani (1) yüklem-sonu tespitiyle temel bölme, (2) "ve" ile
ayrılmış iki birim arasında ortak/paylaşılan yüklemi kopyalayarak bölme.
Nominalleştirilmiş gömülü cümlelerden ayrı yargı çıkarma ("Denize...
taşlı olduğunu fark etmezsiniz" -> "deniz taşlıdır" gibi) KASITLI OLARAK
KAPSAM DIŞI bırakıldı (kullanıcı: "risk yüksek, şimdilik atlayalım").

1) "ve" bağlacı: iki tarafında da BAĞIMSIZ çekimli yüklem varsa böl
   (örn. "...otelde kalıyoruz ve ...su sorunu yaşıyoruz", "...okuduk ve
   ...karar verdik"). Ortak bir yükleme bağlı iki ayrı özne/isim öbeği
   varsa ("hotelin konumu VE sunulan hizmet harikaydı") yüklemi HER İKİ
   tarafa da kopyalayarak böl. Yüklem hiç yoksa ama iki taraf da farklı
   birer içerik kelimesiyle bitiyorsa ("Lezzetli yemekler ve muhteşem
   manzara") yine böl, ama bu ŞÜPHELİ (düşük güven) sayılır.
2) "var"/"yok": varlık-yokluk bildiren bu kelimeler bir cümle sonu
   sayılır, sonrasındaki içerik yeni bir parça olur (örn. "...eğlence
   ekibi var; bilgi yarışmaları, karaoke...").
3) Virgülle ayrılmış parçaların HEPSİ kendi bağımsız yüklemine sahipse
   (örn. "Konaklama...yarattı, havuz harikaydı, animatör harikaydı,
   yemekler...hayal kırıklığıydı.") her biri ayrı parça olur. Parçalardan
   biri bile kendi yüklemine sahip değilse (karışık/belirsiz durum),
   güvenli tarafta kalınıp HİÇ bölünmez.
4) "bu nedenle"/"bu yüzden"/"bu sebeple" gibi sonuç bağlaçları yeni bir
   parça başlangıcı sayılır.
5) " - " (boşluk-tire-boşluk) bir liste/madde ayracı sayılır (örn.
   "Olumlu noktalar: - Güneş... - Genel tuvaletlerin temizliği - ...").
6) NOKTALAMASIZ uzun metinlerde (ör. tek bir dev cümle hâlinde gelen
   yorumlar): fragmanda 2+ yüklem tespit edilip başka hiçbir kural
   devreye girmediyse, soldan sağa taranıp her yüklem tespit
   edildiğinde bir kesim yapılır (bu en düşük güvenli/ŞÜPHELİ kural).

KULLANICI YORUM İNCELEMESİ SONRASI İYİLEŞTİRMELER (5b6c4ca7-sonuc4.xlsx
"Yorum" sütunu, 2026-09-27) - ÖNCELİK B: LİSTE DAĞITIMI
--------------------------------------------------------------------------
Kullanıcının 264 satırlık manuel yorumu (Yorum sütunu) kategorize edilip
tüm veri setinde (4304 satır) taranarak doğrulandı. En yüksek hacimli
kategorilerden biri (~88 satır): "ÖZNE1, ÖZNE2 ve ÖZNE3 YÜKLEM." kalıbında,
virgülle ayrılmış birden çok özne/isim öbeğinin SONUNDA TEK bir paylaşılan
yüklem/copula varsa ("...havuzu, ...yemekleri ve ...personeli var.";
"Karşılama sıcak, oda konforlu ve açık büfe kahvaltı iyiydi."), eski kod bu
yüklemi sadece EN YAKIN öbeğe bağlıyor, diğer öbekler yüklemsiz/eksik
kalıyordu. _liste_ortak_yuklem_dagit() bunu düzeltir: sondaki yüklem HER
özneye ayrı ayrı dağıtılır (_liste_ve_ozne_dagit'in "aynası" - orada
sondaki bir İSİM öne dağıtılıyordu, burada sondaki bir YÜKLEM). Aynı
güvenlik ilkeleri uygulanır: tek "ve", 2-5 terim, terim başına en fazla 9
kelime, hiçbir terimin kendi başına bir yüklemi olmaması ve
DETACHED_EKFIIL_KELIMELERI ile tutarlı ek-fiil kopya mantığı (bkz. aşağıda
"ve: ortak sondaki yüklem kopyalandı" bölümü).

CANLI VERİ TESTİ SONRASI EK GÜVENLİK KİLİDİ (f34b4241-sonuc4.xlsx,
2026-09-27) - HAFİF/DESTEK FİİL (ÖNCELİK A ile kesişim): B iyileştirmesi
gerçek veride denendiğinde, sondaki "yüklem" bir hafif/destek fiil kalıbı
olduğunda ("teşekkür ediyoruz", "hayran kaldık", "karar verdim", "keyif
aldım" gibi isim+yardımcı fiil ikilisi) kalıbın İSİM kısmının yalnızca son
terime yapışıp kaldığı, diğer terimlere ise anlamsız çıplak yardımcı fiilin
dağıtıldığı görüldü (ör. "[isim] bey ediyoruz." / "[isim] beye teşekkür
ediyoruz." - ilki anlamsız). Kullanıcı sorusu üzerine netleşti: bu sorunu
boyut sözlüğüne ("teşekkür ediyoruz" vb. kalıpları eklemek) ÇÖZMEZ, çünkü
sözlük eşleştirmesi boyut_atama.py'de, yani BU SCRIPT zaten (yanlış)
böldükten SONRA çalışıyor - kaybolan kelime sözlükle geri getirilemez.
Kullanıcı onayıyla eklenen İLK ÖNLEM: sondaki yüklem HAFIF_FIIL_YUZEY_FORMLARI
kapalı listesindeyse (ederim/ederiz/ediyoruz/ettik, yaptı/yaptık, verdim/
verdik, kaldık, çıkardı, sunuyorum, aldım/aldık, istiyorum, gösterdik,
hissettik gibi yaygın yardımcı fiil yüzey biçimleri), hem tek-'ve' kopyalama
kuralı (_ve_ile_bol) hem liste dağıtımı (_liste_ortak_yuklem_dagit) HİÇ
TETİKLENMEZ - fragman bölünmeden bırakılır.

GÜNCELLEME (2026-09-27, aynı gün, kullanıcı ile devam eden tartışma): yukarıda
"sözlüğe eklemek ÇÖZMEZ" denmişti - bu, sözlüğün SADECE boyut_atama.py'de
(bu script'ten SONRA) kullanıldığı eski mimari için DOĞRUYDU. Kullanıcının
itirazı haklı çıktı: "benim söylediğim şey sadece boyut atamda değil cümle
bölmede de kullanılabilirdi" - yani sözlüğü, bu script'in KENDİSİ içinde,
boyut ATAMASI için değil ama kalıp TESPİTİ için okumak mümkün ve gerçek veride
zaten böyle kayıtlar mevcut (61ee3cfe-sozlukler.xlsx'te "teşekkür ederim"
alternatifleriyle - "teşekkür ederiz/ediyorum/ediyoruz" - ve "hayran kaldık"
alternatifleriyle - "hayran kaldım/kaldı", "hayran bıraktı" - ZATEN kayıtlı
bulundu). Kullanıcı kararı (verbatim): "sözlüğü baz alalım eğer gerçek veride
başka kalıplar çıkarsa onlarda sözlüğe ekleriz ... yüklemler davranış
niyetler ve varsa diğer sözlüklerde kalıplar bir bütün olarak kullanılsın".
Bu YÜZDEN HAFIF_FIIL_YUZEY_FORMLARI kapalı listesi ARTIK BİRİNCİL mekanizma
DEĞİL - yeni birincil mekanizma sozluk_kalip_bigramlarini_yukle() ile
sözlükten (yuklem/davranisniyet/duygu/varlik sayfaları, SADECE veri - boyut
atama mantığı KOPYALANMADI) okunan çok-kelimeli kalıplar: sondaki yüklem +
önündeki kelime sözlükte kayıtlı bir kalıbın son ikilisiyse, artık BÖLMEYİ
İPTAL ETMEK yerine kalıbı BÜTÜN (2 kelime) olarak DOĞRU şekilde dağıtır
(bkz. cache.kalip_uzantisi_uzunlugu, _ve_ile_bol ve _liste_ortak_yuklem_dagit
içindeki "sözlük kalıbı" dalları). HAFIF_FIIL_YUZEY_FORMLARI kapalı listesi
artık sadece sözlüğün henüz KAPSAMADIĞI (yeni/nadir) kalıplar için bir SON
güvenlik ağı - kullanıcı yeni bir kalıp fark ettikçe onu KENDİ sözlüğüne
eklemesi yeterli, bu script'te kod değişikliği gerekmeyecek.

ZEYREK İLE YÜKLEM TESPİTİ (gerçek zeyrek_yuklem_kontrol.py çıktısıyla
doğrulandı, 2026-09-26)
--------------------------------------------------------------------------
Bir kelime, analyze() çıktısındaki adaylardan EN AZ BİRİ şu şartlardan
birini sağlıyorsa ÇEKİMLİ YÜKLEM sayılır:
  (a) morfem listesi DOĞRUDAN 'Verb' ile başlıyor (gerçek fiil kökü -
      "geldim", "arıyordum", "rastladım", "yaptım", "etmezsiniz",
      "olabilir", "gerekir" gibi).
  (b) morfem listesinde 'Zero' var VE ondan HEMEN ÖNCEKİ etiket 'Adj'
      (sıfat+ek-fiil/copula - "harikaydı", "başarılıydı", "iyiydi",
      "derindir" gibi).
BULUNAN GERÇEK RİSK: sıradan isim/sıfat kelimeler (ör. "temiz", "deniz")
zeyrek'in belirsiz ayrıştırmasında UYDURMA bir yorumla ("tem+iz",
"de+n+iz" gibi kısa, anlamsız köklere bölünüp) pos='Verb' çıkabiliyor -
ama bu sahte parse'larda Zero'dan hemen önceki etiket HEP 'Noun' (Adj
DEĞİL). (b) şartındaki "hemen önceki etiket Adj olmalı" kısıtı bu YANLIŞ
POZİTİFLERİ güvenilir şekilde eliyor - test kanıtı: "temiz"/"deniz" için
kural (b) tetiklenmiyor, "harikaydı/başarılıydı/iyiydi/derindir" için
tetikleniyor.
"var"/"yok" AYRI ele alınır (literal kelime kontrolü): zeyrek bunları hiç
Verb+zaman+kişi olarak işaretlemiyor (çıplak Adj/Noun/Adv/Conj kalıyor),
kural (a)/(b) bunları YAKALAYAMAZ.
Nominalleştirilmiş/gömülü biçimler ("olduğunu", "olacağı", "geldiğini",
"ulaşmak") zaten kendiliğinden elenir - bunların TÜM adayları pos='Noun'
veya pos='Adj' olarak sonuçlanıyor (PastPart/FutPart/Inf1 üzerinden
isimleşme - hiçbir aday 'Verb'e ulaşmıyor), yani (a)/(b) hiç tetiklenmez.
Bu, "indiğimiz" (-> in:Verb|diğ:PastPart->Adj/Noun) için GERÇEK veride de
doğrulandı (zeyrek_yuklem_kontrol2.py, 2026-09-26): morfem listesi 'Verb'
ile BAŞLASA bile nihai pos='Adj'/'Noun' olduğu için filtreden geçemiyor.

EK DÜZELTMELER (gerçek veri: zeyrek_yuklem_kontrol2.py çıktısı, sonuc4.xlsx
üzerindeki hatalı bölünmelerden yola çıkılarak, 2026-09-26)
--------------------------------------------------------------------------
(c) İSİM/FİİL EŞSESLİLİĞİ ("fiyatlar" sorunu): bazı kelimelerin AYNI ANDA
    hem düz/türetilmemiş bir İSİM okuması ("fiyat"+lar, çoğul isim) hem de
    GERÇEK ve GEÇERLİ bir FİİL okuması ("fiyatlamak" fiili, "fiyatlar" =
    3. tekil şahıs geniş zaman) vardır - "temiz/deniz" örneğindeki UYDURMA
    kısa köklerden farklı olarak burada fiil kökü gerçek ve uzun olabilir,
    dolayısıyla (b2)'deki lemma-uzunluk filtresi bunu YAKALAYAMAZ.
    İLK DENEMEDE bu, "kelimenin düz isim okuması VARSA fiil okumasına hiç
    güvenilmez" şeklinde KÖRÜ KÖRÜNE (kişi ekinden bağımsız) uygulandı - ama
    bu, GERÇEK veride "ederim" (tavsiye ederim/teşekkür ederim gibi son
    derece yaygın bir yüklem - "eder" ismi + "-im" iyelik ekiyle AYNI
    şekilde eşsesli) gibi kelimeleri de YANLIŞLIKLA elemeye başladı -
    tespit edilip DÜZELTİLDİ (2026-09-26). Doğru/nihai genel kural: bu
    "düz isim rakibi varsa güvenme" kısıtı SADECE kişi eki geniş zamanda
    3. TEKİL şahıs (A3sg - Türkçede EKSİZ/görünmez, ör. "fiyatla-r",
    "gel-ir") olduğunda uygulanır, çünkü SADECE bu durumda fiil çekimi
    yüzeyde noktalama/ek eklemeden isim çoğul/iyelik ekiyle birebir
    çakışabiliyor. "gerekirse" gibi kelimelerde de son etiket A3sg'dir
    ama rakip bir düz isim okuması HİÇ olmadığı için (tek parse) bu
    kısıt zaten devreye girmiyor - yani "gerekirse" güvenlidir. "ederim"
    gibi AÇIK kişi eki taşıyan (A1sg, "-im") çekimlerde ise bu kısıt HİÇ
    uygulanmaz - rakip isim okuması olsa bile fiil okumasına güvenilir
    (gerçek veride bu hep doğru çıkıyor).
(d) EMİR KİPİ ("geç" sorunu): zeyrek, fiil kökü OLABİLECEK hemen hemen HER
    kısa kelimeye (ör. zarf/sıfat "geç" -> "geçmek" fiilinin ekSİZ 2.
    tekil şahıs emir kipi) bir "Imp" okuması sunuyor. Otel yorumu gibi bir
    incelemede bu neredeyse HİÇBİR ZAMAN amaçlanan okuma değildir (komut
    cümlesi değil). Genel kural: morfem listesinde 'Imp' varsa o aday HİÇ
    yüklem sayılmaz (gerçek koşullu/çekimli yüklemler - "gerekirse" gibi -
    Imp içermediği için bu filtreden etkilenmez, ayrıca doğrulandı).

BİLİNEN, KABUL EDİLMİŞ SINIR - DÜZELTİLMEDİ ("gerekirse" ara söz sorunu,
2026-09-26): "Bay [isim] ve kardeşi, ... ev sahipleri ve dürüst olmak
gerekirse, ..." satırındaki bozuk bölünmenin kaynağı "gerekirse" - ama bu
kelime zeyrek'e göre GERÇEKTEN, morfolojik olarak bir yüklem (koşullu
çekim, "Verb"+"Aor"+"Cond"+"A3sg") - (c)/(d) gibi sahte bir ayrıştırma
DEĞİL. Sorun muhtemelen "dürüst olmak gerekirse" ifadesinin ("açıkçası"
anlamında) bir ARA SÖZ/deyimsel kullanım olması - yani anlamsal/söylemsel
bir durum, morfolojik bir hata değil. Satırın TAM orijinal metni elde
olmadığı için (sadece özet alıntı vardı) genel/güvenli bir kural
çıkarılamadı. Kullanıcı kararı: bu, kabul edilmiş bir hata payı olarak
BİLİNÇLİ OLARAK bırakıldı - muhtemelen sonraki bir aşamada (İncelenecek/
ŞÜPHELİ filtreleme, boyut_atama.py sonrası manuel gözden geçirme) elenecek.
Yeni bir gerçek örnekle (tam cümle metniyle) karşılaşılırsa bu bölüm
güncellenip genel bir kural türetilebilir.

ÖNCELİK C (2026-09-27, 45e47ff7-sonuc4.xlsx GERÇEK VERİ - kullanıcı ile
daha önce anlaşılan, uygulanmamış 3 eksiklik) - noktalı virgül, parantez
güvenliği, "değil" güvenlik kilidi
--------------------------------------------------------------------------
V8'in sözlük tabanlı kalıp düzeltmesi 45e47ff7-sonuc4.xlsx (4314 satır)
üzerinde kontrol edilirken, büyük çoğunlukla (24/24 "sözlük kalıbı" grubu
neredeyse tamamen doğru) başarılı bulundu - ama kontrol sırasında, daha
önceki bir değerlendirmede belirlenip henüz kodlanmamış 3 eksikliğin somut
gerçek örnekleri toplandı:
1) NOKTALI VİRGÜL: ";" o ana kadar HİÇ bir sınır olarak kullanılmıyordu -
   "Oteldeki yemekler iyiydi; seçici değildik ve çocuklar da her zaman
   yiyecek bir şeyler buldu." gibi cümlelerde ";"nin İKİ tarafı da kendi
   başına TAM birer yargı olduğu halde tek parça kalıyordu. Kullanıcı
   kararı: ";" artık NOKTA gibi KOŞULSUZ bir sınır (bkz.
   _noktali_virgul_ile_bol) - TÜM diğer kurallardan (tire/sonuç bağlacı/
   liste/virgül/ve/var-yok/noktalamasız tarama) ÖNCE uygulanır, her parça
   ayrı ayrı yeniden TÜM kural setinden (özyinelemeli) geçirilir.
2) PARANTEZ GÜVENLİĞİ: 4314 satırlık dosyada 44 grupta bölme noktası
   kapanmamış bir "("in TAM ORTASINDAN geçmiş - TEK bir kurala özgü değil,
   "ve"/virgül/noktalamasız tarama/tire gibi NEREDEYSE TÜM mekanizmalarda
   aynı sorun görüldü (hiçbirinde parantez farkındalığı yoktu). İKİ FARKLI
   alt-sorun/çözüm gerektirdi (bkz. ilgili yorumlar):
     a) PARÇALAMA (üst üste binmeyen, "ve: iki bağımsız yüklem" gibi) -
        _parcalar_parantez_guvenli_mi / _tokenler_parantez_guvenli_mi:
        parçalar arasındaki sınırların hiçbiri açık bir parantezin ortasına
        denk gelmemeli (taban-sıfırlı/negatife inmeyen derinlik sayacı -
        ":)" gibi eşleşmemiş TEK bir ")" karakterini YANLIŞLIKLA
        "dengesiz" saymaz, gerçek veride çok yaygın emoji/madde numarası
        false-positive'ini önler).
     b) KOPYALAMA ("ortak sondaki yüklem kopyalandı" - _ve_ile_bol'un 3
        dalı, _liste_ortak_yuklem_dagit, _liste_ve_ozne_dagit) - farklı bir
        doğrulama gerektirir çünkü bu bir parçalama değil YİNELEME: gerçek
        gözlemlenen hata "Kissamos, ... yakın ve ... konumda (Kissamos'taki
        ... biriydi)." cümlesinde "biriydi)." (kapanışı YAPIŞIK) sol tarafa
        kopyalanınca "Kissamos, ... yakın biriydi)." ortaya çıktı - açan
        "(" sag'da kalırken kapanan ")" kopyanın içinde SAHİPSİZ kaldı.
        _kopya_guvenli_mi: SADECE kopyalanan kuyruğun kendi başına dengeli
        olup olmadığına bakar (kuyruğun dışındaki metinle karşılaştırma
        yapmaz) - bu, hem doğru hata yakalar hem PARÇALAMA kontrolünün
        (a) buradaki false-negative'ini (yeni_sol'un "kendi içinde" hep
        dengeli GÖRÜNMESİ, çünkü tek başına sayıldığında sahipsiz ")"
        taban-sıfırlı sayaçta hep 0'a yuvarlanır) önler.
3) "DEĞİL" GÜVENLİK KİLİDİ: "ortak sondaki yüklem" kopyalama kuralı,
   sondaki yüklem çıplak bir "değil" olduğunda CİDDİ anlam tersine
   dönmelerine yol açıyordu - iki somut örnek: "Odalar biraz eski ve en
   iyisi değil." -> (eski) "Odalar biraz eski değil." (oysa "biraz eski"
   DOĞRUYDU); "...bu Türkiye'deki ilk tatilim ve hiç de olumlu değil!" ->
   (eski) "Bu Türkiye'deki ilk tatilim değil!" (anlamı TAM TERSİNE
   çevirdi - bu ONUN ilk tatiliydi). KÖK NEDEN: ek-siz/çekimsiz sıfır-
   kopula yüklemler ("Odalar eski." gibi) zeyrek tarafından yüklem olarak
   TANINMIYOR, algoritma solda yüklem yok sanıp sondaki "değil"i paylaşılan
   bir yüklem zannediyor. HAFIF_FIIL_YUZEY_FORMLARI ile AYNI felsefeyle
   çözüldü: DEGIL_YUZEY_FORMLARI - sondaki kelime çıplak "değil" (ya da
   çekimi) ise VE sözlükte genişleten bir kalıp yoksa, kopyalama HİÇ
   TETİKLENMEZ (bilinen sınır: "X ve Y değil" ifadesinin GERÇEKTEN her iki
   tarafı da olumsuzladığı nadir durumları da feda eder - ama bu ayrım saf
   morfolojik bilgiyle güvenilir yapılamadığı için güvenli taraf seçildi).

ÖNCELİK C - 2. TUR (2026-09-27, 06abbe76-sonuc4.xlsx GERÇEK VERİ) -
PARANTEZ GÜVENLİĞİNDE KALAN 3 BOŞLUK
--------------------------------------------------------------------------
Yukarıdaki (1. tur) parantez güvenliği V9'a eklenip 06abbe76-sonuc4.xlsx
(4356 satır, önceki dosyadan SONRAKİ gerçek çalıştırma) üzerinde
doğrulanırken: 79 "noktalı virgül" grubunun ezici çoğunluğu mükemmel
bulundu; girdi dosyasında (boyutayirma.xlsx) aynı (Sıra No, Cümle No)
anahtarını paylaşan BAYAT/ÇİFT satırlar (Bölme Notu=None, garbled metin)
fark edildi - bu bir VERİ HİJYENİ sorunu, bu script'in ürettiği bir hata
DEĞİL (satır (69220,7) için ham satır dökümüyle doğrulandı). Üretim
kodunun KENDİ parantez-koruma algoritmasını (derinlik_ilerlet + sadece
parcalar[:-1] sınırlarını kontrol) birebir tekrarlayan hassas bir
teşhis scripti yazılarak (naif bir yaklaşım 21 "bozuk" grup buluyordu -
çoğu yanlış alarmdı) tam olarak 6 GERÇEK kalan parantez-kırılması grubu
tespit edildi. Kök neden analizi 3 AYRI boşluğa işaret etti:
1) _var_yok_ile_bol HİÇ parantez farkındalığı YOKTU (1. turda hiç
   dokunulmamıştı - "ve"/liste/virgül/tire/noktalamasız-tarama
   mekanizmalarına odaklanılmıştı). Gerçek veride "var"/"yok" kelimeleri
   sıkça bir parantez İÇİNDE geçiyor (örn. "...(başka bir şey yok ve
   bunu saymıyorum bile)."), fonksiyon körlemesine İLK var/yok konumunda
   bölüyordu (6 gerçek hatanın 3'ü). DÜZELTME: artık TÜM var/yok
   konumları taranır, her adayın "sol" tarafı _derinlik_ilerlet ile
   kontrol edilir, güvensiz (kapanmamış "(" bırakan) konumlar atlanır,
   ilk GÜVENLİ konum seçilir - hiçbiri güvenli değilse hiç bölünmez.
2) _kopya_guvenli_mi SADECE kopyalanan kuyruğu (kopyalanan tokenlar)
   kontrol ediyordu - bu 1. turda keşfedilen "biriydi)." kalıbını (kuyruk
   kendi başına dengesiz) doğru yakalıyordu, ama TAM TERSİ bir kalıbı
   KAÇIRIYORDU: "sol" tarafın KENDİSİ kopyalamadan ÖNCE ZATEN dengesizken
   (gerçekten kapanmamış bekleyen bir "(", eşleşen ")" sag'da) kopyalanan
   kuyruğun kendisi tek başına dengeli olabiliyor. Gerçek örnek: "Hava
   tahminleri kötü olsa da (sürekli yağmur ve 23°C) hava konusunda çok
   şanslıydık." -> (eski V9) "Da (sürekli yağmur şanslıydık." (sahipsiz
   açık "("). DÜZELTME: _ve_ile_bol'un 3 kopyalama dalı ve her iki
   _liste_*_dagit fonksiyonu artık ÖNCE TAM/BİRLEŞİK parçayı oluşturur
   (yeni_sol = sol + kopyalanan, ya da her yeniden birleştirilmiş terim
   dizesi), SONRA _kopya_guvenli_mi'yi bu TAM parçaya (izole kuyruğa
   DEĞİL) uygular - bu hem orijinal "biriydi)." kalıbını hem bu yeni
   "sol zaten bozuk" kalıbını yakalar, çünkü gerçek bir uyumsuzluk
   (hangi taraftan kaynaklanırsa kaynaklansın) birleşik sayımda ortaya
   çıkar.
3) _liste_ve_ozne_dagit VE _liste_ortak_yuklem_dagit'in KENDİ iç virgül
   bölmesi (sol_metin.split(",") ile terimler/onceki_terimler üretimi)
   hiç kontrol edilmiyordu - bu kopyalama değil GERÇEK bir PARÇALAMA
   olduğu için bağımsız olarak bir parantezi kesebiliyordu. Gerçek
   örnek: "Et (hindi, tavuk) ve balık (çoğunlukla ızgara)." içindeki
   "hindi, tavuk" virgülü. DÜZELTME: terimler/onceki_terimler
   hesaplandıktan hemen sonra _parcalar_parantez_guvenli_mi (PARÇALAMA
   tipi, taban-sıfırlı kontrol) uygulanır; güvensizse fonksiyon None
   döner, cümle başka (parantezi bozmayan) bir kurala düşer.
Tüm 3 düzeltme regresyon testleriyle (TEST 42-45) doğrulandı, önceki 41
testin hiçbiri bozulmadı (toplam 45/45 test başarılı).

ÖNCELİK C - 3. TUR (2026-09-27, e57f67f1-sonuc4.xlsx GERÇEK VERİ - V10'un
KENDİ ÇIKTISI) - "ORTAK SONDAKİ YÜKLEM KOPYALANDI" VARSAYILAN DALI ARTIK
HER ZAMAN ŞÜPHELİ
--------------------------------------------------------------------------
V10, kendi ürettiği e57f67f1-sonuc4.xlsx (4348 satır, 2601 grup) üzerinde
doğrulanırken: parantez güvenliği TAM olarak teyit edildi (üretim
algoritmasının kendisiyle tarandığında 4348 satırda TEK bir gerçek
parantez kırılması bile bulunamadı - kaba sayımın bulduğu 13 "dengesiz"
fragmanın hepsi orijinal yorum metninde ZATEN var olan emoji/madde
numarası/kesik-kaynak kaynaklıydı, script'in ürettiği bir hata değildi).
Ancak "ve: ortak sondaki yüklem kopyalandı" kuralının VARSAYILAN (sözlükte
kayıtlı olmayan, ayrı ek-fiil de olmayan, düz tek-kelime kopyalayan) dalı
o ana kadar "yüksek güvenli" (ŞÜPHELİ DEĞİL) sayılıyordu - bu dalın
ürettiği 201 gruptan rastgele seçilen 30 örnek tek tek incelendiğinde
%17'sinin (5/30) ciddi anlam kaybına uğradığı, %20 kadarının da okunaklı
ama gramatik olarak bozuk olduğu görüldü. Üç ayrı kök neden tespit edildi:
1) "ve"nin iki tarafı da aslında TEK bir bileşik/çok-yüklemli yapının
   ORTAK NESNELERİYSE ("Çatıyı ve restoranı görebiliyordum ama
   karanlıktı." -> "Çatıyı karanlıktı." + "Restoranı görebiliyordum ama
   karanlıktı." - ilki anlamsız, "görebiliyordum ama" kayboldu).
2) SOL taraf aslında kendi başına TAM bir yükleme sahipken (zeyrek'in
   tanımadığı bir çekim/kalıp yüzünden - ör. "liste başıydı" bileşik isim
   + sıfır-kopula) yanlışlıkla bu kopyalama koluna düşülmesi ("Havuz
   başındaki müzik liste başıydı ve çok hoşumuza gitti." ->
   "...liste başıydı gitti." + "Çok hoşumuza gitti." - ilki bozuk,
   "iki bağımsız yüklem" kuralı devreye girmeliydi).
3) Ek-siz/çekimsiz sıfır-kopula sıfatlarda ("muhteşem", "temiz" gibi)
   kopyalanan yüklemin doğru eklenmemesi ("Kahvaltı muhteşem ve çok
   büyüktü!" -> "Kahvaltı muhteşem büyüktü!" - okunaklı ama gramatik
   olarak bozuk) - "değil" güvenlik kilidiyle AYNI kök nedene (zeyrek'in
   sıfır-kopula yüklemleri tanıyamaması) dayanıyor.
KULLANICI KARARI (2026-09-27): bu üç alt-durumu ayrı ayrı güvenilir
şekilde ayırt etmeye çalışmak yerine (özellikle 1. durum saf morfolojik
bilgiyle ayırt edilemiyor), GÜVENLİ tarafta kalınıp bu VARSAYILAN dal da
artık HER ZAMAN ŞÜPHELİ işaretleniyor ("ve: ortak sondaki yüklem
kopyalandı (ŞÜPHELİ)") - içerik/bölme mantığı DEĞİŞMEDİ, sadece güven
etiketi düzeltildi; kullanıcı son kontrolü Excel'de ŞÜPHELİ filtresiyle
kendisi yapacak. (Sözlük kalıbı ve ayrı ek-fiil dalları zaten önceden
ŞÜPHELİ işaretliydi, onlara dokunulmadı.)

ÖNCELİK D (2026-09-27, 1a5e8e62-sonuc4.xlsx - kullanıcının Excel'deki
"Yorum" sütununa yaptığı elle inceleme) - ORTAK ÖNEK+SONEK DAĞITIMI
--------------------------------------------------------------------------
Kullanıcı, V11'in ürettiği bir dosyada 100 satırı (44 farklı grup, %90'ı
ŞÜPHELİ etiketli) tek tek "Yorum" sütununa not düşerek değerlendirdi:
44 grubun 38'i (%86) kabul edilebilir bulundu - kabul ölçütü "bu parça tek
başına mükemmel mi" değil, "boyut ve duygu bu gruptan çıkarılabiliyor mu"
(bir parça eksik/hatalı olsa bile GRUBUN GERİ KALANINDAN yakalanabiliyorsa
"DOĞRU" sayılıyor). Bu inceleme sırasında YENİ bir kalıp tespit edildi -
"Agnes Agnieszka harika bir su aerobiği ve fitness eğitmeni." cümlesi
"ve: yüklemsiz iki farklı öbek" kuralıyla ikiye bölünüyordu: "Agnes
Agnieszka harika bir su aerobiği." + "Fitness eğitmeni." - kullanıcı
notu: "Harika dağıtılmamış, dağıtılmalıydı" (ikinci parçada paylaşılan
ÖNEK "harika bir" kayboluyor).
Bu, o ana kadar ele alınan kalıpların (sondaki ORTAK yüklemi öne dağıt -
_ve_ile_bol'un kopyalama dalları; öndeki ORTAK özneleri sona dağıt -
_liste_ve_ozne_dagit) HİÇBİRİNE uymuyor - burada paylaşılan bir BAŞTAKİ
sıfat/belirteç grubu ("harika bir") HER İKİ terime birden dağıtılmalı, VE
AYNI ANDA ikinci terimin sonundaki ORTAK başlık ismi ("eğitmeni") de İLK
terime geri tamamlanmalı (çift yönlü elipsis).
_ortak_onek_sonek_dagit() bu kalıbı ele alır (bkz. fonksiyonun kendi
yorumu ayrıntılı gerekçe için): ÖNEK/TERİM1 sınırı SABİT bir kelime
sayısıyla DEĞİL, zeyrek'in POS (sözcük türü) etiketiyle bulunur - sol'un
sonundan geriye doğru ardışık İSİM'ler TERİM1 sayılır, İSİM OLMAYAN ilk
kelimede durulur, öncesindeki her şey ÖNEK'e dahil edilir. Bilinçli
olarak DAR tutuldu (TEK bir gerçek örnekle doğrulandığı için): sadece sag
TAM 2 kelimeyken (TERİM2+SONEK) devreye girer, ÖNEK en fazla 6, TERİM1 en
fazla 3 kelime olabilir, ve DİĞER kopyalama dallarıyla AYNI çoklu-'ve'
zincirleme koruması uygulanır (toplam_ve_sayisi == 1). Sonuç HER ZAMAN
ŞÜPHELİ işaretlenir (TEST 46-48 ile doğrulandı).

ÖNCELİK E (2026-09-27, 6c5a9f46-sonuc4.xlsx - kullanıcının Excel'deki
"Yorum"/"Seviye" sütunlarına yaptığı 341 satırlık elle inceleme) -
PAYLAŞILAN ÖZNE İLERİ DAĞITIMI ("SİSTEMATİK HATA")
--------------------------------------------------------------------------
Kullanıcı bu incelemede aynı kalıbı ÜÇ AYRI yerde işaretleyip aynen şöyle
özetledi: "...bir özne iki yüklem var ve ile ayrılmış yüklemler öznelere
dağıtılmalı kuralı burada işlememiş... çok fazla karşıma çıkınca mutlaka
bunu düzeltmemiz gerekli." Kullanıcının kendi tabiriyle bu, veri setindeki
EN YÜKSEK HACİMLİ ve EN NET talep edilen düzeltmeydi; kendisi "en yüksek
hacimli ve sizin de en net talep ettiğiniz 'tek özne + iki yüklem'
düzeltmesinden başlayalım yaptıkça ileri gidelim" diyerek bu sıralamayı
onayladı.
Kalıp: "[ÖZNE] [YÜKLEM1] ve [YÜKLEM2]." - virgülsüz, TEK bir 've' ile
bağlanmış, TEK bir paylaşılan özneye sahip iki yüklem/sıfat (ör. "Odamız
konforlu ve temizdi.", "Kahvaltı muhteşem ve çok büyüktü!", "Personel her
zaman güler yüzlü ve ilgiliydi."). O ana kadarki iki dal da bunu YANLIŞ ele
alıyordu:
  - "ve: ortak sondaki yüklem kopyalandı" dalı YANLIŞ YÖNE (geriye)
    kopyalıyordu: "Odamız konforlu ve temizdi." -> "Odamız konforlu
    temizdi." + "Temizdi." - ÖZNE ikinci parçada TAMAMEN kayboluyor, yüklem
    ise gereksiz yere iki kez tekrarlanıyor.
  - "ve: yüklemsiz iki farklı öbek" dalı hiçbir dağıtım yapmadan sag'ı
    çıplak bırakıyordu: "Yemekler mükemmel ve çeşitli." -> "Yemekler
    mükemmel." + "Çeşitli." - özne yine ikinci parçada yok.
Her iki durumda da ikinci parçadan boyut/duygu çıkarımı (kullanıcının kabul
ölçütü) ciddi şekilde zorlaşıyor, çünkü ÖZNESİZ bir sıfat/yüklem tek başına
neye atfedildiği belirsiz kalıyor.
_paylasilan_ozne_ileri_dagit() bu kalıbı ele alır (bkz. fonksiyonun kendi
yorumu ayrıntılı gerekçe için): sol OLDUĞU GİBİ bırakılır (zaten doğru,
"ÖZNE YÜKLEM1"), ÖZNE ise sag'a da ÖNE eklenir. Sınır tespiti, ÖNCELİK
D'deki _ortak_onek_sonek_dagit ile AYNI POS-tabanlı ilkeyi kullanır: sol'un
SONUNDAN geriye doğru zeyrek'e göre İSİM OLMAYAN (sıfat/belirteç) ardışık
kelimeler YÜKLEM1 sayılır, İLK İSİM'e varılınca durulur - o isim ve
öncesindeki her şey ÖZNE'ye dahildir.
Bilinçli olarak DAR/TEMKİNLİ tutuldu - kapsam dışı bırakılan, İLGİLİ AMA
FARKLI kalıplar (ayrı bir düzeltme gerektirir, bu sürümde ELE ALINMADI):
  - sol içinde VİRGÜL varsa (çok parçalı virgül+ve zincirleri, ör. "oda
    sıcaktı, sade ve hoştu") - kural hiç devreye girmez.
  - sag'ın KENDİ ismi/öznesi varsa (ör. "Restoran çok temiz ve yemekleri
    oldukça lezzetli." - sag zaten "yemekleri" öznesine sahip) - kural hiç
    devreye girmez, sag'a dokunulmaz.
  - hâl eki elipsisi (ör. "özen ve hassasiyetle" - "özen" kelimesinin
    "-le" ekini "ve"-ortağından ödünç alması) - AYRI bir kalıp, bu
    fonksiyonun kapsamında değil.
  - ortak bir birleşik yüklemin paylaşılan NESNESİ (ör. "Çatıyı ve
    restoranı görebiliyordum ama karanlıktı") - AYRI bir kalıp.
YÜKLEM1 en fazla 4, ÖZNE en fazla 8 kelime olabilir; DİĞER dağıtım
dallarıyla AYNI çoklu-'ve' zincirleme koruması uygulanır (toplam_ve_sayisi
== 1). Sonuç HER ZAMAN ŞÜPHELİ işaretlenir (TEST 49-51 ile doğrulandı).
Kapsam belirleme yöntemi: kullanıcının 341 satırlık elle incelemesinden
tespit edilen kalıp, sonra TÜM veri setinde (hem incelenen hem
incelenmeyen satırlarda) kaba bir yapısal filtreyle (2 parçalı grup + ikinci
parça <=3 kelime) 89 aday grup bulunup 30'luk bir örneklem elle
sınıflandırıldı: ~%40 gerçek pozitif (bu kalıp), geri kalanı ya ilgili-ama-
farklı elipsis türleri ya da sag'ın zaten kendi öznesi olduğu yanlış
pozitifler - bu oran, kapsamın YUKARIDAKİ gibi dar tutulması kararını
doğruladı.

ÖNCELİK F (2026-09-27, 6c5a9f46-sonuc4.xlsx gerçek veri, kullanıcının
"yaptıkça ileri gidelim" onayladığı sıralamadaki 1. madde) - 'YÜKLEMSİZ
İKİ FARKLI ÖBEK' ZİNCİRLEME KORUMASI
--------------------------------------------------------------------------
"ve: yüklemsiz iki farklı öbek" dalı, DİĞER "tahmin" dallarının (kopyalama
varyantları, _ortak_onek_sonek_dagit, _paylasilan_ozne_ileri_dagit - hepsi
toplam_ve_sayisi == 1 ile korunuyor) AKSİNE bu korumaya sahip DEĞİLDİ.
Gerçek veride birden fazla "ve" olduğunda bu dal zincirleme çalışıp
anlamsız/sahipsiz parçalar üretiyordu (ör. "...mağazaların ve güzel
manzaranın bulunduğu limana..." -> "Mağazaların." (!) tek başına anlamsız
bir parça). Kullanıcı kararıyla bu dal da artık SADECE toplam_ve_sayisi ==
1 iken deneniyor - diğer dallarla tutarlı (bkz. _ve_ile_bol içindeki ilgili
yorum, TEST 52-53).

ÖNCELİK G (2026-09-27, 1a5e8e62-sonuc4.xlsx ve 5b6c4ca7-sonuc4.xlsx,
kullanıcının "Yorum" sütunu) - KOŞUL (-sa/-se) YAN CÜMLESİ KORUMASI
--------------------------------------------------------------------------
"noktalamasız yüklem taraması" (bkz. _noktalamasiz_yuklem_taramasi), bir
koşul yan cümlesinin KENDİ (gerçek, 'Cond' etiketli) yüklemine varmadan
ÖNCE, aradaki rastgele bir kelime yüzünden ERKEN kesiyordu:
  - "Eğer böyle bir şey arıyorsanız, ..." -> "Eğer." (!) - "eğer" (bağlaç)
    zeyrek'e göre AYNI ZAMANDA "eğmek" (bükmek) fiilinin geniş zaman 3.
    tekil çekimiyle ("eğ-er") eşsesli, bu YANLIŞ okuma yuklem_mi()
    tarafından gerçek bir yüklem sayılıyordu. Kullanıcı notu: "Doğru ama
    eğeri bölmeseydin daha iyi olurdu."
  - "...lüks bir tatil köyü olmaya devam edeceklerse birkaç adım daha
    yukarı çıkmaları gerekiyor." -> "...olmaya." (!) - "olmaya" bir
    MASTAR/amaç eki almış, finit olmayan bir çekim, ama yuklem_mi()'nin
    "morfemin ilk öğesi Verb'se True" kısayolu bunu ayırt edemiyor, asıl
    koşul yüklemi ("edeceklerse") hiç görülmeden erken kesim yapılıyordu.
    Kullanıcı notu: "Neden bölünmüş bir de anlamsız bir yerden bölünmüş."
Kullanıcı talebi (verbatim): "se sa ile şartlı kısımlarda yükleme kadar
devam etsin diyemiyor muyuz?" Çözüm: yeni bir cache.kosullu_mu() metodu
(sadece Verb POS'u VE 'Cond' morfemi olan GERÇEK koşul yüklemlerini
tanır) ile _noktalamasiz_yuklem_taramasi artık, fragmanda İLERİDE
(henüz ulaşılmamış) gerçek bir koşul yüklemi varsa, ona varılana kadar
ARADAKİ diğer (koşullu olmayan) yüklem adaylarında KESMİYOR - koşul yan
cümlesi kendi gerçek yüklemiyle BÜTÜN kalıyor. Fragmanda hiç koşul
yüklemi yoksa (ya da o kelimenin kendisi zaten koşul yüklemiyse) eski
davranış aynen korunuyor - bu yüzden 'olsa'/'gerekirse' gibi tek-koşullu,
sıradan durumlarda (bkz. TEST 15, 43) davranış DEĞİŞMİYOR (TEST 54-56 ile
doğrulandı). NOT: bu düzeltme sadece "-sa/-se" (Cond) yan cümlelerini
kapsar - "-ken" gibi diğer zarf-fiil/bağımlı cümle türleri (ör.
5b6c4ca7-sonuc4.xlsx'teki "ben kıyafet değiştirirken..." örneği, kullanıcı
notu: "şartlı cümleleri kesmeyelim") KASITLI OLARAK kapsam dışı bırakıldı
- bu, çok daha genel bir "bağımlı cümle sınırı" sorunu, ayrı bir
tasarım/kapsam tartışması gerektiriyor.

ÖNCELİK H (2026-09-27, 1a5e8e62-sonuc4.xlsx ve 5b6c4ca7-sonuc4.xlsx,
kullanıcının "Yorum" sütunu) - "_liste_ortak_yuklem_dagit HİÇ
TETİKLENMİYOR" ARAŞTIRMASI
--------------------------------------------------------------------------
_liste_ortak_yuklem_dagit ("ÖZNE1, ÖZNE2 ve ÖZNE3 YÜKLEM." -> yüklemi her
özneye dağıt), dağıtılacak terimlerin HİÇBİRİNİN kendi başına bir yüklem
İÇERMEMESİNİ şart koşuyor - ama iki çok yaygın, DEYİMSEL sıfat/katılımcı
kullanımı, "geç"/"fiyatlar"/"eğer" ile AYNI ailede bir eşseslilik yüzünden
yanlışlıkla GERÇEK bir yüklem sanılıp kuralı gereksiz yere devre dışı
bırakıyordu:
  - "Odalar her zaman temiz, havuz mükemmel ve herkese yetecek kadar
    şezlong var." -> kural tetiklenmedi, eski "ortak sondaki yüklem
    kopyalandı" kuralı yanlış bir sonuç üretti. Kullanıcı notu: "...
    şeklinde ayırmasını beklerdim." Kök neden: "yetecek" ("yetecek kadar"
    = "enough to/as much as suffices") zeyrek'e göre AYNI ZAMANDA "yetmek"
    fiilinin gelecek zaman 3. tekil çekimiyle ("yet-ecek") eşsesli.
  - "Çok güler yüzlü hizmet, temiz ama sade odalar ve kahvaltı...
    oluşuyor." -> aynı şekilde kural tetiklenmedi. Kullanıcı notu: "...
    ayrı cümleler olmasını beklerdim." Kök neden: "güler" ("güler yüzlü" =
    güleryüzlü/samimi, otel yorumlarında son derece yaygın bir personel
    tabiri) zeyrek'e göre AYNI ZAMANDA "gülmek" fiilinin geniş zaman 3.
    tekil çekimiyle ("gül-er") eşsesli.
Her iki kelime de rakip bir NOUN okuması taşımadığı için mevcut
a3sg_riskli/duz_isim_var koruması bu tuzağı YAKALAMIYORDU. Otel yorumu
bağlamında bu iki kelime neredeyse HER ZAMAN bu deyimsel (yüklem OLMAYAN)
anlamda kullanıldığı için, "geç" (Imp filtresi) ve "eğer" ile AYNI
pragmatik yaklaşım izlendi: yeni bir SIFAT_FIIL_HOMOGRAF_TUZAKLARI kapalı
listesiyle ("güler", "yetecek"), bu kelimeler yuklem_mi() içinde HİÇBİR
ZAMAN gerçek bir yüklem sayılmıyor (TEST 57-58 ile doğrulandı).
NOT/KASITLI OLARAK ERTELENEN: aynı araştırmada, "Doğası ve yemyeşil
görünümü, ağaçlar, çiçekler ve martılar çok güzeller." gibi BİRDEN FAZLA
"ve" içeren, iç içe geçmiş listelerin de bu kuralı tetikleyememesi ayrıca
tespit edildi (kullanıcı notu: "...en sonraki 'çok güzeller' nitelemesi
bunlara dağıtılmalıydı") - bu, kuralın "TAM OLARAK tek 've'" varsayımını
GENİŞLETMEYİ gerektiren, daha büyük/riskli AYRI bir değişiklik olduğu için
kullanıcı kararıyla bu sürüme dahil edilmedi, ileride ayrıca ele alınacak.

ÖNCELİK I (2026-09-27, 938c2c5a-sonuc4.xlsx - V16'nın kullanıcı tarafından
GERÇEK veri/zeyrek ile çalıştırılmış çıktısı) - "GÜLER" ÖZEL İSİM
HOMOGRAF TUZAĞI (kullanıcı talebi: "güler isminin hemen halledelim")
--------------------------------------------------------------------------
V16'daki yuklem_mi() düzeltmesinden SONRA bile, "ve: paylaşılan özne ileri
dağıtıldı" kuralının GERÇEK 19 örneğinin TAMAMI tek tek incelendiğinde
8'inin hâlâ BOZUK çıktı ürettiği görüldü - hepsi "... güler yüzlü ve ..."
kalıbında:
  - "Her zaman güler yüzlü ve ulaşılabilirlerdi." -> YANLIŞ "Her zaman
    güler yüzlü." + "Her zaman güler ulaşılabilirlerdi." ("yüzlü" ikinci
    parçada tamamen kayboluyor, "güler" ise özneye sızıyor).
Kök neden: _paylasilan_ozne_ileri_dagit özne/yüklem1 sınırını yuklem_mi
DEĞİL isim_mi ile buluyor (geriye doğru tarayıp İLK İSİM'de duruyor) - ve
GERÇEK zeyrek'e göre "güler" AYRICA rakip bir İSİM okumasına da sahip
(büyük olasılıkla çok yaygın bir Türk kadın ismi olan "Güler" özel
ismiyle eşsesli, Proper-Noun okuması). SIFAT_FIIL_HOMOGRAF_TUZAKLARI bu
kelimeyi yuklem_mi() içinde zaten dışlıyordu (ÖNCELİK H) ama isim_mi()
için AYRI bir koruma yoktu, dolayısıyla sınır-tarama algoritması "zaman"a
(gerçek isim) değil "güler"e (yanlış isim) varır varmaz duruyor, özneyi
bir kelime erken kesip "yüzlü"yü YÜKLEM1'in dışında bırakıyordu.
Çözüm: AYNI pragmatik kapalı-liste yaklaşımı, bu kez isim_mi() için ayrı
bir sabitle (OZEL_ISIM_HOMOGRAF_TUZAKLARI = {"güler"}) - "güler" artık
isim_mi() içinde de HİÇBİR ZAMAN gerçek bir isim/özel isim sınırı
sayılmıyor (TEST 59 ile doğrulandı: "Her zaman güler yüzlü ve
ulaşılabilirlerdi." artık doğru şekilde "Her zaman güler yüzlü." +
"Her zaman ulaşılabilirlerdi." olarak bölünüyor). Aynı kelime böylece iki
farklı fonksiyonda, iki farklı (ama ilişkili) sebeple engellenmiş oluyor.
NOT: _ortak_onek_sonek_dagit ile ilgili burada eskiden açık bekleyen bir
madde vardı ("13/14 örnekte yanlış sonuç, kullanıcı kararı bekleniyor") -
bu madde ÖNCELİK K'de KAPATILDI (kural kalıcı olarak devre dışı bırakıldı,
detaylar aşağıda).

ÖNCELİK J (2026-09-27, 74909c08/e74a5514-sonuc4.xlsx, çok turlu canlı TANI
oturumu) - "EDECEKLERSE" ARAŞTIRMASININ GERÇEK KÖK NEDENİ: ZEYREK'İN
KENDİ "Unk" (BİLİNMEYEN/PES) SAHTE-PARSE'I
--------------------------------------------------------------------------
ÖNCELİK I'de "kosullu_mu(), 'edeceklerse'yi (gelecek+çoğul+koşul) real
veride yakalayamıyor" diye not edilmişti - kullanıcıyla birlikte canlı bir
teşhis oturumu yapıldı: önce kullanıcının kendi izole
analyzer.analyze("edeceklerse") testinde zeyrek bu kelimeyi DOĞRU analiz
edip gerçek "Cond" morfemi içeren okumalar verdi; ardından AYNI cümle
mod.fragmani_bol() ve düşük seviye _noktalamasiz_yuklem_taramasi ile TEK
BAŞINA test edildiğinde de (hem kullanıcının gerçek sözlük kalıp dosyasıyla
kurulmuş cache ile de) HER SEFERİNDE DOĞRU sonuç çıktı - ama TAM script
(main(), binlerce satırlık gerçek çalıştırma) hep ESKİ/YANLIŞ sonucu
üretmeye devam etti. Geçici bir TANI çıktısı eklenip TAM çalıştırma bir
kez daha yapıldığında kök neden ortaya çıktı:
    [TANI] kosullu_mu('edeceklerse') analiz: [[Parse(word='edeceklerse',
    lemma='Unk', pos='Unk', morphemes='Unk', ...)], []]
Yani zeyrek'in KENDİSİ, UZUN/gerçek çalıştırmada (binlerce farklı kelime
art arda analiz edildikten sonra) bu kadar çok-morfemli/nadir bir çekim
için ARA SIRA pes edip özel bir "Unk" (bilinmeyen) sahte-parse
döndürüyor - izole/taze bir çağrıda AYNI kelime SORUNSUZ analiz ediliyor.
Kök neden BİZİM kod mantığımızda DEĞİL, zeyrek kütüphanesinin kendi iç
davranışında (muhtemelen FST arama derinliği/önbellek durumu uzun
çalıştırmalarda tutarsızlaşabiliyor).
Ama bunun ORTAYA ÇIKARDIĞI GERÇEK KOD HATASI bizde: yuklem_mi/isim_mi/
kosullu_mu'nun HER BİRİ "pos böyle DEĞİLSE" mantığıyla çalışıyor - "Unk"
da bu testlerin hepsinden "geçiyor" (yani "Verb değil", "Noun değil"
sayılıyor), bu da metodun "hiç analiz yok, temkinli davran" yoluna DEĞİL
"analiz VAR ama bu POS değil" yoluna yanlışlıkla düşmesine neden oluyordu
- isim_mi için özellikle riskli (normalde "analiz yok" -> TEMKİNLİ True
varsayılıyor, ama "Unk tek parse" durumunda yanlışlıkla False'a
düşüyordu). Bu, SADECE "edeceklerse" için değil, zeyrek'in "Unk"
döndürdüğü HER kelime için geçerli, sistemik bir risk.
Çözüm (iki parça):
  1) Yeni _gecerli_parseleri_ayikla() yardımcı fonksiyonu, analiz'den gelen
     parse listesinden "Unk" (pos=='Unk' ya da lemma=='Unk') olanları HEMEN
     eleyip geriye kalan (varsa GERÇEK) parse'larla devam ediyor - hiç
     gerçek parse kalmazsa her metodun KENDİ "analiz yok" güvenli
     varsayılanı devreye giriyor. yuklem_mi/isim_mi/kosullu_mu'nun ÜÇÜNDE
     de kullanılıyor (TEST 60 ile doğrulandı).
  2) Yeni _analiz_getir() sarmalayıcısı (deneysel bir mitigasyon,
     KESİN garanti değil): sonuç sadece "Unk" parse'lardan oluşuyorsa
     (izole testte bu geçici görünüyordu), aynı kelimeyi birkaç kez daha
     dener - gerçek bir parse bulur bulmaz hemen döner. "Unk" şimdiye
     kadar SADECE tek bir kelimede gözlemlendiği için maliyeti ihmal
     edilebilir düzeyde. _sessiz_analiz'in yerini üç metotta da bu
     sarmalayıcı aldı.
NOT: bu mitigasyonun "edeceklerse"yi HER ÇALIŞTIRMADA kesin olarak
düzelteceği garanti EDİLEMİYOR (zeyrek'in "Unk" tetikleyen iç durumu tam
olarak anlaşılmadı) - ama artık bu durumda EN KÖTÜ İHTİMALLE eski/güvenli
davranışa (koşul korumasız, ÖNCELİK G öncesi gibi) düşülüyor, YANLIŞ bir
sonuca YOL AÇMIYOR; kullanıcıdan tam çalıştırmayı tekrarlayıp sonucu
doğrulaması istendi. Kullanıcı sonraki gerçek çalıştırmada (97618b0f-
sonuc4.xlsx) bu belirli "edeceklerse" örneğinin YİNE düzelmediğini bildirdi
- mitigasyon bu tek örnek için işe yaramadı (görünüşe göre bu belirli
çalıştırma bağlamında "Unk" hatası KALICI/deterministik, izole testte
gözlemlenen "geçici" davranışın aksine). Kullanıcı bunu kabul edilebilir
hata payı içinde saydı ("o zaman bunu boş geçelim. hata payımız olsun") ve
bu tek örnek için ek bir düzeltme (ör. kelimeyi özel olarak sabit kodlamak)
YAPILMADI - genel _gecerli_parseleri_ayikla()/_analiz_getir() düzeltmesi
zeyrek'in "Unk" döndürdüğü BAŞKA kelimeler için hâlâ geçerli bir güvenlik
ağı olduğu için yerinde bırakıldı.

ÖNCELİK K (2026-09-27, 97618b0f-sonuc4.xlsx, kullanıcıyla birlikte 14
GERÇEK örneğin TAMAMININ elle/tek tek incelenmesi) - "_ortak_onek_sonek_
dagit" KURALI KALICI OLARAK DEVRE DIŞI BIRAKILDI (KULLANICI KARARI)
--------------------------------------------------------------------------
ÖNCELİK I'nin sonunda açık bırakılan madde ("_ortak_onek_sonek_dagit,
GERÇEK verideki 14 örneğin 13'ünde/%93 yanlış sonuç üretiyor") bu turda
kapatıldı. Kullanıcı, kuralın tetiklendiği 14 gerçek örneğin HER BİRİNİ
sonuc4.xlsx dosyasından bizzat bulup kendi dilbilgisi bilgisiyle
değerlendirdi (ben Sıra No/Cümle No verip o baktı, sonra bulgusunu bana
anlattı). Sonuç: 14 örneğin sadece 2'si doğruydu, 12'si (%86) YANLIŞ/garip
çıktı üretiyordu - ama bu 12 yanlışın hepsi AYNI nedenden değil, ÜÇ FARKLI
dilbilgisel nedenden kaynaklanıyordu:
  (a) TERİM1 aslında BAĞIMSIZ/TAM bir isim öbeği, SONEK ile hiçbir gerçek
      tamlama ilişkisi yok - örn. "Çok güzel bir otel ve mükemmel hizmet."
      (kullanıcı: "bu hatalı. ve den sonra sıfat ve hizmet burada
      vurgulanan durum. yüklem değil... bu tip durumlarda olduğu gibi
      ikiye ayırmamız yeterli") ve "Gerçekten güler yüzlü personel ve
      güzel tesisler..." (kullanıcı: "ilk iki cümle problemli çünkü
      tesisleri dağıtmış, tesisleri neden dağıttı bu isim").
  (b) SONEK, hâl eki (ör. yönelme -e/-a) GEREKTİRİYOR ve Türkçe'de bağlaçlı
      yapılarda bu hâl eki sadece SON isme yazılıp öncekilerden düşürülüyor
      - örn. "Olağanüstü hizmet ve konuma sahip..." ("sahip" yönelme
      ister; "hizmet" kendi "-e" ekini taşımıyor çünkü bağlaçta düşmüş;
      "sahip"i çıplak "hizmet"e de kopyalamak "Olağanüstü hizmet sahip."
      gibi dilbilgisel olarak bozuk bir cümle üretiyor) (kullanıcı:
      "hizmetin yüklem olmadığını sisteme yada zeyreğe nasıl
      anlatabiliriz?").
  (c) Kalıp aslında paylaşılan bir SONEK değil, paylaşılan bir ÖZNE +
      iki yüklem - örn. "Konumu gereği de mutluluk verici Sahili
      akşamları sessiz, ve huzur verici." (doğru okuma: "Sahili
      akşamları" = paylaşılan özne, "sessiz"/"huzur verici" = iki ayrı
      yüklem) - AYRICA bu örnekte sol içinde VİRGÜL var ve
      _ortak_onek_sonek_dagit, kardeş fonksiyonu
      _paylasilan_ozne_ileri_dagit'in sahip olduğu virgül-güvenlik
      korumasına sahip DEĞİL (kullanıcı: "bazılarında iyi çalışmış
      bazılarında çalışmamış").
Sadece 2 doğru örnek: "Agnes Agnieszka harika bir su aerobiği ve fitness
eğitmeni." ve "Plajdaki çadırlarda ücretsiz minibar ve kasa mevcut."
(kullanıcı: "bunlar düzelmiş, yorum yapma" / "bu gayet güzel çalışmış").
Bu üç farklı kök neden basit bir POS/morfoloji kontrolüyle güvenilir
biçimde ayırt edilemediği (denenen bir hipotez - SONEK'te iyelik/P3sg eki
arama - de yetersiz kaldı: "mevcut" örneği hiç iyelik eki olmadan zaten
doğru çalışıyordu, "sahip" örneği ise TAMAMEN FARKLI bir nedenle
[hâl-eki-düşmesi] bozuktu) için, kullanıcı iki seçenek arasında karar
verdi: (1) her alt-durum için ayrı güvenlik kontrolü eklemek (riskli, yeni
örneklerde yine kaçırma ihtimali yüksek) vs (2) kuralı TAMAMEN devre dışı
bırakıp sade "ve"den ikiye bölme davranışına düşmek. Kullanıcının kararı,
kendi ifadesiyle: "Bu noktada iki yol var: ... kesinlikle Agnes'i gözden
çıkarıp daha genel bir düzeltme yapmalıyız."
Çözüm: _ortak_onek_sonek_dagit ARTIK _ve_ile_bol() içinden HİÇ
ÇAĞRILMIYOR - fonksiyon tanımı geçmiş referans/belgeleme amacıyla dosyada
duruyor ama devre dışı. Bu durumda artık doğrudan zaten var olan daha
güvenli "yüklemsiz iki farklı öbek" (sade 've'den ikiye bölme) davranışına
düşülüyor. Sonuç: nadir doğru vakalar (Agnes, minibar/kasa) artık YANLIŞ
bölünüyor (basit ikiye bölme, tamlama tamamlanmıyor) ama ÇOK DAHA FAZLA
sayıdaki yanlış/garip vaka artık zararsız/basit bir bölünmeye dönüşüyor.
TEST 46 bu bilinçli feda edilen vakayı, TEST 46B ise düzelen bir yanlış
vakayı ("otel"/"hizmet" örneği) doğruluyor.
"""

import contextlib
import io
import json
import os
import re
import sys
import time
from pathlib import Path

from openpyxl import Workbook, load_workbook


# =====================================================================
# YAPILANDIRMA - kullanım senaryonuza göre bu üç satırı düzenleyin.
# =====================================================================

# KULLANICI TALEBİ (2026-09-27) - "giriş sayfamı değiştir, sana sonuc3.xlsx,
# çıktı olarak sonuc4.xlsx olsun": pipeline artık boyutayirma.xlsx yerine
# sonuc3.xlsx dosyasını GİRDİ olarak okuyor - çıktı dosya adı (sonuc4.xlsx)
# değişmedi.
KAYNAK_DOSYASI = r"C:\absa\seg\sonuc3.xlsx"
CIKTI_DOSYASI = r"C:\absa\seg\sonuc4.xlsx"

# KULLANICI TALEBİ (2026-09-27) - "exceldeki satır sınırlamalarına dikkat
# et, yan sayfa açsın ve devam etsin, uzun bir süre açacaktır bu
# çalıştırma": Excel'in .xlsx formatında sayfa başına satır limiti
# 1.048.576 (başlık satırı dahil). Yeni "dev noktasız cümle" kuralı bazı
# satırları 15-20+ parçaya kadar bölebildiği için (bkz. ÖNCELİK L), TAM
# veri setinde (sonuc3.xlsx, uzun sürecek tam çalıştırma) üretilen TOPLAM
# satır sayısı bu limite yaklaşabilir/hatta aşabilir - limit aşılırsa
# openpyxl hata verip TÜM çıktıyı kaybettirir. GÜVENLİK PAYIYLA daha düşük
# tutulan bu eşiğe ulaşılınca, çıktı workbook'unda YENİ bir sayfa (aynı
# başlık satırıyla) otomatik açılıp yazmaya oradan devam ediliyor - veri
# KESİLMİYOR/KAYBOLMUYOR, sadece birden fazla sayfaya yayılıyor (bkz.
# main() içindeki _cikti_satirini_yaz()).
EXCEL_SATIR_LIMITI = 1_000_000

# KULLANICI TALEBİ (2026-09-27) - "bu şekilde kaldı, ilerlemeyi
# göstermedin mi mesela 5k gibi, yoksa hatam mı var?": tam veri setinde
# (sonuc3.xlsx) satır satır zeyrek analizi yapıldığı için konsol UZUN
# SÜRE hiçbir çıktı vermeden bekletebiliyordu - kullanıcı script'in
# donduğunu mu sandığını anlayamıyordu. ILERLEME_ARALIGI her bu kadar
# satırda bir "[İLERLEME] ... %XX ... tahmini kalan süre" satırı
# yazdırıyor (kullanıcının önerdiği "5k" örneğiyle aynı büyüklükte).
ILERLEME_ARALIGI = 1_000

# ARA_KAYIT_ARALIGI (2026-09-27'de eklendi, 2026-09-28'de KULLANICI
# TALEBİYLE DEVRE DIŞI BIRAKILDI): "bana yeni bir versiyon ver, nereden
# kaldığını söylesin ama artık ara ara kaydetmesin, sonunda kaydetsin, bu
# şekilde çok yavaş oluyor" - ölçümle doğrulandı ki openpyxl'in normal
# modunda HER ara-kayıt, o ana kadarki TÜM dosyayı sıfırdan yeniden
# yazıyor (200 bin satırda ~6.7 saniyeye kadar çıkan, veri büyüdükçe
# ORANTILI BÜYÜYEN bir maliyet). Kullanıcıya "hızlı parça-dosya kaydı
# (güvenlik + hız bir arada)" ile "sadece sonunda kaydet, ara-kayıt hiç
# yok" arasında AÇIKÇA seçim sorduk - kullanıcı BİLİNÇLİ olarak ikincisini
# seçti, güvenlik ağını (kesinti olursa o ana kadarki veri kaybı riski)
# kabul ederek. Bu sabit artık main() içinde HİÇBİR YERDE kullanılmıyor -
# ileride periyodik kayıt yeniden istenirse diye SADECE referans olarak
# bırakıldı.
ARA_KAYIT_ARALIGI = 20_000

# KULLANICI TALEBİ (2026-09-28) - "uzun süreceği için bilgisayarın
# kapanmasını göze alamam, ara kayıt yapması gayet mantıklı... programı
# kaldığı satırdan mı başlatayım diye bir soru sorsan, satırı seçersem
# sonuc4.xlsx'in belirttiğim satırdan sonrasına hiç dokunmasan olur mu?":
# DEVAM ETME (RESUME) ÖZELLİĞİ - kaç kaynak satırın işlendiği bu küçük
# JSON dosyasına yazılır. NOT (2026-09-28 güncellemesi): periyodik
# ara-kayıt kaldırıldığı için (yukarıdaki ARA_KAYIT_ARALIGI notuna bakın)
# bu dosya artık SADECE bir çalıştırma BAŞARIYLA TAMAMLANIP normal şekilde
# bittiğinde yazılıyor/güncelleniyor - yani devam etme artık ancak TAMAMEN
# BİTMİŞ bir çalıştırmadan sonra (ör. kasıtlı olarak belirli bir noktadan
# yeniden işletmek istendiğinde) ya da kullanıcının ELLE gireceği bir
# sayıyla anlamlı; YARIDA KESİLEN (çökme/Ctrl+C/elektrik kesintisi) bir
# çalıştırmadan artık OTOMATİK devam noktası KALMAZ. Script başlarken
# çıktı dosyası zaten varsa kullanıcıya SORUYOR: baştan mı başlasın
# (üzerine yazar), kayıtlı noktadan mı devam etsin, yoksa kullanıcı ELLE
# bir kaynak satır sayısı mı girecek. Devam modunda daha önce YAZILMIŞ
# satırlara HİÇ dokunulmuyor - sadece o kadar kaynak satır (zeyrek'e hiç
# sorulmadan, hızlıca) atlanıp kaldığı yerden yeni satırlar EKLENİYOR. İş
# tamamen bitince bu dosya silinir (tekrar "devam" sorusu çıkmasın diye).
ILERLEME_DOSYASI = str(Path(CIKTI_DOSYASI).with_suffix(".ilerleme.json"))

# KULLANICI KARARI (2026-09-27, ÖNCELİK B canlı veri testi sonrası):
# hafif/destek fiil (kalıp) güvenlik kilidi artık boyut_atama.py'nin AYNI
# sözlük dosyasını (SADECE VERİ olarak - eşleştirme/boyut atama MANTIĞI
# kopyalanmadı, ayrı script kalmaya devam ediyor) okuyor - bkz. aşağıdaki
# sozluk_kalip_bigramlarini_yukle() ve modül docstring'indeki gerekçe.
SOZLUK_DOSYASI = r"C:\absa\seg\sozlukler.xlsx"


# =====================================================================
# SÜTUN ADLARI (debug_c_13.py çıktısının GERÇEK şeması - 2026-09-26
# tarihinde c0acd497-testboyut.xlsx üzerinde doğrulandı)
# =====================================================================

SUTUN_CUMLE_NO = ["Cümle No", "Cumle No", "Cumle_No"]
SUTUN_BAGLAC_ALT_CUMLE = ["Bağlaç Alt Cümle", "Baglac Alt Cumle"]
SUTUN_ALT_CUMLE_NO = ["Alt Cümle No", "Alt Cumle No"]
SUTUN_TOPLAM_ALT_CUMLE = ["Toplam Alt Cümle", "Toplam Alt Cumle"]
BOLME_NOTU_BASLIGI = "Bölme Notu"

# KULLANICI KARARI (2026-09-26): "cümle ayırma" (bu script) ile "boyut
# ayırma" (boyut_atama.py) BİLİNÇLİ OLARAK ayrı iki aşama - bu script boyut
# ATAMA mantığıyla (SABİT/DEĞİŞKEN ayrımı, zeyrek-lemma çapraz eşleştirme,
# öncelik sıralaması vb.) hiç ilgilenmiyor ve boyut sütunlarını asla
# doldurmuyor (bkz. modül docstring). [GÜNCELLEME 2026-09-27: script artık
# AYNI sözlük dosyasını dar bir amaçla - sadece hafif fiil/kalıp güvenlik
# kilidi için çok-kelimeli kalıpları okumak amacıyla - açıyor; bu, boyut
# ATAMA mantığını KOPYALAMIYOR, sadece VERİYİ paylaşıyor, bkz.
# sozluk_kalip_bigramlarini_yukle().] Kullanıcının elindeki girdi dosyası
# (boyutayirma.xlsx) daha önce ZATEN boyut_atama.py'den
# geçmiş olduğu için 7 boyut sütunu + İncelenecek + Teşhis DOLU geliyor -
# ama bir fragman bölündüğünde bu değerler ARTIK GEÇERSİZ (eski/bölünmemiş
# metne ait), her yeni alt-cümle için boyut ayırma zaten SONRAKİ aşamada
# (bu script'ten SONRA tekrar boyut_atama.py çalıştırılarak) YENİDEN
# yapılacak. Kullanıcı talimatı: "boyut kısmını sessize al çıkar" - yani bu
# sütunlar çıktıda BOŞ bırakılır (satır bölünsün ya da bölünmesin fark
# etmez - tutarlılık için HER satırda), böylece çıktı dosyası sadece "temiz
# bölünmüş cümle" verisi taşır, bir sonraki boyut_atama.py çalıştırması bu
# sütunları sıfırdan dolduracak. Girdide bu sütunlardan biri yoksa (zaten
# boyut_atama.py'den GEÇMEMİŞ, ham debug_c_13.py çıktısıysa) sorun değil -
# find_column None döner, o sütun için hiçbir şey yapılmaz.
SUTUN_BOYUT_ADLARI = [
    "Personel", "üzret", "temizlik", "odakonforu", "rekreasyon",
    "yiyecek içecek", "otel genel",
]
SUTUN_INCELENECEK = ["İncelenecek", "Incelenecek"]
SUTUN_TESHIS = ["Teşhis", "Teshis"]


def find_column(headers, adaylar):
    """Başlık listesinde, verilen aday isimlerden (büyük/küçük harf ve
    boşluk duyarsız) ilk eşleşenin index'ini döner, yoksa None."""
    norm = lambda s: re.sub(r"\s+", "", str(s or "")).casefold()
    hedefler = {norm(a) for a in adaylar}
    for i, h in enumerate(headers):
        if norm(h) in hedefler:
            return i
    return None


# =====================================================================
# ZEYREK İLE YÜKLEM TESPİTİ
# =====================================================================

SONUC_BAGLACLARI = ["bu nedenle", "bu yüzden", "bu sebeple"]
VARLIK_YOKLUK_KELIMELERI = {"var", "yok"}

# GERÇEK VERİ BULGUSU (1a5e8e62-sonuc4.xlsx ve 5b6c4ca7-sonuc4.xlsx,
# kullanıcının "Yorum" sütunu, ÖNCELİK H, 2026-09-27) - "_liste_ortak_
# yuklem_dagit HİÇ TETİKLENMİYOR" araştırması: bu kural, dağıtılacak
# terimlerin HİÇBİRİNİN kendi başına bir yüklem İÇERMEMESİNİ şart koşuyor
# - ama bazı çok yaygın, DEYİMSEL sıfat/katılımcı (participle) kullanımları,
# "geç"/"fiyatlar"/"eğer" ile AYNI ailede bir eşseslilik yüzünden yanlışlıkla
# GERÇEK bir yüklem sanılıyor, kuralı gereksiz yere devre dışı bırakıyor:
#   - "Çok güler yüzlü hizmet, temiz ama sade odalar ve kahvaltı..." ->
#     kural tetiklenmedi, eski "ortak sondaki yüklem kopyalandı" kuralı
#     yanlış bir sonuç üretti. Kullanıcı notu: "...ayrı cümleler olmasını
#     beklerdim." Kök neden: "güler" ("güler yüzlü" = güleryüzlü/samimi,
#     otel yorumlarında son derece yaygın bir personel tabiri) zeyrek'e
#     göre AYNI ZAMANDA "gülmek" fiilinin geniş zaman 3. tekil çekimiyle
#     ("gül-er") eşsesli - "eğer"/"geç" ile BİREBİR AYNI kalıp (rakip bir
#     NOUN okuması olmadığı için mevcut a3sg_riskli/duz_isim_var koruması
#     bunu YAKALAMIYOR).
#   - "Odalar her zaman temiz, havuz mükemmel ve herkese yetecek kadar
#     şezlong var." -> kural tetiklenmedi, aynı şekilde yanlış bir kopyalama
#     oldu. Kullanıcı notu: "...şeklinde ayırmasını beklerdim." Kök neden:
#     "yetecek" ("yetecek kadar" = "enough to/as much as suffices", çok
#     yaygın bir deyim) zeyrek'e göre AYNI ZAMANDA "yetmek" fiilinin gelecek
#     zaman 3. tekil çekimiyle ("yet-ecek") eşsesli - katılımcı/sıfat-fiil
#     kullanımı, çekimli/bağımsız bir yüklem DEĞİL.
# Bu iki kelime, otel yorumu bağlamında neredeyse HER ZAMAN bu deyimsel
# (yüklem OLMAYAN) anlamda kullanıldığı için - "fiyatlar"/"değil" gibi genel
# bir morfolojik ayırt edici bulmak yerine (bu ikisinin ayırt edicisi güvenilir
# değil) - "geç" (Imp filtresi) ve "eğer" ile AYNI pragmatik yaklaşım
# izleniyor: kapalı/dar bir yüzey-biçim listesiyle, bu kelimeler yuklem_mi()
# içinde HİÇBİR ZAMAN gerçek bir yüklem sayılmıyor.
#
# GERÇEK VERİ BULGUSU (cd20f901-sonuc4.xlsx, ÖNCELİK L devamı, 2026-09-27,
# kullanıcı talebi: "burada sadece eğer'i yine yüklem almış, tek koymuş -
# bu eğer'i özel bir fonksiyonla yüklem olmadığını anlatalım, bölmesin") -
# YENİ dev noktasız cümle kuralı (_dev_noktasiz_cumle_bol), ÖNCELİK G'deki
# kosullu_mu ileri-bakma korumasını KASITLI OLARAK kullanmadığı için (bkz.
# ÖNCELİK L, kullanıcı kararı: "hiçbir kuralımıza tabi olmayacak"), "eğer"
# ("eğmek" fiilinin geniş zaman 3. tekil çekimiyle, "eğ-er", eşsesli) o
# dalda YENİDEN tek başına anlamsız bir parça olarak kesiliyordu - ör.
# "...Tek önerim eğer havuzu daha çok kullanmak istiyorsanız..." ->
# "...Tek önerim." + "Eğer." (!) + "Havuzu daha çok kullanmak
# istiyorsanız." ÇÖZÜM: ÖNCELİK G'deki gibi dar bir ileri-bakma mekanizması
# eklemek yerine (yeni kuralın KASITLI basitliğini bozardı), "eğer" de
# AYNI pragmatik kapalı-liste yaklaşımıyla buraya eklendi - "eğer" artık
# yuklem_mi() içinde HİÇBİR YERDE (ne eski ne yeni kuralda) gerçek bir
# yüklem sayılmıyor. "eğer" bağlaç kullanımı otel yorumlarında neredeyse
# %100 baskın olduğu için (gerçek "eğmek" fiili anlamında kullanımı bu
# bağlamda pratikte hiç görülmüyor), bu güvenli bir dışlama - ayrıca eski
# ÖNCELİK G'deki ileri-bakma korumasının kendisi de aslında EKSİKTİ (fragman
# içinde "eğer"den SONRA gerçek bir koşul yüklemi hiç gelmezse o koruma
# devreye girmiyordu, "eğer" yine yanlışlıkla kesilebiliyordu) - bu yüzden
# bu değişiklik eski kuralı da dolaylı olarak sağlamlaştırıyor.
SIFAT_FIIL_HOMOGRAF_TUZAKLARI = {"güler", "yetecek", "eğer"}

# GERÇEK VERİ BULGUSU (938c2c5a-sonuc4.xlsx, V16 çıktısının kullanıcı
# tarafından çalıştırılmış GERÇEK sonucu üzerinde 19 "ve: paylaşılan özne
# ileri dağıtıldı" örneğinin TAMAMININ tek tek incelenmesi, ÖNCELİK I,
# 2026-09-27) - kullanıcı talebi: "güler isminin hemen halledelim". 19
# örnekten 8'i BOZUK çıktı üretiyordu, hepsi AYNI kalıpta: "... güler
# yüzlü ve ..." Örnek: "Her zaman güler yüzlü ve ulaşılabilirlerdi." ->
# YANLIŞ "Her zaman güler yüzlü." + "Her zaman güler ulaşılabilirlerdi."
# (özne "güler"i de içeriyor, "yüzlü" ikinci parçada tamamen kayboluyor -
# doğrusu "Her zaman güler yüzlü." + "Her zaman ulaşılabilirlerdi." olmalı).
# Kök neden: SIFAT_FIIL_HOMOGRAF_TUZAKLARI, "güler"i yuklem_mi() içinde
# zaten dışlıyor (bkz. ÖNCELİK H) ama _paylasilan_ozne_ileri_dagit
# özne/yüklem1 SINIRINI yuklem_mi DEĞİL isim_mi ile buluyor (bkz. o
# fonksiyonun yorumu) - ve GERÇEK zeyrek'e göre "güler" AYRICA rakip bir
# İSİM okumasına da sahip (büyük olasılıkla çok yaygın bir Türk kadın
# ismi olan "Güler" özel ismiyle eşsesli bir Proper-Noun okuması). Bu
# yüzden isim_mi("güler") YANLIŞLIKLA True dönüyor, sınır-tarama algoritması
# "zaman"a (gerçek isim) değil "güler"e (yanlış isim) varır varmaz duruyor,
# özneyi bir kelime ERKEN kesiyor ve "yüzlü"yü YÜKLEM1'in dışında bırakıyor.
# Çözüm aynı pragmatik/kapalı-liste yaklaşımı: "güler" isim_mi() içinde de
# HİÇBİR ZAMAN gerçek bir isim/özel isim sınırı sayılmıyor - yuklem_mi'den
# AYRI bir amaca hizmet ettiği için ayrı bir sabitle tutuluyor (aynı kelime
# iki farklı fonksiyonda iki farklı sebeple engellenmiş oluyor).
OZEL_ISIM_HOMOGRAF_TUZAKLARI = {"güler"}

# KULLANICI BULGUSU (2026-09-27): Türkçe ek-fiil ("imek" - to be) bazen
# kelimeye YAPIŞIK ("harikaydı"), bazen AYRI bir kelime olarak yazılır
# ("harika idi") - ikisi de AYNI anlama gelir ama AYRI yazıldığında tek
# başına (önündeki içerik kelimesi olmadan) anlamsızdır. Kapalı/sınırlı bir
# ek listesi olduğu için (Türkçenin ek-fiil çekim paradigması) genel bir
# kural olarak güvenle listelenebilir - bkz. _ve_ile_bol.
DETACHED_EKFIIL_KELIMELERI = {
    "idi", "idim", "idin", "idik", "idiniz", "idiler",
    "imiş", "imişim", "imişsin", "imişiz", "imişsiniz", "imişler",
    "ise", "isem", "isen", "isek", "iseniz", "iseler",
}

# GERÇEK VERİ BULGUSU (45e47ff7-sonuc4.xlsx, 2026-09-27, ÖNCELİK C):
# "ortak sondaki yüklem" kopyalama kuralı, sondaki yüklem çıplak bir
# "değil" (ya da çekimli hâli) olduğunda CİDDİ anlam tersine dönmelerine
# yol açıyor - çünkü "değil" SADECE kendi hemen önündeki öğeyi olumsuzlar,
# rastgele SOL tarafa kopyalanamaz. İki somut gerçek örnek:
#   "Odalar biraz eski ve en iyisi değil." -> (eski) "Odalar biraz eski
#   değil." + "En iyisi değil." - oysa "biraz eski" doğruydu, olumsuzlanmamıştı!
#   "...bu Türkiye'deki ilk tatilim ve hiç de olumlu değil!" -> (eski)
#   "Bu Türkiye'deki ilk tatilim değil!" - anlamı TAM TERSİNE çevirdi (bu
#   ONUN ilk tatiliydi, "değil" oraya hiç ait değildi).
# KÖK NEDEN: "biraz eski"/"bu ... tatilim" gibi sıfat/isim+iyelik EK-siz
# (çekimsiz) yüklemler zeyrek tarafından yüklem olarak TANINMIYOR (Türkçenin
# 3. tekil şahısta ek almayan sıfır-kopula yüklemi - "Odalar eski." = "The
# rooms are old." - hiçbir morfolojik iz bırakmıyor), bu yüzden algoritma
# solda yüklem YOK sanıp sondaki "değil"i paylaşılan/kopyalanabilir bir
# yüklem zannediyor. BU, HAFIF_FIIL_YUZEY_FORMLARI ile AYNI güvenlik
# felsefesiyle çözüldü: sondaki kelime çıplak "değil" (ya da ek-fiilli
# çekimi) ise VE sözlükte bunu genişleten kayıtlı bir kalıp yoksa, kopyalama
# HİÇ TETİKLENMEZ - fragman bölünmeden bırakılır (ŞÜPHELİ/manuel incelemeye
# düşer). NOT/BİLİNEN SINIR: bu, "Yemekler taze ve lezzetli değil." gibi
# GERÇEKTEN HER İKİ tarafın da olumsuzlandığı (kasıtlı ortak olumsuzlama)
# nadir durumlarda doğru bölmeyi de feda eder - ama "değil"in kapsamı
# (sadece son öğe mi, yoksa TÜM "ve" zinciri mi) saf sözdizimsel/morfolojik
# bilgiyle GÜVENİLİR şekilde ayırt edilemediği için, kullanıcının kabul
# ettiği "yanlış tahmin etmektense bölünmeden bırak" ilkesi gereği güvenli
# taraf seçildi.
DEGIL_YUZEY_FORMLARI = {
    "değil",
    "değilim", "değilsin", "değildir", "değiliz", "değilsiniz", "değiller",
    "değildi", "değildim", "değildin", "değildik", "değildiniz", "değildiler",
    "değilmiş", "değilmişim", "değilmişsin", "değilmişiz", "değilmişsiniz",
    "değilmişler",
    "değilse", "değilsem", "değilsen", "değilsek", "değilseniz", "değilseler",
}

# GERÇEK VERİ BULGUSU (f34b4241-sonuc4.xlsx, 2026-09-27, ÖNCELİK B canlı
# testi): "ortak sondaki yüklem" hem tek-kopya hem liste-dağıtım kuralında,
# sondaki yüklem aslında bir HAFİF/DESTEK FİİL ("teşekkür ediyoruz", "hayran
# kaldık", "karar verdim", "keyif aldım", "teşekkürlerimi sunuyorum", "fark
# edeceksiniz", "tatil yaptık" gibi isim+yardımcı fiil KALIBI) olduğunda,
# kalıbın İSİM kısmı (teşekkür/hayran/karar/keyif/fark/tatil) yanlışlıkla
# SADECE en sona en yakın terime yapışıp kalıyor, geri kalan terimlere ise
# anlamsız/çıplak yardımcı fiil ("ediyoruz", "kaldık"...) dağıtılıyor (ör.
# "[isim] bey ediyoruz.", "[isim] bey ediyoruz." ... "[isim] beye teşekkür
# ediyoruz." - ilk üçü anlamsız). KÖK NEDEN morfolojik değil, SÖZCÜKSEL: bu
# kalıpları ayırt etmek bir kalıp/sözlük bilgisi gerektirir - ki bu bilinçli
# olarak boyut_atama.py'nin sözlük aşamasına bırakılmıştı (bkz. modül
# docstring'i). O sözlüğe bu kalıpları eklemek SORUNU ÇÖZMEZ: sözlük
# eşleştirmesi boyut_atama.py'de, yani bu script ZATEN (yanlış) böldükten
# SONRA çalışıyor - "teşekkür" kelimesi hangi fragmana düştüyse düşsün,
# diğer fragmanlardan SİLİNMİŞ durumda; sözlükte kalıp olsa bile kayıp
# kelimeyi geri getiremez. Kullanıcı onayıyla (2026-09-27) alınan ÖNLEM:
# sondaki yüklem bu KAPALI/dar yüzey-biçim listesindeyse, ilgili liste/ve
# dağıtım kuralı HİÇ TETİKLENMEZ - fragman bölünmeden bırakılır (daha güvenli
# ama daha düşük kapsamlı bir tarafta kalınır; kalıp/destek fiil ayrımının
# TAM çözümü ayrı, sonraki bir aşamada (ÖNCELİK A) ele alınacak).
    # GENİŞLETME (4f3f47b9-sonuc4.xlsx, 2026-09-27): önceki liste sadece
    # 1. tekil/çoğul çekimleri kapsıyordu - aynı (zaten onaylanmış) köklerin
    # 3. tekil/çoğul çekimleri eksikti ve GERÇEK VERİDE bir kaçağa yol açtı:
    # "Restoranlarda sunuyor." / "Plajda sunuyor." / "...personel birinci
    # sınıf hizmet sunuyor." ("hizmet sunmak" kalıbının "hizmet" kısmı yine
    # kaybolmuş - "sunuyorum/sunuyoruz" listede vardı ama "sunuyor" yoktu).
    # Bu YÜZDEN aynı (halihazırda güvenli kabul edilmiş) kökler için 3.
    # tekil/çoğul (geniş/şimdiki/di'li geçmiş/gelecek) çekimleri de eklendi -
    # YENİ bir kök DEĞİL, var olan köklerin eksik çekim biçimleri.
HAFIF_FIIL_YUZEY_FORMLARI = {
    # etmek
    "ederim", "ederiz", "eder", "ederler",
    "ediyorum", "ediyoruz", "ediyor", "ediyorlar",
    "ettim", "ettik", "etti", "ettiler",
    "edeceğim", "edeceğiz", "edeceksin", "edeceksiniz", "edecek", "edecekler",
    # yapmak
    "yaparım", "yaparız", "yapar", "yaparlar",
    "yapıyorum", "yapıyoruz", "yapıyor", "yapıyorlar",
    "yaptım", "yaptık", "yaptı", "yaptılar",
    "yapacağım", "yapacağız", "yapacak", "yapacaklar",
    # vermek
    "veririm", "veririz", "verir", "verirler",
    "veriyorum", "veriyoruz", "veriyor", "veriyorlar",
    "verdim", "verdik", "verdi", "verdiler",
    "vereceğim", "vereceğiz", "verecek", "verecekler",
    # kalmak (hayran/memnun kalmak vb.)
    "kalırım", "kalırız", "kalır", "kalırlar",
    "kalıyorum", "kalıyoruz", "kalıyor", "kalıyorlar",
    "kaldım", "kaldık", "kaldı", "kaldılar",
    "kalacağım", "kalacağız", "kalacak", "kalacaklar",
    # çıkarmak (iyi/kötü bir iş çıkarmak vb.)
    "çıkarırım", "çıkarırız", "çıkarır", "çıkarırlar",
    "çıkarıyorum", "çıkarıyoruz", "çıkarıyor", "çıkarıyorlar",
    "çıkardım", "çıkardık", "çıkardı", "çıkardılar",
    "çıkaracağım", "çıkaracağız", "çıkaracak", "çıkaracaklar",
    # sunmak (hizmet/teşekkür sunmak vb.)
    "sunarım", "sunarız", "sunar", "sunarlar",
    "sunuyorum", "sunuyoruz", "sunuyor", "sunuyorlar",
    "sundum", "sunduk", "sundu", "sundular",
    "sunacağım", "sunacağız", "sunacak", "sunacaklar",
    # almak (keyif almak vb.)
    "alırım", "alırız", "alır", "alırlar",
    "alıyorum", "alıyoruz", "alıyor", "alıyorlar",
    "aldım", "aldık", "aldı", "aldılar",
    "alacağım", "alacağız", "alacak", "alacaklar",
    # istemek (teşekkür etmek istemek vb.)
    "isterim", "isteriz", "ister", "isterler",
    "istiyorum", "istiyoruz", "istiyor", "istiyorlar",
    "istedim", "istedik", "istedi", "istediler",
    "isteyeceğim", "isteyeceğiz", "isteyecek", "isteyecekler",
    # göstermek (ilgi göstermek vb.)
    "gösteririm", "gösteririz", "gösterir", "gösterirler",
    "gösteriyorum", "gösteriyoruz", "gösteriyor", "gösteriyorlar",
    "gösterdim", "gösterdik", "gösterdi", "gösterdiler",
    "göstereceğim", "göstereceğiz", "gösterecek", "gösterecekler",
    # hissetmek (fark hissetmek vb.)
    "hissederim", "hissederiz", "hisseder", "hissederler",
    "hissediyorum", "hissediyoruz", "hissediyor", "hissediyorlar",
    "hissettim", "hissettik", "hissetti", "hissettiler",
    "hissedeceğim", "hissedeceğiz", "hissedecek", "hissedecekler",
}


def _sessiz_analiz(analyzer, kelime):
    """KULLANICI İSTEĞİ (2026-09-26): zeyrek kütüphanesinin kendi iç
    ayrıştırma adımlarını ekrana basması ("APPENDING RESULT: <...>" gibi
    satırlarca çıktı - her analyze() çağrısında, yani binlerce satırlık bir
    dosyada EKRANI TAMAMEN doldurabilir) İSTENMİYOR. Bu çıktı zeyrek'in
    kendi print() çağrılarından geliyor (Python logging modülü değil - bu
    yüzden logging seviyesini değiştirmek işe yaramaz), o yüzden tek genel
    ve güvenilir çözüm: analyze() çağrısı sırasında stdout/stderr'i geçici
    olarak yutmak. Bizim KENDİ ilerleme/özet mesajlarımız (print ile
    yazılanlar) bu sarmalayıcının DIŞINDA kaldığı için ekranda görünmeye
    devam eder - sadece zeyrek'in kendi iç çıktısı bastırılır."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return analyzer.analyze(kelime)


def _gecerli_parseleri_ayikla(parses):
    """GERÇEK VERİ BULGUSU (74909c08/e74a5514-sonuc4.xlsx, ÖNCELİK I devamı,
    2026-09-27) - "edeceklerse" (gelecek+çoğul+koşul) TANI ARAŞTIRMASI:
    kullanıcının kendi izole testinde zeyrek bu kelimeyi doğru analiz edip
    gerçek 'Cond' morfemi içeren okumalar veriyordu, ama GERÇEK/uzun
    çalıştırmada (binlerce farklı kelime art arda analiz edildikten sonra)
    AYNI kelime için zeyrek bazen pes edip özel bir "Unk" (bilinmeyen)
    sahte-parse döndürüyor: Parse(word=..., lemma='Unk', pos='Unk',
    morphemes='Unk', ...) - yani zeyrek'in KENDİ İÇ durumu/FST arama
    derinliği, özellikle bu kadar çok-morfemli/nadir çekimlerde, uzun
    çalıştırmalarda TUTARSIZ davranabiliyor (kök neden zeyrek kütüphanesinde,
    bizim kod mantığımızda değil - izole/taze bir analyzer'da SORUNSUZ
    çalıştığı doğrulandı).

    Bu "Unk" sahte-parse'ı ELENMEDEN bırakmak TEHLİKELİ: yuklem_mi/isim_mi/
    kosullu_mu'nun HER BİRİ "pos böyle DEĞİLSE" mantığıyla çalışıyor
    (ör. "pos != 'Verb' ise atla") - "Unk" da bu POS testlerinin HEPSİNDEN
    "geçer" (yani "Verb değil", "Noun değil" sayılır), bu da metodun "hiç
    analiz yok, temkinli/varsayılan davran" yoluna DEĞİL, "analiz VAR ama
    bu POS/morfem değil" yoluna yanlışlıkla düşmesine neden olur - isim_mi
    için bu ÖZELLİKLE riskli, çünkü "analiz yok" durumunda TEMKİNLİ True
    varsayılıyor, ama "Unk tek parse" durumunda yanlışlıkla False'a düşer.
    Çözüm: analiz'den gelen parse listesinden "Unk" (pos=='Unk' ya da
    lemma=='Unk') olanları HEMEN eleyip, geriye kalan (varsa GERÇEK) parse'
    larla devam et - hiç GERÇEK parse kalmazsa, her metodun KENDİ "analiz
    yok" varsayılan davranışı devreye girer (bu zaten her metod için ayrı
    ayrı düşünülmüş, güvenli bir davranış)."""
    return [
        p for p in (parses or [])
        if getattr(p, "pos", None) != "Unk" and getattr(p, "lemma", None) != "Unk"
    ]


def _analiz_getir(analyzer, kelime, deneme_sayisi=3):
    """_sessiz_analiz'i çağırır, ama GERÇEK VERİ BULGUSU (ÖNCELİK I devamı,
    2026-09-27) yüzünden TEK SEFERLİK bir çağrıyla YETİNMEZ: "edeceklerse"
    örneğinde görüldüğü gibi, zeyrek UZUN çalıştırmada bir kelime için
    "Unk" (bilinmeyen/pes) sahte-parse dönebiliyor, ama AYNI kelime İZOLE/
    taze bir çağrıda (kullanıcının kendi testinde doğrulandığı gibi)
    SORUNSUZ analiz ediliyor - yani bu TUTARSIZLIK muhtemelen GEÇİCİ
    (zeyrek'in kendi iç durumuna bağlı). Bu yüzden: sonuç SADECE "Unk"
    parse'lardan oluşuyorsa (gerçek/kullanılabilir bir parse YOKSA), aynı
    kelimeyi birkaç kez daha dener - gerçek bir parse bulur bulmaz hemen
    onu döner. TÜM denemeler "Unk" ile sonuçlanırsa (kelime GERÇEKTEN
    analiz edilemiyorsa - ör. sözlükte hiç olmayan yabancı bir kelime),
    son (Unk içeren) sonucu olduğu gibi döner - çağıran taraf zaten
    _gecerli_parseleri_ayikla ile bunu güvenli şekilde ele alıyor.
    NOT: bu KESİN bir garanti değil, düşük riskli/ucuz bir mitigasyon -
    "Unk" HER ZAMAN nadir olduğu için (şimdiye kadar sadece TEK bir
    kelimede gözlemlendi) yeniden deneme maliyeti ihmal edilebilir düzeyde
    kalıyor."""
    son_analiz = None
    for _ in range(max(1, deneme_sayisi)):
        try:
            analiz = _sessiz_analiz(analyzer, kelime)
        except Exception:
            analiz = None
        son_analiz = analiz
        if analiz:
            parses = analiz[0] if isinstance(analiz, list) and analiz else []
            if _gecerli_parseleri_ayikla(parses):
                return analiz  # gerçek/kullanılabilir bir parse bulundu
    return son_analiz


def create_analyzer():
    try:
        import zeyrek
    except ImportError:
        raise RuntimeError(
            "\nZeyrek kurulu değil.\n\nÖnce şunu çalıştır:\npy -3.10 -m pip install zeyrek\n"
        )
    print("Zeyrek başlatılıyor...")
    analyzer = zeyrek.MorphAnalyzer()
    print("Zeyrek hazır.\n")
    return analyzer


# KULLANICI KARARI (2026-09-27, f34b4241/4f3f47b9-sonuc4.xlsx testleri
# sonrası): hafif fiil/kalıp güvenlik kilidi için elle yazılmış kapalı bir
# yüzey-biçim listesi (HAFIF_FIIL_YUZEY_FORMLARI) YETERSİZ - gerçek veride
# görülmeyen HERHANGİ bir kalıp ("vakit geçirdik", "memnun kaldık" gibi)
# yine aynı şekilde bozuk bölünmeye yol açar. Kullanıcının kendi sözlüğü
# (sozlukler.xlsx) ZATEN frekans analiziyle en sık kullanılan kalıpları
# derlemiş durumda - gerçek veride doğrulandı: "davranisniyet" sayfasında
# "teşekkür ederim" (alternatifleri: "teşekkür ederiz/ediyorum/ediyoruz/
# teşekkürler" ile birlikte), "yuklem" sayfasında "hayran kaldık"
# (alternatifleri: "hayran kaldım/kaldı", "hayran bıraktı" ile birlikte)
# ZATEN kayıtlı. Kullanıcı talimatı (verbatim, 2026-09-27): "sözlüğü baz
# alalım eğer gerçek veride başka kalıplar çıkarsa onlarda sözlüğe ekleriz
# ... H sütunu ve sonrasındaki tüm kalıplarla beraber yüklemler davranış
# niyetler ve varsa diğer sözlüklerde kalıplar bir bütün olarak
# kullanılsın".
#
# UYGULAMA NOTU: "H sütunu" kullanıcının örnek olarak baktığı BİR satırdaki
# (ör. "hayran kaldık" - alternatifler F/G boş olduğu için bu satırda
# rastlantısal olarak H'den başlıyordu) gözlemiydi; sayfadan sayfaya (hatta
# satırdan satıra) alternatiflerin başladığı sütun değişiyor ("yuklem"
# sayfasında F, "davranisniyet" sayfasında E). Kullanıcının niyetine
# ("TÜM kalıplar bir bütün olarak") sadık kalmak için harf yerine daha
# GENEL/sağlam bir kural kullanıldı: her sayfanın BAŞLIK satırında adı
# OLMAYAN (None/boş) her sütun bir alternatif-yüzey-biçimi slotu sayılır -
# bu, "H'den sonrası" değil "isimlendirilmemiş her ek sütun" anlamına gelir
# ve örn. davranisniyet'teki E/F/G alternatiflerini de (H'nin yanı sıra)
# KAÇIRMADAN yakalar.
#
# KAPSAM: boyut_atama.py'nin TÜM sözlük eşleştirme mantığı (SABİT/DEĞİŞKEN
# ayrımı, zeyrek-lemma çapraz kontrolü, öncelik/boyut ataması vb.)
# KASITLI OLARAK kopyalanmadı - bu script'in tek ilgisi, çok-kelimeli bir
# kalıbın TÜM kelime dizisini ("teşekkür ederiz" -> ("teşekkür","ederiz"))
# bir KÜMEYE eklemek; bölme kararı için sadece "bu kelime dizisi sözlükte
# BÜTÜN olarak kayıtlı mı" bilgisi yeterli, boyut/öncelik/kutup bilgisiyle
# hiç ilgilenilmiyor. Sadece "davranış/yargı/varlık" niteliğindeki sayfalar
# (yuklem, davranisniyet, duygu, varlik) tarandı - "ozne" (özne isim
# öbekleri), "sifat" (tek kelimelik sıfatlar), "niteleyici"/"kapsam"/
# "tersleyici" (sayı/kapsam/olumsuzlama belirteçleri) bu güvenlik kilidinin
# amacıyla (yüklem sonu kalıp koruması) doğrudan ilgili değil, KASITLI
# OLARAK dışarıda bırakıldı.
#
# DÜZELTME (c74dcc92-sonuc4.xlsx, 2026-09-27, GERÇEK VERİ BULGUSU): İLK
# denemede sadece SON İKİ kelime bir {son: {önceki,...}} eşlemesine
# çıkarılıyordu - ama sözlükte 3-4 kelimelik kalıplar da var ("tebrik etmek
# istiyorum", "dönmek için tereddüt etmem" gibi). Sadece son ikiliyi almak
# ("etmek istiyorum") ORTADAKİ anlam taşıyan kelimeyi ("tebrik"/"teşekkür")
# KAYBEDİYORDU - gerçek veride görüldü: "Ayrıca animasyon ekibinden [isim],
# [isim] ve [isim]'a buradan tekrar teşekkür etmek istiyorum." cümlesinde
# "teşekkür" kelimesi ilk iki özneye YİNE kaybolmuştu ("[isim] etmek
# istiyorum." gibi) - tam olarak çözmeye çalıştığımız hatanın KENDİSİ,
# sadece sözlük üzerinden yeniden ortaya çıkmıştı. DÜZELTME: artık TÜM
# kelime dizisi (2, 3 ya da 4 kelime - KALIP_MAKS_UZUNLUK) bir KÜMEDE
# saklanıyor; eşleştirirken fragmanın son N kelimesi TAM OLARAK sözlükte
# kayıtlı mı diye En UZUN eşleşmeden başlanarak kontrol ediliyor (bkz.
# YuklemCache.kalip_uzantisi_uzunlugu) - böylece "teşekkür etmek istiyorum"
# BÜTÜN olarak yakalanıyor, sadece "etmek istiyorum" ile YETİNİLMİYOR. Bu
# aynı zamanda YANLIŞ eşleşmeleri de önlüyor: "hitap ediyor" tek başına
# sözlükte KAYITLI DEĞİL (sadece "çocuklara hitap ediyor" 3 kelimelik hâliyle
# var) - eski (bigram) yöntem "Yemekler mükemmel ve her zevke hitap
# ediyor."daki "hitap ediyor"u YANLIŞLIKLA eşleştirip "Yemekler mükemmel
# hitap ediyor." gibi anlamsız bir sonuç üretmişti; yeni yöntemde "zevke
# hitap ediyor" (3 kelime) sözlükteki "çocuklara hitap ediyor"la
# EŞLEŞMEDİĞİ için (ilk kelime farklı), bu kalıp artık YANLIŞLIKLA
# genişletilmiyor - HAFIF_FIIL_YUZEY_FORMLARI güvenlik ağına düşüyor.
KALIP_MAKS_UZUNLUK = 4  # sözlükteki en uzun kayıtlı kalıp (gerçek veride
                         # doğrulandı: "dönmek için tereddüt etmem" = 4 kelime)


def sozluk_kalip_bigramlarini_yukle(yol):
    """sozlukler.xlsx'teki yuklem/davranisniyet/duygu/varlik sayfalarından
    çok-kelimeli (2-KALIP_MAKS_UZUNLUK arası) her ifadenin TAM kelime
    dizisini (küçük harfe çevrilmiş, noktalamasız tuple olarak) bir KÜMEYE
    ekleyip döndürür. Dosya bulunamazsa/okunamazsa BOŞ küme döner ve script
    çalışmaya devam eder (bu özellik sadece EK bir güvenlik/genişletme
    katmanı - yoksa da script HAFIF_FIIL_YUZEY_FORMLARI kapalı listesiyle
    idare eder)."""
    kalip_dizileri = set()
    try:
        wb = load_workbook(yol, read_only=True, data_only=True)
    except Exception as e:
        print(f"UYARI: sözlük dosyası okunamadı ({yol}): {e}")
        print("Hafif fiil/kalıp güvenlik kilidi SADECE dahili kapalı "
              "listeyle (HAFIF_FIIL_YUZEY_FORMLARI) çalışacak.\n")
        return kalip_dizileri

    HEDEF_SAYFALAR = ["yuklem", "davranisniyet", "duygu", "varlik"]
    for sayfa_adi in HEDEF_SAYFALAR:
        if sayfa_adi not in wb.sheetnames:
            continue
        ws = wb[sayfa_adi]
        satir_iter = ws.iter_rows(values_only=True)
        try:
            baslik = next(satir_iter)
        except StopIteration:
            continue
        # ilk sütun (kelime/kelimeler) hariç, başlığı OLMAYAN her sütun bir
        # alternatif-yüzey-biçimi slotu sayılır (bkz. yukarıdaki UYGULAMA
        # NOTU - sayfadan sayfaya bu slotların başladığı sütun değişiyor).
        alternatif_idx = [i for i, h in enumerate(baslik) if i > 0 and not h]
        for satir in satir_iter:
            if not satir or not satir[0]:
                continue
            adaylar = [satir[0]]
            adaylar += [satir[i] for i in alternatif_idx
                        if i < len(satir) and satir[i]]
            for ifade in adaylar:
                kelimeler = [temiz_kelime(k).casefold() for k in str(ifade).split()]
                kelimeler = [k for k in kelimeler if k]
                if 2 <= len(kelimeler) <= KALIP_MAKS_UZUNLUK:
                    kalip_dizileri.add(tuple(kelimeler))

    print(f"Sözlükten {len(kalip_dizileri)} çok-kelimeli kalıp yüklendi "
          f"(taranan sayfalar: {HEDEF_SAYFALAR}).\n")
    return kalip_dizileri


class YuklemCache:
    """Her farklı kelimeyi yalnızca BİR KEZ zeyrek'e sorar (performans -
    aynı kelime binlerce kez tekrar edecektir). Sonucu, kelimenin ÇEKİMLİ
    YÜKLEM olup olmadığını gösteren bir bool olarak saklar (bkz. modül
    docstring'indeki (a)/(b) kuralı)."""

    def __init__(self, analyzer, kalip_kelime_dizileri=None):
        self.analyzer = analyzer
        self.cache = {}
        # KULLANICI KARARI (2026-09-27): sözlükten (yuklem/davranisniyet/
        # duygu/varlik sayfaları) yüklenen, her biri bir kalıbın TAM kelime
        # dizisi (tuple) olan bir KÜME - bkz. sozluk_kalip_bigramlarini_yukle()
        # ve kalip_uzantisi_uzunlugu(). Verilmezse boş küme varsayılır
        # (testler / sözlük dosyası bulunamadığında script YİNE DE çalışmaya
        # devam eder - sadece bu ek güvenlik/genişletme özelliği pasif
        # kalır). DÜZELTME (c74dcc92-sonuc4.xlsx, 2026-09-27): önceki
        # sürüm sadece SON İKİ kelimeyi (bigram) saklıyordu - 3-4 kelimelik
        # kalıplarda ("teşekkür etmek istiyorum") ortadaki anlam taşıyan
        # kelimeyi kaybediyordu, bkz. modül docstring'i.
        self.kalip_kelime_dizileri = kalip_kelime_dizileri or set()

    def kalip_uzantisi_uzunlugu(self, tokenlar):
        """tokenlar: sonu YÜKLEM olan ham token listesi (ör. sag_tokenlar -
        son eleman zaten cache.yuklem_mi ile doğrulanmış olmalı). Sözlükte
        kayıtlı, bu tokenların SONUYLA TAM eşleşen EN UZUN kalıbın kaç
        kelimeden oluştuğunu (2, 3, ... KALIP_MAKS_UZUNLUK) döndürür; hiç
        eşleşme yoksa None döner. Uzun eşleşme kısaya HER ZAMAN tercih
        edilir (ör. "teşekkür etmek istiyorum" sözlükte kayıtlıysa, "etmek
        istiyorum" bigramıyla YETİNİLMEZ, 3 döner) - bkz. modül
        docstring'indeki GERÇEK VERİ BULGUSU (2026-09-27)."""
        en_uzun = None
        for uzunluk in range(2, min(len(tokenlar), KALIP_MAKS_UZUNLUK) + 1):
            aday = tuple(temiz_kelime(t).casefold() for t in tokenlar[-uzunluk:])
            if all(aday) and aday in self.kalip_kelime_dizileri:
                en_uzun = uzunluk
        return en_uzun

    def yuklem_mi(self, kelime_ham):
        kelime = temiz_kelime(kelime_ham).casefold()
        if not kelime:
            return False
        if kelime in VARLIK_YOKLUK_KELIMELERI:
            return True
        if kelime in SIFAT_FIIL_HOMOGRAF_TUZAKLARI:
            return False
        if kelime in self.cache:
            return self.cache[kelime]

        sonuc = False
        try:
            analiz = _analiz_getir(self.analyzer, kelime)
        except Exception:
            analiz = None

        if analiz:
            parses = analiz[0] if isinstance(analiz, list) and analiz else []
            parses = _gecerli_parseleri_ayikla(parses)  # bkz. o fonksiyonun yorumu ("Unk" tuzağı)

            # GERÇEK VERİ BULGUSU (zeyrek_yuklem_kontrol2.py, 2026-09-26,
            # "fiyatlar" - sonuc4.xlsx satır 3 "İyi hizmet ve uygun
            # fiyatlar." yanlış bölünmesi): bazı kelimelerin AYNI ANDA hem
            # DÜZ (türetilmemiş) bir İSİM okuması ("fiyat"+lar, çoğul isim)
            # hem de gerçek/geçerli bir FİİL okuması ("fiyatla-mak", "fiyat
            # biçmek" fiili) vardır - bu UYDURMA bir parse değil, GERÇEK bir
            # isim/fiil eşsesliliği (Türkçede "puanlar", "fiyatlar" gibi
            # -lAmAk fiili olan her isim kökünde tekrarlanan GENEL bir kalıp).
            # "temiz/deniz" kısa-uydurma-kök sorunundan (b2'deki lemma-uzunluk
            # filtresiyle çözüldü) FARKLI bir kategori: burada kök gerçek ve
            # yeterince uzun olabilir.
            duz_isim_var = any(
                getattr(p, "pos", None) == "Noun"
                and list(getattr(p, "morphemes", None) or [])[:1] == ["Noun"]
                and "Zero" not in (getattr(p, "morphemes", None) or [])
                for p in parses or []
            )

            for p in parses or []:
                pos = getattr(p, "pos", None)
                morfemler = list(getattr(p, "morphemes", None) or [])
                if pos != "Verb":
                    continue

                # DÜZELTME (2026-09-26, "ederim" REGRESYONU): İlk denemede
                # duz_isim_var TEK BAŞINA (kişi ekinden bağımsız) tüm Fiil
                # adaylarını eliyordu - ama bu, "ederim" (tavsiye ederim,
                # teşekkür ederim gibi son derece YAYGIN bir yüklem) gibi
                # kelimeleri de YANLIŞLIKLA elemeye başladı: "ederim" kelimesi
                # de AYNI ŞEKİLDE hem gerçek fiil ("etmek") hem düz isim+iyelik
                # ("eder" ismi + "-im" 1.tekil iyelik) okumasına sahip. Gerçek
                # ayırt edici, kişi ekinde: geniş zamanda 3. TEKİL şahıs
                # (A3sg) hiçbir ek ALMAZ (kök+zaman eki YETERLİ - "fiyatla-r",
                # "gel-ir" gibi) - bu YÜZDEN "fiyat-lar" (çoğul isim) ile aynı
                # yüzeysel forma çakışabiliyor. Ama "ederim" gibi 1. tekil
                # (A1sg, "-im" ekli) bir çekim AYRI bir ek taşır - çakışma
                # riski çok daha düşük ve gerçek veride hep doğru yüklem
                # çıkıyor. Bu yüzden düz-isim-rakibi kuralı SADECE kişi eki
                # A3sg (eksiz/görünmez) olduğunda uygulanır, diğer tüm kişi
                # çekimlerinde (A1sg, A2sg, A1pl, A2pl, Cond'lu A3sg vb. -
                # "gerekirse" gibi) rakip isim okuması olsa bile FİİL
                # okumasına güvenilmeye devam edilir.
                a3sg_riskli = duz_isim_var and bool(morfemler) and morfemler[-1] == "A3sg"
                if a3sg_riskli:
                    continue
                if "Imp" in morfemler:
                    # GERÇEK VERİ BULGUSU ("geç" - sonuc4.xlsx satır 2,
                    # "...oldukça geç indiğimiz için..." cümlesinin yanlış
                    # parçalanması): zeyrek, fiil kökü OLABİLECEK hemen
                    # hemen HER kısa kelimeye (bu örnekte zarf/sıfat "geç")
                    # ekSİZ 2. tekil şahıs EMİR KİPİ okuması sunuyor - bu
                    # otel yorumu/inceleme metinlerinde (komut cümlesi
                    # değil) HİÇBİR ZAMAN gerçek/amaçlanan okuma değildir.
                    # Genel kural: emir kipi (Imp) ASLA yüklem sinyali
                    # sayılmaz. ("gerekirse" gibi GERÇEK koşullu/çekimli
                    # yüklemler Imp içermediği için bu filtreden etkilenmez.)
                    continue
                if morfemler and morfemler[0] == "Verb":
                    sonuc = True
                    break
                if "Zero" in morfemler:
                    idx = morfemler.index("Zero")
                    onceki = morfemler[idx - 1] if idx > 0 else None
                    if onceki == "Adj" and not duz_isim_var:
                        # sıfat + ek-fiil (harikaydı, iyiydi, derindir,
                        # başarılıydı) - güvenilir, kısa sıfat kökü olsa
                        # bile (iyi=3 harf) sorun değil.
                        # AYRICA (2026-09-27, TUTARLILIK): "fiyatlar" ile
                        # AYNI kategoriden bir risk sıfat+ek-fiil dalında
                        # da mümkün - ör. "tatlılar" hem düz çoğul isim
                        # ("tatlı" = tatlı yiyecek) hem de "Adj+Zero+Verb+
                        # Pres+A3pl" okumasıyla ("[onlar] tatlıdır/
                        # tatlılar" - "sweet" sıfatının yüklem hali)
                        # eşsesli olabilir - yemek listesi bağlamında neredeyse
                        # HER ZAMAN düz isim kastedilir. Bu yüzden (b) kuralı
                        # da artık (a)/(b2) ile TUTARLI şekilde düz-isim-
                        # rakibi kontrolünden geçiyor. [NOT: bu, gerçek
                        # zeyrek çıktısıyla DOĞRULANMIŞ değil - "tatlılar"
                        # sonuc4.xlsx'te şüpheli bir örnek olarak gözlendi
                        # ama gerçek analyze() çıktısı henüz alınmadı; bu
                        # genelleme (a)/(b2)'de zaten KANITLANMIŞ ilkenin
                        # doğal bir uzantısı olduğu için ekleniyor.]
                        sonuc = True
                        break
                    if onceki is not None and not duz_isim_var:
                        # isim + ek-fiil (ör. "kırıklığıydı" ->
                        # kırıklık+ydı). Bu YAPI, zeyrek'in kısa/uydurma
                        # köklerle ürettiği SAHTE pozitiflerle (ör.
                        # "temiz" -> "tem"+Zero→Verb) AYNI şekle sahip -
                        # tek güvenilir ayırt edici, gerçek sözlük
                        # projesindeki lemma_guvenilir_mi ile AYNI ilke:
                        # KÖK (lemma) yeterince UZUN mu (>=5 harf).
                        # AYRICA (2026-09-26, "fiyatlar" - parse #4: Noun+
                        # A3sg+Zero+Verb+Pres+A3pl, lemma='fiyat' 5 harf,
                        # bu filtreyi TEK BAŞINA geçerdi): burada da AYNI
                        # düz-isim-rakibi kontrolü uygulanır - kelimenin
                        # zaten düz bir İSİM okuması varsa, bu Zero-türetme
                        # yoluyla üretilen "isim aslında yüklendi" okumasına
                        # da güvenilmez.
                        lemma = getattr(p, "lemma", None) or ""
                        if len(lemma) >= 5:
                            sonuc = True
                            break

        self.cache[kelime] = sonuc
        return sonuc

    def isim_mi(self, kelime_ham):
        """kelime_ham: zeyrek'e göre EN AZ BİR okumada düz İSİM (Noun)
        olarak ayrıştırılıp ayrıştırılamadığını döndürür.
        _ortak_onek_sonek_dagit fonksiyonunun "paylaşılan terim/sonek"
        sınırını bulmak için kullanılır (bkz. o fonksiyonun yorumu) -
        yuklem_mi'DEN FARKLI bir amaca hizmet eder, o yüzden AYRI bir
        önbellek anahtarı (tuple) kullanır. Analiz hiç sonuç vermezse
        (zeyrek'in sözlüğünde olmayan yabancı kökenli bir kelime - ör.
        'fitness' gibi) TEMKİNLİ davranıp True döner: bu tür kelimeler bu
        kalıpta genelde TAM OLARAK paylaşılan terimin kendisidir, onları
        dışlamak yanlış-negatif üretip fonksiyonu gereksiz yere
        devre dışı bırakır.

        OZEL_ISIM_HOMOGRAF_TUZAKLARI: bkz. o sabitin yorumu (ör. "güler" -
        "Güler" özel ismiyle eşsesli olduğu için burada da HER ZAMAN
        İSİM SAYILMIYOR, sınır-tarama algoritmalarını yanlış yönlendirmesin
        diye)."""
        kelime = temiz_kelime(kelime_ham).casefold()
        if not kelime:
            return False
        if kelime in OZEL_ISIM_HOMOGRAF_TUZAKLARI:
            return False
        anahtar = ("isim", kelime)
        if anahtar in self.cache:
            return self.cache[anahtar]

        sonuc = True  # bilinmeyen/analiz edilemeyen kelime için varsayılan
        try:
            analiz = _analiz_getir(self.analyzer, kelime)
        except Exception:
            analiz = None

        if analiz:
            parses = analiz[0] if isinstance(analiz, list) and analiz else []
            parses = _gecerli_parseleri_ayikla(parses)  # bkz. o fonksiyonun yorumu ("Unk" tuzağı)
            if parses:
                sonuc = any(getattr(p, "pos", None) == "Noun" for p in parses)

        self.cache[anahtar] = sonuc
        return sonuc

    def kosullu_mu(self, kelime_ham):
        """kelime_ham GERÇEKTEN çekimli bir KOŞUL (-sa/-se) yüklemi mi -
        yani zeyrek'e göre en az bir okumada hem Fiil (Verb) POS'una HEM
        DE 'Cond' (koşul) morfemine sahip mi (ör. 'arıyorsanız',
        'edeceklerse', 'gerekirse', 'olsa'). yuklem_mi'DEN FARKLI/DAHA DAR
        bir amaca hizmet eder (bkz. _noktalamasiz_yuklem_taramasi) - o
        yüzden ayrı bir önbellek anahtarı (tuple) kullanır: yuklem_mi
        "genel olarak bir yüklem mi" sorusuna cevap verirken, bu metod
        özellikle "bu, bir koşul yan cümlesini KAPATAN gerçek/finit
        yüklem mi" sorusuna cevap verir - mastar/zarf-fiil (ör. 'olmaya')
        gibi YARIM/finit-olmayan çekimler bile yuklem_mi'yi yanlışlıkla
        True döndürebiliyor (bkz. ÖNCELİK G), ama ASLA 'Cond' morfemi
        taşımazlar, bu yüzden bu metod onlarla karışmaz."""
        kelime = temiz_kelime(kelime_ham).casefold()
        if not kelime:
            return False
        anahtar = ("kosullu", kelime)
        if anahtar in self.cache:
            return self.cache[anahtar]

        sonuc = False
        try:
            analiz = _analiz_getir(self.analyzer, kelime)
        except Exception:
            analiz = None

        if analiz:
            parses = analiz[0] if isinstance(analiz, list) and analiz else []
            parses = _gecerli_parseleri_ayikla(parses)  # bkz. o fonksiyonun yorumu ("Unk" tuzağı)
            for p in parses or []:
                if getattr(p, "pos", None) != "Verb":
                    continue
                morfemler = list(getattr(p, "morphemes", None) or [])
                if "Cond" in morfemler:
                    sonuc = True
                    break

        self.cache[anahtar] = sonuc
        return sonuc


# =====================================================================
# TOKENİZASYON - orijinal metni (boşluk/noktalama dahil) yeniden
# kurabilmek için HAM (ham noktalamalı) token'lar üzerinde çalışıyoruz.
# =====================================================================

_NOKTALAMA_KIRP = re.compile(r"^\W+|\W+$", re.UNICODE)


def temiz_kelime(token):
    """Bir ham token'ın (örn. 'harikaydı,' ya da '(uçak') başındaki/
    sonundaki noktalamayı kırpar, sadece harf/rakam çekirdeği bırakır."""
    return _NOKTALAMA_KIRP.sub("", token or "")


def ham_tokenlara_ayir(metin):
    """Metni SADECE boşluğa göre böler - noktalama kelimelere yapışık
    kalır (yeniden birleştirirken orijinal metne sadık kalmak için)."""
    return metin.split()


def parcayi_birlestir(tokenlar, buyuk_harfle_basla=True):
    """Ham token listesini tekrar bir cümleye çevirir - başa büyük harf,
    sona (yoksa) nokta ekler. Türkçe İ/I büyütme sorununa dikkat eder."""
    if not tokenlar:
        return ""
    metin = " ".join(tokenlar).strip()
    metin = metin.rstrip(" ,;:")
    if buyuk_harfle_basla and metin:
        ilk = metin[0]
        if ilk == "i":
            metin = "İ" + metin[1:]
        else:
            metin = ilk.upper() + metin[1:]
    if metin and metin[-1] not in ".!?…":
        metin += "."
    return metin


# =====================================================================
# PARANTEZ GÜVENLİK KATMANI
# =====================================================================
# GERÇEK VERİ BULGUSU (45e47ff7-sonuc4.xlsx, 2026-09-27, ÖNCELİK C): 4314
# satırlık dosyada 44 grupta bölme noktası kapanmamış bir "("in TAM
# ORTASINDAN geçmiş - parantez içeriği iki anlamsız parçaya bölünmüş. Örnek:
# "Kissamos, Hanya şehrine yakın ve Hanya ilindeki en iyi plajları ziyaret
# etmek için mükemmel bir konumda (Kissamos'taki Mavros Molos favorilerimizden
# biriydi)." -> (eski) "Kissamos, Hanya şehrine yakın biriydi)." + "...
# konumda (...biriydi)." Bu TEK bir kurala özgü değildi - "ve", virgül,
# noktalamasız yüklem taraması, tire listesi gibi NEREDEYSE TÜM bölme
# mekanizmalarında aynı sorun görüldü, çünkü hiçbirinde parantez farkındalığı
# yoktu. ÇÖZÜM: her kuralın ürettiği aday parça listesi, kabul edilmeden ÖNCE
# bu ORTAK güvenlik fonksiyonuyla doğrulanır - herhangi bir parça dengesiz
# parantez içeriyorsa ("(" sayısı != ")" sayısı, yani bir parantez açılmış
# ama parçanın içinde kapanmamış ya da tersi) o bölme İPTAL edilir (kural
# hiç tetiklenmemiş gibi None/aynı davranış döner, fragman ya bir sonraki
# daha zayıf kurala düşer ya da bölünmeden kalır). Basit ama güçlü bir
# doğrulama: bölme karakterleri EKLEMEDİĞİ/SİLMEDİĞİ için, bir parantez
# çiftinin iki ucu FARKLI parçalara düşerse, o iki parçadan en az biri
# dengesiz çıkar - bu yüzden "her parça kendi içinde dengeli mi" kontrolü
# yeterli ve genel bir doğrulayıcı.
#
# DÜZELTME (aynı gün, ilk deneme sırasında fark edildi): "her parça kendi
# içinde '(' sayısı == ')' sayısı olmalı" şeklindeki İLK/naif deneme YANLIŞ
# POZİTİF üretiyordu - gerçek veride ":)" / ":-)" gülen yüz emojileri ve
# "2)" gibi madde numaraları çok yaygın (GERÇEK bir parantez ÇİFTİ değil,
# TEK BAŞINA bir ")" karakteri). Bu tür bir fragmanın TAMAMI zaten baştan
# dengesiz olduğu için ("(" ve ")" sayıları hiç eşit değil), o fragmanı KAÇ
# parçaya bölersek bölelim en az bir parça hep "dengesiz" çıkardı - yani bu
# naif kural, emoji/madde-numarası içeren onlarca fragmanı YANLIŞLIKLA hiç
# bölünemez hale getirirdi (gereksiz kapsam kaybı). DOĞRU çözüm: parçalar
# arasındaki her SINIRDA "şu an açık bir parantezin İÇİNDE miyiz" sorusunu,
# soldan sağa TABAN SIFIRLI (negatife inmeyen) bir derinlik sayacıyla takip
# etmek - eşleşmemiş tek bir ")" derinliği negatife düşürmez (0'da kalır,
# emoji/madde-numarası zararsızca yutulur), ama GERÇEKTEN açılmış bir "("
# bir sonraki parçaya sarkarsa derinlik o sınırda sıfırdan farklı olur ve
# yakalanır.
def _derinlik_ilerlet(metin, derinlik):
    for ch in metin:
        if ch == "(":
            derinlik += 1
        elif ch == ")":
            derinlik = max(0, derinlik - 1)
    return derinlik


def _parcalar_parantez_guvenli_mi(parcalar):
    """parcalar: bir bölme adayının SIRALI ürettiği metin parçaları (liste/
    tuple). Parçalar arasındaki HİÇBİR sınır açık bir parantezin ortasına
    denk gelmiyorsa True döner (son parçanın kendi İÇİNDE/SONUNDA kalan
    açık parantezi kontrol edilmez - bu, bölmeden ÖNCE de var olan bir
    kaynak-metin özelliğidir, bölmenin kendisi bunu YARATMAZ)."""
    derinlik = 0
    for p in parcalar[:-1]:
        derinlik = _derinlik_ilerlet(p, derinlik)
        if derinlik != 0:
            return False
    return True


def _tokenler_parantez_guvenli_mi(*token_listeleri):
    """_parcalar_parantez_guvenli_mi'nin token-listesi sürümü - GERÇEK,
    AYRIŞIK (üst üste binmeyen/kopyasız) bir PARÇALAMA üreten kurallar için
    (ör. "ve: iki bağımsız yüklem" - sol ve sag birbirinin devamı, hiçbir
    kelime iki tarafta BİRDEN bulunmuz). Her token listesini boşlukla
    birleştirip aynı sınır-tabanlı kontrolü uygular."""
    return _parcalar_parantez_guvenli_mi([" ".join(tl) for tl in token_listeleri])


# GERÇEK VERİ BULGUSU (45e47ff7-sonuc4.xlsx, 2026-09-27): "ortak sondaki
# yüklem KOPYALANDI" tarzı kurallar (bkz. _ve_ile_bol'daki üç dal ve
# _liste_ortak_yuklem_dagit/_liste_ve_ozne_dagit) yukarıdaki sınır-tabanlı
# (taban sıfırlı derinlik) kontrole UYMAZ - çünkü bunlar bir PARÇALAMA
# değil, metnin bir kuyruğunun YİNELENMESİDİR (aynı kuyruk hem sol/
# terim(ler)e KOPYALANIR HEM sag'da olduğu gibi kalır), taban-sıfırlama ise
# tam olarak BU bağlamda YANLIŞ pozitif/negatif üretiyor. İKİ AYRI gerçek
# hata örneği bunu kanıtladı:
#   a) (45e47ff7, satır 40292/6) "Kissamos, ... yakın ve ... konumda
#      (Kissamos'taki ... biriydi)." - kopyalanan kuyruk "biriydi)." (kapanış
#      YAPIŞIK) sol'a taşınınca "Kissamos, ... yakın biriydi)." oluştu - sol
#      KENDİ BAŞINA baştan beri dengeliydi (hiç "(" yok), sorunu SADECE
#      kopyalanan kuyruk yarattı.
#   b) (06abbe76-sonuc4.xlsx, 2026-09-27, satır 153751/3 VE 27533/3) "Hava
#      tahminleri kötü olsa da (sürekli yağmur ve 23°C) hava konusunda çok
#      şanslıydık." - burada TERSİ oldu: sol ZATEN kendi başına dengesizdi
#      ("da (sürekli yağmur" - "(" sag'da kapanacaktı), kopyalanan kuyruk
#      ("şanslıydık.") KENDİ BAŞINA tamamen dengeliydi - ama sol+kuyruk
#      birleşimi YİNE "Da (sürekli yağmur şanslıydık." gibi sahipsiz bir "("
#      bırakıyordu. İLK denemede SADECE kuyruk kontrol edildiği için bu
#      YAKALANAMAMIŞTI (kuyruk tek başına suçsuzdu, ama sol zaten bozuktu).
# DÜZELTME: kontrol artık ne SADECE kuyruğa ne de taban-sıfırlı sınır
# algoritmasına dayanıyor - bunun yerine, kopyalamadan SONRA ortaya çıkan
# TAM/BİRLEŞİK parçanın (sol+kuyruk, ya da her terim+kuyruk) kendi başına,
# HİÇ TABAN SIFIRLAMADAN (yani "(" ve ")" sayıları TAM eşit mi diye) basit
# bir sayım kontrolü yapılıyor - bu, HER İKİ örneği de doğru yakalıyor (bkz.
# fonksiyonun kendi docstring'i) - bilinen/kabul edilen küçük bedeli: sol'da
# (kopyalamadan bağımsız, kendi başına) zaten var olan alakasız bir tekil
# işaret (ör. bir ":(" emoji) da bu kuralı YANLIŞLIKLA tetikleyip geçerli
# bir bölmeyi engelleyebilir - ama bu, sahte bir birleşme üretmekten HER
# ZAMAN daha güvenli bir taraf (proje genelindeki "tahmin etmektense
# bölünmeden bırak" ilkesiyle tutarlı).
def _kopya_guvenli_mi(tokenlar):
    """tokenlar: bir 'ortak sondaki yüklem' kuralının KOPYALAMA/DAĞITIM
    sonrası ortaya çıkardığı TAM/BİRLEŞİK parça (ör. sol+kopyalanan kuyruk,
    ya da bir terim+dağıtılan yüklem) - SADECE kopyalanan kuyruğun kendisi
    DEĞİL. Bu TAM parça, HİÇ taban sıfırlamadan (basit sayım), parantez
    açısından dengeli mi diye kontrol eder. Taban sıfırlı sınır algoritması
    (_parcalar_parantez_guvenli_mi) burada YANLIŞ sonuç verebilir çünkü o,
    bir parçanın SONUNDA kalan sahipsiz bir ')'yi (ör. kopyalanan kuyruktan
    gelen) zararsız sayıp yutar - ama kopyalama bağlamında bu TAM TERSİNE
    asıl yakalanması gereken hatanın kendisidir (bkz. yukarıdaki modül üstü
    açıklama, örnek (a))."""
    metin = " ".join(tokenlar)
    return metin.count("(") == metin.count(")")


# =====================================================================
# BÖLME KURALLARI
# =====================================================================

class Parca:
    """Bir bölme sonucu alt-parçası: metin + hangi kuralla üretildiği +
    güven seviyesi (şüpheli mi)."""

    __slots__ = ("metin", "kural", "supheli")

    def __init__(self, metin, kural, supheli=False):
        self.metin = metin
        self.kural = kural
        self.supheli = supheli


def _herhangi_biri_yuklem_mi(tokenlar, cache):
    return any(cache.yuklem_mi(t) for t in tokenlar)


def _ortak_onek_sonek_dagit(sol, sag, cache):
    """GERÇEK VERİ BULGUSU (1a5e8e62-sonuc4.xlsx, kullanıcının Excel'deki
    "Yorum" sütununa yaptığı elle inceleme, 2026-09-27): "ve: yüklemsiz
    iki farklı öbek" kuralı, "[ORTAK ÖNEK] TERİM1 ve TERİM2 [ORTAK SONEK]"
    kalıbında ("Agnes Agnieszka harika bir su aerobiği ve fitness
    eğitmeni.") sadece 've'den ikiye bölüyordu: "Agnes Agnieszka harika
    bir su aerobiği." + "Fitness eğitmeni." - ikinci parçada paylaşılan
    ÖNEK ("harika bir") kayboluyordu (kullanıcı notu: "Harika
    dağıtılmamış, dağıtılmalıydı"). Bu fonksiyon HER İKİ tarafı da
    tamamlar: "Agnes Agnieszka harika bir su aerobiği eğitmeni." + "Agnes
    Agnieszka harika bir fitness eğitmeni.".

    SINIR TESPİTİ: ÖNEK/TERİM1 sınırı sabit bir kelime sayısı DEĞİL ("su
    aerobiği" 2 kelime ama başka bir cümlede 1 ya da 3 olabilir) - bu
    yüzden sol'un SONUNDAN (ve'den hemen önce) geriye doğru, zeyrek'e
    göre İSİM olan ardışık kelimeler TERİM1 sayılır; İSİM OLMAYAN bir
    kelimeye (sıfat/belirteç/vb., ör. "bir") varılınca durulur - ondan
    ÖNCEKİ HER ŞEY (kendisi isim olsa bile, ör. özel isimler "Agnes
    Agnieszka") ÖNEK'e dahil edilir.

    KASITLI OLARAK DAR/TEMKİNLİ koşullar (şu ana kadar TEK bir gerçek
    örnekle doğrulandığı için - bkz. modül docstring'i):
      - sag TAM 2 kelimeden oluşmalı: [TERİM2, SONEK] - farklı uzunlukta
        sag'larda sınır belirsizleşir, güvenli tarafta kalınıp None
        dönülür (bu durumda normal "yüklemsiz iki farklı öbek" kuralı
        devreye girmeye devam eder).
      - SONEK zeyrek'e göre İSİM olmalı.
      - ÖNEK ve TERİM1 boş OLMAMALI, ayrıca ÖNEK en fazla 6, TERİM1 en
        fazla 3 kelime olmalı (çok uzun/karmaşık cümlelerde bu sezgisel
        yöntem güvenilirliğini yitirir).
    Sonuç, ÇAĞIRAN TARAFTA (bkz. _ve_ile_bol) HER ZAMAN ŞÜPHELİ
    işaretlenir - bu bir tahmin/yeniden inşa, kesin bir dilbilgisi kuralı
    değil."""
    if len(sag) != 2:
        return None
    sonek = sag[1]
    if not cache.isim_mi(sonek):
        return None
    if temiz_kelime(sonek).casefold() == temiz_kelime(sol[-1]).casefold():
        return None  # zaten aynı kelime - paylaşılan/eksik bir sonek yok

    i = len(sol)
    while i > 0 and cache.isim_mi(sol[i - 1]) and (
            temiz_kelime(sol[i - 1]).casefold() != temiz_kelime(sonek).casefold()):
        i -= 1
    onek = sol[:i]
    terim1 = sol[i:]
    if not onek or not terim1:
        return None
    if len(onek) > 6 or len(terim1) > 3:
        return None

    yeni_sol = sol + [sonek]
    yeni_sag = onek + sag
    if not _kopya_guvenli_mi(yeni_sol) or not _kopya_guvenli_mi(yeni_sag):
        return None
    return yeni_sol, yeni_sag


def _paylasilan_ozne_ileri_dagit(sol, sag, cache):
    """GERÇEK VERİ BULGUSU (6c5a9f46-sonuc4.xlsx, kullanıcının Excel'deki
    "Yorum"/"Seviye" sütunlarına yaptığı 341 satırlık elle inceleme,
    2026-09-27) - kullanıcının kendi tabiriyle "SİSTEMATİK HATA": "[ÖZNE]
    [YÜKLEM1] ve [YÜKLEM2]." kalıbında (ör. "Odamız konforlu ve
    temizdi.", "Kahvaltı muhteşem ve çok büyüktü!") TEK bir paylaşılan
    özne, 've' ile ayrılmış İKİ yükleme/sıfata bağlıyken:
      - "ve: ortak sondaki yüklem kopyalandı" dalı YANLIŞ yöne (geriye)
        kopyalıyordu: "Odamız konforlu temizdi." + "Temizdi." - özne
        İKİNCİ parçada tamamen KAYBOLUYOR, yüklem ise GEREKSİZ YERE İKİ
        KEZ tekrarlanıyordu.
      - "ve: yüklemsiz iki farklı öbek" dalı ise HİÇ dağıtım yapmadan
        sag'ı çıplak bırakıyordu: "Yemekler mükemmel." + "Çeşitli." -
        özne "Yemekler" ikinci parçada yok.
    Kullanıcı notu (üç ayrı yerde, aynen): "...bir özne iki yüklem var ve
    ile ayrılmış yüklemler öznelere dağıtılmalı kuralı burada
    işlememiş... çok fazla karşıma çıkınca mutlaka bunu düzeltmemiz
    gerekli." Doğru davranış: sol'u OLDUĞU GİBİ bırakıp (zaten doğru,
    "ÖZNE YÜKLEM1"), ÖZNE'yi sag'a da ÖNE eklemek: "Odamız konforlu." +
    "Odamız temizdi.".

    SINIR TESPİTİ: sol'un SONUNDAN geriye doğru, zeyrek'e göre İSİM
    OLMAYAN (sıfat/belirteç) ardışık kelimeler YÜKLEM1 sayılır; İLK
    İSİM'e varılınca durulur - o isim VE ÖNCESİNDEKİ HER ŞEY ÖZNE'ye
    dahildir (bkz. _ortak_onek_sonek_dagit'teki AYNI sınır-tespit
    ilkesi, POS etiketine dayalı).

    KASITLI OLARAK DAR/TEMKİNLİ koşullar:
      - sol içinde VİRGÜL varsa (çok parçalı/karmaşık virgül+ve
        zincirleri, ör. "oda sıcaktı, sade ve hoştu") bu fonksiyon
        DEVREYE GİRMEZ - kapsam dışı bırakıldı, güvenli tarafta kalınıp
        eski davranışa düşülür.
      - sag'ın HİÇBİR kelimesi İSİM olmamalı - sag zaten kendi ismini
        (kendi öznesini) içeriyorsa ("Restoran çok temiz ve yemekleri
        oldukça lezzetli." -> sag='yemekleri oldukça lezzetli' zaten
        kendi öznesine sahip) bu fonksiyon DEVREYE GİRMEZ, dokunulmaz.
      - YÜKLEM1 en fazla 4, ÖZNE en fazla 8 kelime olmalı.
    Sonuç ÇAĞIRAN TARAFTA (bkz. _ve_ile_bol) HER ZAMAN ŞÜPHELİ
    işaretlenir."""
    if any("," in t for t in sol):
        return None
    if any(cache.isim_mi(t) for t in sag):
        return None

    i = len(sol)
    yuklem1_uzunluk = 0
    bulundu = False
    while i > 0 and yuklem1_uzunluk < 4:
        if cache.isim_mi(sol[i - 1]):
            bulundu = True
            break
        i -= 1
        yuklem1_uzunluk += 1
    if not bulundu:
        return None  # sınır 4 kelime içinde bulunamadı - güvenli tarafta kal

    ozne = sol[:i]
    yuklem1 = sol[i:]
    if not ozne or not yuklem1:
        return None
    if len(ozne) > 8:
        return None

    yeni_sag = ozne + sag
    if not _kopya_guvenli_mi(yeni_sag):
        return None
    return yeni_sag


def _ve_ile_bol(tokenlar, cache):
    """Tek bir "ve" bağlacı etrafında (a) iki bağımsız yüklem, (b) tek
    ortak/paylaşılan (sondaki) yüklem, ya da (c) yüklemsiz iki farklı
    içerik öbeği durumlarını tespit edip böler. Bölünmezse None döner.
    NOT: sadece İLK "ve" işlenir - kalan sağ taraf çağıran tarafından
    (döngüyle) tekrar bu fonksiyona verilmeli."""
    # GERÇEK VERİ BULGUSU (dcc9126b-sonuc4.xlsx, 2026-09-26): "ortak sondaki
    # yüklem kopyalandı" kuralı rastgele örneklerle test edildiğinde
    # GÜVENİLMEZ çıktı - kullanıcı onayıyla iki kısıt eklendi, biri
    # kullanıcının 2026-09-27 tarihli düzeltmesiyle DAHA DA NETLEŞTİRİLDİ:
    #   1) Fragmanda BİRDEN FAZLA "ve" varsa bu kural HİÇ tetiklenmez -
    #      zincirleme (3+ parçaya bölme) neredeyse HER ZAMAN bozuk sonuç
    #      üretiyordu (ör. "...hem hızlı yemekler ve özel salatalar için,
    #      hem de yerel ürünlerle yapılan ve ... et ve balık yemekleri için
    #      ... tavsiye ederim." cümlesi 4 anlamsız parçaya bölünüyordu; "4 ve
    #      5 yıldız" gibi bir SAYI ARALIĞI bile yanlışlıkla ayrı cümle
    #      sanılıyordu).
    #   2) [DÜZELTME 2026-09-27] Kullanıcının tespiti: "Bahçe ve peyzaj
    #      harika idi." -> "Bahçe idi." hatasının KÖK NEDENİ ek-fiilin AYRI
    #      YAZILMIŞ olması ("idi") - kelimeye YAPIŞIK yazıldığında
    #      ("harikaydı" gibi) kopyalama zaten TAM ve DOĞRU çalışıyor
    #      (kullanıcı onayı: "cümle bahçe ve otel harikaydı yazmış olsaydı
    #      bunu düzgün yapıyordu"). Bu yüzden İLK denemedeki "tek 've' olsa
    #      bile HER ZAMAN ŞÜPHELİ" kuralı GERİ ALINDI (aşırı genel/kaba bir
    #      önlemdi) - yerine, sadece sondaki kelime GERÇEKTEN ayrı yazılmış
    #      bir ek-fiil ise (DETACHED_EKFIIL_KELIMELERI), kopyalama ONUN
    #      HEMEN ÖNÜNDEKİ içerik kelimesini de KAPSAYACAK şekilde
    #      genişletiliyor ("harika" + "idi" birlikte kopyalanıyor) - bu
    #      durum yine de ŞÜPHELİ kalıyor (önündeki BAŞKA belirteçler -
    #      "çok harika idi" gibi - kaybedilebilir). Normal/yapışık çekimli
    #      durumlarda (harikaydı, temizdi, güzeldi...) kopyalama TEK kelime
    #      ile tam ve güvenilir olduğu için ARTIK ŞÜPHELİ işaretlenMİyor.
    toplam_ve_sayisi = sum(1 for t in tokenlar if temiz_kelime(t).casefold() == "ve")

    for i, t in enumerate(tokenlar):
        if temiz_kelime(t).casefold() != "ve":
            continue
        sol = tokenlar[:i]
        sag = tokenlar[i + 1:]
        if not sol or not sag:
            continue

        sol_yuklem = _herhangi_biri_yuklem_mi(sol, cache)
        sag_yuklem = _herhangi_biri_yuklem_mi(sag, cache)

        # GERÇEK VERİ BULGUSU (6c5a9f46-sonuc4.xlsx, kullanıcı "sistematik
        # hata" tespiti, 2026-09-27): sol'da GERÇEK bir yüklem yokken
        # ("Odamız konforlu" gibi sıfır-kopula), aşağıdaki iki dal
        # (kopyalama VE yüklemsiz-iki-öbek) İKİSİ DE paylaşılan özneyi
        # sag'a taşımıyordu - bkz. _paylasilan_ozne_ileri_dagit. Bu yüzden
        # o dallardan ÖNCE denenir; uygun değilse (None dönerse) eski
        # davranışa (aşağıdaki dallar) sorunsuzca düşülür.
        if (not sol_yuklem) and toplam_ve_sayisi == 1:
            yeni_sag_ozne = _paylasilan_ozne_ileri_dagit(sol, sag, cache)
            if yeni_sag_ozne:
                return (sol, yeni_sag_ozne,
                        "ve: paylaşılan özne ileri dağıtıldı (ŞÜPHELİ)", True)

        if sol_yuklem and sag_yuklem:
            if _tokenler_parantez_guvenli_mi(sol, sag):
                return (sol, sag, "ve: iki bağımsız yüklem", False)
            continue  # PARANTEZ GÜVENLİĞİ: bölme bir parantezi ortadan kesiyor

        if (not sol_yuklem) and sag_yuklem and cache.yuklem_mi(sag[-1]) and toplam_ve_sayisi == 1:
            # paylaşılan/ortak SONDAKİ yüklem - sol tarafa kopyala.
            son_kelime_temiz = temiz_kelime(sag[-1]).casefold()
            kalip_uzunluk = cache.kalip_uzantisi_uzunlugu(sag)
            if kalip_uzunluk:
                # KULLANICI KARARI (2026-09-27): sondaki N kelime SÖZLÜKTE
                # (yuklem/davranisniyet/duygu/varlik) TAM olarak kayıtlı bir
                # kalıpsa (ör. "teşekkür ederiz" -> 2, "teşekkür etmek
                # istiyorum" -> 3 kelime), bu artık TAHMİN değil - kalıbı
                # BÜTÜN (N kelime) olarak kopyala, HAFIF_FIIL_YUZEY_FORMLARI
                # kilidiyle sadece bölmeyi iptal etmek yerine DOĞRU şekilde
                # böl. DÜZELTME (c74dcc92-sonuc4.xlsx): sabit "son 2 kelime"
                # yerine sözlükteki GERÇEK kalıp uzunluğu kullanılıyor - bkz.
                # modül docstring'i (3-4 kelimelik kalıp kaybı düzeltmesi).
                kopyalanan = sag[-kalip_uzunluk:]
                yeni_sol = sol + kopyalanan
                if _kopya_guvenli_mi(yeni_sol):
                    return (yeni_sol, sag,
                            "ve: ortak sondaki yüklem (sözlük kalıbı) kopyalandı (ŞÜPHELİ)",
                            True)
                continue  # PARANTEZ GÜVENLİĞİ (bkz. _kopya_guvenli_mi)
            if son_kelime_temiz in HAFIF_FIIL_YUZEY_FORMLARI:
                # GERÇEK VERİ BULGUSU (2026-09-27): sondaki yüklem bir
                # hafif/destek fiilse ("teşekkür ederiz" vb.) kalıbın isim
                # kısmı kaybolabilir - güvenli tarafta kal, bölme (bkz.
                # HAFIF_FIIL_YUZEY_FORMLARI yorumu).
                continue
            if son_kelime_temiz in DEGIL_YUZEY_FORMLARI:
                # GERÇEK VERİ BULGUSU (45e47ff7-sonuc4.xlsx, 2026-09-27):
                # çıplak "değil" rastgele sol tarafa kopyalanamaz, anlamı
                # tersine çevirebilir - güvenli tarafta kal, bölme (bkz.
                # DEGIL_YUZEY_FORMLARI yorumu).
                continue
            if son_kelime_temiz in DETACHED_EKFIIL_KELIMELERI and len(sag) >= 2:
                # Ayrı yazılmış ek-fiil ("idi"/"imiş"/"ise" ve kişi
                # çekimleri) TEK BAŞINA anlamsız - hemen önündeki içerik
                # kelimesiyle BİRLİKTE kopyala ("harika" + "idi").
                kopyalanan = sag[-2:]
                yeni_sol = sol + kopyalanan
                if _kopya_guvenli_mi(yeni_sol):
                    return (yeni_sol, sag,
                            "ve: ortak sondaki yüklem (ayrı ek-fiil) kopyalandı (ŞÜPHELİ)",
                            True)
                continue  # PARANTEZ GÜVENLİĞİ (bkz. _kopya_guvenli_mi)
            # GERÇEK VERİ BULGUSU (e57f67f1-sonuc4.xlsx, 2026-09-27): bu
            # VARSAYILAN (sözlükte kayıtlı olmayan, ayrı ek-fiil de olmayan)
            # tek-kelime kopyalama dalı önceden "yüksek güvenli" (ŞÜPHELİ
            # DEĞİL) sayılıyordu, ama 30 gerçek örneklik rastgele bir
            # örneklemde %17'si ciddi anlam kaybına uğramış bulundu - üç
            # farklı kök neden: (a) "ve"nin iki tarafı da aslında TEK bir
            # bileşik yüklemin ortak NESNELERİYSE ("çatıyı ve restoranı
            # görebiliyordum ama karanlıktı" -> "çatıyı karanlıktı" gibi
            # anlamsız bir sonuç), (b) SOL taraf aslında kendi başına TAM
            # bir yüklüme sahipken (zeyrek'in tanıyamadığı bir çekim/kalıp
            # yüzünden) yanlışlıkla bu kopyalama koluna düşülüyorsa ("liste
            # başıydı" + "gitti" kopyalanınca "liste başıydı gitti"), (c)
            # ek-siz/çekimsiz sıfır-kopula sıfatlarda ("muhteşem", "temiz"
            # gibi) kopyalanan yüklemin doğru eklenmemesi (okunaklı ama
            # gramatik olarak bozuk, ör. "Kahvaltı muhteşem büyüktü!").
            # Kullanıcı kararı (2026-09-27): bu üç alt-durumu ayrı ayrı
            # ayırt etmeye çalışmak yerine (özellikle (a) güvenilir şekilde
            # tespit edilemiyor), GÜVENLİ tarafta kalınıp bu dal da artık
            # ŞÜPHELİ işaretleniyor - kullanıcı Excel'de filtreleyip elle
            # son kontrolü kendisi yapacak.
            yeni_sol = sol + [sag[-1]]
            if _kopya_guvenli_mi(yeni_sol):
                return (yeni_sol, sag, "ve: ortak sondaki yüklem kopyalandı (ŞÜPHELİ)", True)
            continue  # PARANTEZ GÜVENLİĞİ (bkz. _kopya_guvenli_mi)

        if (not sol_yuklem) and (not sag_yuklem):
            # KULLANICI KARARI (2026-09-27, ÖNCELİK K) - _ortak_onek_sonek_dagit
            # ARTIK BURADAN ÇAĞRILMIYOR: "[ORTAK ÖNEK] TERİM1 ve TERİM2
            # [ORTAK SONEK]" tahmini, GERÇEK verideki 14 örneğin sadece
            # 2'sinde ("Agnes Agnieszka harika bir su aerobiği ve fitness
            # eğitmeni." ve "...minibar ve kasa mevcut.") doğru çalışıyordu -
            # kalan 12'si (%86) FARKLI FARKLI dilbilgisel nedenlerle
            # (TERİM1'in aslında kendi başına TAM/bağımsız bir isim öbeği
            # olması - "Çok güzel bir otel ve mükemmel hizmet." gibi; SONEK'in
            # hâl eki gerektirmesi ve bu hâl ekinin bağlaçlı yapıda sadece SON
            # isme yazılması - "Olağanüstü hizmet ve konuma sahip." gibi;
            # kalıbın aslında paylaşılan bir SONEK değil paylaşılan bir ÖZNE
            # olması - "Sahili akşamları sessiz, ve huzur verici." gibi)
            # yanlış/garip sonuç üretiyordu - kullanıcının kendi tabiriyle:
            # "kesinlikle Agnes'i gözden çıkarıp daha genel bir düzeltme
            # yapmalıyız". Bu FARKLI nedenlerin her biri için ayrı bir
            # güvenlik kontrolü eklemek (ör. SONEK'te iyelik eki arama, hâl
            # eki uyuşmazlığı tespiti, virgül koruması) hem riskli hem de
            # yeni örneklerde yine kaçırma ihtimali yüksek görüldüğü için,
            # kural TAMAMEN devre dışı bırakıldı - artık bu durumda doğrudan
            # aşağıdaki daha güvenli "yüklemsiz iki farklı öbek" (sade 've'den
            # ikiye bölme) davranışına düşülüyor. _ortak_onek_sonek_dagit
            # fonksiyonu, geçmiş referans/belgeleme amacıyla dosyada duruyor
            # ama artık HİÇBİR YERDEN ÇAĞRILMIYOR.
            # GERÇEK VERİ BULGUSU (6c5a9f46-sonuc4.xlsx, kullanıcı "yaptıkça
            # ileri gidelim" onayıyla 2026-09-27, ÖNCELİK F - kullanıcının
            # sıralamasındaki "1 numara"): bu dal, DİĞER "tahmin" dallarının
            # (kopyalama varyantları, _ortak_onek_sonek_dagit,
            # _paylasilan_ozne_ileri_dagit - hepsi toplam_ve_sayisi == 1 ile
            # korunuyor) AKSİNE bu korumaya sahip DEĞİLDİ - halbuki AYNI
            # "iki taraf da zeyrek'e göre yüklemsiz, yani KANITSIZ/tahmini"
            # risk sınıfına giriyor (farkı: "iki bağımsız yüklem" dalı
            # GERÇEK/doğrulanmış yüklem kanıtına dayandığı için korumasız
            # kalabiliyor - bu dal öyle değil). Gerçek veride BİRDEN FAZLA
            # 've' olduğunda bu dal zincirleme çalışıp anlamsız/sahipsiz
            # parçalar üretiyordu, ör.:
            #   "...otobüse sadece 10 dakika ve mağazaların ve güzel
            #   manzaranın bulunduğu limana 5-6 dakika uzaklıkta." ->
            #   "...10 dakika." + "Mağazaların." (!) + "Güzel manzaranın
            #   bulunduğu limana 5-6 dakika uzaklıkta." - ortadaki parça
            #   ("Mağazaların.") TEK BAŞINA anlamsız, sahipsiz bir tamlayan
            #   eki kalıntısı (aslında "mağazaların VE güzel manzaranın"
            #   TEK bir bileşik tamlayan öbeği, ayrı cümleler değil).
            #   Benzer gerçek örnekler: "Girit'in batısındaki en güzel
            #   plajlara ve Hanya'ya yakın, sakin ve şirin bir apart otel."
            #   -> "...plajlara." + "Hanya'ya yakın, sakin." + "Şirin bir
            #   apart otel." (ilk parça sahipsiz/anlamsız); "Mutfaktaki
            #   Bayram ve ekibine, ... Bourak ve tüm yemek salonu ekibine
            #   bravo!" -> "Mutfaktaki Bayram." (!) + ... (bir isim tek
            #   başına ayrı cümle sanılmış).
            # Kullanıcı kararı: DİĞER tahmin dallarıyla TUTARLI olacak
            # şekilde bu dal da artık SADECE toplam_ve_sayisi == 1 iken
            # dener - birden fazla 've' varsa kural hiç tetiklenmez, cümle
            # bölünmeden ("bölünmedi") bütün kalır (yanlış/sahipsiz parça
            # üretmektense güvenli tarafta kalınır - boyut/duygu bütün
            # cümleden yine de çıkarılabilir).
            if toplam_ve_sayisi == 1:
                son_sol = temiz_kelime(sol[-1]).casefold()
                son_sag = temiz_kelime(sag[-1]).casefold()
                if son_sol and son_sag and son_sol != son_sag:
                    if _tokenler_parantez_guvenli_mi(sol, sag):
                        return (sol, sag, "ve: yüklemsiz iki farklı öbek (ŞÜPHELİ)", True)
                    continue  # PARANTEZ GÜVENLİĞİ

        # başka örtüşmeyen durum (örn. sadece sol tarafta yüklem) -
        # şimdilik güvenli tarafta kalıp bu "ve"yi atlıyoruz, sonraki
        # "ve" varsa onu deneriz.
    return None


def _ve_zincirini_coz(tokenlar, cache, kural_onek=""):
    """_ve_ile_bol'u, kalan sağ tarafta yeni 've' bulundukça tekrar tekrar
    uygular (örn. 'X ve Y ve Z YÜKLEM' gibi zincirler için)."""
    sonuclar = []
    kalan = tokenlar
    while True:
        bulunan = _ve_ile_bol(kalan, cache)
        if bulunan is None:
            sonuclar.append(Parca(parcayi_birlestir(kalan), kural_onek + "(bölünmedi)", False))
            break
        sol, sag, kural, supheli = bulunan
        sonuclar.append(Parca(parcayi_birlestir(sol), kural_onek + kural, supheli))
        # sağ taraf başka bir 've' içerebilir - onu da işleriz
        if any(temiz_kelime(t).casefold() == "ve" for t in sag):
            kalan = sag
            continue
        sonuclar.append(Parca(parcayi_birlestir(sag), kural_onek + kural, supheli))
        break
    return sonuclar


def _var_yok_ile_bol(tokenlar):
    """'var'/'yok' kelimesinden hemen sonra hâlâ içerik varsa, orada
    böler (tek seviye - çağıran tekrar çağırarak zincirleyebilir).
    GERÇEK VERİ BULGUSU (06abbe76-sonuc4.xlsx, 2026-09-27, ÖNCELİK C): bu
    kural HİÇ parantez farkındalığı olmadan İLK 'var'/'yok' kelimesinde
    bölüyordu - ama gerçek veride 'var'/'yok' sık sık bir parantezin
    İÇİNDE geçiyor (ör. "...(sabahları yiyecek başka bir şey yok ve...
    bile)." - buradaki 'yok' parantezin içinde), bu durumda İLK 'var'/
    'yok'ta bölmek parantezi ortadan kesiyordu. DÜZELTME: artık İLK değil,
    bölmenin GÜVENLİ olduğu (sol tarafın kendi içinde kapanmamış bir '('
    bırakmadığı) İLK 'var'/'yok' konumu seçiliyor - güvenli bir konum
    yoksa hiç bölünmez."""
    for i, t in enumerate(tokenlar):
        if temiz_kelime(t).casefold() in VARLIK_YOKLUK_KELIMELERI:
            if i + 1 < len(tokenlar):
                sol = tokenlar[: i + 1]
                if _derinlik_ilerlet(" ".join(sol), 0) != 0:
                    continue  # PARANTEZ GÜVENLİĞİ - bu konumu atla, sonrakini dene
                return sol, tokenlar[i + 1:]
    return None


def _virgul_ile_bol(metin, cache):
    """Virgülle ayrılmış parçaların HEPSİ kendi yüklemine sahipse hepsini
    ayrı parça yapar. Değilse (karışıksa) HİÇ dokunmaz, [metin] döner."""
    parcalar_ham = [p.strip() for p in metin.split(",")]
    parcalar_ham = [p for p in parcalar_ham if p]
    if len(parcalar_ham) < 2:
        return None
    hepsi_yuklemli = all(
        _herhangi_biri_yuklem_mi(ham_tokenlara_ayir(p), cache) for p in parcalar_ham
    )
    if not hepsi_yuklemli:
        return None
    if not _parcalar_parantez_guvenli_mi(parcalar_ham):
        return None  # PARANTEZ GÜVENLİĞİ (bkz. modül üstü açıklama)
    return parcalar_ham


def _liste_ve_ozne_dagit(metin, cache):
    """KULLANICI KURALI (2026-09-26, gerçek örnek "Ucuz, temiz ve rahat
    bir otel."): virgülle ayrılmış kısa TERİMLER (yüklemsiz, örn. sıfat
    listesi) son terimle 've' bağlanmış ve 've'den hemen sonra bir
    ÖZNE/isim öbeği geliyorsa, sondaki 've' de tıpkı virgül gibi davranır
    - ARADAKİ ÖZNE HER TERİME dağıtılır. Kullanıcının kendi ifadesiyle:
    "terim, terim ve terim + sonrasında bir kaç kelime içinde özne varsa
    son ve, gibi davranır" - "Ucuz, temiz ve rahat bir otel." ->
    "Ucuz bir otel.", "Temiz bir otel.", "Rahat bir otel." (kullanıcı
    ideal sonucu "ucuz otel/temiz otel/rahat otel" olarak verdi, "bir"
    kelimesini atlamak yerine metne sadık kalıp OLDUĞU GİBİ dağıtıyoruz -
    kullanıcı bunun da doğru olacağını onayladı: "bu da doğru").

    Kalıp uymuyorsa (virgül yok, 've' yok, ya da 've'den sonra tek
    kelimeden fazlası - yani dağıtılacak bir özne kuyruğu - yoksa, ya da
    terimlerden biri kendi başına bir YÜKLEM içeriyorsa - o zaman bu
    farklı bir kalıp, örn. bağımsız cümleler listesi) None döner, çağıran
    taraf eski/daha basit bölme davranışına düşer (kullanıcı bunu da
    kabul etti: "senin yazdığında ucuz ayrı, temiz ayrı, rahat bir otel
    ayrı satırda çıkıyorsa bu da doğru")."""
    if "," not in metin:
        return None
    ve_eslesmeleri = list(re.finditer(r"\bve\b", metin, re.IGNORECASE))
    if len(ve_eslesmeleri) != 1:
        # GERÇEK VERİ BULGUSU (2026-09-26, sonuc4.xlsx üzerinde görüldü):
        # metinde BİRDEN FAZLA 've' varsa (ör. "...otobüse 10 dakika VE
        # mağazaların VE güzel manzaranın bulunduğu limana...") bu kural
        # yanlış/iç içe geçmiş bir yapıyı basit bir liste sanıp anlamsız
        # parçalar üretiyordu. Güvenlik için: SADECE tam olarak TEK 've'
        # varsa bu kural denenir.
        return None
    son_ve = ve_eslesmeleri[0]
    sol_metin = metin[: son_ve.start()].strip().rstrip(",")
    sag_metin = metin[son_ve.end():].strip()
    if "," not in sol_metin:
        return None

    terimler = [t.strip(" .") for t in sol_metin.split(",")]
    terimler = [t for t in terimler if t]
    if len(terimler) < 2 or len(terimler) > 4:
        return None
    # GERÇEK VERİ BULGUSU: terimlerin KISA (tek/iki kelimelik sıfat gibi)
    # olması gerekir - uzun bir alt cümleyi (ör. "havaalanına giden
    # otobüse sadece 10 dakika") "terim" sanıp buraya dağıtmak anlamsız
    # sonuçlar üretiyordu. Güvenlik için: her terim EN FAZLA 3 kelime.
    if any(len(t.split()) > 3 for t in terimler):
        return None
    # PARANTEZ GÜVENLİĞİ (06abbe76-sonuc4.xlsx, 2026-09-27, GERÇEK VERİ):
    # "Et (hindi, tavuk) ve balık (çoğunlukla ızgara)." gibi cümlelerde
    # sol_metin'in VİRGÜLLE bölünmesi ("Et (hindi" / "tavuk)") TEK BAŞINA
    # (kopyalamadan bağımsız) bir parantezi ortadan kesebiliyor - bu, GERÇEK
    # bir PARÇALAMA (terimler birbirinin kopyası değil) olduğu için burada
    # sınır-tabanlı (taban sıfırlı) kontrol doğru araç.
    if not _parcalar_parantez_guvenli_mi(terimler):
        return None

    sag_tokenlar = ham_tokenlara_ayir(sag_metin)
    if len(sag_tokenlar) < 2:
        return None  # 've'den sonra TEK kelime varsa dağıtılacak özne yok
    if len(sag_tokenlar) > 7:
        return None  # 've'den sonrası çok uzunsa muhtemelen basit bir
        # "terim ve terim özne" kalıbı değil, başka bir cümle yapısı

    son_terim = sag_tokenlar[0]
    ozne_kuyruk = sag_tokenlar[1:]
    tum_terimler = terimler + [son_terim]

    # Terimlerden biri (ya da özne kuyruğu) kendi YÜKLEMİYSE bu farklı bir
    # kalıp (bağımsız cümleler listesi) - buraya karışmıyoruz.
    if any(cache.yuklem_mi(t) for t in tum_terimler):
        return None
    if _herhangi_biri_yuklem_mi(ozne_kuyruk, cache):
        return None

    sonuc = [parcayi_birlestir(t.split() + ozne_kuyruk) for t in tum_terimler]
    # PARANTEZ GÜVENLİĞİ (bkz. _kopya_guvenli_mi'nin modül üstü açıklaması -
    # ozne_kuyruk HER terime YİNELENEREK kopyalandığı için, TAM/BİRLEŞİK
    # sonuçların HER BİRİNİN kendi başına (taban sıfırlamadan) dengeli
    # olması kontrol edilir - ne SADECE ozne_kuyruk'un kendisi, ne de
    # taban sıfırlı sınır algoritması burada doğru/yeterli tek başına).
    if not all(_kopya_guvenli_mi([s]) for s in sonuc):
        return None
    return sonuc


def _liste_ortak_yuklem_dagit(metin, cache):
    """KULLANICI KURALI (2026-09-27, gerçek örnekler - 5b6c4ca7-sonuc4.xlsx
    üzerindeki yorumlar): "ÖZNE1, ÖZNE2 ve ÖZNE3 YÜKLEM." kalıbında
    (virgülle ayrılmış birden çok özne/isim öbeği + tek "ve" + sonunda TEK
    bir PAYLAŞILAN yüklem), yüklem HER ÖZNEYE ayrı ayrı dağıtılır - bu,
    _liste_ve_ozne_dagit'in "aynası": orada sondaki bir İSİM öbeği öne
    dağıtılıyordu (terimler yüklemsizdi), burada sondaki bir YÜKLEM her
    özneye dağıtılıyor (özneler yüklemsiz, ama SONDAKİ eleman gerçek bir
    yüklem). Örnekler:
      "Bu otelin muhteşem bir havuzu, harika yemekleri ve ... sevimli
      personeli var." -> "...havuzu var.", "...yemekleri var.",
      "...personeli var."
      "Karşılama sıcak, oda konforlu ve açık büfe kahvaltı iyiydi." ->
      "Karşılama sıcak iyiydi.", "Oda konforlu iyiydi.", "Açık büfe
      kahvaltı iyiydi." (kullanıcı onayı - kendi ifadesiyle "karşılama
      sıcak iyidi, oda konforu iyidi açık büfe kahvaltı iyiydi şeklinde
      üçlü olmasını beklerdim").

    _ve_ile_bol'daki "ortak sondaki yüklem kopyalandı" kuralıyla AYNI
    ek-fiil ayrımını kullanır (DETACHED_EKFIIL_KELIMELERI - "idi/imiş/ise"
    ayrı yazılmışsa önündeki kelimeyle birlikte alınır) VE AYNI sözlük
    tabanlı kalıp-uzatma mekanizmasını (cache.kalip_uzantisi_uzunlugu) kullanır
    - bkz. modül docstring'i, "CANLI VERİ TESTİ SONRASI EK GÜVENLİK KİLİDİ"
    bölümü.

    Kalıp uymuyorsa (virgül yok, 've' birden fazla/hiç yok, terimlerden
    biri zaten kendi yüklemine sahip, ya da terimler/sayı sınırları
    aşılıyorsa) None döner, çağıran taraf eski davranışa düşer. Uyuyorsa
    (liste_sonucu, ek_kural_notu) ikilisi döner - ek_kural_notu normalde
    "" (boş), sadece sözlük kalıbıyla genişletme uygulandıysa dolu bir
    ŞÜPHELİ notu taşır (çağıran bunu kural etiketine eklemeli)."""
    if "," not in metin:
        return None
    ve_eslesmeleri = list(re.finditer(r"\bve\b", metin, re.IGNORECASE))
    if len(ve_eslesmeleri) != 1:
        # GÜVENLİK: tıpkı diğer liste/ve kurallarında olduğu gibi - birden
        # fazla "ve" varsa iç içe geçmiş karmaşık bir yapı riski var,
        # denenmiyor (bkz. _ve_ile_bol'daki AYNI gerekçe).
        return None
    son_ve = ve_eslesmeleri[0]
    sol_metin = metin[: son_ve.start()].strip().rstrip(",")
    sag_metin = metin[son_ve.end():].strip()
    if "," not in sol_metin:
        return None

    onceki_terimler = [t.strip(" .") for t in sol_metin.split(",")]
    onceki_terimler = [t for t in onceki_terimler if t]
    if len(onceki_terimler) < 2:
        return None
    # PARANTEZ GÜVENLİĞİ (06abbe76-sonuc4.xlsx, 2026-09-27, GERÇEK VERİ -
    # bkz. _liste_ve_ozne_dagit'teki AYNI kontrol/gerekçe): sol_metin'in
    # virgülle bölünmesi TEK BAŞINA bir parantezi ortadan kesebilir.
    if not _parcalar_parantez_guvenli_mi(onceki_terimler):
        return None

    sag_tokenlar = ham_tokenlara_ayir(sag_metin)
    if len(sag_tokenlar) < 2:
        return None  # 've'den sonra sadece yüklem varsa bu _ve_ile_bol'un işi

    if not cache.yuklem_mi(sag_tokenlar[-1]):
        return None  # sonda gerçek bir yüklem yoksa bu kalıp değil

    son_kelime_temiz = temiz_kelime(sag_tokenlar[-1]).casefold()
    ek_kural_notu = ""
    kalip_uzunluk = cache.kalip_uzantisi_uzunlugu(sag_tokenlar)
    if kalip_uzunluk:
        # KULLANICI KARARI (2026-09-27): sözlükte (yuklem/davranisniyet/
        # duygu/varlik) sondaki N kelime TAM olarak kayıtlı bir kalıpsa (ör.
        # "teşekkür ediyoruz" -> 2, "teşekkür etmek istiyorum" -> 3 kelime),
        # bunu ARTIK bölmeyi iptal etmek yerine DOĞRU şekilde bölebiliriz -
        # kalıbı BÜTÜN (N kelime) olarak her özneye dağıt. DÜZELTME
        # (c74dcc92-sonuc4.xlsx): sabit "son 2 kelime" yerine sözlükteki
        # GERÇEK kalıp uzunluğu kullanılıyor (bkz. modül docstring'i).
        yuklem_tokenlar = sag_tokenlar[-kalip_uzunluk:]
        son_terim_tokenlar = sag_tokenlar[:-kalip_uzunluk]
        ek_kural_notu = "sözlük kalıbıyla genişletildi (ŞÜPHELİ)"
    elif son_kelime_temiz in HAFIF_FIIL_YUZEY_FORMLARI:
        # GERÇEK VERİ BULGUSU (f34b4241-sonuc4.xlsx, 2026-09-27): sondaki
        # yüklem bir hafif/destek fiilse ("teşekkür ediyoruz", "hayran
        # kaldık", "karar verdim" gibi isim+yardımcı fiil kalıpları) VE
        # sözlükte bu spesifik kalıp KAYITLI DEĞİLSE (yukarıdaki kontrol
        # zaten yakalardı), kalıbın İSİM kısmı yanlışlıkla sadece SON terime
        # yapışıp kalıyor, diğer terimlere anlamsız çıplak yardımcı fiil
        # dağıtılıyor. Güvenli taraf: bu liste dağıtım kuralı hiç
        # tetiklenmesin (bkz. HAFIF_FIIL_YUZEY_FORMLARI yorumu). Kullanıcı
        # kararı (2026-09-27): sözlükte YENİ kalıp fark edilirse sözlüğe
        # eklenecek - bu kapalı liste sadece sözlüğün henüz kapsamadığı
        # durumlar için bir SON güvenlik ağı.
        return None
    elif son_kelime_temiz in DEGIL_YUZEY_FORMLARI:
        # GERÇEK VERİ BULGUSU (45e47ff7-sonuc4.xlsx, 2026-09-27): çıplak
        # "değil" liste dağıtımında da AYNI risk - her özneye anlamsız/
        # yanlış bir olumsuzlama yapıştırılabilir. Güvenli taraf: bölme
        # (bkz. DEGIL_YUZEY_FORMLARI yorumu).
        return None
    elif son_kelime_temiz in DETACHED_EKFIIL_KELIMELERI and len(sag_tokenlar) >= 3:
        yuklem_tokenlar = sag_tokenlar[-2:]
        son_terim_tokenlar = sag_tokenlar[:-2]
    else:
        yuklem_tokenlar = sag_tokenlar[-1:]
        son_terim_tokenlar = sag_tokenlar[:-1]

    if not son_terim_tokenlar:
        return None

    son_terim = parcayi_birlestir(son_terim_tokenlar, buyuk_harfle_basla=False).rstrip(".")
    tum_terimler = onceki_terimler + [son_terim]

    # GERÇEK VERİ BULGUSU: burada terimler (_liste_ve_ozne_dagit'in aksine)
    # TAM İSİM ÖBEKLERİ olabiliyor ("çocuklarımızı ailenin bir parçası gibi
    # hissettiren sevimli personeli" gibi) - o yüzden kelime sınırı daha
    # gevşek, ama yine de güvenlik için bir üst sınır var.
    if len(tum_terimler) < 2 or len(tum_terimler) > 5:
        return None
    if any(len(t.split()) > 9 for t in tum_terimler):
        return None

    # Terimlerden HİÇBİRİ kendi başına bir yüklem içermemeli - içeriyorsa bu
    # farklı bir kalıp (bağımsız cümleler listesi), buraya karışmıyoruz.
    if any(_herhangi_biri_yuklem_mi(ham_tokenlara_ayir(t), cache) for t in tum_terimler):
        return None

    yuklem_metni = " ".join(yuklem_tokenlar)
    sonuc = [parcayi_birlestir(t.split() + yuklem_metni.split()) for t in tum_terimler]
    # PARANTEZ GÜVENLİĞİ (06abbe76-sonuc4.xlsx, 2026-09-27, bkz.
    # _kopya_guvenli_mi'nin modül üstü açıklaması): yuklem_tokenlar HER
    # özneye YİNELENEREK kopyalandığı için, TAM/BİRLEŞİK sonuçların HER
    # BİRİNİN kendi başına (taban sıfırlamadan) dengeli olması kontrol
    # edilir - ne SADECE yuklem_tokenlar'ın kendisi, ne de taban sıfırlı
    # sınır algoritması burada doğru/yeterli tek başına.
    if not all(_kopya_guvenli_mi([s]) for s in sonuc):
        return None
    return sonuc, ek_kural_notu


def _sonuc_baglaci_ile_bol(metin):
    metin_kucuk = metin.casefold()
    for baglac in SONUC_BAGLACLARI:
        idx = metin_kucuk.find(baglac)
        if idx > 0:  # başta değilse (başta olsaydı zaten tek parça)
            parcalar = (metin[:idx].strip(), metin[idx:].strip())
            if not _parcalar_parantez_guvenli_mi(parcalar):
                continue  # PARANTEZ GÜVENLİĞİ - başka bağlaç adayı dene
            return parcalar
    return None


def _tire_ile_bol(metin):
    if " - " not in metin:
        return None
    parcalar = [p.strip(" -") for p in metin.split(" - ")]
    parcalar = [p for p in parcalar if p]
    if len(parcalar) < 2:
        return None
    if not _parcalar_parantez_guvenli_mi(parcalar):
        return None  # PARANTEZ GÜVENLİĞİ (bkz. modül üstü açıklama)
    return parcalar


# GERÇEK VERİ BULGUSU (45e47ff7-sonuc4.xlsx, 2026-09-27, ÖNCELİK C): noktalı
# virgül (";") şu ana kadar hiç bir sınır olarak KULLANILMIYORDU - iki
# bağımsız yargıyı ayıran ";" olsa bile fragman tek parça kalıyordu (ör.
# "Oteldeki yemekler iyiydi; seçici değildik ve çocuklar da her zaman
# yiyecek bir şeyler buldu." cümlesinde ";"nin İKİ tarafı da kendi başına
# TAM birer yargı). KULLANICI KARARI: ";" normal bir NOKTA gibi KOŞULSUZ bir
# alt-cümle sınırı sayılsın. Virgülün aksine (ki çok daha gevşek/çok amaçlı
# kullanılır - liste ayracı, ara söz vb.) ";" Türkçe yorumlarda neredeyse
# HİÇBİR ZAMAN bir öbek/yüklem İÇİNDE kullanılmaz, bu yüzden "her iki taraf
# da kendi yüklemine sahip mi" gibi ek bir güvenlik kontrolüne GEREK
# duyulmadı - virgül kuralından farklı olarak koşulsuz bölünür.
def _noktali_virgul_ile_bol(metin):
    if ";" not in metin:
        return None
    parcalar = [p.strip() for p in metin.split(";")]
    parcalar = [p for p in parcalar if p]
    if len(parcalar) < 2:
        return None
    if not _parcalar_parantez_guvenli_mi(parcalar):
        return None  # PARANTEZ GÜVENLİĞİ (bkz. modül üstü açıklama)
    return parcalar


def _noktalamasiz_yuklem_taramasi(tokenlar, cache):
    """Noktalama/virgül/ve/var-yok hiçbiri devreye girmediyse ve fragman
    2+ yüklem içeriyorsa: soldan sağa tarayıp her yüklemde keser (EN
    DÜŞÜK güvenli/ŞÜPHELİ kural). Her kesilen alt-parça daha sonra ayrıca
    've' zincirinden geçirilir (çağıran tarafından).

    GERÇEK VERİ BULGUSU (1a5e8e62-sonuc4.xlsx ve 5b6c4ca7-sonuc4.xlsx,
    kullanıcının "Yorum" sütunu, ÖNCELİK G, 2026-09-27) - KOŞUL (-sa/-se)
    YAN CÜMLESİ ORTADAN KESİLİYORDU: bu tarama, bir koşul yan cümlesinin
    KENDİ (gerçek, 'Cond' etiketli) yüklemine varmadan ÖNCE, aradaki
    rastgele bir kelime yüzünden ERKEN kesiyordu:
      - "Eğer böyle bir şey arıyorsanız, ..." -> "Eğer." (!) diye tek
        kelimelik anlamsız bir parça üretiliyordu - "eğer" (bağlaç, 'if')
        zeyrek'e göre AYNI ZAMANDA "eğmek" (bükmek) fiilinin geniş zaman
        3. tekil çekimiyle ("eğ-er") eşsesli, ve bu YANLIŞ okuma
        yuklem_mi() tarafından gerçek bir yüklem sayılıyordu. Kullanıcı
        notu: "Doğru ama eğeri bölmeseydin daha iyi olurdu."
      - "...lüks bir tatil köyü olmaya devam edeceklerse birkaç adım daha
        yukarı çıkmaları gerekiyor." -> "...olmaya." diye kesiliyordu -
        "olmaya" bir MASTAR/amaç eki almış (finit/çekimli bir cümle-sonu
        yüklemi DEĞİL) ama yuklem_mi()'nin "morfemin İLK öğesi 'Verb'se
        True" kısayolu bunu ayırt edemiyor, asıl koşul yüklemi
        ("edeceklerse") hiç görülmeden erken kesim yapılıyordu. Kullanıcı
        notu: "Neden bölünmüş bir de anlamsız bir yerden bölünmüş."
    Kullanıcı talebi (2026-09-27, verbatim): "se sa ile şartlı kısımlarda
    yükleme kadar devam etsin diyemiyor muyuz?" - Çözüm: fragmanda
    İLERİDE (henüz ulaşılmamış) GERÇEK bir koşul (Cond) yüklemi varsa,
    ona varılana kadar ARADAKİ diğer (koşullu OLMAYAN) yüklem adaylarında
    KESİLMEZ, birikmeye devam edilir - koşul yan cümlesi kendi gerçek
    yüklemiyle BÜTÜN kalır. Koşul yüklemine ulaşılınca (ya da fragmanda
    hiç koşul yüklemi yoksa) eski davranışa (o noktada kes) dönülür -
    bu yüzden 'olsa'/'gerekirse' gibi tek-koşullu, sıradan durumlarda
    (bkz. TEST 15, 43) davranış DEĞİŞMİYOR."""
    kosullu_indeksler = [i for i, t in enumerate(tokenlar) if cache.kosullu_mu(t)]
    kesimler = []
    mevcut = []
    for i, t in enumerate(tokenlar):
        mevcut.append(t)
        if cache.yuklem_mi(t):
            ileride_kosullu_var = any(k > i for k in kosullu_indeksler)
            if ileride_kosullu_var and not cache.kosullu_mu(t):
                continue  # koşul yan cümlesinin kendi yüklemine kadar bekle
            kesimler.append(mevcut)
            mevcut = []
    if mevcut:
        if kesimler:
            kesimler[-1] = kesimler[-1] + mevcut
        else:
            kesimler.append(mevcut)
    return kesimler


# =====================================================================
# ÖNCELİK L (2026-09-27, cd20f901-sonuc4.xlsx, kullanıcı talebi: "bazı
# cümlelerde belki 1K'dan fazla cümle hiç noktalama işaretine sahip
# değil") - DEV NOKTALAMASIZ CÜMLE BÖLME (kullanıcı algoritması)
# =====================================================================
# GERÇEK VERİ BULGUSU: cd20f901-sonuc4.xlsx'te 2601 benzersiz cümlenin
# 63'ü (%2,4) HİÇBİR noktalama işareti içermiyor - kullanıcının tüm gerçek
# veri setinde bunun 1000+ olması makul. Bu 63'ün bir kısmı kısa/atomik
# ("Gerçekten…", "Otelin…") ama önemli bir kısmı 100-300+ kelimelik DEV
# bloklar - içinde onlarca ayrı düşünce/cümle var ama TEK bir noktalama
# işareti bile yok (ör. Sıra 187095/Cümle 1, 100+ kelime: "Rutubet
# Çalışanlar çok güler yüzlü ve ellerinden geleni yapıyorlar Ortam çok
# güzel çam ağaçları ve diğer bitkiler çok güzel ve bakımlı deniz güzel
# Yemekler bol her şey var fakat kahvaltı dışındaki yemekler lezzetli
# değil 2 oda deneyimim oldu...").
# Mevcut kural seti (ve/var-yok/virgül/tire/vb.) bu bloklarda İLK bulduğu
# tek bir sınırda (ör. ilk "ve" ya da "var/yok") kesip GERİYE KALAN
# kısmı (hâlâ onlarca ayrı cümle içeren) TEK bir parça olarak bırakıyordu
# - ör. bir kesim şöyle çıkıyordu: "Fakat sanırım oda içi havayı sirküle
# ediyor Rutubet olması çok normal fakat kapılarda sineklik olmaması
# normal değil Kertenkele örümcek..." - bu TEK "parça" içinde en az 3
# farklı, alakasız boyut (klima, rutubet, böcekler) karışmış durumda,
# yani boyut/duygu artık grup bazında bile net çıkarılamıyor.
# KULLANICI KARARI: bu "dev noktasız cümle"ler artık şu ana kadar
# yazdığımız HİÇBİR kurala (ve, var/yok, virgül, tire, noktalı virgül,
# noktalamasız yüklem taraması dahil) TABİ TUTULMUYOR - tamamen ayrı,
# kendi başına bir dala yönlendiriliyor. "Dev noktasız cümle" sayılma
# şartı: (1) metinde HİÇ noktalama işareti yok (. , ; : ! ? ( ) - – — …)
# VE (2) kelime sayısı DEV_NOKTASIZ_KELIME_ESIGI'yi (15) aşıyor - kısa
# noktasız cümleler ("Gerçekten…" gibi) zaten atomik, bölünmeye ihtiyaç
# duymuyor, mevcut kural setine (özellikle noktalamasız yüklem taraması,
# len(tokenlar) > 8 şartıyla) bırakılıyor.
# KULLANICI ALGORİTMASI (verbatim akış): "tüm kelimleri diziye yerleştir.
# her bir elemana tek tek bak. özneyi tespit et. işaretle. sonrakine bak
# yine özne olabilir. sıralı özne gibi problem değil atla. taki yükleme
# kadar. yüklemi görünce işaretli özneden yükleme kadar kısmı parçala.
# sonra devam et." - kullanıcı sonradan netleştirdi: cümle bir isimle
# değil sıfat/zarfla başlıyorsa da aynı şekilde biriktirmeye baştan
# başlanır ("bir şekilde isim gelecek ve yüklem gelecek, yüklemle
# bitiriz") - yani pratikte ayrı bir "özne tespiti" adımına GEREK YOK:
# soldan sağa ilerlerken her kelime (POS'u ne olursa olsun) biriktirilir,
# SADECE cache.yuklem_mi() ile GERÇEK bir yüklem görüldüğünde o ana kadar
# biriken kısım bir PARÇA olarak kesilir, işaretçi sıfırlanıp bir sonraki
# kelimeden devam edilir. Art arda gelen isimler ("A B C" gibi sıralı
# özneler) bu yüzden zaten sorun değil - yüklem olmadıkları için kesim
# tetiklemiyorlar, aynı parçanın içinde birikmeye devam ediyorlar.
# Metnin sonunda yüklemsiz bir kalıntı kalırsa (kullanıcı: "artık cümle
# olmayan parçayı cümleymiş gibi son satıra ekleriz") bu kalıntı ÖNCEKİ
# parçaya BİRLEŞTİRİLMİYOR - _noktalamasiz_yuklem_taramasi'nın aksine -
# kendi başına AYRI bir SON parça olarak ekleniyor.
# Zeyrek'in "saçma sapan köke indirip" ürettiği yanlış özne/yüklem
# tespitleri (kullanıcının kendi ifadesiyle) - yani "Unk" sahte-parse'lar
# ve bilinen homograf tuzakları (güler/yetecek/var/yok) - burada da AYNI
# cache.yuklem_mi() üzerinden, mevcut tüm güvenlik filtreleriyle (ÖNCELİK
# H/I/J) birlikte otomatik olarak devam ediyor; ayrıca bir şey eklemeye
# gerek yok (kullanıcı: "önceki kullandığımız yapıları burada da
# kullanabiliriz").
# Üretilen HER parça ŞÜPHELİ işaretleniyor (kullanıcı: "şüpheli
# işaretleyebilirsin kontrol ederken rahat ederiz") - bu, diğer tüm
# tahmin/kopyalama kurallarıyla TUTARLI bir seçim.
# KASITLI OLARAK BURAYA DAHİL EDİLMEYEN bir incelik: ÖNCELİK G'deki koşul
# (Cond, -sa/-se) yan cümlesi ileri-bakma koruması bu yeni dalda YOK -
# kullanıcı bu dalın mevcut kuralların HİÇBİRİNE tabi olmamasını istedi,
# bu basitlik kasıtlı. Pratikte dev noktasız bloklar bu tür açık koşul
# yapılarını nadiren içeriyor gibi görünüyor; ileride gerçek veride bu
# tür bir örnek görülürse ayrıca ele alınabilir.
DEV_NOKTASIZ_KELIME_ESIGI = 15

_DEV_NOKTASIZ_NOKTALAMA_DESENI = re.compile(r"[.,;:!?()\-–—…]")


def _dev_noktasiz_cumle_mi(metin):
    """metin HİÇ noktalama işareti içermiyorsa VE kelime sayısı
    DEV_NOKTASIZ_KELIME_ESIGI'yi aşıyorsa True. Kesme işareti (') KASITLI
    OLARAK noktalama sayılmıyor - Türkçe'de özel isim + ek ayracı olarak
    ("Fatih'e", "İstanbul'da" gibi) çok yaygın, bunu noktalama saymak
    gerçek dev-noktasız cümlelerin çoğunu bu daldan KAÇIRIRDI."""
    if not metin:
        return False
    if _DEV_NOKTASIZ_NOKTALAMA_DESENI.search(metin):
        return False
    return len(metin.split()) > DEV_NOKTASIZ_KELIME_ESIGI


def _dev_noktasiz_cumle_bol(tokenlar, cache):
    """Bkz. ÖNCELİK L (modül üstü açıklama) - kullanıcı algoritması: soldan
    sağa ilerle, her kelimeyi biriktir, cache.yuklem_mi() ile GERÇEK bir
    yüklem görülünce o ana kadar biriken kısmı bir parça olarak kes ve
    baştan başla. Sona yüklemsiz bir kalıntı kalırsa (kullanıcı kararı)
    ÖNCEKİ parçaya birleştirilmez, kendi başına AYRI bir son parça olarak
    eklenir."""
    kesimler = []
    mevcut = []
    for t in tokenlar:
        mevcut.append(t)
        if cache.yuklem_mi(t):
            kesimler.append(mevcut)
            mevcut = []
    if mevcut:
        kesimler.append(mevcut)
    return kesimler


def fragmani_bol(fragman_metni, cache):
    """Bir 'Bağlaç Alt Cümle' fragmanını, modül docstring'indeki kural
    setine göre 1+ Parca'ya böler. Fragman zaten atomikse [Parca(orijinal
    metin, 'bölünmedi', False)] döner - çağıran taraf bunu "hiç
    değişmedi" olarak yorumlayıp satırı olduğu gibi bırakabilir."""
    metin = (fragman_metni or "").strip()
    if not metin:
        return [Parca(metin, "boş", False)]

    # -1) DEV NOKTASIZ CÜMLE (ÖNCELİK L, bkz. modül üstü açıklama) - TÜM
    # diğer kurallardan ÖNCE ve onlardan TAMAMEN BAĞIMSIZ kontrol edilir;
    # koşul sağlanırsa aşağıdaki kuralların HİÇBİRİ çalıştırılmaz.
    if _dev_noktasiz_cumle_mi(metin):
        dev_tokenlar = ham_tokenlara_ayir(metin)
        dev_kesimler = _dev_noktasiz_cumle_bol(dev_tokenlar, cache)
        if len(dev_kesimler) >= 2:
            return [
                Parca(parcayi_birlestir(k),
                      "dev noktalamasız cümle: yüklem taraması (ŞÜPHELİ)",
                      True)
                for k in dev_kesimler
            ]
        # hiç yüklem bulunamadıysa (dev_kesimler tek parça) normal akışa
        # düş - aşağıdaki kurallar zaten noktalama olmadığı için devreye
        # girmeyecek, en sonunda "bölünmedi" olarak kalacak.

    # 0) noktalı virgül - koşulsuz sınır, TÜM diğer kurallardan ÖNCE
    # uygulanır (bkz. _noktali_virgul_ile_bol). Her parça, geri kalan TÜM
    # kural setinden (tire/sonuç bağlacı/liste/virgül/ve/var-yok/
    # noktalamasız tarama) AYRI AYRI geçirilmesi için ÖZYİNELEMELİ olarak
    # tekrar fragmani_bol'a verilir.
    nv_bolum = _noktali_virgul_ile_bol(metin)
    if nv_bolum:
        nv_sonuclari = []
        for nv_parca in nv_bolum:
            for p in fragmani_bol(nv_parca, cache):
                if p.kural in ("bölünmedi", "boş"):
                    yeni_kural = "noktalı virgül sınırı"
                else:
                    yeni_kural = "noktalı virgül sınırı + " + p.kural
                nv_sonuclari.append(Parca(p.metin, yeni_kural, p.supheli))
        return nv_sonuclari

    sonuc_parcalari = []

    # 1) tire/liste ayracı
    tire_bolum = _tire_ile_bol(metin)
    ham_parcalar = tire_bolum if tire_bolum else [metin]
    tire_kural = "tire listesi" if tire_bolum else None

    for parca_metin in ham_parcalar:
        # 2) sonuç bağlacı ("bu nedenle" vb.)
        sb = _sonuc_baglaci_ile_bol(parca_metin)
        alt_parcalar_metin = list(sb) if sb else [parca_metin]
        sb_kural = "sonuç bağlacı" if sb else None

        for alt_metin in alt_parcalar_metin:
            # 2.5) 'terim, terim ve terim [özne]' -> özneyi her terime
            # dağıt (kullanıcı kuralı - bkz. _liste_ve_ozne_dagit).
            lvo = _liste_ve_ozne_dagit(alt_metin, cache)
            if lvo:
                etiketler = [e for e in [tire_kural, sb_kural, "liste + ve: özne her terime dağıtıldı"] if e]
                kural_metni = " + ".join(etiketler)
                for s in lvo:
                    sonuc_parcalari.append(Parca(s, kural_metni, False))
                continue

            # 2.6) 'özne, özne ve özne YÜKLEM' -> yüklemi her özneye dağıt
            # (kullanıcı kuralı - bkz. _liste_ortak_yuklem_dagit). 2.5'in
            # aynası: burada dağıtılan bir İSİM değil, sondaki YÜKLEM.
            loy_sonuc = _liste_ortak_yuklem_dagit(alt_metin, cache)
            if loy_sonuc:
                loy, loy_ek_kural = loy_sonuc
                etiketler = [e for e in [tire_kural, sb_kural, "liste: ortak yüklem her özneye dağıtıldı", loy_ek_kural or None] if e]
                kural_metni = " + ".join(etiketler)
                loy_supheli = bool(loy_ek_kural)
                for s in loy:
                    sonuc_parcalari.append(Parca(s, kural_metni, loy_supheli))
                continue

            # 3) virgül (hepsi kendi yüklemine sahipse)
            vb = _virgul_ile_bol(alt_metin, cache)
            virgul_parcalari = vb if vb else [alt_metin]
            vb_kural = "virgülle ayrılmış bağımsız yüklemler" if vb else None

            for vparca in virgul_parcalari:
                tokenlar = ham_tokenlara_ayir(vparca)

                # 4) var/yok (zincirleme - birden fazla olabilir)
                var_yok_parcalari = []
                kalan = tokenlar
                while True:
                    vy = _var_yok_ile_bol(kalan)
                    if vy is None:
                        var_yok_parcalari.append((kalan, False))
                        break
                    sol, sag = vy
                    var_yok_parcalari.append((sol, False))
                    kalan = sag

                for vy_tokenlar, _ in var_yok_parcalari:
                    if not vy_tokenlar:
                        continue
                    # 5) "ve" zinciri (her var/yok parçası için ayrı)
                    ve_sonuclari = _ve_zincirini_coz(vy_tokenlar, cache)

                    for parca in ve_sonuclari:
                        etiketler = [e for e in [
                            tire_kural, sb_kural, vb_kural,
                            "var/yok cümle sonu" if len(var_yok_parcalari) > 1 else None,
                            parca.kural if parca.kural != "(bölünmedi)" else None,
                        ] if e]
                        kural_metni = " + ".join(etiketler) if etiketler else "bölünmedi"
                        sonuc_parcalari.append(Parca(parca.metin, kural_metni, parca.supheli))

    # 6) hiçbir şey bölmediyse VE fragman uzun/çok-yüklemliyse: noktalamasız
    # yüklem taraması (en düşük güvenli kural).
    if len(sonuc_parcalari) == 1 and sonuc_parcalari[0].metin.strip(" .!?") == metin.strip(" .!?"):
        tum_tokenlar = ham_tokenlara_ayir(metin)
        yuklem_sayisi = sum(1 for t in tum_tokenlar if cache.yuklem_mi(t))
        if len(tum_tokenlar) > 8 and yuklem_sayisi >= 2:
            kesimler = _noktalamasiz_yuklem_taramasi(tum_tokenlar, cache)
            kesim_metinleri = [" ".join(k) for k in kesimler]
            if len(kesimler) >= 2 and not _parcalar_parantez_guvenli_mi(kesim_metinleri):
                kesimler = []  # PARANTEZ GÜVENLİĞİ - bu kuralı hiç uygulama
            if len(kesimler) >= 2:
                yeni_sonuclar = []
                for kesim in kesimler:
                    for parca in _ve_zincirini_coz(kesim, cache):
                        yeni_sonuclar.append(
                            Parca(parca.metin,
                                  "noktalamasız yüklem taraması (ŞÜPHELİ)"
                                  + (" + " + parca.kural if parca.kural != "(bölünmedi)" else ""),
                                  True)
                        )
                sonuc_parcalari = yeni_sonuclar

    if not sonuc_parcalari:
        sonuc_parcalari = [Parca(metin, "bölünmedi", False)]

    return sonuc_parcalari


# =====================================================================
# EXCEL OKUMA/YAZMA
# =====================================================================

def main():
    print("=" * 70)
    print("ALT CÜMLE BÖLME - V31 (ve/var-yok/virgül/sonuç bağlacı/tire + "
          "noktalamasız yüklem taraması; isim/fiil eşsesliliği ve emir kipi "
          "filtreleri; ayrı yazılmış ek-fiil kopyalama düzeltmesi; çoklu "
          "'ve' zincirleme koruması; zeyrek konsol çıktısı bastırıldı; "
          "boyut/İncelenecek/Teşhis sütunları çıktıda boşaltılıyor; "
          "'özne1, özne2 ve özne3 ORTAK YÜKLEM' kalıbında yüklem her "
          "özneye dağıtılıyor - liste dağıtımı; hafif/destek fiil (kalıp) "
          "kalıpları sözlükten (sozlukler.xlsx - yuklem/davranisniyet/"
          "duygu/varlik sayfaları) OKUNUYOR, TAM kalıp uzunluğuna göre "
          "(2-4 kelime) eşleştiriliyor; ÖNCELİK C (1. tur): noktalı virgül "
          "(';') artık nokta gibi koşulsuz bir alt-cümle sınırı; parantez "
          "güvenlik katmanı - hiçbir kural artık kapanmamış bir '('in "
          "ortasından bölme/kopyalama yapamıyor (44 grupta tespit edilen "
          "hata düzeltildi); 'değil' güvenlik kilidi - çıplak 'değil' "
          "artık rastgele sol tarafa kopyalanıp cümlenin anlamını tersine "
          "çeviremiyor; YENİ ÖNCELİK C (2. tur, 06abbe76-sonuc4.xlsx "
          "gerçek veri): _var_yok_ile_bol artık parantez içindeki var/yok'ta "
          "bölmüyor (tüm konumlar taranıp ilk GÜVENLİ konum seçiliyor); "
          "kopyalama güvenliği artık TAM birleşik parçayı (izole kuyruk "
          "değil) kontrol ediyor - 'sol' tarafın kopyalamadan ÖNCE zaten "
          "bozuk olduğu durumlar da yakalanıyor; liste dağıtımının kendi "
          "iç virgül bölmesi (terimler/onceki_terimler) artık ayrıca "
          "parantez güvenliğinden geçiyor; sözlükte KAYITLI OLMAYAN hafif "
          "fiil yüzey biçimleri için dahili kapalı liste "
          "(HAFIF_FIIL_YUZEY_FORMLARI) son bir güvenlik ağı olarak kalmaya "
          "devam ediyor; YENİ ÖNCELİK C (3. tur, e57f67f1-sonuc4.xlsx "
          "gerçek veri - V10'un kendi çıktısı doğrulandı, 4348 satırda "
          "SIFIR gerçek parantez kırılması bulundu): 've: ortak sondaki "
          "yüklem kopyalandı' kuralının VARSAYILAN (sözlükte kayıtlı "
          "olmayan/ayrı ek-fiil olmayan) dalı artık HER ZAMAN ŞÜPHELİ "
          "işaretleniyor - gerçek veride bu dalın %17 oranında ciddi anlam "
          "kaybına uğradığı görüldü, kullanıcı kararıyla güvenli tarafta "
          "kalınıp son kontrol kullanıcıya bırakıldı; YENİ ÖNCELİK D "
          "(1a5e8e62-sonuc4.xlsx, kullanıcının Excel 'Yorum' sütununa elle "
          "yaptığı inceleme): 'ORTAK ÖNEK+SONEK DAĞITIMI' - '[ORTAK ÖNEK] "
          "TERİM1 ve TERİM2 [ORTAK SONEK]' kalıbında (ör. 'harika bir su "
          "aerobiği ve fitness eğitmeni') artık HEM baştaki paylaşılan "
          "sıfat/belirteç grubu HEM sondaki paylaşılan başlık ismi POS "
          "etiketine dayalı bir sınır tespitiyle her iki tarafa da "
          "tamamlanıyor (ŞÜPHELİ) - bkz. _ortak_onek_sonek_dagit); YENİ "
          "ÖNCELİK E (6c5a9f46-sonuc4.xlsx, kullanıcının 341 satırlık elle "
          "incelemesi, 'SİSTEMATİK HATA' - kullanıcının en yüksek hacimli "
          "ve en net talep ettiği düzeltme): 'PAYLAŞILAN ÖZNE İLERİ "
          "DAĞITIMI' - '[ÖZNE] [YÜKLEM1] ve [YÜKLEM2].' kalıbında (ör. "
          "'Odamız konforlu ve temizdi.', 'Kahvaltı muhteşem ve çok "
          "büyüktü!') artık paylaşılan özne POS etiketine dayalı bir sınır "
          "tespitiyle sag'a da ÖNE eklenerek taşınıyor (ŞÜPHELİ) - önceden "
          "özne ikinci parçada ya tamamen kayboluyor ya da yüklem yanlış "
          "yöne kopyalanıp özneyi siliyordu; sol içinde virgül varsa veya "
          "sag zaten kendi ismine/öznesine sahipse kural devreye girmiyor "
          "- bkz. _paylasilan_ozne_ileri_dagit); YENİ ÖNCELİK F "
          "(6c5a9f46-sonuc4.xlsx gerçek veri, kullanıcının 'yaptıkça ileri "
          "gidelim' onayladığı sıralamadaki 1. madde): 've: yüklemsiz iki "
          "farklı öbek' dalı artık DİĞER tahmin dallarıyla (kopyalama "
          "varyantları, önek+sonek, paylaşılan özne) TUTARLI şekilde "
          "SADECE toplam_ve_sayisi == 1 iken tetikleniyor - önceden "
          "birden fazla 've' içeren cümlelerde zincirleme çalışıp "
          "'Mağazaların.' gibi sahipsiz/anlamsız parçalar üretebiliyordu, "
          "artık böyle durumlarda cümle bölünmeden bütün kalıyor; YENİ "
          "ÖNCELİK G (1a5e8e62/5b6c4ca7-sonuc4.xlsx, kullanıcı talebi: "
          "'se sa ile şartlı kısımlarda yükleme kadar devam etsin "
          "diyemiyor muyuz?'): KOŞUL (-sa/-se) YAN CÜMLESİ KORUMASI - "
          "'noktalamasız yüklem taraması' artık, fragmanda ileride gerçek "
          "bir koşul (Cond) yüklemi varsa ona varılana kadar aradaki "
          "diğer yüklem adaylarında ERKEN KESMİYOR (yeni cache.kosullu_mu() "
          "metoduyla tespit ediliyor) - önceden 'eğer' bağlaç/fiil "
          "eşsesliliği ('eğer' -> 'eğ-er' fiili) ve mastar/amaç eki almış "
          "finit-olmayan çekimler ('olmaya' gibi) koşul yan cümlesini "
          "kendi gerçek yükleminden ('arıyorsanız', 'edeceklerse' gibi) "
          "ÖNCE ortadan kesiyordu (ör. 'Eğer.' (!) tek başına anlamsız bir "
          "parça üretiliyordu) - bkz. _noktalamasiz_yuklem_taramasi; YENİ "
          "ÖNCELİK H (1a5e8e62/5b6c4ca7-sonuc4.xlsx, kullanıcı talebi: "
          "'1 ve 2'yi birlikte yapalım'): '_liste_ortak_yuklem_dagit HİÇ "
          "TETİKLENMİYOR' araştırması - 'güler' ('güler yüzlü' -> "
          "'gülmek' fiiliyle eşsesli) ve 'yetecek' ('yetecek kadar' -> "
          "'yetmek' fiiliyle eşsesli) deyimsel kullanımları artık gerçek "
          "bağımsız yüklem sayılmıyor (yeni SIFAT_FIIL_HOMOGRAF_TUZAKLARI "
          "listesi) - önceden bu iki kelime yüzünden liste dağıtım kuralı "
          "gereksiz yere devre dışı kalıp eski/hatalı kopyalama kuralına "
          "düşülüyordu; YENİ ÖNCELİK I (938c2c5a-sonuc4.xlsx - V16'nın "
          "GERÇEK veri/zeyrek ile çalıştırılmış çıktısının 19 örneklik tam "
          "taraması, kullanıcı talebi: 'güler isminin hemen halledelim'): "
          "'GÜLER' ÖZEL İSİM HOMOGRAF TUZAĞI - 'güler', yuklem_mi()'nin "
          "yanı sıra artık isim_mi() içinde de HİÇBİR ZAMAN gerçek bir "
          "isim/özel isim sınırı sayılmıyor (yeni "
          "OZEL_ISIM_HOMOGRAF_TUZAKLARI listesi) - önceden gerçek "
          "zeyrek'teki rakip 'Güler' özel isim okuması, "
          "_paylasilan_ozne_ileri_dagit'in özne/yüklem1 sınır-taramasını "
          "bir kelime erken durdurup 'yüzlü' gibi takip eden sıfatları "
          "kaybettiriyor, 'güler'i yanlışlıkla özneye dahil ediyordu (8/19 "
          "gerçek örnek etkilenmişti); YENİ ÖNCELİK J (74909c08/"
          "e74a5514-sonuc4.xlsx, çok turlu canlı TANI oturumu): "
          "ZEYREK'İN KENDİ 'Unk' (BİLİNMEYEN/PES) SAHTE-PARSE'I TUZAĞI - "
          "'edeceklerse' araştırmasının gerçek kök nedeni bulundu: zeyrek "
          "UZUN/gerçek çalıştırmada bazı çok-morfemli/nadir çekimler için "
          "ARA SIRA pes edip pos='Unk' sahte-parse dönebiliyor (izole "
          "testte aynı kelime sorunsuzdu) - bu 'Unk' parse, yuklem_mi/"
          "isim_mi/kosullu_mu'nun POS testlerinden yanlışlıkla 'geçip' "
          "metodun güvenli 'analiz yok' varsayılanını bozuyordu (isim_mi "
          "için özellikle riskli); yeni _gecerli_parseleri_ayikla() üç "
          "metotta da 'Unk' parse'ları eleyip güvenli varsayılana "
          "düşülmesini sağlıyor, yeni _analiz_getir() sarmalayıcısı da "
          "(deneysel mitigasyon) sonuç sadece 'Unk' ise aynı kelimeyi "
          "birkaç kez daha deniyor; YENİ ÖNCELİK K (97618b0f-sonuc4.xlsx, "
          "kullanıcıyla birlikte 14 GERÇEK örneğin TAMAMININ elle "
          "incelenmesi, kullanıcı kararı: 'kesinlikle Agnes'i gözden "
          "çıkarıp daha genel bir düzeltme yapmalıyız'): '_ortak_onek_"
          "sonek_dagit' KALICI OLARAK DEVRE DIŞI BIRAKILDI - 14 örneğin "
          "sadece 2'si doğruydu, 12'si (%86) ÜÇ FARKLI dilbilgisel "
          "nedenle (bağımsız isim öbeğini yanlış tamamlama; bağlaçta "
          "düşen hâl ekini yanlış kopyalama; paylaşılan sonek yerine "
          "aslında paylaşılan özne olan kalıbı yanlış sınıflandırma) "
          "yanlış/garip sonuç üretiyordu - artık bu durumda doğrudan daha "
          "güvenli 've: yüklemsiz iki farklı öbek' (sade ikiye bölme) "
          "davranışına düşülüyor; nadir doğru vakalar (Agnes, minibar/"
          "kasa) artık basit bölünüyor ama çok daha fazla yanlış vaka "
          "artık zararsızlaşıyor; YENİ ÖNCELİK L (cd20f901-sonuc4.xlsx, "
          "kullanıcı talebi: 'bazı cümlelerde belki 1K'dan fazla cümle "
          "hiç noktalama işaretine sahip değil'): DEV NOKTALAMASIZ CÜMLE "
          "BÖLME - hiç noktalama içermeyen ve 15 kelimeyi aşan bloklar "
          "artık şu ana kadarki HİÇBİR kurala tabi olmuyor, kendi başına "
          "AYRI ve BASİT bir dala yönlendiriliyor (kullanıcı algoritması): "
          "soldan sağa ilerlenip HER GERÇEK yüklemde (cache.yuklem_mi) "
          "kesiliyor, sondaki yüklemsiz kalıntı ÖNCEKİ parçaya "
          "karıştırılmadan kendi başına AYRI bir son parça oluyor, "
          "üretilen HER parça ŞÜPHELİ işaretleniyor - önceden bu dev "
          "bloklar sadece İLK 've'/var-yok sınırında kesilip GERİYE "
          "KALAN onlarca kelimelik kısım (içinde birden fazla alakasız "
          "boyut/konu karışmış halde) TEK bir parça olarak bırakılıyordu "
          "- bkz. _dev_noktasiz_cumle_bol; kullanıcı talebi üzerine bu "
          "kuralın ürettiği HER satırda Teşhis sütununa 'X' yazılıyor "
          "(diğer boyut/İncelenecek/Teşhis boşaltmasının İSTİSNASI) - "
          "Excel'de filtrelenip sadece bu satırlar kolayca görülebiliyor; "
          "YENİ (aynı gün, gerçek veri geri bildirimi): 'eğer' de artık "
          "SIFAT_FIIL_HOMOGRAF_TUZAKLARI listesine eklendi - dev noktasız "
          "dalı ÖNCELİK G'nin ileri-bakma korumasını kullanmadığı için "
          "'eğer' orada yeniden tek başına anlamsız bir parça olarak "
          "kesiliyordu, artık hiçbir yerde (ne eski ne yeni kuralda) "
          "gerçek bir yüklem sayılmıyor; YENİ (aynı gün, kullanıcı "
          "talebi): giriş dosyası artık boyutayirma.xlsx değil "
          "sonuc3.xlsx (çıktı dosya adı sonuc4.xlsx aynı); çıktı sayfası "
          f"{EXCEL_SATIR_LIMITI} satıra ulaşırsa (Excel'in gerçek "
          "1.048.576 satır/sayfa limitine karşı güvenlik payı) veri "
          "kesilmeden otomatik YENİ bir sayfa açılıp yazmaya oradan "
          "devam ediliyor - bkz. _cikti_satirini_yaz(); YENİ (aynı gün, "
          "kullanıcı talebi: 'ilerlemeyi göstermedin mi mesela 5k gibi, "
          "yoksa hatam mı var?'): artık her "
          f"{ILERLEME_ARALIGI} satırda bir yüzde/tahmini kalan süre "
          "raporu, her "
          f"{ARA_KAYIT_ARALIGI} satırda bir de çıktı dosyasına GEÇİCİ "
          "ara-kayıt yapılıyor - uzun çalıştırma sırasında konsol artık "
          "hiç çıktı vermeden uzun süre bekletmiyor, kesinti olursa da "
          "veri kaybolmuyor; YENİ (aynı gün, kullanıcı talebi: 'bana 5k "
          "değil 1k şeklinde ver'): ilerleme raporu aralığı 5000'den "
          "1000 satıra düşürüldü - erken bir çalıştırmada gerçek "
          "işleme başlamadan önce sadece kaynak dosyanın açılması "
          "(load_workbook) 1 dakikaya yakın sürmüştü, bu artık ilk "
          "raporu çok daha erken görüp 'donmuş mu' endişesini azaltıyor; "
          "NOT: 'toplam kaynak satır' sayısı ws.max_row'dan geliyor - "
          "kaynak dosyada gerçek veri bitse bile daha önce biçimlendirme "
          "uygulanmış boş satırlar varsa bu sayı OLDUĞUNDAN BÜYÜK "
          "görünebilir (Excel'in 'kullanılmış alan' tuzağı) ve kalan "
          "süre tahmini şişebilir - gerçek veri sayısından şüpheleniliyorsa "
          "kaynak dosyada Ctrl+End ile gerçek son dolu satır kontrol "
          "edilmeli; boş satırlar zaten zeyrek'e hiç gönderilmiyor "
          "(fragman boşsa analiz atlanıyor), o yüzden gerçek veri "
          "bittikten sonraki kısım çok daha hızlı akar; YENİ (aynı gün, "
          "kullanıcı talebi: 'ilk sayfada bu kadar var, ama ikinci "
          "sayfada da 570k veri var, sistem direkt ikinci sayfaya gidip "
          "işlem yapacak değil mi?'): ÖNEMLİ DÜZELTME - önceki sürümler "
          "kaynak dosyanın SADECE aktif/ilk sayfasını (wb_kaynak.active) "
          "okuyordu, ikinci/üçüncü sayfaları hiç görmüyordu; artık kaynak "
          "dosyadaki TÜM sayfalar sırayla, tek bir akış halinde okunup "
          "işleniyor (ilerleme yüzdesi ve tahmini kalan süre de tüm "
          "sayfaların toplam satır sayısına göre hesaplanıyor); her "
          "sayfanın sütunları kendi başlığından ayrı ayrı bulunuyor, "
          "sadece ilk geçerli sayfanın başlıkları çıktı başlığı olarak "
          "sabitleniyor - sonraki bir sayfada 'Bağlaç Alt Cümle' sütunu "
          "bulunamazsa o sayfa (tüm çalıştırmayı durdurmadan) atlanıp "
          "UYARI basılıyor; YENİ (aynı gün, kullanıcı talebi: 'bilgisayarın "
          "kapanmasını göze alamam, programı kaldığı satırdan mı "
          "başlatayım diye bir soru sorsan, sonuc4.xlsx'in belirttiğim "
          "satırdan sonrasına hiç dokunmasan olur mu?'): DEVAM ETME "
          "(RESUME) ÖZELLİĞİ - her ara-kayıtta artık kaç kaynak satırın "
          "işlendiği küçük bir '.ilerleme.json' dosyasına da yazılıyor; "
          "çıktı dosyası zaten varsa script başlarken SORUYOR: baştan mı "
          "başlasın (üzerine yazar), kayıtlı noktadan mı devam etsin, "
          "yoksa kullanıcı ELLE bir kaynak satır sayısı mı girsin (eski "
          "bir sürümle kesintiye uğramış bir çalıştırmadan devam etmek "
          "için) - devam modunda önceden YAZILMIŞ satırlara HİÇ "
          "dokunulmuyor, sadece o kadar kaynak satır (analiz yapılmadan, "
          "hızlıca) atlanıp kaldığı yerden yeni satırlar ekleniyor; bu "
          "özelliğin bir yan faydası da şu: eğer çalıştırma zamanla "
          "yavaşlıyorsa (bkz. bellek/GC şüphesi), kullanıcı periyodik "
          "olarak scripti durdurup devam modundan yeniden başlatarak "
          "belleği sıfırlayıp hızı tazeleyebilir - iş bitince bu dosya "
          "otomatik siliniyor; YENİ (aynı gün, kullanıcı sorusu: 'bu "
          "işlenen satır kaynak dosyasındaki satır mı, çıktı dosyasındaki "
          "satır mı? satırlar birbirini tutmayacaktır'): NETLEŞTİRME - "
          "devam modundaki 'işlenen satır' HER ZAMAN KAYNAK "
          "(sonuc3.xlsx) satır sayısıdır, ÇIKTI (sonuc4.xlsx) satır "
          "sayısı DEĞİLDİR (bölünen satırlar yüzünden çıktıda her zaman "
          "daha fazla satır olur, bu ikisi kasıtlı olarak farklıdır) - "
          "tüm ilerleme/ara-kayıt mesajları artık 'KAYNAK satır' diye "
          "açıkça belirtiyor, elle satır girme ekranında ayrıca UYARI "
          "basılıyor, ve devam modu başlarken çıktıdaki gerçek satır "
          "sayısıyla karşılaştırmalı bir bilgi mesajı gösteriliyor); YENİ "
          "(aynı gün, kullanıcı sorusu: 'ben sonuc4'ün ismini "
          "değiştirsem, yerine yeni boş bir sonuc4 koysam, kaldığı "
          "satırdan mı devam eder, sonuc4'te en baş satırdan mı "
          "çıkarır?'): 'KAÇ KAYNAK SATIR ATLANACAK' ile 'ÇIKTI NEREYE "
          "YAZILACAK' artık İKİ AYRI soru - devam modunda kullanıcı "
          "isterse [a] mevcut çıktıya (dokunmadan) EKLER, isterse [b] "
          "eski çıktıya HİÇ dokunmadan çıktı dosyası yolunda "
          "SIFIRDAN yeni/boş bir dosya oluşturup SADECE bu çalıştırmada "
          "üretilecek satırları (kendi 1. satırından başlayarak, boş "
          "satır BIRAKMADAN) yazabiliyor - çıktı dosyası zaten yoksa "
          "(kullanıcı onu başka bir isme taşımış/silmişse) bu [b] "
          "otomatik uygulanıyor; YENİ (aynı gün, kullanıcı sorusu: "
          "'kayıt işleminden sonra RAM'i/önbelleği boşaltan bir komut "
          "ekleyebilir miyiz?'): her ara-kayıttan sonra artık Python'ın "
          "çöp toplayıcısı (gc.collect()) elle tetikleniyor - ama bu "
          "KÜÇÜK/GÜVENLİ bir ek önlem, ASIL ÇÖZÜM DEĞİL: bellek "
          "tüketiminin asıl sebebi, o ana kadar YAZILMIŞ TÜM satırları "
          "hâlâ bellekte tutmak ZORUNDA olan çıktı workbook nesnesidir "
          "(openpyxl'in normal modu böyle çalışıyor) - bu 'atılabilir "
          "önbellek' değil, sonraki ara-kayıtta yine TAMAMEN diske "
          "yazılması gereken gerçek veridir, o yüzden silinemez. Belleği "
          "GERÇEKTEN sıfırlamanın kanıtlanmış tek yolu, DEVAM ETME "
          "özelliğini kullanarak PROCESS'İ PERİYODİK OLARAK YENİDEN "
          "BAŞLATMAKTIR; YENİ DÜZELTME (aynı gün, kullanıcı ekran "
          "görüntüsü: 'ilk baştaki yaptığı satıra bak hızla düşüşe bak, "
          "bu sırf kayıttan dolayı mı?'): DEVAM MODU SONRASI SAHTE "
          "YAVAŞLAMA GÖRÜNTÜSÜ DÜZELTİLDİ - 'satır/sn' hızı önceden "
          "'toplam_satir / gecen_sn' olarak hesaplanıyordu; devam "
          "modunda toplam_satir devam noktasından (ör. 460000) "
          "BAŞLADIĞI için, bu formül devam sonrası İLK birkaç raporda "
          "GERÇEKTE HİÇ VAR OLMAYAN devasa bir hız (~50000 satır/sn) "
          "gösterip sonra zamanla 'düşüyormuş' gibi görünüyordu - bu SAF "
          "MATEMATİKSEL BİR YAKINSAMAYDI, gerçek performansla hiç "
          "ilgisi yoktu (kullanıcının verdiği örnek rakamlarla "
          "doğrulandı: gerçek hız aslında sabit ~200 satır/sn imiş). "
          "Artık hız SADECE bu çalıştırmada gerçekten işlenen satır "
          "sayısına göre hesaplanıyor, devam noktasının etkisi hıza "
          "hiç karışmıyor; YENİ (aynı gün, kullanıcı talebi: 'bana yeni "
          "bir versiyon ver, nereden kaldığını söylesin ama artık ara "
          "ara kaydetmesin, sonunda kaydetsin, bu şekilde çok yavaş "
          "oluyor'): PERİYODİK ARA-KAYIT TAMAMEN KALDIRILDI - ölçümle "
          "doğrulandı ki her ara-kayıt TÜM dosyayı sıfırdan yeniden "
          "yazıyordu (200 bin satırda ~6.7 saniyeye kadar çıkan, veri "
          "büyüdükçe orantılı büyüyen bir maliyet); kullanıcıya 'hızlı "
          "parça-dosya kaydı (güvenlik + hız)' ile 'sadece sonunda "
          "kaydet' arasında açıkça seçim sorduk, kullanıcı BİLİNÇLİ "
          "olarak ikincisini seçti - artık çıktı SADECE iş tamamen "
          "bitince TEK SEFERDE kaydediliyor (ilerleme raporu/[İLERLEME] "
          "satırları DEĞİŞMEDİ, hâlâ canlı gösteriliyor); BEDELİ: bu "
          "çalıştırma tamamlanmadan kesilirse (çökme/Ctrl+C/elektrik "
          "kesintisi) o ana kadar üretilen hiçbir satır diske "
          "yazılmamış olacağı için TAMAMEN KAYBOLUR - devam etme "
          "özelliği artık ancak TAMAMLANMIŞ bir çalıştırmadan sonra "
          "veya elle girilen bir sayıyla anlamlı")
    print("=" * 70)
    print()
    print(f"Kaynak dosya : {KAYNAK_DOSYASI}")
    print(f"Çıktı dosya  : {CIKTI_DOSYASI}")
    print(f"Sözlük dosya : {SOZLUK_DOSYASI} (sadece hafif fiil/kalıp "
          f"güvenlik kilidi için - boyut ATAMASI yapılmıyor)")
    print()

    analyzer = create_analyzer()
    kalip_kelime_dizileri = sozluk_kalip_bigramlarini_yukle(SOZLUK_DOSYASI)
    cache = YuklemCache(analyzer, kalip_kelime_dizileri=kalip_kelime_dizileri)

    wb_kaynak = load_workbook(KAYNAK_DOSYASI, data_only=True)
    # KULLANICI TALEBİ (2026-09-27) - "ilk sayfada bu kadar var, ama ikinci
    # sayfada da 570k veri var, sistem direkt ikinci sayfaya gidip işlem
    # yapacak değil mi?": önceki sürümler SADECE wb_kaynak.active'i (tek bir
    # sayfayı) okuyordu, ikinci/üçüncü sayfaları HİÇ görmüyordu. Kaynak
    # dosya muhtemelen kendisi de (tıpkı bizim çıktı tarafında yaptığımız
    # EXCEL_SATIR_LIMITI güvenliği gibi) Excel'in satır limitine takılıp
    # birden fazla sayfaya bölünerek üretilmiş. Artık dosyadaki TÜM
    # sayfalar, dosyadaki sırayla, tek bir akış halinde işleniyor.
    kaynak_sayfalari = wb_kaynak.worksheets
    if len(kaynak_sayfalari) > 1:
        print(f"[BİLGİ] Kaynak dosyada {len(kaynak_sayfalari)} sayfa "
              f"bulundu, hepsi sırayla işlenecek: " + ", ".join(
                  f"'{ws.title}' ({max(0, ws.max_row - 1)} satır)"
                  for ws in kaynak_sayfalari
              ))

    # KULLANICI TALEBİ (2026-09-27) - "bu şekilde kaldı, herhangi bir
    # işleme/yazı gelmiyor, ilerlemeyi göstermedin mi, hatam mı var?":
    # tam veri setinde (artık sonuc3.xlsx, çok satırlı) hem zeyrek analizi
    # hem de openpyxl okuma/yazma satır satır ilerlediği için, önceki
    # sürümlerde konsola HİÇBİR periyodik ilerleme çıktısı yazılmıyordu -
    # kullanıcı, script'in donduğunu/hata verdiğini mi yoksa sadece uzun
    # sürdüğünü mü anlayamıyordu. Toplam kaynak satır sayısı burada
    # (döngü başlamadan, TÜM sayfalar toplanarak) alınıyor ki aşağıdaki
    # ilerleme çıktısı bir YÜZDE ve tahmini kalan süre de gösterebilsin.
    toplam_kaynak_satir = sum(max(0, ws.max_row - 1) for ws in kaynak_sayfalari)

    wb_cikti = Workbook()
    ws_cikti = wb_cikti.active
    cikti_sayfa_sayaci = 1
    # İlk geçerli kaynak sayfasının başlıkları çıktı başlığı olarak SABİT
    # kullanılıyor (sonraki sayfaların da aynı sütun yapısında olduğu
    # varsayılıyor - bu makul bir varsayım çünkü sayfalar muhtemelen aynı
    # dosyanın Excel limiti yüzünden bölünmüş devamı; farklıysa aşağıda
    # UYARI basılır ama işlem yine de sütun İSİMLERİNE göre devam eder).
    cikti_basliklari = None
    devam_edilecek_satir = 0

    # bkz. ILERLEME_DOSYASI tanımı (modül üstü) - DEVAM ETME (RESUME) SORUSU
    kayitli_ilerleme = None
    if os.path.exists(ILERLEME_DOSYASI):
        try:
            with open(ILERLEME_DOSYASI, "r", encoding="utf-8") as f:
                kayitli_ilerleme = json.load(f).get("islenen_kaynak_satir")
        except Exception:
            kayitli_ilerleme = None

    mevcut_cikti_dosyasi_var = os.path.exists(CIKTI_DOSYASI)

    # KULLANICI SORUSU (2026-09-28) - "ben sonuc4'ün ismini değiştirsem,
    # oraya yeni boş bir sonuc4 koysam, onu en baştan mı yapar - yani
    # kaldığı satırı [atlar] ama sonuc4'te en baş satırdan mı çıkarır?":
    # bu soru gösterdi ki "kaç KAYNAK satır atlanacak" ile "çıktı NEREYE
    # yazılacak" aslında İKİ AYRI karar - önceki sürüm bunları TEK soruya
    # sıkıştırıp SADECE "mevcut çıktıya devam et" senaryosunu
    # destekliyordu. Artık ikisi AYRI AYRI soruluyor: kullanıcı isterse
    # eski çıktıyı (başka bir isme taşıyıp/silip) hiç dokunmadan, SADECE
    # bu çalıştırmada üretilecek satırları içeren TAMAMEN YENİ/BOŞ bir
    # dosya da oluşturabiliyor (kendi başlık satırıyla, KENDİ 1.
    # satırından başlayarak) - bunu sonradan elle eski dosyayla
    # birleştirebilir.
    if mevcut_cikti_dosyasi_var or kayitli_ilerleme:
        if mevcut_cikti_dosyasi_var:
            print(f"[BİLGİ] '{CIKTI_DOSYASI}' zaten mevcut.")
        else:
            print(f"[BİLGİ] '{CIKTI_DOSYASI}' şu an yok (silinmiş/taşınmış/"
                  f"yeniden adlandırılmış olabilir), ama eski bir ilerleme "
                  f"kaydı bulundu.")
        if kayitli_ilerleme:
            print(f"[BİLGİ] Kayıtlı ilerleme noktası bulundu: {kayitli_ilerleme} "
                  f"kaynak satır daha önce işlenmiş görünüyor.")

        print("Kaynak dosyadan nereden devam edilsin?")
        print("  [1] Baştan başlat (kaynağın TAMAMI yeniden işlenir)")
        if kayitli_ilerleme:
            print(f"  [2] Kayıtlı ilerleme noktasından devam et "
                  f"({kayitli_ilerleme} kaynak satır atlanır)")
        print("  [3] Elle bir kaynak satır sayısı girerek devam et "
              "(o sayı kadarı atlanır)")

        secim = None
        while secim not in ("1", "2", "3"):
            secim = input("Seçiminiz (1/2/3): ").strip()
            if secim == "2" and not kayitli_ilerleme:
                print("[UYARI] Kayıtlı ilerleme noktası yok, lütfen 1 veya 3 seçin.")
                secim = None
            elif secim not in ("1", "2", "3"):
                print("[UYARI] Lütfen 1, 2 ya da 3 girin.")

        if secim == "1":
            devam_edilecek_satir = 0
            if mevcut_cikti_dosyasi_var:
                print(f"[BİLGİ] Baştan başlanıyor - '{CIKTI_DOSYASI}' ÜZERİNE YAZILACAK.")
        elif secim == "2":
            devam_edilecek_satir = kayitli_ilerleme
        else:
            # ÖNEMLİ (kullanıcı sorusu, 2026-09-28) - "işlenen satır" KESİN
            # OLARAK KAYNAK (sonuc3.xlsx) satır sayısıdır, ÇIKTI
            # (sonuc4.xlsx) satır sayısı DEĞİLDİR! Bölünen satırlar yüzünden
            # çıktıda her zaman DAHA FAZLA satır olur, bu ikisi ASLA
            # birbirini tutmaz - o yüzden buraya sonuc4.xlsx'te sayılan bir
            # satır numarası GİRİLMEMELİ, sadece konsolda görülen
            # "[BİLGİ] Ara-kayıt yapıldı (X KAYNAK satır işlendi
            # itibarıyla)" mesajındaki X sayısı girilmeli.
            print("[UYARI] DİKKAT: buraya KAYNAK (sonuc3.xlsx) dosyasındaki "
                  "işlenen satır sayısı girilmeli - konsolda gördüğünüz "
                  "'Ara-kayıt yapıldı (X KAYNAK satır işlendi itibarıyla)' "
                  "mesajındaki X. ÇIKTI (sonuc4.xlsx) dosyasındaki satır "
                  "sayısını GİRMEYİN - bölünen satırlar yüzünden bu ikisi "
                  "FARKLI sayılardır ve çıktı sayısını girerseniz bazı "
                  "kaynak satırlar hiç işlenmeden atlanmış olur.")
            while True:
                deger = input("Kaç KAYNAK satır zaten işlenmiş (bu sayıdan "
                               "SONRASI işlenecek)?: ").strip()
                try:
                    devam_edilecek_satir = max(0, int(deger))
                    break
                except ValueError:
                    print("[UYARI] Geçerli bir tam sayı girin.")

        # --- İKİNCİ SORU: çıktı NEREYE yazılsın? ---
        if devam_edilecek_satir > 0:
            secim2 = "b"  # varsayılan: yeni/boş dosya (çıktı yoksa TEK seçenek zaten bu)
            if mevcut_cikti_dosyasi_var:
                print("Çıktı için ne yapılsın?")
                print(f"  [a] Mevcut '{CIKTI_DOSYASI}' dosyasına EKLE "
                      f"(içindeki satırlara HİÇ dokunulmaz, sonuna eklenir)")
                print(f"  [b] '{CIKTI_DOSYASI}' yolunda SIFIRDAN YENİ/BOŞ bir "
                      f"dosya oluştur (SADECE bu çalıştırmada üretilecek "
                      f"satırları, kendi 1. satırından başlayarak içerir - "
                      f"mevcut dosyanın ÜZERİNE YAZILIR, önce başka bir "
                      f"isimle YEDEKLEDİĞİNİZDEN emin olun!)")
                secim2 = None
                while secim2 not in ("a", "b"):
                    secim2 = input("Seçiminiz (a/b): ").strip().lower()
                    if secim2 not in ("a", "b"):
                        print("[UYARI] Lütfen a ya da b girin.")
            else:
                print(f"[BİLGİ] '{CIKTI_DOSYASI}' bulunamadığı için otomatik "
                      f"olarak SIFIRDAN yeni/boş bir dosya oluşturulacak - "
                      f"bu dosya SADECE bu çalıştırmada üretilecek (kaynağın "
                      f"{devam_edilecek_satir}. satırından sonrası) satırları, "
                      f"kendi 1. satırından başlayarak içerecek. Eski "
                      f"çıktınızla birleştirmeniz gerekiyorsa bunu sonradan "
                      f"elle (veya bana söyleyerek) yapmanız gerekir.")

            if secim2 == "a":
                print(f"[BİLGİ] DEVAM MODU (EKLEME): ilk {devam_edilecek_satir} "
                      f"KAYNAK satır atlanacak (zeyrek'e hiç sorulmadan, "
                      f"hızlıca); mevcut '{CIKTI_DOSYASI}' İÇİNDEKİ "
                      f"satırlara HİÇ dokunulmadan kaldığı yerden yeni "
                      f"satırlar eklenecek.")
                wb_cikti = load_workbook(CIKTI_DOSYASI)
                ws_cikti = wb_cikti.worksheets[-1]
                cikti_sayfa_sayaci = len(wb_cikti.worksheets)
                ilk_cikti_sayfasi = wb_cikti.worksheets[0]
                cikti_basliklari = list(next(ilk_cikti_sayfasi.iter_rows(
                    min_row=1, max_row=1, values_only=True)))
                # BOLME_NOTU_BASLIGI son sütun olarak zaten çıktıda var -
                # cikti_basliklari'nda OLMAMALI (aşağıda _cikti_basligini_yaz
                # onu zaten ayrıca ekliyor), o yüzden burada çıkarılıyor.
                if cikti_basliklari and cikti_basliklari[-1] == BOLME_NOTU_BASLIGI:
                    cikti_basliklari = cikti_basliklari[:-1]
                # KARŞILAŞTIRMA (kullanıcının aynı soruyu tekrar sormaması
                # için) - çıktıdaki GERÇEK satır sayısını da gösteriyoruz,
                # bu sayı yukarıdaki KAYNAK satır sayısından FARKLI
                # (genelde daha BÜYÜK) olacaktır - bu NORMALDİR, bölünen
                # satırlar yüzünden.
                mevcut_cikti_satir = sum(
                    max(0, s.max_row - 1) for s in wb_cikti.worksheets
                )
                print(f"[BİLGİ] Karşılaştırma: '{CIKTI_DOSYASI}' şu an "
                      f"toplam {mevcut_cikti_satir} ÇIKTI satırı içeriyor - "
                      f"bu sayının {devam_edilecek_satir} (girdiğiniz "
                      f"KAYNAK satır sayısı) ile aynı olmaması NORMALDİR "
                      f"(genelde büyük olur, çünkü bölünen satırlar birden "
                      f"fazla çıktı satırı üretir). Eğer bu iki sayı "
                      f"birbirine ÇOK YAKINSA (aradaki fark neredeyse hiç "
                      f"bölünme olmamış gibi görünüyorsa) ve aslında çok "
                      f"sayıda bölünme beklediğiniz bir veri setindeyseniz, "
                      f"yanlışlıkla ÇIKTI satır sayısını girmiş "
                      f"olabilirsiniz - programı durdurup (Ctrl+C) doğru "
                      f"KAYNAK satır sayısıyla tekrar başlatın.")
            else:
                # YENİ/BOŞ ÇIKTI: wb_cikti taze bir Workbook() olarak kalır
                # (fonksiyonun en başında zaten öyle oluşturulmuştu),
                # cikti_basliklari da None kalır - aşağıdaki normal
                # per-sayfa döngüsü, tıpkı hiç devam modu yokmuş gibi,
                # başlıkları KAYNAK dosyasının kendi başlığından alıp
                # YENİ bir başlık satırı yazacak. Sadece kalan_atlanacak
                # (aşağıda) kaynak tarafında doğru satırdan başlanmasını
                # sağlıyor - iki mekanizma birbirinden bağımsız.
                print(f"[BİLGİ] DEVAM MODU (YENİ/BOŞ DOSYA): ilk "
                      f"{devam_edilecek_satir} KAYNAK satır atlanacak "
                      f"(zeyrek'e hiç sorulmadan, hızlıca); '{CIKTI_DOSYASI}' "
                      f"SIFIRDAN oluşturulacak ve SADECE bu çalıştırmada "
                      f"üretilen satırları (kendi 1. satırından itibaren) "
                      f"içerecek.")

    def _cikti_basligini_yaz(ws):
        ws.append(list(cikti_basliklari) + [BOLME_NOTU_BASLIGI])

    def _cikti_satirini_yaz(satir):
        """bkz. EXCEL_SATIR_LIMITI (modül üstü açıklama) - aktif çıktı
        sayfası limite ulaştıysa önce YENİ bir sayfa açıp (aynı başlık
        satırıyla) oraya geçiyor, sonra satırı yazıyor - çağıran taraf
        (main() döngüsü) hangi sayfada olduğuyla hiç ilgilenmek zorunda
        kalmıyor."""
        nonlocal ws_cikti, cikti_sayfa_sayaci
        if ws_cikti.max_row >= EXCEL_SATIR_LIMITI:
            cikti_sayfa_sayaci += 1
            yeni_ad = f"Sayfa{cikti_sayfa_sayaci}"
            ws_cikti = wb_cikti.create_sheet(title=yeni_ad)
            _cikti_basligini_yaz(ws_cikti)
            print(f"[BİLGİ] Çıktı sayfası {EXCEL_SATIR_LIMITI} satır "
                  f"limitine ulaştı, yazmaya '{yeni_ad}' sayfasından "
                  f"devam ediliyor.")
        ws_cikti.append(satir)

    print(f"[BİLGİ] İşlenecek toplam kaynak satır (tüm sayfalar dahil): "
          f"{toplam_kaynak_satir} - her {ILERLEME_ARALIGI} satırda bir "
          f"ilerleme raporu yazdırılacak. NOT: kullanıcı talebiyle "
          f"periyodik ara-kayıt DEVRE DIŞI - çıktı dosyası SADECE iş "
          f"tamamen bitince (en sonda) TEK SEFERDE kaydedilecek; bu "
          f"çalıştırma tamamlanmadan kesilirse (çökme/Ctrl+C/elektrik "
          f"kesintisi) bu çalıştırmada üretilen hiçbir satır diske "
          f"yazılmamış olur.")

    toplam_satir = devam_edilecek_satir
    bolunen_satir = 0
    uretilen_satir = 0
    baslangic_zamani = time.time()
    # DEVAM MODU (bkz. yukarıdaki soru) - kaç kaynak satırın DAHA
    # atlanması gerektiğini takip eden sayaç; sayfalar sırayla dolaşılırken
    # ya tüm bir sayfa atlanır (o sayfa zaten tamamen işlenmişse) ya da
    # bir sayfanın İLK birkaç satırı atlanıp geri kalanından devam edilir.
    kalan_atlanacak = devam_edilecek_satir

    for ws_kaynak in kaynak_sayfalari:
        rows = ws_kaynak.iter_rows(values_only=True)
        try:
            headers = list(next(rows))
        except StopIteration:
            print(f"[UYARI] '{ws_kaynak.title}' sayfası tamamen boş, atlanıyor.")
            continue

        idx_cumle_no = find_column(headers, SUTUN_CUMLE_NO)
        idx_bagliac = find_column(headers, SUTUN_BAGLAC_ALT_CUMLE)
        idx_alt_no = find_column(headers, SUTUN_ALT_CUMLE_NO)
        idx_toplam = find_column(headers, SUTUN_TOPLAM_ALT_CUMLE)

        # KULLANICI KARARI (2026-09-26): "boyut kısmını sessize al" - bu
        # script SADECE cümle ayırma yapar, boyut ayırma AYRI/SONRAKİ bir
        # aşama (bkz. yukarıdaki SUTUN_BOYUT_ADLARI notu). Girdide bu
        # sütunlar varsa (daha önce boyut_atama.py'den geçmiş bir dosyaysa)
        # bulunur ve çıktıda BOŞALTILIR; yoksa (ham/henüz boyut atanmamış
        # bir dosyaysa) sorun değil, idx None kalır, hiçbir şey yapılmaz.
        idx_boyutlar = [
            i for i in (find_column(headers, [ad]) for ad in SUTUN_BOYUT_ADLARI)
            if i is not None
        ]
        idx_incelenecek = find_column(headers, SUTUN_INCELENECEK)
        idx_teshis = find_column(headers, SUTUN_TESHIS)
        idx_bosaltilacak = idx_boyutlar + [
            i for i in (idx_incelenecek, idx_teshis) if i is not None
        ]

        if idx_bagliac is None:
            print(f"[UYARI] '{ws_kaynak.title}' sayfasında 'Bağlaç Alt "
                  f"Cümle' sütunu bulunamadı, bu sayfa TAMAMEN ATLANIYOR. "
                  f"Başlıklar: {headers}")
            continue
        if idx_cumle_no is None or idx_alt_no is None or idx_toplam is None:
            print(f"[UYARI] '{ws_kaynak.title}' sayfasında 'Cümle No' / "
                  f"'Alt Cümle No' / 'Toplam Alt Cümle' sütunlarından biri "
                  f"bulunamadı - bulunanlar kullanılacak, eksik olanlar "
                  f"için numaralandırma yapılamayabilir.")

        if cikti_basliklari is None:
            cikti_basliklari = headers
            ws_cikti.title = ws_kaynak.title or "Sayfa1"
            _cikti_basligini_yaz(ws_cikti)
            if idx_bosaltilacak:
                print(f"[BİLGİ] {len(idx_bosaltilacak)} boyut/İncelenecek/"
                      f"Teşhis sütunu bulundu, çıktıda boşaltılacak (boyut "
                      f"ayırma sonraki aşamada tekrar yapılacak).")
        elif list(headers) != list(cikti_basliklari):
            print(f"[UYARI] '{ws_kaynak.title}' sayfasının sütun başlıkları "
                  f"ilk sayfadan farklı görünüyor - sütunlar yine de "
                  f"İSİMLERİNE göre bulunup işlenecek, ama çıktıdaki başlık "
                  f"satırı ilk sayfanınkiyle sabit kalacak.")

        sayfa_satir_sayisi = max(0, ws_kaynak.max_row - 1)
        if kalan_atlanacak >= sayfa_satir_sayisi:
            # DEVAM MODU: bu sayfa daha önce tamamen işlenmiş - zeyrek'e
            # hiç sorulmadan, tek tek satır okumadan tamamen atlanıyor.
            kalan_atlanacak -= sayfa_satir_sayisi
            print(f"[BİLGİ] '{ws_kaynak.title}' sayfası devam modunda "
                  f"tamamen atlanıyor (daha önce işlenmiş).")
            continue
        elif kalan_atlanacak > 0:
            # DEVAM MODU: bu sayfanın İLK kalan_atlanacak satırı daha önce
            # işlenmiş - onları (analiz yapmadan) hızlıca atlayıp sayfanın
            # geri kalanından devam ediliyor.
            print(f"[BİLGİ] '{ws_kaynak.title}' sayfasının ilk "
                  f"{kalan_atlanacak} satırı devam modunda atlanıyor, "
                  f"kalanından devam ediliyor.")
            for _ in range(kalan_atlanacak):
                next(rows, None)
            kalan_atlanacak = 0

        print(f"[BİLGİ] '{ws_kaynak.title}' sayfası işleniyor "
              f"({sayfa_satir_sayisi} satır)...")

        for row in rows:
            row = list(row)
            while len(row) < len(headers):
                row.append(None)
            toplam_satir += 1

            if toplam_satir % ILERLEME_ARALIGI == 0:
                gecen_sn = time.time() - baslangic_zamani
                # KULLANICI BULGUSU (2026-09-28, ekran görüntüsü) - "ilk
                # baştaki yaptığı satıra bak hızla düşüşe bak" - devam
                # modunda toplam_satir devam noktasından (ör. 460000)
                # başladığı için, hızı 'toplam_satir / gecen_sn' diye
                # hesaplamak yanlış: pay devam öncesi satırları da
                # içeriyor ama payda SADECE bu çalıştırmanın süresi -
                # sonuç, gerçekte hiç yavaşlama YOKKEN devasa/şişirilmiş
                # bir ilk değer verip zamanla "düşüyormuş" gibi
                # görünüyordu (saf matematiksel yakınsama, gerçek
                # performansla ilgisi yok). Doğrusu: SADECE bu
                # çalıştırmada işlenen satır sayısını (toplam_satir -
                # devam_edilecek_satir) kullanmak.
                bu_calistirmada_islenen = toplam_satir - devam_edilecek_satir
                hiz = bu_calistirmada_islenen / gecen_sn if gecen_sn > 0 else 0
                if toplam_kaynak_satir:
                    yuzde = 100 * toplam_satir / toplam_kaynak_satir
                    kalan_satir = max(0, toplam_kaynak_satir - toplam_satir)
                    tahmini_kalan_sn = kalan_satir / hiz if hiz > 0 else 0
                    print(f"[İLERLEME] {toplam_satir}/{toplam_kaynak_satir} "
                          f"KAYNAK satır (%{yuzde:.1f}) - {gecen_sn/60:.1f} dk "
                          f"geçti, ~{tahmini_kalan_sn/60:.1f} dk kaldı "
                          f"({hiz:.1f} satır/sn).")
                else:
                    print(f"[İLERLEME] {toplam_satir} KAYNAK satır işlendi "
                          f"({gecen_sn/60:.1f} dk geçti, {hiz:.1f} satır/sn).")

            # KULLANICI TALEBİ (2026-09-28) - "bana yeni bir versiyon ver,
            # bunun gibi nereden kaldığını söylesin ama artık ara ara
            # kaydetmesin, sonunda kaydetsin, bu şekilde çok yavaş
            # oluyor": periyodik ara-kayıt (ARA_KAYIT_ARALIGI'da bir
            # wb_cikti.save() + devam noktası JSON'u) TAMAMEN KALDIRILDI.
            # Kullanıcıya güvenlik ağı (ara-kayıt) ile hız arasında AÇIKÇA
            # seçim sorduk - kullanıcı BİLİNÇLİ olarak "sadece sonunda
            # kaydet, ara-kayıt hiç olmasın" seçeneğini seçti (diğer
            # seçenek, her ara-kayıtta TÜM dosyayı değil sadece yeni
            # satırları küçük bir parça dosyasına yazan hızlı/güvenli bir
            # alternatifti). SONUÇ: script artık SADECE döngü bitince (en
            # altta) TEK BİR KEZ kaydediyor - bu, önceki sürümlerde her
            # ARA_KAYIT_ARALIGI'da (ör. 200 binlerce satırda 6-7 saniyeye
            # kadar çıkan, veri büyüdükçe orantılı büyüyen) tam-dosya
            # yeniden-yazma maliyetini tamamen ortadan kaldırıyor - ama
            # bunun bedeli şu: iş bitmeden BİLGİSAYAR KAPANIRSA/script
            # ÇÖKERSE/Ctrl+C ile DURDURULURSA, bu çalıştırmada o ana kadar
            # üretilmiş HİÇBİR satır diske yazılmamış olacağı için TAMAMEN
            # KAYBOLUR (kullanıcının daha önce kullandığı "belirli bir
            # noktada durdur, dosyayı yeniden adlandır, oradan devam et"
            # yöntemi de artık bu ara noktalarda ÇALIŞMAZ, çünkü o ara
            # noktada diskte henüz hiçbir şey yoktur). İlerleme raporu
            # (bkz. yukarıdaki ILERLEME_ARALIGI/[İLERLEME] satırları)
            # DEĞİŞMEDİ - kullanıcı hâlâ nereye geldiğini canlı görebiliyor,
            # sadece diske YAZMA kısmı en sona taşındı.

            fragman = row[idx_bagliac]
            parcalar = fragmani_bol(fragman, cache) if fragman else [Parca(fragman, "boş", False)]

            if len(parcalar) <= 1:
                # HİÇ değişmedi - satırı BİREBİR olduğu gibi yaz (boyut/
                # İncelenecek/Teşhis sütunları HARİÇ - bkz. yukarıdaki not).
                satir = list(row)
                for i in idx_bosaltilacak:
                    satir[i] = None
                _cikti_satirini_yaz(satir + [None])
                uretilen_satir += 1
                continue

            bolunen_satir += 1
            # KULLANICI DÜZELTMESİ (2026-09-26): "cümlenin bir önceki gibi
            # kendisini dağıtıyor, halbuki artık ALT CÜMLELERİ dağıtmamız
            # lazım" - yani bu satır ZATEN önceki bir bölmeden gelen bir ALT
            # CÜMLE ise (Alt Cümle No dolu, ör. "5.2"), yeni numaralandırma bu
            # alt cümlenin KENDİ kimliğine dayanmalı ("5.2.1", "5.2.2"), her
            # seferinde en baştaki "Cümle No"ya dönüp "5.1"/"5.2" diye YENİDEN
            # başlamamalı (bu, farklı alt cümlelerin numaralarının çakışmasına/
            # aynı kimliği paylaşmasına yol açardı). Alt Cümle No boşsa (bu
            # satır ilk kez bölünüyorsa) eskisi gibi "Cümle No" tabanı kullanılır.
            mevcut_alt_no = row[idx_alt_no] if idx_alt_no is not None else None
            if mevcut_alt_no not in (None, ""):
                taban = mevcut_alt_no
            else:
                taban = row[idx_cumle_no] if idx_cumle_no is not None else ""
            toplam = len(parcalar)
            for i, parca in enumerate(parcalar, start=1):
                yeni_satir = list(row)
                yeni_satir[idx_bagliac] = parca.metin
                if idx_alt_no is not None:
                    yeni_satir[idx_alt_no] = f"{taban}.{i}"
                if idx_toplam is not None:
                    yeni_satir[idx_toplam] = toplam
                for bosluk_idx in idx_bosaltilacak:
                    yeni_satir[bosluk_idx] = None
                # KULLANICI TALEBİ (2026-09-27, ÖNCELİK L devamı): "teşhis
                # kısmına bu şekilde bölünenlere X etiketini koy, ben ona göre
                # filtreleme yapayım" - dev noktasız cümle kuralıyla üretilen
                # HER parça için, yukarıdaki blanket boşaltmanın ÜZERİNE
                # yazılarak Teşhis sütununa "X" konuyor - böylece kullanıcı
                # Excel'de bu sütunu filtreleyip SADECE bu yeni kuralın
                # ürettiği satırları (diğer "(ŞÜPHELİ)" kurallarından ayrı
                # olarak) kolayca görebiliyor.
                if idx_teshis is not None and parca.kural.startswith("dev noktalamasız cümle"):
                    yeni_satir[idx_teshis] = "X"
                _cikti_satirini_yaz(yeni_satir + [parca.kural + (" [ŞÜPHELİ]" if parca.supheli else "")])
                uretilen_satir += 1

    wb_cikti.save(CIKTI_DOSYASI)
    # İş tamamen bitti - devam noktası dosyasına artık gerek yok (aksi
    # halde bir sonraki çalıştırma bitmiş bir işi "devam" sanabilir).
    try:
        if os.path.exists(ILERLEME_DOSYASI):
            os.remove(ILERLEME_DOSYASI)
    except Exception:
        pass

    print(f"Toplam okunan KAYNAK satır (bu çalıştırmada, devam noktasından itibaren) : {toplam_satir - devam_edilecek_satir}")
    print(f"Toplam okunan KAYNAK satır (genel toplam)   : {toplam_satir}")
    print(f"Bölünen satır sayısı  : {bolunen_satir}")
    print(f"Üretilen toplam satır : {uretilen_satir}")
    print()
    print(f"Bitti -> {CIKTI_DOSYASI}")


if __name__ == "__main__":
    main()
