# -*- coding: utf-8 -*-
"""
CSEGV4 (V11 EKLEMELERİYLE)
======

MİMARİ
-------
Her cümle soldan sağa, gerçek kelime sırasıyla okunur.

1. Kelime alınır.
2. Zeyrek ile morfolojik analiz yapılır.
3. Kelimenin lemma/kök adayları çıkarılır.
4. -lar / -ler / -ları / -leri çoğul ekleri ayrıca kontrol edilir.
5. Üretilen adaylar ÖZNE / YÜKLEM / VARLIK sözlüklerinde aranır.
6. Eşleşme varsa kelimenin GERÇEK HALİ korunur;
   sözlükteki lemma ayrıca saklanır.
7. Her eşleşme gerçek kelime sırasını korur.
8. Bağlaçlar pozisyonlarına göre sol/sağ yapı olarak değerlendirilir.

ÖRNEK
------
tatlılar
    yüzey biçimi = tatlılar
    lemma         = tatlı
    ek            = lar
    sözlük        = özne

mevcuttu
    yüzey biçimi = mevcuttu
    lemma         = mevcut
    sözlük        = varlık/yüklem

ÖNEMLİ
------
- "mevcut" gibi bir yüklem/varlık tek başına çıktı OLAMAZ.
- Ortak yüklem/varlık yalnızca özne ile birlikte çıktı üretir.
- Sağ tarafta özne yoksa ortak yüklem/varlık dağıtılmaz.
- Virgül ve emoji henüz segmentasyon kuralı değildir (bkz. V10 NOTLARI).
- "ev eşyaları" gibi çok kelimeli yapıların öncelik sistemi
  henüz ayrıca ele alınmamıştır.

============================================================
V10 EKLEME NOTLARI (bu dosyaya özel, debug_c_11.py'den farkı)
============================================================

Bu sürüm, debug_c_11.py'nin BİREBİR AYNISIDIR; üzerine sadece iki
ek yapılmıştır. Orijinal dosyaya hiçbir satır dokunulmamıştır,
sadece ekleme yapılmıştır. Değişen/eklenen yerler "V10 EKLEME"
yorum bloklarıyla işaretlidir, arattığında hepsini bulabilirsin.

EKLEME 1 - YENİ BAĞLAÇLAR
    BAGLACLAR listesine "bu yüzden", "bu nedenle", "bu sebeple",
    "dolayısıyla" eklendi. İlk üçü iki kelimelik olduğu için,
    eskiden BEKLEMEDEN çalışmayan (bkz. "bunun yanında",
    "bununla birlikte" - onlar da aslında hiç yakalanmıyordu,
    çünkü scan_sentence sadece TEK kelimelik bağlaçları arıyordu)
    çok kelimeli bağlaç tanıma mekanizması da eklendi
    (find_multiword_baglac_matches fonksiyonu ve scan_sentence
    içindeki kullanımı). Bu sayede "bu yüzden" gibi 2 kelimelik
    bağlaçlar artık gerçekten TEK bir bağlaç tokeni olarak
    yakalanıyor ve mevcut KURAL 1 / KURAL 2 mantığı onlar için de
    normal şekilde çalışıyor.

EKLEME 2 - TEK YÜKLEM/VARLIK DAĞITIMI (virgül grubu, ilk adım)
    Senin özetlediğin kural: "cümlede (ya da bağlaçla bölünmüş bir
    alt parçada) 2 veya daha fazla özne, ama sadece 1 tane
    yüklem/varlık varsa, o tek yüklem/varlığı TÜM öznelere dağıt."
    Bu, hem "Su, limonata, dondurma mevcut." gibi ortak yüklemin
    SONDA olduğu durumları, hem de "Biraz kum var, çoğunlukla
    çakıl taşları." gibi ortak yüklemin BAŞTA olduğu durumları
    kapsıyor - artık öznenin/yüklemin virgülden önce mi sonra mı
    olduğuna bakılmıyor, sadece "1 yüklem + 2+ özne" şartına
    bakılıyor.

    İSTİSNA (senin "sadece/yalnızca" örneğinle doğruladığın kural):
    Cümlede kapsam sözlüğündeki KISITLAYICI kelimelerden biri
    geçiyorsa (sadece, yalnızca, hariç, dışında, haricinde, dahil -
    yani "dagit" davranışlı OLMAYAN kapsam kelimeleri), bu dağıtım
    YAPILMAZ. Çünkü bu durumda virgülden sonraki kısım yeni bir öge
    değil, öncekinin açıklaması/apozisyonudur.
    Örnek: "Çok az salata sosu vardı, sadece birkaç temel sos."
    -> "sadece" var, dağıtım yapılmaz, cümle olduğu gibi kalır.

    Bu yeni dağıtım, SADECE mevcut process_conjunction hiçbir şeyi
    bölemediğinde (yani cümle tek parça olarak kaldığında) devreye
    giriyor - yani "ve" ile zaten çalışan mevcut KURAL 2 mantığına
    hiç dokunulmadı, sadece onun yakalayamadığı (bağlaçsız, sadece
    virgüllü) durumlar için bir YEDEK/EK katman eklendi.

    HENÜZ YAPILMAYANLAR (bir sonraki turda ele alınacak):
    - Parantez içi listelerin ayrımı (örnekleme mi, ayrı cümle mi).
    - Yanlış pozitif özne tespiti (örn. "havuz alanının" içindeki
      "havuz" kelimesinin ayrı bir özne sanılması).
    Bunlar bilerek bu turda ele alınmadı, aksi halde çok fazla
    değişkeni aynı anda test etmiş olurduk.

============================================================
V11 EKLEME NOTLARI (bu dosyaya özel, debug_c_12.py'den farkı)
============================================================

Bu sürüm debug_c_12.py'nin BİREBİR AYNISIDIR; üzerine sadece TEK bir
kural eklenmiştir. Değişen/eklenen yerler "V11 EKLEME" yorum
bloklarıyla işaretlidir.

EKLEME - VİRGÜL, KURAL 1'İN EŞDEĞERİ OLARAK
    Senin talimatın (kelimesi kelimesine): "ve ile , türkçede iki
    ayrı cümleyi birleştiren bir görevi de var. yani 've'de nasıl
    iki tarafta da özne ve yüklem varsa, ','de de varsa ayrılmalı."

    Yani: bir ',' işaretinin SOLUNDA ve SAĞINDA ayrı ayrı tam yapı
    (özne + yüklem/varlık) varsa - bağlaç olsun ya da olmasın -
    tıpkı mevcut KURAL 1'de ("ve" vb. için) olduğu gibi cümle o
    ',' noktasından ikiye bölünür. Yeni fonksiyon:
    comma_independent_split (bkz. process_conjunction'dan hemen önce).

    EK DÜZELTME (aynı sorunun köküyle ilgili): senin gönderdiğin
    gerçek örnekte
        "Odalar biraz kirli, yemek saatlerinde temiz tabak
         sıkıntısı var ve personel yetersiz kalıyor."
    önce "ve" KURAL 1'i tetikliyor ve cümleyi ikiye bölüyordu:
        "Odalar biraz kirli, yemek saatlerinde temiz tabak
         sıkıntısı var"
        "personel yetersiz kalıyor"
    Ama bu iki parça ESKİDEN bir daha asla process_conjunction'dan
    geçirilmiyordu (KURAL 0'ın aksine - o zaten kendi ürettiği iki
    parçayı tekrar işliyordu). Bu yüzden ilk parçanın içindeki ','
    hiç fark edilmiyordu. Şimdi KURAL 1 (bağlaçlı) de ürettiği HER
    İKİ parçayı KURAL 0 gibi tekrar process_conjunction'dan
    geçiriyor. Böylece yukarıdaki örnek artık ÜÇ parçaya ayrılıyor:
        "Odalar biraz kirli"
        "yemek saatlerinde temiz tabak sıkıntısı var"
        "personel yetersiz kalıyor"

    BİLİNÇLİ SINIRLAMA: sadece KURAL 1'in virgül karşılığı eklendi.
    KURAL 0 ve KURAL 2'nin virgül karşılığı bu turda eklenmedi
    (kademeli/düşük riskli ilerleme - üzerinde anlaştığımız gibi).

    KRİTİK BUGFIX (ilk teslimattan sonra senin test sonucunla ortaya
    çıktı): process_conjunction fonksiyonunun EN BAŞINDA
        if not tree.conjunctions:
            return [text], tokens, ""
    diye bir erken çıkış vardı. Bu satır, cümlede/parçada HİÇ bağlaç
    (ve/ama/... ) yoksa fonksiyonu anında bitiriyordu - yani ne yeni
    virgül kontrolüne (comma_independent_split) NE DE V10'un genel
    tek-yüklem dağıtımına (general_single_predicate_distribution) hiç
    sıra gelmiyordu. Bu yüzden ilk gönderdiğim sürümde "ve" önce
    cümleyi ikiye bölüyordu, ama bölünen ilk parçanın ("Odalar biraz
    kirli, ... var") kendisinde bağlaç OLMADIĞI için bu parça hemen bu
    erken çıkışa takılıyor ve içindeki ',' hiç kontrol edilmiyordu.
    Bu erken çıkış tamamen kaldırıldı; "tree.conjunctions" boşsa zaten
    aşağıdaki for döngüsü hiç dönmüyor ve akış doğrudan virgül / genel
    dağıtım kontrollerine düşüyor. Bağlaçlı cümlelerin davranışı
    DEĞİŞMEDİ.

    İKİNCİ BUGFIX (bir önceki testte ortaya çıkan yeni sorun): virgül
    düzeltmesi "Odalar biraz kirli"yi doğru ayırdı, ama geri kalan
    "yemek saatlerinde temiz tabak sıkıntısı var" parçası bu sefer
    YANLIŞ bölündü: "yemek var." / "tabak var." Sebep: bu parçada
    "yemek" VE "tabak" ikisi de özne sözlüğünde var, aralarında ','
    yok (tek bir bileşik isim öbeğinin parçalar), ama
    general_single_predicate_distribution (V10) sadece "2+ özne + 1
    PE" şartına bakıyordu, aralarında GERÇEKTEN ',' olup olmadığını
    hiç kontrol etmiyordu. Senin tarif ettiğin çözüm birebir uygulandı:
    yeni subjects_form_comma_list() fonksiyonu, dağıtılacak öznelerin
    HER ADIMDA ',' ile ayrılmış GERÇEK bir liste olup olmadığını
    kontrol ediyor ("Su, limonata, dondurma mevcut." gibi). Değilse
    (aradaki en az bir geçişte ',' yoksa) dağıtım hiç denenmiyor,
    metin OLDUĞU GİBİ tek parça kalıyor - tam da senin tarif ettiğin
    "ilk özneden yükleme kadarki her şeyi kesintisiz tek cümle olarak
    çıkar" kuralı.

ÇIKTI DOSYASI bilinçli olarak "sonuc_3.xlsx" yapıldı (sonuc_1.xlsx ve
sonuc_2.xlsx üzerine yazılmasın, üçünü yan yana karşılaştırabilesin
diye). Girdi dosyası (test3.xlsx) ve klasör yolları AYNI bırakıldı,
sadece CIKTI_DOSYASI adı değişti.

============================================================
V12 EKLEME NOTLARI (bu dosyaya özel, sonuc_3.xlsx testinden sonra)
============================================================

sonuc_3.xlsx'in tam taramasında (609 satır) ortaya çıkan, birbirine
bağlı ÜÇ sorun tek seferde ele alındı - kullanıcının somut örneği:

    "Diğer mobilyalar arasında tek çekmeceli bir makyaj masası/dolap
     ve aynı kirli ayna, bir puf ve yıpranmış, lekeli bir kanepe
     vardı."

    ESKİ (YANLIŞ) ÇIKTI:
        "Diğer mobilyalar kirli."
        "Diğer ayna kirli."
        (kalanı hiç görünmüyordu)

    YENİ (kullanıcının onayladığı) ÇIKTI:
        "ayna kirli."
        "Diğer mobilyalar arasında tek çekmeceli bir makyaj
         masası/dolap ve aynı ayna, bir puf ve yıpranmış, lekeli
         bir kanepe vardı."

EKLEME 1 - SIFAT / YÜKLEM BAĞLAM AYRIMI (demote_attributive_yuklem_
tokens, acts_as_attributive_adjective, word_ends_with_comma):
    Kullanıcı kuralı: "kelimenin sıfat olması için arkasından bir
    isim gelmeli (kirli ayna gibi). ama kirli bir isimden sonra
    geliyorsa ya da yapının sonunda (',' ile bitiyorsa) ise yüklem
    sayılır." "kirli" gibi hem sıfat hem yüklem sözlüğünde olabilen
    kelimeler artık BAĞLAMA göre sınıflandırılıyor: hemen ardından
    (arada ',' olmadan) bir ÖZNE geliyorsa SIFAT (niteleyici) sayılır
    ve artık predicate_entities'e girmez; ',' ile bitiyorsa ya da
    ardından özne gelmiyorsa eskisi gibi YÜKLEM sayılır.

EKLEME 2 - "ÖZNE SIFAT." YARGISININ AYRICA ÇIKARILMASI
(extract_attributive_predicate_judgments, remove_token_spans):
    EKLEME 1 bir kelimeyi sıfata çevirdiğinde bu bilgi kaybolmasın
    diye ayrı bir yargı cümlesi üretiliyor ("kirli ayna" ->
    "ayna kirli."), kelime ana metinden çıkarılıyor ve geri kalan
    metin YENİDEN taranıp normal akışa (KURAL 0/1/2, virgül, genel
    dağıtım) oradan devam ediliyor. Bu iş için process_conjunction
    artık ince bir sarmalayıcı (wrapper); asıl mantık
    _process_conjunction_core'a taşındı - böylece iç içe (recursive)
    çağrıların HER SEVİYESİNDE aynı temizlik otomatik uygulanıyor.

EKLEME 3 - KURAL 2'NİN (shared_predicate_split) "ORTAK ÖNEK" HATASI
DÜZELTİLDİ: KURAL 2 şimdiye kadar sol+sağ TÜM öznelere, ilk sol
öznenin önündeki metni ("ortak önek") kör bir şekilde yapıştırıp tek
bir ortak yüklem dağıtıyordu. 2 özneli basit durumlarda doğru
("daha az personel ve tabak var" gibi - "daha az" gerçekten ikisini
de niteliyor), ama 3+ özneli/uzun cümlelerde var olmayan cümleler
üretiyordu (bkz. yukarıdaki "Diğer ayna kirli." örneği - ki bu örnek
aslında EKLEME 1/2 sayesinde artık KURAL 2'ye hiç düşmüyor, ama aynı
kalıp başka satırlarda da görüldüğü için kural genel olarak
düzeltildi). Artık KURAL 2, özneler GERÇEKTEN ',' ile ayrılmış bir
liste değilse VE toplam özne sayısı 2'den fazlaysa hiç çalışmıyor;
bu durumda o bağlaç bir pivot olarak reddediliyor ve metin bütünsel
kalıyor (subjects_form_comma_list ile aynı kontrol, general_single_
predicate_distribution'da zaten kullanılıyordu).

BİLİNÇLİ OLARAK BU TURDA ELE ALINMAYAN (ayrı, daha derin bir sorun -
kullanıcıya ayrıca bildirildi): "Duvarlarda ... priz ve anahtar var,
bunların yarısı çalışmıyor." gibi durumlarda KURAL 2 hâlâ EN SONraki
yüklemi (çalışmıyor) doğru yüklem (var) yerine alabiliyor, çünkü
latest_predicate_entity sağ tarafta bir VİRGÜL sınırını fark etmeden
en sondaki PE'yi seçiyor. Bu, EKLEME 3'ün çözdüğü "kaç özne var"
sorunundan farklı bir "hangi PE doğru" sorunu; ayrı bir turda ele
alınacak.

EKLEME 3 - EK DÜZELTME (aynı gün, ikinci test turunda bulunan
REGRESYON): "Su, limonata, dondurma, tahıllar, tatlılar ve ev
eşyaları mevcut." gibi ÇOK YAYGIN bir Türkçe liste kalıbı - son iki
öğe 've' ile, öncekiler ',' ile ayrılıyor - EKLEME 3'ün ilk hali
yüzünden YANLIŞLIKLA bölünmez oldu. Sebep: subjects_form_comma_list
TÜM (sol+sağ birleşik) öznelere bakıyordu, ama sol grubun SON öznesi
ile sağ grubun İLK öznesi arasında zaten KURAL 2'yi tetikleyen 've'
bağlacının kendisi var - bu normal/beklenen bir sınır, "liste değil"
işareti değil. Düzeltme: artık sol ve sağ özneler AYRI AYRI kendi
İÇLERİNDE gerçek bir ',' listesi oluşturup oluşturmadığına bakılıyor
(subjects_form_comma_list iki kez, solda ve sağda ayrı ayrı
çağrılıyor). Ayrıca subjects_form_comma_list'in kendisi de
güçlendirildi: iki özne arasındaki metinde ',' olsa bile eğer bir
BAĞLAÇ kelimesi (ve/ama/fakat/ancak/...) de geçiyorsa artık gerçek
liste SAYILMIYOR (ör. "puf ve yıpranmış, lekeli bir kanepe" - burada
',' var ama 've' de var, bu yüzden liste değil).

============================================================
V13 EKLEME NOTLARI ("bunların/onların" göndermeli zamirleri)
============================================================

Kullanıcının somut örneği:
    "Duvarlarda yaklaşık bir düzine priz ve anahtar var, bunların
     yarısı çalışmıyor."

Kullanıcı kuralı (kelimesi kelimesine): "bu 'bunların' gibi
kelimeler öndeki özneleri nitelemektedir. bundan dolayı 'bunların'
kelimesi kaldırılarak özne konulacak ve cümlenin gerisi aynen
kalacak." Ayrıca netleştirdiği ikinci kural: sol taraf ("priz ve
anahtar var") da, tıpkı çok daha önceki "daha az personel ve tabak
var" örneğinde olduğu gibi, KURAL 2 ile kendi içinde dağıtılmalı.

Onaylanan nihai çıktı (4 satır):
    "Duvarlarda yaklaşık bir düzine priz var."
    "Duvarlarda yaklaşık bir düzine anahtar var."
    "priz yarısı çalışmıyor."
    "anahtar yarısı çalışmıyor."

Yeni find_referential_comma_split() fonksiyonu bunu, bağlaç
döngüsünden ÖNCE ve AYRI olarak yapıyor (bkz. fonksiyonun kendi
üzerindeki uzun açıklama): sebep, bu virgülü bağlaç döngüsüne
bırakırsak KURAL 2'nin "priz ve anahtar" arasındaki 've'yi tetikleyip
latest_predicate_entity ile virgülün farkına varmadan SAĞDAKİ EN
SONraki yüklemi ("çalışmıyor") yanlışlıkla "var" yerine alması, ve
virgülden sonraki tüm cümlenin ("bunların yarısı çalışmıyor") sessizce
kaybolmasıydı.

ŞU AN SADECE "bunların" ve "onların" tanınıyor - kullanıcı başka
benzer kelime görürse (ör. "bunun", "onun") REFERENTIAL_PRONOUNS
kümesine eklenebilir.

HENÜZ ELE ALINMAYAN, DAHA GENEL SORUN: latest_predicate_entity'nin
sağ tarafta bir VİRGÜL sınırını fark etmeden en sondaki PE'yi seçmesi
sorunu, SADECE "bunların/onların" örüntüsü için (bu yeni erken kural
sayesinde) çözüldü. Virgülden sonra göndermeli bir zamir OLMAYAN,
ama yine de yanlış PE seçimine yol açabilecek başka örnekler
çıkarsa ayrıca ele alınmalı.

============================================================
V13 EK DÜZELTME: subjects_form_comma_list'TEKİ GERÇEK KÖK HATA
============================================================

Kullanıcının "priz/anahtar" testini kodlarken fark ettim: "Su,
limonata, dondurma, tahıllar, tatlılar ve ev eşyaları mevcut." gibi
GERÇEK bir liste hâlâ (V12'deki "per-side" düzeltmesine rağmen)
bölünmeden kalıyordu. Kendi kodumu (zeyrek olmadan, sahte/basit bir
sözlükle) doğrudan çalıştırıp adım adım izleyerek kök sebebi buldum:

    word_spans() boşluksuz gelen ',' işaretini kelimenin KENDİ ham
    aralığına dahil ediyor - yani "Su," kelimesinin token["end"]'i
    virgülden SONRAKİ pozisyon. subjects_form_comma_list ise iki özne
    arasındaki ',' i SADECE text[a["end"]:b["start"]] ("boşluk"
    kısmı) içinde arıyordu - ama virgül zaten a'nın KENDİ aralığının
    İÇİNDE, hiç "boşluk"a düşmüyordu! Yani fonksiyon MEVCUT OLAN
    her ',' işaretini gerçekte hiç göremiyordu.

    Bu, V11'den beri (bu fonksiyonun ilk yazıldığı andan beri) var
    olan bir hataydı; daha önce hep "engelleme" (False dönmesi
    gereken) durumlarda test edildiği için yanlışlıkla hep DOĞRU
    sonuç veriyormuş gibi görünüyordu - ama "izin verme" (True
    dönmesi gereken, gerçek liste) durumunda hatası ortaya çıktı.

    Düzeltme: ',' araması artık a'nın kendi BAŞLANGICINDAN başlayan
    bir pencerede (text[a["start"]:b["start"]]) yapılıyor; bağlaç
    kelimesi araması hâlâ sadece gerçek "ara" metninde yapılıyor.

Bu düzeltmeyi TESLIM ETMEDEN ÖNCE kendi kodum üzerinde (zeyrek'e
ihtiyaç duymayan, sahte bir lemma_cache ve basit sözlüklerle) hem bu
örneği hem de "Diğer mobilyalar" ve "daha az personel ve tabak var"
örneklerini tekrar çalıştırıp üçünün de artık doğru sonuç verdiğini
doğruladım.

============================================================
V13 EK DÜZELTME 2: "ORTAK ÖNEK" HATASI + "hepsi" ZAMİRİ
============================================================

Kullanıcının yeni sonuc_3.xlsx'ini (25 çok-parçalı satır) tek tek
inceleyerek bulundu.

1) shared_predicate_split ("KURAL 2" / sag_ortak_yuklem_varlik_
   dagitildi) eskiden İLK sol öznenin ÖNÜNDEKİ ham metni ("ortak
   önek") hesaplayıp TÜM öznelere (kaç tane olursa olsun) aynen
   yapıştırıyordu:

       "Bir masa, iki sandalye ve bolca alan var."
       -> "Bir masa var." / "Bir sandalye var." / "Bir alan var."
       ("iki" ve "bolca" kayboldu, hepsine "Bir" yapıştırıldı)

       "Yulaf lapası, omlet, ... - BU OTELDE YOK." (Yulaf lapası özne
       sözlüğünde YOK varsayımıyla)
       -> "Yulaf lapası, omlet YOK." / "Yulaf lapası, tatlılar YOK." / ...
       (ortak önek aslında ayrı, tanınmayan bir liste öğesiydi)

   DÜZELTME: artık HER özne, sırayla, kendinden ÖNCEKİ öznenin
   bittiği yerden kendi başına kadar olan ham metne ("own_qualifier")
   bakar. Bağlaç/','  çıkarıldıktan sonra 1-3 kelimelik basit bir şey
   kalıyorsa SADECE o özneye uygulanır ("iki" -> sadece sandalye,
   "bolca" -> sadece alan). Hiçbir şey kalmıyorsa (sadece 've'/','),
   ilk öznenin ortak önekini miras alır (ör. "daha az personel ve
   tabak var" hâlâ ikisine de "daha az" veriyor - REGRESYON YOK).
   3 kelimeden fazla kalıyorsa (tanınmayan başka liste öğeleri
   karışmış demektir) hiç önek eklenmez, tahmin yürütülmez. Ayrıca
   ilk öznenin ortak öneki ',' ile bitiyorsa (ayrı bir öge olduğu
   belliyse) baştan geçersiz sayılır.

2) "hepsi" de tıpkı "bunların/onların" gibi göndermeli bir zamir
   olarak REFERENTIAL_PRONOUNS'a eklendi - ama "hepsi" her zaman ','
   ile değil, bazen 've' ile bağlanıyor:

       "Banyoda şampuanlar, ... ve duş başlıkları vardı ve hepsi
        yenilenmişti."
       (eskiden "hepsi" hiç tanınmadığı için yanlış bir bağlaç pivot
        seçilip yanlış PE dağıtılıyor, "duş jelleri"/"kalıp sabun"
        gibi bileşik kelimeler parçalanıyordu)

   Bunun için find_referential_comma_split'in mantığı ortak bir
   çekirdeğe (_referential_split_core) çıkarıldı ve YENİ bir
   find_referential_conjunction_split eklendi (aynı mantık, ama sınır
   noktası ',' değil bir bağlaç). ÖNEMLİ EK DÜZELTME: zamir artık
   sınırın HEMEN sağındaki İLK kelime olmak ZORUNDA (aksi halde
   "hepsi" cümlenin çok gerisinde geçtiği için ondan önceki alakasız
   bir virgül/bağlaç da yanlışlıkla eşleşiyordu).

Her iki düzeltme de TESLİM EDİLMEDEN ÖNCE kendi kodum üzerinde (zeyrek
olmadan, sahte/basit sözlüklerle) doğrudan process_conjunction()
çağrılarak test edildi: "Bir masa, iki sandalye ve bolca alan var.",
"Yulaf lapası, omlet, ... YOK." ve "Banyoda ... vardı ve hepsi
yenilenmişti." artık doğru dağıtım veriyor; "Su, limonata, ...",
"daha az personel/tabak" emsali, "Duvarlarda .../bunların", "Diğer
mobilyalar/ayna" ve "Odalar biraz kirli/personel/tabak" örnekleri
hâlâ eskisi gibi doğru çalışıyor (regresyon yok).

============================================================
V13 EK DÜZELTME 3: "sorun" (İSİM) / "sorun!" (EMİR KİPİ) HOMONİMİ
============================================================

Kullanıcı verisiyle bulunan örnek:
    "Herhangi bir sorunuz varsa, lütfen sorun!"
    -> "sorunuz varsa." / "sorun varsa."  (kullanıcı: "bu benim
        yakalamak istediğim bir cümle değil, aynı şeyi iki satırda
        da yakalamış, anlamadım")

Sebep: "sorunuz" (sorun+iyelik, GERÇEK özne: problem) ile cümle
sonundaki "sorun" (aslında "sormak" fiilinin emir kipi - "ask!") YAZI
OLARAK birebir aynı olduğu için özne sözlüğü ikisini de "sorun"
(problem) sanıyor; tek bir "varsa" ikisine dağıtılınca anlamsız bir
çift satır çıkıyor.

Kullanıcının onayladığı DAR KAPSAMLI kural: bir özne kelimesi, cümle/
parça sonunda '!' işaretinin HEMEN önünde duruyorsa VE öncesinde bir
yerde "lütfen"/"sakın" gibi bir emir belirteci geçiyorsa, özne
SAYILMAZ (bkz. IMPERATIVE_MARKERS, demote_imperative_final_subjects).
"Otelde büyük bir sorun vardı." gibi gerçek kullanımlara dokunmaz (ne
'!' ne emir belirteci var).

EK BUGFIX (aynı kök sebep ailesinden): word_spans() burada da '!'
işaretini kelimenin KENDİ ham aralığına dahil ediyordu ("sorun!" tek
bir \\S+ eşleşmesi), bu yüzden ilk yazılan kontrol hiç tetiklenmedi -
token_immediately_precedes_exclamation artık önce kelimenin KENDİ ham
aralığında '!' var mı bakıyor.

Sonuç, teslim etmeden önce doğrulandı: "Herhangi bir sorunuz varsa,
lütfen sorun!" artık bölünmeden kalıyor (tek bir gerçek özne -
sorunuz - kaldığı için 2+ özne şartı sağlanmıyor, sahte "sorun varsa."
satırı hiç üretilmiyor); "Otelde büyük bir sorun vardı." ve emir
belirteci OLMADAN "!" içeren cümleler etkilenmedi.

============================================================
V13 EK DÜZELTME 4: "vardık" GİBİ KİŞİ EKLİ FORMLAR "varmak" FİİLİDİR,
VARLIK "var" DEĞİL
============================================================

Kullanıcı verisiyle bulunan örnek:
    "Saat 10 civarında vardık ve her zaman şezlong bulabiliyorduk,
     hatta bazen denize daha da yakın."
    -> "şezlong vardık." / "denize vardık."  (kullanıcı: "bu kısım
        yanlış")

Sebep: zeyrek "vardık" için kök aday olarak "var" döndürüyor, çünkü
"varmak" (gitmek/ulaşmak) fiilinin gövdesi de yazı olarak "var".
Kod salt string eşleşmesi yaptığı için bunu VARLIK sözlüğündeki "var"
(there is/are) ile karıştırıyor.

Dilbilgisel gerçek: VARLIK "var" hiçbir zaman KİŞİ EKİ almaz (özneyle
kişi uyumu yapmaz) - sadece zaman/kip eki alır (var, vardı, varmış,
varsa). Yani "vardım/vardın/vardık/vardınız/vardılar" gibi kişi ekli
bir biçim KESİNLİKLE "varmak" fiilidir, VARLIK "var" OLAMAZ. Bu
yüzden classify_word artık bu 5 yüzey biçimi için "varlik"
sınıflandırmasını tamamen bastırıyor (bkz. VARMAK_KISISEL_GECMIS_
FORMLARI).

NOT: Bu düzeltme tek başına yukarıdaki örnek cümleyi TAM doğru hale
getirmiyor - "denize" hâlâ "bulabiliyorduk" ile yanlışlıkla
birleştiriliyor, çünkü "yakın" (sıfat/yüklem) kullanıcının sözlüğünde
henüz yok ve bu, ayrı, önceden bilinen bir sınır sorunu (virgül
sonrası farklı bir yüklem cümlesinin yanlışlıkla aynı dağıtıma
girmesi). Kullanıcının sözlüğüne "yakın" eklemesiyle birlikte test
edildi: "yakın" eklenince cümle doğru şekilde virgülden ikiye
bölünüyor ("Saat 10 civarında vardık ve her zaman şezlong
bulabiliyorduk" / "hatta bazen denize daha da yakın.").

============================================================
V13 EK DÜZELTME 5: "yakın" SÖZLÜĞE EKLENİNCE ORTAYA ÇIKAN 2 YENİ
YANLIŞ EŞLEŞME ("yakınında" İLGECİ VE "yakın olan" SIFAT FİİLİ)
============================================================

Kullanıcı "yakın"ı yüklem sözlüğüne ekledikten SONRA, yeni sonuc_3
dosyasını incelerken bulundu - "yakın" kelimesinin en az 3 farklı
gramer kullanımı var ve hepsi aynı sözlük girdisiyle karışıyordu:

1) "X'in yakınında/yakınına/yakınından" (İLGEÇ - postposition,
   "X'e yakın bir yerde" anlamında) - asla cümle sonu bir yüklem
   DEĞİLDİR, iyelik+hal eki almış bir isim gibi davranır.
       "Otel, Kemer'in eteklerinde, Çalış Dağı ve ormanın yakınında
        yer alıyor."
       -> "yer yakınında."  (YANLIŞ - "yer alıyor" kalıp fiili
           parçalanmış)

2) "yakın olan" (SIFAT FİİL / ilgi cümleciği yapısı) - "yakın" burada
   da cümle sonu bir yüklem DEĞİLDİR, hemen ardından "olan" gelir.
       "Balkona çıktığımda, tüm olanaklara bu kadar yakın olan Toros
        Dağları'nın ihtişamına hayran kaldık!"
       -> "Dağları'nın yakın."  (YANLIŞ - ayrıca önceden bilinen
           "hal ekli özne" sorunuyla birleşince daha da bozuyordu)

ÇÖZÜM:
- YAKIN_ILGEC_FORMLARI (modül başında, VARMAK_KISISEL_GECMIS_
  FORMLARI ile aynı yerde): "yakınında/yakınına/yakınından/
  yakınlarında/yakınlarına/yakınlarından" - classify_word içinde bu
  yüzey biçimleri için "yuklem" sınıflandırması tamamen bastırılıyor
  (vardık düzeltmesiyle birebir aynı desen).
- demote_relative_clause_yakin(text, tokens): "yakın" tokenının HAM
  METİNDE hemen ardından "olan" kelimesi geliyorsa (bu kelime hiçbir
  sözlükte olmadığı için kendi başına bir token ÜRETİLMEDİĞİNDEN,
  next_meaningful_token değil doğrudan ham metin taranıyor) niteleyici
  olarak yeniden damgalanıyor.

ÖNEMLİ SIRALAMA NOTU: demote_relative_clause_yakin, scan_sentence
içinde demote_attributive_yuklem_tokens'TAN ÖNCE çağrılmalı. Aksi
halde "yakın olan Dağları'nın" yapısında "olan" hiç token
üretmediğinden, V12'nin "kirli ayna" mekanizması next_meaningful_token
ile "olan"ı atlayıp bir SONRAKİ özneyi ("Dağları'nın") buluyor ve
YANLIŞLIKLA "kirli ayna" tipi bir sıfat/yüklem ayrımına girip "Dağları'nın
yakın." gibi anlamsız bir yargı üretiyordu.

NOT: "Ayrıca birinci kattaki lobiye yakın odalarda da mevcut
olabilir." gibi GERÇEK bitişik-sıfat kullanımları ("yakın" hemen
ardından ',' olmadan bir özne geliyor) bu düzeltmelerden ETKİLENMEDİ
- bunlar hâlâ "kirli ayna" ile aynı (kullanıcının zaten onayladığı)
mekanizmayla "odalarda yakın." şeklinde ayrı bir yargıya çıkarılıyor.

Teslim etmeden önce doğrulandı: yukarıdaki 2 örnek artık doğru
(bölünmüyor); "Saat 10 civarında vardık ... yakın." (hedef örnek) ve
"Ayrıca ... lobiye yakın odalarda ..." (mevcut sıfat/yüklem tasarımı)
hâlâ eskisi gibi çalışıyor; tüm önceki regresyon testleri (Su/
limonata, Bir masa/sandalye/alan, Yulaf lapası, hepsi, priz/anahtar,
Diğer mobilyalar, Odalar/personel/tabak, sorun, vardık) tekrar
doğrulandı.

============================================================
V13 EK DÜZELTME 6: "-SİZ/-SIZ/-SUZ/-SÜZ" (YOKSUNLUK EKİ) KÖKÜN
SÖZLÜK ANLAMINI MİRAS ALMAMALI
============================================================

Kullanıcı verisiyle bulunan örnek:
    "Ayrıca terlikler, ücretsiz kasa ve minibar da vardı."
    -> "Ayrıca ücretsiz vardı."  (YANLIŞ satır)

Kullanıcı: "ücretsiz sıfat bende" (yani "ücretsiz" onun SIFAT
sayfasında - bu script sıfat sözlüğünü hiç yüklemiyor). Sorun: zeyrek
"ücretsiz" için kök aday olarak "ücret" döndürüyor (ücret+siz), ve
kullanıcının "ücret" (fee, isim) diye GERÇEK bir özne sözlük girdisi
olduğu için kod bunu körce eşleştirip "ücretsiz"i "ücret" sanıyordu.

Dilbilgisel gerçek: "-siz/-sız/-suz/-süz" bir YOKSUNLUK ekidir - kökün
anlamını TERSİNE çevirir ("ücret" = fee ama "ücretsiz" = fee YOK,
free). Bu ek eklendiğinde kökün sözlük anlamı ARTIK GEÇERLİ DEĞİLDİR.
Bu aynı zamanda "sorunsuz" (= sorun YOK) gibi DUYGU YÖNÜNÜ TERSİNE
ÇEVİREN kelimeler için de kritik bir koruma - kullanıcı bunu spesifik
olarak istemedi ama "ücretsiz" ile BİREBİR AYNI kök sebep olduğu için
aynı düzeltme onu da otomatik olarak kapsıyor.

ÇÖZÜM: classify_word içinde, kelimenin kendisi bu eklerden biriyle
bitiyorsa, aday listesi SADECE kelimenin kendisiyle (key(word)) VEYA
yine aynı ekle biten adaylarla sınırlanıyor - eksiz/kısaltılmış kök
adayları (ör. "ücret") tamamen eleniyor (bkz. PRIVATIVE_SUFFIXES,
has_privative_suffix).

SONUÇ: "ücretsiz" artık hiçbir sözlükte eşleşmiyor (kendisi hiçbir
yüklü sözlükte yok, kökü de artık aday değil) - ama V13 EK DÜZELTME
2'deki "her özne kendi niteleyicisini taşır" mantığı sayesinde ham
metinde "kasa"nın hemen ÖNÜNDE kaldığı için otomatik olarak "kasa"nın
KENDİ niteleyicisi oluyor. Kullanıcının onayladığı nihai sonuç:
"Ayrıca terlikler vardı." / "ücretsiz kasa vardı." / "Ayrıca minibar
vardı." - kullanıcının kuralı: "özne yani ismi bir sıfat niteliyorsa
asla bunlar ayrılmamalı" tam olarak sağlanıyor.

V13 EK DÜZELTME 7: "AYNI FİLTRELER PAKET (KALIP) SİSTEMİNDE EKSİKTİ"
--------------------------------------------------------------------
KULLANICI RAPORU: EK5/EK6 teslim edildikten, kullanıcı doğru dosyayı
çalıştırdığını (sürüm damgasıyla) doğruladıktan SONRA bile gerçek
verisinde "...ormanın yakınında yer alıyor." hâlâ "yer yakınında."
diye bölünüyordu ve "Ayrıca terlikler, ücretsiz kasa ve minibar da
vardı." hâlâ "Ayrıca ücretsiz vardı." / "kasa minibar vardı." gibi
yanlış çıkıyordu - oysa AYNI dosyada "vardık" ve "yakın olan"
düzeltmeleri doğru çalışıyordu. Bu tutarsızlık, sorunun dosya/sürüm
değil KOD MANTIĞINDA bir boşluk olduğunu gösterdi.

KÖK NEDEN: Kullanıcıdan gerçek zeyrek çıktısını istedim ve doğrulandı:
lemmatize("yakınında") -> [('yakınında', ['yakın'])], yani zeyrek
tam olarak varsaydığım gibi "yakın" kökünü döndürüyor. Sorun zeyrek'te
değildi. Sorun: load_package_dictionaries() aynı ozne/yuklem/varlik
sayfalarını 1-3 kelimelik "paket" (kalıp) tarama sistemine de AYRICA
yüklüyor, ve classify_package() / package_candidate_forms() kendi
lemma-aday çapraz çarpımını classify_word()'den TAMAMEN BAĞIMSIZ
üretiyor. "Paket taraması" (tekli kelimeler için bile) klasik
kelime-bazlı taramadan ÖNCE çalıştığı için, "yakınında" tek-kelimelik
paket olarak "yakın" a indirgenip package_dictionaries["yuklem"]
içinde eşleşiyor ve EK5/EK6'daki YAKIN_ILGEC_FORMLARI / PRIVATIVE_
SUFFIXES filtreleri hiç devreye giremeden token kilitleniyordu.

ÇÖZÜM: classify_package() içine, SADECE tek kelimelik paketler için
(len(words) == 1), classify_word ile BİREBİR aynı üç filtre eklendi:
YAKIN_ILGEC_FORMLARI (yuklem hariç), VARMAK_KISISEL_GECMIS_FORMLARI
(varlik hariç), PRIVATIVE_SUFFIXES (kök adayı hariç).

BU DÜZELTMEYİ TESLİM ETMEDEN ÖNCE: gerçek zeyrek çıktısının BİREBİR
aynı tuple biçimiyle ([('yakınında', ['yakın'])] gibi) LemmaCache
üzerinden geçirilip classify_package()'a ulaştığı uçtan uca kendi
test ortamımda doğrulandı - hem de İKİ hedef cümlenin TAMAMI (Otel/
Kemer cümlesi artık bölünmeden kalıyor; "ücretsiz kasa" cümlesi
kullanıcının önceden onayladığı "Ayrıca terlikler vardı." / "ücretsiz
kasa vardı." / "Ayrıca minibar vardı." çıktısını üretiyor) ve TÜM
önceki regresyon örnekleri (vardık, yakın olan, sorunsuz, sorun/!,
hepsi, ortak önek vb.) yeniden çalıştırılıp bozulma olmadığı
teyit edildi.

AYRICA NOT: Bu vesileyle, önceki "DEBUG7" teşhis bloğunun HER
cümledeki HER bağlaç için koşulsuz konsola yazdığı fark edildi -
bu, kullanıcının "cmd ekranına çok satır çıkıyor" şikayetinin
sebebiydi. Artık DEBUG_MODE / DEBUG_HEDEF_KELIMELER ile kontrol
ediliyor (varsayılan: kapalı, bkz. modül başındaki ayar bloğu).

V13 EK DÜZELTME 11: "TEK ÖZNE + BİRDEN FAZLA YÜKLEM/NİTELEYİCİ"
----------------------------------------------------------------
KULLANICI KURALI (1100 satırlık inceleme sonrası, cümle cümle
tartışılıp onaylandı): "genel_tek_yuklem_dagitimi" (V10/EK DÜZELTME
başlığı altındaki genel_single_predicate_distribution) ve KURAL 2
(shared_predicate_split) hep AYNI YÖNDE çalışıyordu: BİRDEN FAZLA
ÖZNE + TEK ortak yüklem/varlık -> özne başına bir satır. Kullanıcının
onayladığı yeni örnekler bunun TAM TERSİNİ istiyor: TEK ÖZNE +
BİRDEN FAZLA yüklem/niteleyici ('ve'/',' ile zincirlenmiş) -> her
yüklem/niteleyici için ayrı bir satır, özne her satıra tekrar
yapıştırılır.

ÖRNEKLER (kullanıcının "Açıklama" sütununda onayladığı gerçek
veriler):
  "... personel çok cana yakın ve naziktı."
      -> personel çok cana yakın. / personel nazik.
  "Bar büyük, lezzetli, ..." (ayrı bir cümlede)
      -> bar büyük. / bar lezzetli.
  "Odalar çok modern, bakımlı ve geniş balkona sahip."
      -> odalar çok modern. / odalar bakımlı. / odalar geniş
         balkona sahip.
  "Çocuk odasında çok küçük ve kalitesiz iki tek kişilik yatak
   vardı."
      -> küçük yatak vardı. / kalitesiz yatak vardı.

YENİ FONKSİYON: extract_single_subject_multi_predicate_judgments().
Bu fonksiyonun çalışabilmesi için İKİ küçük, DAR KAPSAMLI yardımcı
kural daha eklendi (SADECE bu yeni fonksiyonun içinde kullanılıyor,
pipeline'ın başka hiçbir yerini etkilemiyor):

  a) "yer bildiren" (bulunma hâli: -da/-de/-ta/-te, ör. "odasında")
     ekli bir özne kelimesi, cümlede BAŞKA bir özne de varsa,
     TEK özne sayımı için göz ardı edilir (ör. "Çocuk odasında ...
     yatak vardı" cümlesinde "odasında" değil "yatak" tek özne
     sayılır; "Çocuk odasında" hiçbir çıktıya sızmaz).
  b) "... sahip" yapısının hemen önündeki (datif ekli) nesne
     kelimesi (ör. "balkona" / "geniş balkona sahip") ayrı bir özne
     SAYILMAZ - "sahip" ile birlikte TEK bir yüklem öbeği olarak
     kalır.

Zincirdeki her öğenin ARASINDAKİ ham metin (',' / 've' dışında kalan
kelimeler, en fazla 4 kelime) bir sonraki öğenin KENDİ metnine dahil
edilir (bu sayede "geniş balkona sahip" bir bütün olarak korunur).
Özne ile zincirin bitişik ucu arasındaki dolgu ise YÖNE göre
farklı ele alınır: zincir ÖZNEDEN SONRA geliyorsa (ör. "Odalar ÇOK
modern") dolgu ilk öğeye ("çok modern") eklenir; zincir ÖZNEDEN ÖNCE
geliyorsa (ör. "... kalitesiz İKİ TEK KİŞİLİK yatak") dolgu bilinçli
olarak ATLANIR (özneyi nitelendiren sayı/tür ayrıntısı, duygu
analizi için önemsiz sayılıyor - kullanıcının "Çocuk odasında"yı da
tamamen düşürme onayıyla tutarlı bir varsayım).

Bu kural, sürecin EN SONUNDA (hiçbir mevcut kural bir şey
bölemediğinde, tam da genel_tek_yuklem_dagitimi'nin denendiği
noktadan hemen sonra) devreye giriyor - yani mevcut, gerçek veriyle
doğrulanmış davranışların HİÇBİRİNE dokunmuyor, sadece daha önce
"bölünmeden kalan" cümlelere yeni bir seçenek ekliyor.

NOT (kullanıcıya iletilmesi gereken açık sınır): bu turda SADECE bu
kural (KURAL 2'nin genellemesi + onu çalıştırmak için gereken dar
kapsamlı yer/sahip istisnaları) eklendi. Tartışılan diğer kurallar
(içinli amaç cümleciğinin kırpılması, koşul cümleciğinin kırpılması,
"çünkü" sınırı, ve yer/sahip istisnalarının pipeline'ın GENELİNE
yayılması) HENÜZ kodlanmadı - bunlar bir sonraki turun konusu.

V13 EK DÜZELTME 12: KULLANICININ GERÇEK VERİSİYLE BULUNAN İKİ EK SORUN
------------------------------------------------------------------
KULLANICI RAPORU: EK11'i gerçek verisiyle (gerçek zeyrek + gerçek
sözlükler.xlsx) çalıştırdı. Hedeflenen cümlelerin bir kısmı hiç
bölünmedi, bir kısmı da beklenmedik biçimde bölündü (ör. "Odalar çok
modern, bakımlı ve geniş bir balkona sahip." -> "Odalar çok sahip." /
"Odalar modern bakımlı ve geniş bir sahip." gibi anlamsız satırlar).

KÖK NEDEN 1 - "SIFAT" SAYFASI HİÇ YÜKLENMİYORDU: kullanıcının
paylaştığı gerçek sözlukler.xlsx incelendi. "küçük", "bakımlı",
"lezzetli", "nazik", "yakın" gibi bir çok gerçek sıfat, küçük (50
satırlık) "niteleyici" sayfasında DEĞİL, çok daha büyük ve zengin
(147 satırlık) "sifat" sayfasında duruyor - ama bu sayfa kod
tabanında (grep ile doğrulandı) hiçbir yerde referans edilmiyordu,
yani hiç yüklenmiyordu. Bu yüzden EK11'in ihtiyaç duyduğu "zincir"
(2+ niteleyici) gerçek veride neredeyse hiç oluşamıyordu. ÇÖZÜM:
load_optional_niteleyiciler() artık "sifat" sayfasını da (varsa)
AYNI niteleyici kümesine dahil ediyor (bkz. SIFAT_SHEET_NAMES).
Mevcut niteleyici mekanizmasının kendisi HİÇ değişmedi.

NOT: bu incelemede "kalitesiz", "modern" ve tek başına "büyük"
kelimelerinin kullanıcının HİÇBİR sözlük sayfasında (ozne, yuklem,
varlik, niteleyici, sifat, kapsam, duygu) bulunmadığı da tespit
edildi - bu bir kod eksikliği DEĞİL, kullanıcının dolduracağı bir
sözlük boşluğu. Bu kelimeler eklenmeden "Çocuk odasında çok küçük
ve kalitesiz iki tek kişilik yatak vardı." cümlesindeki "kalitesiz"
zincire katılamaz (tek başına "küçük" yetmez, EK11 en az 2 zincir
öğesi arıyor) - cümle güvenli şekilde bölünmeden kalır.

KÖK NEDEN 2 - "SAHİP" KULLANICININ SÖZLÜĞÜNDE VARLIK SAYFASINDA:
EK11 tasarlanırken "sahip"in YUKLEM sayfasında olacağı varsayılmıştı;
gerçekte kullanıcının varlik sayfasında duruyor. EK11'in eski mantığı
"varlik" türündeki TEK kelimeyi her zaman "ortak ek" (her satırın
sonuna eklenen, "var/vardı" gibi genel bir varoluş kopülası) sayıyordu
- ama "sahip" dilbilgisel olarak öyle değil, kendi datif nesnesini
taşıyan BAĞIMSIZ bir yargı kuruyor (ör. "geniş balkona sahip"). Bu
karışıklık yukarıdaki garip çıktının ikinci sebebiydi. ÇÖZÜM: "sahip"
ile başlayan bir kelime, tur="varlik" olsa BİLE artık her zaman kendi
zincir öğesi sayılıyor, asla "ortak ek" rolüne girmiyor (bkz.
extract_single_subject_multi_predicate_judgments içindeki
_is_sahip_word kontrolü).

DOĞRULAMA: kendi test ortamımda hem "sahip" yuklem hem varlik olarak
sınıflandırıldığı iki senaryo da ayrı ayrı denendi, ikisi de doğru
("Odalar çok modern." / "Odalar bakımlı." / "Odalar geniş balkona
sahip.") sonucu veriyor. Ayrıca "modern" sözlükte YOKKEN bile ("bir
sonraki zincir öğesine dolgu olarak yapışır") makul bir yedek
davranış (ör. "Odalar çok modern bakımlı." / "Odalar geniş bir
balkona sahip.") üretildiği doğrulandı - mükemmel değil ama önceki
anlamsız/garip çıktıdan çok daha iyi, ve "modern" sözlüğe eklendiğinde
otomatik olarak 3 ayrı satıra ayrılacak. Mevcut TÜM regresyon testleri
(harness.py ve diğerleri) değişmeden geçti.

V13 EK DÜZELTME 13: EK11/EK12'YE ÖZEL İÇ TEŞHİS EKLENDİ
------------------------------------------------------------------
KULLANICI RAPORU: EK12'yi (sifat sayfası + sahip düzeltmesi) gerçek
verisiyle çalıştırdı; "kalitesiz" ve "modern"i sözlüğe eklemesine
rağmen "Çocuk odasında ... yatak vardı." cümlesi hâlâ hiç bölünmedi,
"Odalar çok modern, bakımlı ve geniş bir balkona sahip." cümlesi de
"Odalar sahip." / "balkona sahip." gibi hâlâ yanlış bölündü. Kendi
test ortamımda AYNI senaryolar doğru çalıştığı için (bkz. yukarıdaki
DOĞRULAMA), sorun muhtemelen kullanıcının gerçek zeyrek/sözlük
etkileşiminde benim burada göremediğim bir ayrıntıda.

ÇÖZÜM (henüz bir DAVRANIŞ düzeltmesi değil, bir TEŞHİS eklemesi):
extract_single_subject_multi_predicate_judgments() ve demote_
locative_and_sahip_object_subjects() içine, DEBUG_MODE/DEBUG_
HEDEF_KELIMELER ile aynı mekanizmayı kullanan (_debug_hedef_aktif)
ayrıntılı adım adım print'ler eklendi: hangi tokenların geldiği,
özne listesinin demotion öncesi/sonrası hâli, zincir adaylarının
listesi, ve fonksiyonun TAM OLARAK HANGİ satırda/hangi sebeple None
döndüğü artık görülebiliyor. DEBUG_MODE=False iken (varsayılan,
üretim çalıştırmasında hep böyle kalmalı) bu print'lerin HİÇBİRİ
çalışmıyor - mevcut TÜM regresyon testleri (harness.py ve diğerleri)
satır satır aynı çıktıyı verdi, davranışta hiçbir değişiklik yok.

KULLANICIDAN BEKLENEN: DEBUG_MODE=True, DEBUG_HEDEF_KELIMELER =
["odasında", "geniş bir balkona"] yapıp aynı örnek üzerinde tekrar
çalıştırması ve konsol çıktısını (özellikle "[EK13]" ve "[EK13-
DEMOTE]" ile başlayan satırları) paylaşması - bu, tahmin yürütmek
yerine kesin kök nedeni (ör. "yatak" gerçekten özne olarak
tanınıyor mu, "odasında" gerçekten demote ediliyor mu, zincir kaç
öğe buluyor) ortaya çıkaracak.

V13 EK DÜZELTME 14: EK13 TEŞHİSİNİN ORTAYA ÇIKARDIĞI İKİ KÖK NEDEN
------------------------------------------------------------------
KULLANICI RAPORU: EK13'ü DEBUG_MODE=True ile çalıştırıp tam konsol
çıktısını paylaştı. Bu çıktı iki AYRI, kesin kök neden ortaya
çıkardı:

KÖK NEDEN 1 - ZİNCİRİ KİRLETEN "GERÇEK OLMAYAN SIFATLAR": "Çocuk
odasında çok küçük ve kalitesiz iki tek kişilik yatak vardı."
cümlesinde "çok" ve "iki" kelimeleri (küçük "niteleyici" sayfasından
gelen genel yoğunluk/sayı belirteçleri, gerçek sıfat DEĞİL) de
chain_candidates listesine giriyordu. "çok" ile "küçük" arasında
virgül/bağlaç YOK ("çok küçük" bitişik) - bu yüzden _chain_gap_
analysis doğru şekilde "ayraç yok" sonucuna varıp KURALIN TAMAMINI
iptal ediyordu (debug satırı: "[EK13] 'çok' ile 'küçük' arasında ','
ya da bağlaç YOK -> None dönüyor."). Yani EK12'nin sifat sayfasını
yüklemesi DOĞRU çalışıyordu, ama küçük niteleyici sayfasındaki genel
kelimeler zincire karışınca kuralı baltalıyordu.

ÇÖZÜM: Modül seviyesinde yeni bir SIFAT_KELIME_KUMESI kümesi
eklendi; load_optional_niteleyiciler() artık "sifat" sayfasından
gelen kelimeleri bu kümeye AYRICA kaydediyor (niteleyici+sifat
birleşik küme geriye dönük uyumluluk için hâlâ döndürülüyor).
extract_single_subject_multi_predicate_judgments içine yeni bir
_is_gercek_sifat(t) yardımcı fonksiyonu eklendi - bir "niteleyici"
türündeki token SADECE SIFAT_KELIME_KUMESI'nde de varsa "gerçek
sıfat" (yani geçerli bir zincir öğesi) sayılıyor. chain_candidates
artık "çok"/"iki" gibi kelimeleri DIŞLIYOR, sadece gerçek sıfatları
(ve yuklem/sahip-varlık tokenlarını) kabul ediyor.

KÖK NEDEN 2 - detect_qualifier_tokens İÇİNDE ÖNCEDEN VAR OLAN "sira"
ÇAKIŞMASI HATASI: Aynı debug çıktısında "Odalar çok modern, bakımlı
ve geniş bir balkona sahip." cümlesinde "geniş" kelimesinin sira
değeri 8 olarak görünüyordu - ki bu "balkona" kelimesinin GERÇEK
sira'sıyla (8) birebir ÇAKIŞIYORDU; aynı şekilde "bir" kelimesi de
sira=9 alıyordu, "sahip" kelimesininkiyle (9) çakışarak. Kök neden:
detect_qualifier_tokens() fonksiyonu (V8'den kalma, niteleyici
sayfasındaki kelimeleri işaretleyen fonksiyon), her eşleşen kelimeye
sira değerini "o ana kadar listeye kaç token eklendiği" sayacından
("sira": len(result) + 1) veriyordu - yani metindeki GERÇEK kelime
POZİSYONU değil, "ekleme sırası" kullanıyordu. Bu, niteleyici
tokenları V6'nın ana taramasından SONRA listeye eklendiği için,
V6'nın kendi (doğru, pozisyon tabanlı) sira değerleriyle çakışmasına
yol açıyordu. Bu hata EK12'den ÖNCE de vardı, ama sifat sayfası
yüklenmediği için niteleyici eşleşme sayısı azdı ve çakışma nadiren
tetikleniyordu; EK12 sifat sayfasını da yükleyince çakışma ihtimali
çok arttı. Bu çakışma, kuralın "ordered = sorted(chain_candidates,
key=lambda x: x['sira'])" ve all_before/all_after gibi TÜM sira
tabanlı sıralama mantığını bozuyordu.

ÇÖZÜM: detect_qualifier_tokens() artık word_spans(text)'i
enumerate(..., start=1) ile geziyor ve her eşleşen niteleyici
tokenına GERÇEK metin pozisyonunu ("position") sira olarak atıyor -
tam olarak ana V6 taramasının (scan_sentence içindeki "for position,
match in enumerate(word_spans(text), start=1)") kullandığı şemayla
birebir aynı.

Ayrıca, extract_single_subject_multi_predicate_judgments içindeki
other_token_in_range(a, b) "yabancı token" kontrolü de güncellendi:
"baglac" ve "yer_bilgisi" türlerine ek olarak, artık _is_gercek_
sifat() testini GEÇEMEYEN niteleyici tokenları (ör. "iki") da
"yabancı" sayılmıyor - aksi hâlde chain_candidates filtresi doğru
çalışsa bile, zincir ile özne arasındaki boşlukta duran "iki" gibi
bir kelime kuralı yine yanlışlıkla iptal ederdi.

DOĞRULAMA: harness_multi_predicate.py'deki TÜM senaryolar (kullanıcının
iki hedef cümlesi dâhil) artık doğru sonuç veriyor:
  - "Çocuk odasında çok küçük ve kalitesiz iki tek kişilik yatak
    vardı." -> "küçük yatak vardı." / "kalitesiz yatak vardı."
  - "Odalar çok modern, bakımlı ve geniş balkona sahip." ->
    "Odalar çok modern." / "Odalar bakımlı." / "Odalar geniş
    balkona sahip."
Mevcut TÜM regresyon testleri (harness.py, harness_hatta.py,
harness_paketfix.py, harness_siz.py, harness_vardik.py,
harness_yakin.py) DEBUG_MODE=False iken satır satır AYNI çıktıyı
verdi - hiçbir davranış değişikliği/regresyon yok.

V13 EK DÜZELTME 15: "SAHİP" NESNESİNİ NİTELEYEN SIFAT SORUNU
------------------------------------------------------------------
KULLANICI RAPORU: EK14'ü GERÇEK verisiyle (sonuc_3.xlsx) çalıştırdı.
1. hedef cümle ("Çocuk odasında ... yatak vardı.") artık mükemmel
çalışıyordu. Ama 2. hedef cümle ("Odalar çok modern, bakımlı ve
geniş bir balkona sahip.") HÂLÂ hiç bölünmüyordu (bu sefer yanlış
bölünme değil, hiç bölünmeme).

KÖK NEDEN: Kendi test ortamımdaki önceki doğrulamada cümlenin "bir"
kelimesi YOKTU ("... geniş balkona sahip."); kullanıcının gerçek
cümlesinde ise VARDI ("... geniş bir balkona sahip."). Bu görünüşte
küçük fark, gerçekte KENDİ testimin YANLIŞLIKLA "geniş"i hiç
niteleyici olarak tanımlamamış olmasından kaynaklanan bir kör noktayı
ortaya çıkardı: "geniş" kelimesi "sifat" sayfasından geldiği için
gerçek veride EK12/EK14 sayesinde artık DOĞRU şekilde niteleyici/
gerçek-sıfat olarak tanınıyor ve chain_candidates'a bağımsız bir
zincir öğesi olarak giriyordu. Ama "geniş" burada aslında ÖZNEYE
("Odalar") ait bağımsız bir yargı DEĞİL - "sahip"in datif nesnesini
("balkona") niteliyor: "geniş bir balkona sahip" = "geniş bir
balkonu var" - TEK bir bütün yargı. "geniş" bağımsız bir zincir öğesi
sayılınca, kendisiyle "sahip" arasında (aralarında sadece "bir" ve
demote edilmiş "balkona" durduğu için) hiçbir ',' ya da bağlaç
bulunamıyor ve _chain_gap_analysis kuralı tamamen iptal ediyordu
(tıpkı EK14'teki "çok"/"küçük" sorununa benzer, ama "bir" kelimesinin
ARADA durması nedeniyle EK14'ün kendi testinde hiç yakalanmamış bir
varyant).

ÇÖZÜM: extract_single_subject_multi_predicate_judgments içine yeni
bir _is_sahip_modifier(t) yardımcı fonksiyonu eklendi: bir "gerçek
sıfat" tokenından başlayıp (araya sadece "bir" gibi gerçek sıfat
SAYILMAYAN niteleyiciler ve/veya zaten yer_bilgisi'ne demote edilmiş
datif nesne girmiş olsa da) ARADA VİRGÜL OLMADAN bir "sahip"
kelimesine ulaşılabiliyorsa, bu sıfat artık chain_candidates'tan
ÇIKARILIYOR - ham metindeki asıl hâliyle zaten "sahip" öğesinin
dolgu/önek metnine (own_texts, _chain_gap_analysis'in filler
mekanizması sayesinde) doğal olarak dahil oluyor. other_token_in_range
içindeki "yabancı token" kontrolü de aynı istisnayı tanıyacak şekilde
güncellendi - aksi halde artık chain_candidates'tan çıkarılan "geniş"
bu sefer "yabancı token" sayılıp kuralı yine iptal ederdi.

DOĞRULAMA: yeni harness_ek14_verify.py dosyasında, kullanıcının
GERÇEK cümlesi ("bir" dahil) ve "bir" OLMADAN eski varyant birlikte
test edildi - ikisi de artık doğru sonucu veriyor:
  - "Odalar çok modern, bakımlı ve geniş bir balkona sahip." ->
    "Odalar çok modern." / "Odalar bakımlı." / "Odalar geniş bir
    balkona sahip."
  - "Odalar çok modern, bakımlı ve geniş balkona sahip." (eski,
    "bir"siz varyant) -> aynı şekilde doğru, değişmedi.
Ayrıca "Bar büyük, lezzetli." (sahip YOK, sıfatlar özneye ait
bağımsız yargılar) gibi "sahip" içermeyen zincirlerin ETKİLENMEDİĞİ
doğrulandı. Mevcut TÜM regresyon testleri (harness.py, harness_hatta.py,
harness_paketfix.py, harness_siz.py, harness_vardik.py,
harness_yakin.py, harness_multi_predicate.py) DEBUG_MODE=False iken
satır satır AYNI çıktıyı verdi - hiçbir davranış değişikliği/regresyon
yok.

AÇIK NOT (bu turun kapsamı dışında, gözlemlendi ama dokunulmadı):
kendi test ortamımda "personel çok cana yakın ve naziktı." cümlesini
"çok" kelimesi de niteleyici sözlüğüne dahil edilerek test ettiğimde,
farklı (ve bu örnekte yanlış) bir ERKEN bağlaç kuralının (KURAL 1/2
ailesi, EK11'den önce çalışan) devreye girip cümleyi "personel çok
cana yakın" / "naziktı." diye özne tekrarı OLMADAN böldüğü görüldü.
Kullanıcının gerçek sonuc_3.xlsx verisinde bu basit kalıp yalnız
başına (başka ek cümlecikler olmadan) hiç geçmediği için şu an pratik
bir etkisi yok, ama "çok"un niteleyici sayfasında gerçekten var olduğu
göz önüne alınırsa ileride benzer başka bir cümlede ortaya çıkabilir.
Bu, EK11/14/15'in kendisiyle ilgili değil, ondan önce çalışan daha
eski bir bağlaç kuralı ailesiyle ilgili ayrı bir konu - bir sonraki
tur için not düşüldü.

V13 EK DÜZELTME 16: "SAHİP" AİLESİ ÇOKLU ÖZNEYE DAĞITILAMAZ (GENELLEME)
------------------------------------------------------------------
KULLANICI RAPORU: sonuc_3.xlsx'teki 57 bölünmüş cümlenin TAMAMINI tek
tek inceleyip şüpheli/hatalı örnekleri bildirdim. Kullanıcı bunlardan
"sahip" ailesiyle ilgili olanlara (ör. "Oda sahip." / "oda sahip.";
"Otel sahip." / "pitoresk Toros Dağları sahip." / "çam ormanları
sahip." / "kristal berraklığında denizle sahip.") bakıp ŞU GENEL
KURALI tarif etti (kelimesi kelimesine): "özne + niteleme sıfatı +
nitelenen + sahip/var/yok/harika/yüklem gibi bir yapı olmalı... özne
ile sahip arasındaki nitelik belirten sıfat ve onun nitelediği kelime
alınmayabilir, bunu almamamız yeterli." Yani: ortadaki sıfat+nesne
öbeğini atıp TEK, temiz bir "ÖZNE sahip." yargısı üretmek yeterli -
kullanıcı ayrıca "avantaj" kelimesinin sifat sayfasında olup
olmadığını sordu; kontrol ettim, GERÇEKTEN sifat sayfasında
(Kutup: Pozitif, Öncelik: 3) - yani her iki örnek de AYNI kök
nedenden kaynaklanıyor.

KÖK NEDEN: EK12'de "sahip" ailesinin genel bir "var/yok" gibi
PAYLAŞILABİLİR/DAĞITILABİLİR bir yüklem olmadığını, kendi TEK bir
özne+nesne yargısı kurduğunu öğrenmiştik - ama bu ilkeyi SADECE
kendi yazdığım YENİ kurala (extract_single_subject_multi_predicate_
judgments, EK11/14/15) uygulamıştım. Kod tabanının çok daha ESKİ iki
kuralı - shared_predicate_split (KURAL 2, bağlacın sağında/solunda
tam yapı varken) ve general_single_predicate_distribution (KURAL 3,
bağlaç olsun olmasın 2+ özne + 1 ortak yüklem/varlık varken) - bu
korumaya hiç sahip değildi. Gerçek verideki iki örnek de tam olarak
buradan kaynaklanıyordu:
  - "Oda, ... küçük bir balkona sahip köşe bir oda." cümlesinde
    "oda" kelimesi (aynı kelimenin cümle başında VE sonunda iki
    ayrı tekrarı, GERÇEK bir liste öğesi değil) her ikisi de özne
    sanılıp "sahip" ikisine de dağıtılıyordu.
  - "Otel, pitoresk Toros Dağları, çam ormanları ve kristal
    berraklığında denizle çevrili çok avantajlı bir konum sahip."
    cümlesinde "Toros Dağları"/"çam ormanları"/"deniz" gibi özne
    sözlüğünde bulunan (ve tourism/otel yorumları bağlamında GERÇEKTEN
    meşru birer aspect kelimesi olan), ama aslında "konum"u betimleyen
    bir "... ile çevrili" yan tümcesinin İÇİNDE kalan kelimeler,
    virgül/'ve' ile ayrılmış GERÇEK bir liste sanılıp hepsine "sahip"
    dağıtılıyordu.

ÇÖZÜM: SAHIP_YUKLEM_ONEKI sabiti artık dosyanın daha yukarısına
taşınıp shared_predicate_split, general_single_predicate_distribution
VE extract_single_subject_multi_predicate_judgments arasında ORTAK
kullanılıyor. Her iki eski kuralda da: ortak yüklem/varlık "sahip"
ailesindense dağıtım HİÇ denenmiyor - sadece cümledeki İLK (en
soldaki, gerçek) özne alınıp TEK bir "ÖZNE sahip." satırı üretiliyor;
aradaki niteleyici/nesne öbeği (ör. "küçük bir balkona", "avantajlı
bir konum", "ev gibi bir atmosfere") olduğu gibi atılıyor - kullanıcının
tarif ettiği genel kural budur. "var/yok/mevcut" gibi GERÇEKTEN
paylaşılabilir/dağıtılabilir yüklemler (ör. "Su, limonata, dondurma
mevcut.", "Bir masa, iki sandalye ve bolca alan var.") bu değişiklikten
ETKİLENMEDİ - sadece "sahip" ailesi için özel davranış eklendi, çünkü
"sahip" (Türkçede geçişli, kendi nesnesini taşıyan bir yüklem) ile
"var/yok/mevcut" (birden fazla bağımsız özneye doğal olarak
uygulanabilen genel bir varoluş yüklemi) dilbilgisel olarak FARKLI
kategorilerdir.

DOĞRULAMA: yeni harness_ek16_verify.py'de, kullanıcının GERÇEK
sözlük yapısını (ör. "bir"in niteleyici sayfasında olması, ki bu
next_meaningful_token zincirini etkiliyor) doğru simüle eden
senaryolarla üç hedef cümle de test edildi - üçü de artık TEK, temiz
bir "ÖZNE sahip." satırı üretiyor. "Su, limonata, dondurma mevcut."
ve "Bir masa, iki sandalye ve bolca alan var." gibi GERÇEK listelerin
hâlâ doğru dağıtıldığı, ve EK11/14/15'in kendi "sahip" senaryolarının
("Odalar çok modern, bakımlı ve geniş bir balkona sahip." ->
3 satır) ve iki hedef cümlenin ETKİLENMEDİĞİ ayrıca doğrulandı.
Mevcut TÜM regresyon testleri (harness.py, harness_hatta.py,
harness_paketfix.py, harness_siz.py, harness_vardik.py,
harness_yakin.py, harness_multi_predicate.py, harness_ek14_verify.py)
DEBUG_MODE=False iken satır satır AYNI çıktıyı verdi - hiçbir
davranış değişikliği/regresyon yok.

AÇIK NOT: kullanıcının işaret ettiği diğer kalıplar (uzun/karmaşık
listelerin yanlış eşleşmesi veya öğe kaybetmesi; bir sıfatın virgülle
ayrılmış bir sonraki öğeye yanlışlıkla "sızması"; "en X" üstünlük
yapılarında "en"in ortada yalnız kalması; bölme noktasının parantez/
bağlı ifadelerin ortasından geçmesi) bu turun kapsamı DIŞINDA - ayrı,
daha büyük bir çalışma gerektiriyorlar ve kullanıcıyla önceliklendirme
sonrası ele alınacaklar.

V13 EK DÜZELTME 17: "SAHİPSİZ İÇERİK" KORUMASI (SATIR BAZLI DEĞİL, SİSTEMİK)
------------------------------------------------------------------
KULLANICI RAPORU: veri 3500 satıra çıkarıldı (sonuc_3.xlsx, İşlenen
cümle 3562, Bölünen cümle 203). Kullanıcının talimatı satır satır
düzeltme değil, "önemli bir kısmını halledecek bir SİSTEM" kurmaktı
("çözümleri sorunlu satır bazından düşünmeyelim... öyle bir sistem
geliştirelim ki önemli bir kısmını halletsin"). Bunun için 203
bölünmüş cümle grubunun TAMAMI tek tek okundu; en sık tekrar eden yeni
kalıp şuydu:

  "Otel sahibi ve personeli çok cana yakın, yardımsever ve
   misafirperverdi." -> ESKİDEN: "Otel sahibi yakın." / "personeli
   yakın." ("yardımsever"/"misafirperverdi" sessizce kayboluyordu)

  "Yataklar çok rahattı, kahvaltı harikaydı ve personel çok cana
   yakın ve yardımseverdi." -> ESKİDEN: garip/birleşik satırlar (ör.
   "çok rahattı kahvaltı yakın." gibi) - her özne kendi yargısını
   kaybediyordu.

KÖK NEDEN: shared_predicate_split (KURAL 2) ve general_single_
predicate_distribution (KURAL 3) hep AYNI varsayımla çalışıyor: "N
özne + TEK bir ortak yüklem/varlık -> o tek yüklemi hepsine dağıt."
Bu varsayım GERÇEK listelerde doğru ("Su, limonata, dondurma
mevcut."), ama yukarıdaki örneklerde YANLIŞ: bunlar aslında virgül/
've' ile yan yana gelmiş, HER BİRİNİN KENDİ AYRI yüklemi/sıfatı olan
BAĞIMSIZ cümlecikler. subjects_form_comma_list bu ayrımı YAPAMAZ
(sadece virgül/bağlaç dizilimine bakar, cümledeki DİĞER kelimelere
bakmaz) - bu yüzden "ortak" sanılan tek yüklem tüm öznelere
yapıştırılırken, cümledeki DİĞER (aslında her özneye ait) yüklem/
sıfatlar sessizce çöpe atılıyordu. shared_predicate_split özelinde
ayrıca ikinci bir kör nokta vardı: common = latest_predicate_entity
(right) SAĞ taraftaki EN SONDAKİ tanınan yüklemi seçiyor, ama bu
common'dan METİNDE DAHA SONRA başka tanınan içerik (ör. "misafirperverdi")
gelemeyeceği anlamına gelmiyordu - bu içerik de fark edilmeden
kayboluyordu.

ÇÖZÜM (satır bazlı değil, SİSTEMİK): her iki fonksiyona da, dağıtımı
denemeden ÖNCE çalışan genel bir "sahipsiz içerik" kontrolü eklendi.
Önce EK14'ün extract_single_subject_multi_predicate_judgments İÇİNDE
yerel kalan "gerçek sıfat mı?" testi (_is_gercek_sifat) modül
seviyesine taşınıp is_gercek_sifat_token(t) adıyla genel kullanıma
açıldı - böylece "niteleyici" türündeki bir token SADECE küçük
"niteleyici" sayfasından (çok/iki/bir gibi zararsız dolgu kelimeleri)
değil, "sifat" sayfasından (SIFAT_KELIME_KUMESI - gerçek, anlam taşıyan
sıfatlar) geliyorsa "gerçek içerik" sayılıyor.
  - general_single_predicate_distribution: özneler VE ortak yüklem
    DIŞINDA, tur'u yuklem/varlik olan ya da is_gercek_sifat_token'dan
    geçen BAŞKA bir token varsa, dağıtım hiç denenmiyor (return None).
  - shared_predicate_split: mevcut "her özne kendi kısa (<=3 kelime)
    önekini taşır" mekanizması KORUNDU (ör. "Bir masa, iki sandalye ve
    bolca alan var." hâlâ doğru çalışıyor) - yeni kontrol SADECE (a)
    iki özne arasındaki boşluk 3 kelimeden UZUNSA (eskiden bu içerik
    sessizce "" önekine düşürülüyordu) VE bu boşlukta gerçek içerik
    varsa, (b) son özne ile ortak yüklem arasında gerçek içerik varsa,
    ya da (c) ortak yüklemin KENDİSİNDEN SONRA (metnin sonuna kadar)
    gerçek içerik varsa devreye giriyor - üçünde de dağıtımın TAMAMI
    iptal ediliyor (return None). Prensip, projede zaten yerleşik olan
    ilkenin (bkz. EK DÜZELTME 10: "içerik kaybı yerine 'bölünmedi'
    tercih ediliyor") bu iki çok daha eski kurala da genellenmesi.

DOĞRULAMA: yeni harness_ek17_verify.py'de kullanıcının iki hedef
cümlesi de artık İÇERİK KAYBETMİYOR - birincisi güvenli şekilde
bölünmeden kalıyor (RULE=""), ikincisi ise EK17 yanlış shared_
predicate_split yolunu kapatınca ÖNCELİKLİ, doğru bir başka kural
("iki_tarafta_tam_yapi") devreye girip TEMİZ bir 3'lü bölünme
üretiyor: "Yataklar çok rahattı." / "kahvaltı harikaydı." / "personel
çok cana yakın ve yardımseverdi." - yani EK17 sadece kötü sonucu
engellemekle kalmıyor, altta yatan DOĞRU kuralın önünü de açıyor.
Ayrıca 203 örnekteki GERÇEK liste kalıpları ("Duvarlarda yaklaşık bir
düzine priz ve anahtar var.", "daha az personel ve tabak var" gibi)
ve EK16'nın "sahip" senaryoları hâlâ doğru/değişmeden çalışıyor. Mevcut
TÜM regresyon testleri (harness.py, harness_hatta.py, harness_paketfix.py,
harness_siz.py, harness_vardik.py, harness_yakin.py,
harness_multi_predicate.py, harness_ek14_verify.py,
harness_ek16_verify.py) DEBUG_MODE=False iken satır satır AYNI çıktıyı
verdi - hiçbir davranış değişikliği/regresyon yok.

AÇIK NOT (kısmen çözüldü, bkz. V13 EK DÜZELTME 19): sözlükteki
"davranisniyet" sayfasının ÇOK KELİMELİ öbekleri (ör. "büyük çaba
gösterdi", "asla tavsiye etmem") hâlâ yüklenmiyor - mevcut "paket"/
çok-kelimeli eşleştirme sistemine benzer bir genişletme gerektiriyorlar,
ayrı bir sonraki tur işi olarak bekliyor. Sayfanın TEK KELİMELİK
satırları (ör. "yardımsever") ise artık yükleniyor - bkz. aşağıdaki
V13 EK DÜZELTME 19.

V13 EK DÜZELTME 18: NİTELEYİCİ TOKENLARIN "LEMMA" ALANI HİÇ İNDİRGENMİYORDU
------------------------------------------------------------------
KULLANICI RAPORU: 3500+ satırlık gerçek veriyi EK17'den SONRA tekrar
çalıştırdı (562113f6-sonuc_3.xlsx, Bölünen cümle 203'ten 174'e düştü -
EK17'nin KISMEN işe yaradığının kanıtı) - AMA EK17'nin hedeflediği İKİ
örnek cümle DE hâlâ AYNEN eskisi gibi bozuk çıkıyordu:
  "Otel sahibi ve personeli çok cana yakın, yardımsever ve
   misafirperverdi." -> hâlâ "Otel sahibi yakın." / "personeli yakın."
  "Yataklar çok rahattı, kahvaltı harikaydı ve personel çok cana yakın
   ve yardımseverdi." -> hâlâ "Yataklar yakın." / "çok rahattı kahvaltı
   yakın." / "harikaydı personel yakın." gibi garip parçalar.

KÖK NEDEN (gerçek sozlukler.xlsx'in kendisi openpyxl ile incelenerek
VE process_conjunction yerine GERÇEK giriş noktası olan
v9_split_scope_sentences + v9_process_sentence_sequence üzerinden
sahte-ama-gerçekçi bir harness ile adım adım izlenerek bulundu -
önceki EK14/16/17 harness'larının HEPSİ process_conjunction'ı
DOĞRUDAN çağırıyordu, bu üst v9 katmanını hiç test etmiyordu):
detect_qualifier_tokens() bir kelimeyi niteleyici olarak işaretlerken
"lemma" alanına HER ZAMAN sadece key(word) (kelimenin HAM yüzey
biçimi) yazıyordu. niteleyici_matches() içeride lemma_cache üzerinden
"rahattı" -> "rahat" gibi bir İNDİRGEME ile eşleşme bulmuş olsa BİLE,
üretilen token'ın "lemma" alanı bu indirgenmiş biçimi hiç yansıtmıyordu
- hâlâ "rahattı" olarak kalıyordu. is_gercek_sifat_token(t) hem "text"
hem "lemma" alanına bakıp SIFAT_KELIME_KUMESI (sözlükteki KÖK biçim:
"rahat") ile karşılaştırdığı için, geçmiş zaman ekli ("-tı/-ydı/-di"
gibi doğrudan sıfat köküne yapışan hikaye birleşik zaman eki taşıyan)
GERÇEK sıfatlar için SESSİZCE False dönüyordu - oysa ek eki OLMAYAN
("geniş", "temiz", "modern" gibi, 3. tekil şahısta çıplak sıfat zaten
yüklem olabildiği için) kelimeler hep DOĞRU çalışıyordu. Bu, EK14/16/
17'nin TAMAMININ (is_gercek_sifat_token'a dayanan HER koruma) geçmiş
zaman ekli gerçek sıfatlarda SESSİZCE devre dışı kaldığı anlamına
geliyordu - muhtemelen tek başına en yüksek etkili sistemik hata.

ÇÖZÜM: yeni niteleyici_matched_form() fonksiyonu, niteleyici_matches
ile AYNI aday listesini dener ama GERÇEKTEN eşleşen adayı (varsa)
döndürür; detect_qualifier_tokens artık "lemma" alanına bunu yazıyor.
Başka HİÇBİR mekanizma değişmedi - is_gercek_sifat_token dahil "lemma"
alanına bakan her yer artık sadece DOĞRU, indirgenmiş biçimi görüyor.

DOĞRULAMA: yeni harness_v9_pipeline.py (gerçek v9_split_scope_sentences
+ v9_process_sentence_sequence giriş noktasını kullanıyor) ile her iki
hedef cümle de artık güvenli şekilde bölünmeden kalıyor (içerik kaybı
yok). Ayrıca "Yatak son derece rahattı, yumuşak çarşaflar ve yastık
seti vardı!" gibi başka bir gerçek örnek de eskiden "Yatak vardı."
(anlamsız) üretirken artık güvenli şekilde bölünmeden kalıyor. Mevcut
10 regresyon testinin TAMAMI (harness.py, harness_hatta.py,
harness_paketfix.py, harness_siz.py, harness_vardik.py, harness_yakin.py,
harness_multi_predicate.py, harness_ek14_verify.py, harness_ek16_verify.py,
harness_ek17_verify.py) DEBUG_MODE=False iken satır satır AYNI çıktıyı
verdi - hiçbir regresyon yok.

V13 EK DÜZELTME 19: "DAVRANISNIYET" SAYFASININ TEK KELİMELİK SATIRLARI
------------------------------------------------------------------
EK18'in analizinde ortaya çıktı: "misafirperver" (sifat sayfasında)
görünür olduğu için EK17'nin koruması bir hedef cümlede zaten
tetiklenebiliyordu, ama "yardımsever" (SADECE davranisniyet sayfasında,
hiç yüklenmiyor) tamamen görünmezdi - tek başına başka içerik yoksa bu
körlük EK17/18'in korumasını atlatabilirdi. Kullanıcının GERÇEK
sözlüğü (openpyxl ile salt-okunur incelendi, pipeline ÇALIŞTIRILMADI)
davranisniyet sayfasının 88 satırından 14'ünün GERÇEKTEN tek kelime
olduğunu doğruladı: anlamadı, anlamıyor, anlıyor, çözmedi, çözüm,
dostça, dostu, düşünülmüş, gelmeyin, güleryüzlü, ilgilenilmedi, takdir,
teşekkür, yardımsever. ÇÖZÜM: load_optional_niteleyiciler artık bu
sayfayı da (SADECE tek kelimelik satırları, single_word_only=True)
sifat sayfasıyla AYNI havuza ("niteleyiciler" genel kümesi VE
SIFAT_KELIME_KUMESI) ekliyor - çok kelimeli öbekler (ör. "büyük çaba
gösterdi") bilinçli olarak ATLANIYOR (bkz. yukarıdaki AÇIK NOT).
DOĞRULAMA: yeni harness_ek18_ek19_verify.py, KULLANICININ GERÇEK
dosyası kullanılmadan, testin kendi ürettiği sentetik bir sözlük
dosyasıyla load_optional_niteleyiciler'ı uçtan uca doğruluyor -
tek kelimelik davranisniyet girdileri doğru yükleniyor, çok kelimeli
öbek doğru şekilde atlanıyor, mevcut sifat/niteleyici yüklemesi
bozulmuyor.

V13 EK DÜZELTME 20: "-DEKI/-DAKI" + BİTİŞİK İKİNCİ ÖZNE KELİMESİNİN
EMİLMESİ ("Resepsiyondaki herkes", "Havuzdaki personel")
------------------------------------------------------------------
KULLANICI RAPORU: EK17/18/19 sonrası incelemede "Resepsiyondaki
herkes çok cana yakın ve yardımseverdi." cümlesinin bölündüğü
satırlardan sadece İLKİNDE "herkes" kelimesinin kaldığı, ikinci
satırda ise düştüğü (tutarsız davranış) gözlemlendi. Kullanıcı ideal
çıktının "Resepsiyon çok cana yakın." / "Resepsiyon yardımseverdi."
olmasını istedi ve ayrıca gerçek verisinde bu kalıbın tek örnekle
sınırlı olmadığını, "resepsiyondaki çalışanlar/görevliler",
"havuzdaki personel" gibi varyantlarla da karşılaşabileceğini
belirtti.

KÖK NEDEN (İKİ KATMANLI):
  1) "herkes/millet/insanlar" gibi kategori taşımayan GENEL toplu
     isim/zamirler kullanıcının GERÇEK ozne sayfasında hiç yok
     (openpyxl ile doğrulandı) - yani SentenceTree.subjects() bunları
     hiçbir zaman özne olarak görmüyor.
  2) "Resepsiyondaki" zaten (zeyrek indirgemesiyle) tek başına geçerli
     bir özne olduğu için, "herkes" salt ham metinde kalan bir "kenar
     boşluğu" (edge_words) olarak extract_single_subject_multi_
     predicate_judgments() içinde SADECE zincirin İLK öğesine
     yapıştırılıyordu (bkz. "all_after and edge_words" bloğu) -
     yapısal olarak tutarsız, tek satıra özel bir yama.

Kullanıcıyla birlikte tartışılırken ortaya çıkan ikinci, daha derin
sorun: "havuz" kelimesi kullanıcının GERÇEK sözlüğünde "Personel"
DEĞİL "Rekreasyon" kategorisinde (openpyxl ile doğrulandı). Yani
"Resepsiyondaki herkes" için işe yarayan "ikinci kelimeyi düşür,
sadece '-deki'li kelimeyi tut" stratejisi "Havuzdaki personel" için
YANLIŞ olurdu - "havuz" tek başına personel anlamı taşımıyor,
"Havuz çok cana yakındı." anlamsız/yanlış bir çıktı üretirdi.

ÇÖZÜM (kullanıcıyla birlikte tasarlandı - bkz. GENEL_TOPLULUK_OZNE_
KELIMELERI / absorb_deki_topluluk_oznesi tanımları):
  - "herkes", "millet", "insanlar" kullanıcının dosyasına HİÇ
    dokunulmadan, sadece kod içinde tur="ozne" tanınır hâle getirildi
    (load_dictionaries).
  - Yeni load_ozne_boyut_haritasi() ozne sayfasının "Boyut" sütununu
    ayrıca okuyor (mevcut dictionaries["ozne"] KÜMESİNİ değiştirmeden,
    "ozne_boyut" adıyla ayrı bir eşleme olarak ekleniyor).
  - Yeni absorb_deki_topluluk_oznesi(), scan_sentence'ın EN SONUNDA,
    "-deki/-daki" ile biten bir özne token'ının (A) hemen ardından
    (aralarında virgül/başka kelime olmadan) gelen başka bir özne
    token'ını (B) TEK bir özne token'ına indirger:
      * A'nın Boyut'u "Personel" ise -> B DÜŞÜRÜLÜR (ör. "Resepsiyondaki
        herkes"/"çalışanlar"/"görevliler" -> sadece "Resepsiyondaki").
      * Aksi hâlde (ör. "havuz" = Rekreasyon) -> İKİSİ DE ham metindeki
        hâliyle korunur ("Havuzdaki personel").
      * Boyut bilgisi hiç bulunamazsa (sayfa/sütun yoksa) güvenli
        tarafta kalınıp HER ZAMAN "birleştir" (ikisini koru)
        davranışı uygulanır.
    Birleşik token'ın konumu HER ZAMAN A'nın başlangıcından B'nin
    bitişine kadar tüm ham metni kapsar (B metinden düşürülse bile) -
    aksi hâlde EK13'ün "edge_words" mekanizması ham metinde hâlâ duran
    ikinci kelimeyi tekrar (ve tutarsızca) yakalardı.
  - Yan fayda: "herkes" artık "-deki" öneki OLMADAN tek başına
    kullanıldığında da (ör. "Herkes çok kibar ve yardımseverdi.")
    geçerli bir özne olarak çoklu-yüklem zincir dağıtımını tetikliyor.

AÇIK NOT (bu turun kapsamı dışında, kullanıcıya ayrıca bildirilecek):
"görevli/görevliler" kelimesi kullanıcının GERÇEK ozne sayfasında hiç
yok (openpyxl ile doğrulandı) ve GENEL bir zamir/topluluk kelimesi
OLMADIĞI için (gerçek, kategori taşıyan bir personel sözcüğü)
GENEL_TOPLULUK_OZNE_KELIMELERI listesine bilerek eklenmedi - bu
"aile" ile aynı kategoride bir sözlük-kapsamı eksikliği, kullanıcının
kendi sözlük dosyasına eklemesi (ya da eklenip geri gönderilmesi)
gerekiyor.

DOĞRULAMA: yeni harness_ek20_deki_emme.py - hem process_conjunction
hem tam v9 giriş noktası üzerinden, kullanıcının gerçek verisinden
DOĞRULANMIŞ Boyut kategorileriyle (resepsiyon=Personel,
havuz=Rekreasyon) kurulmuş sentetik/sahte sözlüklerle 7 senaryo:
"Resepsiyondaki herkes" (düşürme), "Havuzdaki personel" (birleştirme),
"Resepsiyondaki çalışanlar" (düşürme, dictionary-tabanlı kelime),
"otel sahibi" paketinin EK20'den ETKİLENMEDİĞİNİN regresyon kontrolü,
"herkes" kelimesinin -deki'siz tek başına çalışması, ve Boyut bilgisi
hiç bulunamadığında güvenli "birleştir" varsayılanı. Ayrıca mevcut
12 harness'lık tüm regresyon takımı EK20 öncesi/sonrası BAYT BAYT
AYNI çıktıyı üretiyor (fark yok) - kullanıcının gerçek verisi/zeyrek'i
hiç çalıştırılmadı.

V13 EK DÜZELTME 21: BAŞTAKİ "... OLDUĞU/OLDUĞUMUZ ... İÇİN," NEDEN
CÜMLECİĞİNİN KIRPILMASI
------------------------------------------------------------------
KULLANICI RAPORU: EK20 sonrası gerçek veri incelemesinde, kullanıcının
kendi sözlüğüne "aile"yi özne olarak eklemesinin YAN ETKİSİ ortaya
çıktı: "5 kişilik bir aile olduğumuz ve birbirine bağlı 2 odaya
ihtiyacımız olduğu için, bu odalar sadece zemin katta mevcuttu ve
gerçek bir manzarası yoktu." gibi cümlelerde "aile", nedeni açıklayan
baştaki yan cümleciğin İÇİNDE geçmesine rağmen ana cümlenin bağımsız
bir öznesi sanılıp ortak yükleme ("mevcuttu") dağıtılıyor, "5 kişilik
bir aile mevcuttu." gibi anlamsız satırlar üretiyordu. Kullanıcı bunun
YENİ bir hata değil, EK12'nin modül başında "AÇIK SINIR" olarak
bıraktığı ("içinli amaç cümleciğinin kırpılması ... bu turda
YAPILMADI") eksikliğin "aile" eklenince yüzeye çıkması olduğunu kabul
etti ve bu tür NEDEN cümleciklerinin kırpılmasını istedi.

TASARIM KARARI (kullanıcıyla birlikte, iki ayrı konuşma parçası
birleştirilerek netleştirildi): kullanıcı ayrıca, aynı görüşmede,
noktalı virgüllü bir başka cümlenin (bkz. EK20 sonrası inceleme, "C"
maddesi) TEK satır olarak kalmasının sorun OLMADIĞINI, çünkü sonraki
aşamanın aynı özneye yapılan birden fazla nitelemeyi tek satırdan da
ayrı duygu puanları olarak çıkarabildiğini belirtti. Bu iki noktayı
birlikte değerlendirince ortaya çıkan ilke: önceliğimiz "her duygu
mutlaka ayrı satırda olsun" değil, "yanlış/anlam bozucu bir özne ya
da bilgi kaybı olmasın". Bu yüzden EK21 SADECE baştaki neden
cümleciğini (yanlış özne "aile"nin kaynağını) kırpıyor; geri kalan
kısmın ayrıca mükemmel şekilde bölünüp bölünmemesi kritik sayılmadı -
bölünmese bile downstream aynı özneye yapılan nitelemeleri doğru
okuyabilir.

KAPSAM (bilinçli olarak dar): SADECE cümle/parçanın EN BAŞINDAN
başlayıp klasik Türkçe "-DIK için" NEDEN yapısıyla ("...-diği/-dığı/
-duğu/-düğü[iyelik eki] için,") biten ve hemen ardından ',' gelen yan
cümlecikler kırpılıyor (bkz. NEDEN_ICIN_DESENI, strip_leading_neden_
icin_clause). "Bunun için", "senin için" gibi neden BİLDİRMEYEN
sıradan "için" kullanımları ve cümle ORTASINDAKİ "için" yan
cümlecikleri bu turun kapsamı dışında tutuldu (yanlış pozitif riskini
düşük tutmak için). AYRICA NOT: "Ailemizin dört üyesinden üçü, ...
otel hiçbir sorumluluk kabul etmedi." gibi bir başka gerçek örnek bu
düzeltmeyle ÇÖZÜLMEDİ - o cümlede hiç "için" yok, kök nedeni farklı
("Ailemizin dört üyesinden üçü" bir iyelik/parçalı öbek, "Ailemizin"
kendi başına bağımsız bir özne değil) - bu AYRI, henüz ele alınmamış
bir sorun olarak kullanıcıya bildirildi.

UYGULAMA: hem v9_process_sentence_sequence'ın her cümle parçasını
kapsam hafızası için taramaya başladığı yerde, hem de process_
conjunction'ın kendi başında (başka yerden doğrudan çağrıldığında da
aynı temizlik uygulansın diye) - ikinci çağrı zaten kırpılmış metinde
no-op.

DOĞRULAMA: yeni harness_ek21_neden_icin.py - hem birim testler
(gerçek hedef cümle + "Bunun için", "Tatil için", için-siz cümleler
gibi YANLIŞ POZİTİF olmaması gereken kontrol örnekleri) hem gerçek v9
giriş noktasından uçtan uca (hem çıktıdan hem kapsam hafızasından
"aile"nin ve neden cümleciğinin temizlendiği doğrulandı). Mevcut 12
harness'lık regresyon takımı EK21 öncesi/sonrası BAYT BAYT AYNI
çıktıyı üretti (fark yok) - kullanıcının gerçek verisi/zeyrek'i hiç
çalıştırılmadı.

------------------------------------------------------------------
V13 EK DÜZELTME 22: "BİTİŞİK İKİ ÖZNEYİ BİRLEŞTİR" KURALININ
GENELLEŞTİRİLMESİ + GİZLİ VİRGÜL-EMME HATASININ DÜZELTİLMESİ
------------------------------------------------------------------
KULLANICI RAPORU: EK21 sonrası gerçek veri incelemesinde kullanıcı,
EK20'de SADECE "-deki/-daki" ekli özneler için kurulan "bitişik iki
özneyi birleştir/düşür" mekanizmasının genel bir kurala
dönüştürülmesini istedi ("bitişik iki özneyi birleştir kuralını
uygulayalım" - "-deki" şartı olmadan). Somut motivasyon: kullanıcının
kendi sözlüğüne "süit" eklemesiyle "Aile süitimiz geniş ve rahattı."
gibi cümlelerde "aile" ve "süitimiz" ayrı özne olarak görülüp
tutarsız/anlamsız satırlar üretiyordu ("aile" ile "süitimiz" arasında
"-deki" eki olmadığından EK20 hiç devreye girmiyordu).

TASARIM KARARI: absorb_deki_topluluk_oznesi artık İKİ ARDIŞIK özne
token'ı arasında (aralarında virgül/başka kelime YOKSA) her zaman bir
birleştirme adayı kuruyor. "-deki/-daki" eki + Boyut="Personel" hâlâ
ÖZEL bir durum: bu durumda EK20'deki gibi İKİNCİ kelime (topluluk
ismi: "herkes/millet/insanlar" vb.) DÜŞÜRÜLÜP sadece "-deki"li kelime
kalıyor. Diğer TÜM bitişik özne çiftlerinde (bu özel durum
sağlanmıyorsa) iki kelime METİN OLARAK BİRLEŞTİRİLİYOR (ör. "Aile" +
"süitimiz" -> "Aile süitimiz" tek özne metni), EK20'nin orijinal dar
kapsamı korunuyor, sadece "düşürme yerine birleştirme" varsayılan
davranış hâline geliyor.

KRİTİK KÖK NEDEN (EK22'yi uygularken keşfedildi, EK20'de zaten
GİZLİYMİŞ ama hiç tetiklenmemiş): word_spans (basit "\S+" regex'i) +
clean_word (baştaki/sondaki noktalama işaretlerini SADECE token'ın
"text" alanından temizliyor, token'ın start/end konumundan DEĞİL)
birleşimi yüzünden, ör. "Su," gibi bir kelime tek bir "\S+" eşleşmesi
olarak taranıyor ve token'ın "end" konumu virgülden SONRAYA
yerleşiyor - "text" alanı "Su" olsa bile. Bu, iki özne arasındaki
ham metin farkına (between = text[a["end"]:b["start"]]) bakan basit
bir kontrolün, aslında araya bir virgül girmiş olsa bile bunu
GÖRMEMESİNE yol açıyordu. EK20 bu hatayı hiç yaşamadı çünkü sadece
"-deki" ekli kelimelerde tetikleniyordu ve gerçek verideki hiçbir
"-deki" durumu bir virgüllü liste öğesiyle çakışmadı. EK22 "-deki"
şartını kaldırıp kuralı genelleştirince bu gizli hata yüzeye çıktı:
ilk denemede "Su, limonata, dondurma, tahıllar, tatlılar ve ev
eşyaları mevcut." gibi VİRGÜLLE AYRILMIŞ gerçek listeler yanlışlıkla
tek özneye kaynaştırılmaya başladı (regresyon harness'larıyla
yakalandı - "Otel, ev gibi bir atmosfere sahip, güzelce döşenmiş."
gibi cümleler artık hiç bölünmüyordu).

ÇÖZÜM: iki özne arasındaki "boşluk" kontrolüne, token'ların KENDİ
uçlarına bitişik 1 karakterlik bir "dolgu penceresi" eklendi (genis_
kenar = text[a["end"]-1 : b["start"]+1]) ve bu pencerede ',' veya ';'
varsa birleştirme YİNE İPTAL ediliyor - böylece hem EK20'nin orijinal
dar "-deki" davranışı hem de virgüllü gerçek listeler bozulmadan
kalıyor.

DOĞRULAMA: yeni harness_ek22_ek23_verify.py + mevcut TÜM regresyon
takımı (14 harness dosyası, ~12'si EK20 öncesinden kalma) EK22+
bugfix sonrası finalv2_*.txt taban çizgisiyle BAYT BAYT AYNI çıktıyı
üretti - TEK bir istisna dışında: harness.py'deki banyo malzemeleri
listesinde "duş" ve "jelleri" artık doğru şekilde TEK bileşik isim
"duş jelleri" olarak birleşiyor (önceden virgülsüz bitişik iki ayrı
kelime olarak yanlışlıkla ikiye bölünüyordu) - bu davranış incelenip
DOĞRU/İSTENEN bir iyileşme olarak onaylandı. Kullanıcının gerçek
verisi/zeyrek'i hiç çalıştırılmadı.

------------------------------------------------------------------
V13 EK DÜZELTME 23: CÜMLE ORTASINDAKİ "..., ANCAK/AMA/FAKAT ...-DIĞI
İÇİN ..." YAN CÜMLECİĞİNİN İKİ AYRI YARGIYA BÖLÜNMESİ
------------------------------------------------------------------
KULLANICI RAPORU: "Mükemmel soğutuyordu, ancak ayarlanabilir hava
akışı olmadığı için oldukça gürültülüydü." gibi cümlelerde, iki
farklı (özne belirtilmeyen, örtük olarak aynı nesneye - klima vb. -
gönderme yapan) yargı tek satırda kalıyor, oysa kullanıcı bunların
"Mükemmel soğutuyordu." / "oldukça gürültülüydü." şeklinde İKİ AYRI
yargı olarak çıkmasını istedi. Kullanıcı açıkça "ancak"tan başlayıp
"için"e kadar olan ORTADAKİ yan cümleciğin (nedeni açıklayan kısmın)
tamamen DÜŞÜRÜLMESİNİN bir sakıncası olmadığını onayladı.

TASARIM KARARI: EK21 sadece cümlenin EN BAŞINDAKİ "...-diği için,"
yapısını kırpıyordu; bu yeni durum cümlenin ORTASINDA, bir zıtlık
bağlacıyla ("ancak"/"ama"/"fakat") başlayıp yine "...-diği/-dığı/
-duğu/-düğü[iyelik eki] için" ile devam eden bir yan cümleciğin,
SOL ve SAĞ tarafları birbirinden bağımsız iki ayrı cümleye
bölünmesini gerektiriyor - ortadaki bağlaç+neden cümleciği tamamen
atılıyor. SOL ve SAĞ taraflarda genellikle açık bir özne olmadığından
(bkz. örnekteki gibi) bu bölme normal özne-gerektiren kurallardan
BAĞIMSIZ, doğrudan metin seviyesinde yapılıyor - her iki tarafın SADE
metni ayrı ayrı yeniden process_conjunction'a veriliyor (özne yoksa
bile tek cümle olarak kalıyor, çıktıdan hiçbir bilgi kaybolmuyor).

KAPSAM (bilinçli olarak dar, yanlış pozitif riskini düşük tutmak
için): SADECE ',' ile ayrılmış, hemen ardından "ancak"/"ama"/"fakat"
gelen VE aynı yan cümlede "-diği/-dığı/-duğu/-düğü[iyelik eki] için"
kalıbı geçen durumlar eşleşiyor (bkz. ORTADA_ANCAK_NEDEN_ICIN_DESENI,
split_ortada_ancak_neden_icin). Sadece "ama"/"ancak" içeren ama
"için" nedeni olmayan sıradan zıtlık cümleleri (ör. "Otel çok
güzeldi, ama biraz pahalıydı.") ve "için" var ama zıtlık bağlacı
olmayan cümleler (ör. "Fiyatlar makul, ancak kahvaltı zayıftı." -
bunda "için" hiç yok) kapsamın DIŞINDA tutuldu.

UYGULAMA: process_conjunction'ın en başında (EK21'in kırpmasından
HEMEN SONRA) bu desen kontrol ediliyor; eşleşirse SOL ve SAĞ parçalar
ayrı ayrı yeniden process_conjunction'a verilip sonuçlar birleştirilip
doğrudan döndürülüyor (rule="ortada_ancak_neden_icin_boldu"), normal
scan_sentence/tokens akışına hiç girilmiyor.

DOĞRULAMA: yeni harness_ek22_ek23_verify.py - hem split_ortada_ancak_
neden_icin biriminde hem gerçek process_conjunction üzerinden hedef
cümlenin doğru ["Mükemmel soğutuyordu.", "oldukça gürültülüydü."]
çıktısını verdiği, hem de 3 YANLIŞ POZİTİF kontrol cümlesinin (zıtlık
var ama neden yok, neden var ama zıtlık yok, ikisi de yok) hiçbirinin
yanlışlıkla bölünmediği doğrulandı. Mevcut 14 harness'lık tam
regresyon takımı EK23 sonrası (EK22 bugfix'i dahil) finalv2_*.txt
taban çizgisiyle BAYT BAYT AYNI çıktıyı üretti (yukarıda EK22
bölümünde bahsedilen "duş jelleri" iyileşmesi hariç). Kullanıcının
gerçek verisi/zeyrek'i hiç çalıştırılmadı.

------------------------------------------------------------------
V13 EK DÜZELTME 24: "UZAK ÖZNE + TEK ORTAK SON YÜKLEM" DAĞITIMINDA
ARADAKİ/SONDAKİ HAM METNİN KAYBOLMAMASI ("TAM KUYRUK")
------------------------------------------------------------------
KULLANICI RAPORU: "Ailemizin dört üyesinden üçü, Çin temalı bir akşam
yemeğinden sonra, ayrılışımızın sondan bir önceki gününde yemek
zehirlenmesi geçirdi (seyahat ishali değil) ve otel hiçbir sorumluluk
kabul etmedi." gibi bir cümlede kullanıcı şunu istedi: cümledeki ÜÇ
ayrı özne adayının ("aile", "akşam yemeği", "yemek") HER BİRİ, aynı
UZAKTAKİ tek ortak yüklemi ("geçirdi") paylaşarak kendi ayrı satırını
alsın - "Aile geçirdi." / "Akşam yemeği geçirdi." / "Yemek
zehirlenmesi geçirdi." Kullanıcı açıkça belirtti: ilk ikisi duygu
taşımadığı için bir sonraki (duygu analizi) aşamasında zaten elenecek,
sakıncası yok; asıl değerli olan "Yemek zehirlenmesi geçirdi." satırı
- bu, "yemek/içecek" boyutuna doğrudan puanlanabilecek tek anlamlı
satır.

KÖK NEDEN / KEŞİF: bu YAPI (2+ uzak özne + TEK ortak yüklem/varlık,
özneler ',' ile gerçek bir liste oluşturuyorsa) aslında V10'dan beri
var olan general_single_predicate_distribution ("KURAL 3") tarafından
ZATEN genel olarak destekleniyordu - kullanıcının "genel kural olsun,
ne kadar yakın/uzak olduğu bizi ilgilendirmez" isteği zaten bu
fonksiyonun subjects_form_comma_list + unclaimed_content güvenlik
kontrolleriyle KARŞILANIYORDU. Eksik olan tek şey ÇIKTI METNİNİN
kurulma şekliydi: fonksiyon her özneye SADECE ortak yüklemin ÇIPLAK
kelimesini ("geçirdi") yapıştırıyordu - özne ile yüklem arasında
sözlükte ayrı sınıflandırılmamış kelimeler (ör. "zehirlenmesi") VE
yüklemden SONRAKİ ek içerik (ör. "(seyahat ishali değil)") sessizce
kayboluyordu ("Yemek geçirdi." üretilirdi, "zehirlenmesi" kaybolurdu).

Ayrıca kullanıcı "akşam yemeği" (2 kelimelik özne kalıbı) ve "kabul
etmedi" (2 kelimelik yüklem kalıbı) gibi çok-kelimeli sözlük
girdilerinin nasıl tanınacağını sordu - incelemede bu ihtiyacın da
ZATEN var olan bir mekanizma (find_package_matches / classify_package
/ package_candidate_forms, "Öncelik" sütununu 1-3 kelimelik paket
önceliği olarak kullanan, virgül/bağlaç sınırlarını hiç aşmayan genel
bir "paket" tarama sistemi) tarafından karşılandığı görüldü - bunun
için YENİ bir kod yazılmadı, sadece bu mekanizmanın zaten bunu
yapabildiği doğrulandı ve kullanıcıya bildirildi.

ÇÖZÜM (SADECE general_single_predicate_distribution'ın çıktı kurma
kısmı değişti, TÜM güvenlik kontrolleri - subjects_form_comma_list,
contains_blocking_kapsam_word, "sahip" istisnası, unclaimed_content
taraması - AYNEN korundu): ortak yükleme EN YAKIN (en sağdaki) özne
için kendi başlangıcından cümle sonuna kadar olan ham metin OLDUĞU
GİBİ alınır (kullanıcının tarifi: "özne yüklem arasını doğrudan al
mantığı olmalı, bu şekilde zehirlenme kalır"). DAHA UZAKTAKİ her özne
için ise SADECE o öznenin kendi eşleşen yüzey metni + ortak yüklemin
kendi başlangıcından cümle sonuna kadar olan kuyruk (ör. "geçirdi
(seyahat ishali değil).") birleştirilir - aradaki alakasız kelimeler
(ör. "Çin temalı bir ... sonra") bu uzak özneler için metne DAHİL
EDİLMEZ.

GÜVENLİK: bu değişiklik SADECE zaten bu fonksiyonun tetiklenmesine
izin veren cümleleri etkiler; ateşleme KOŞULLARI hiç değişmedi. Kuyruk
bölgesinde özne-yüklem arasında/yüklemden sonra GERÇEKTEN ekstra ham
metin yoksa (ör. önceden doğrulanmış "Bir masa, iki sandalye ve bolca
alan var." gibi listelerde en yakın özne yükleme bitişiktir ve yüklem
zaten cümlenin son kelimesidir) yeni ve eski davranış BAYT BAYT AYNI
sonucu üretir.

KRİTİK KÖK NEDEN (regresyon testiyle bulundu, teslimattan ÖNCE
düzeltildi): "unclaimed_content" kontrolü SADECE yuklem/varlik/gerçek-
sıfat türünden tokenları yakalar - sözlükte HİÇ karşılığı olmayan (bu
yüzden hiçbir tur etiketi almamış) ham kelimeleri YAKALAYAMAZ. Gerçek
regresyon: "Yulaf lapası, omlet, tatlılar, meyveler, hamur işleri ve
hayatın diğer zevkleri - BU OTELDE YOK." cümlesinde "hamur işleri" ve
"hayatın diğer zevkleri" test sözlüğünde hiç yoktu; en yakın özne
("meyveler") ile ortak yüklem ("YOK") arasında bu iki AYRI (sadece
sözlükte bulunmayan) liste öğesi kalıyordu, ve ilk denemede "özne-
yüklem arasını olduğu gibi al" mantığı bunları da yanlışlıkla
"meyveler, hamur işleri ve hayatın diğer zevkleri - BU OTELDE YOK."
şeklinde tek bir satıra yutuyordu (önceki doğru davranış: ayrı ayrı
"omlet YOK." / "tatlılar YOK." / "meyveler YOK."). ÇÖZÜM: zenginleş-
tirilmiş kuyruk artık SADECE en yakın öznenin sonundan cümle sonuna
kadar ',' veya bir bağlaç kelimesi (ve/ama/fakat/...) YOKSA uygulanıyor
(bkz. zenginlestirme_guvenli kontrolü); böyle bir işaret varsa TÜM
özneler için eski ("çıplak ortak yüklem") davranışa dönülüyor - içerik
kaybı riski taşıyan hiçbir durumda yeni davranış devreye girmiyor.

AÇIK RİSK (kullanıcıya bildirildi, gerçek veriyle doğrulanması
gerekiyor): "akşam yemeği" paket eşleşmesinin gerçekten tetiklenmesi,
zeyrek'in "yemeğinden" için döndürdüğü lemma adaylarından birinin
sözlükteki tam "akşam yemeği" biçimiyle (sondaki iyelik "-i" dahil)
eşleşmesine bağlı - zeyrek bu izafet/tamlama yapısını "akşam yemek"
şeklinde (iyelik ekini de düşürerek) indirgerse mevcut paket sistemi
bunu YAKALAYAMAZ ve "akşam yemeği" ayrı bir özne olarak hiç
tanınmayabilir (bu durumda sadece "Aile ..." ve "Yemek zehirlenmesi
geçirdi." satırları üretilir, "Akşam yemeği geçirdi." üretilmez - bir
bilgi kaybı değil, sadece bir eksik satır). Bu SADECE kullanıcının
gerçek zeyrek/gerçek sözlük verisiyle görülebilir.

DOĞRULAMA: yeni harness_ek24_uzak_ozne_ortak_yuklem.py - hem
general_single_predicate_distribution'ın doğrudan birim testinde
(elle kurulmuş tokenlarla, paket eşleştirmesinden bağımsız olarak asıl
YENİ mantığın - tam kuyruk kurma - doğruluğu izole test edildi) hem de
gerçek v9 giriş noktasından uçtan uca (elverişli bir sahte lemma/paket
senaryosuyla) hedef cümlenin ["Aile geçirdi (seyahat ishali değil).",
"Akşam yemeği geçirdi (seyahat ishali değil).", "Yemek zehirlenmesi
geçirdi (seyahat ishali değil)."] çıktısını verdiği, "Otel hiçbir
sorumluluk kabul etmedi." satırının ayrı kaldığı ve önceden doğrulanmış
"Bir masa, iki sandalye ve bolca alan var." gibi listelerin hiç
etkilenmediği doğrulandı. Mevcut 16 harness'lık tam regresyon takımı
EK24 öncesi/sonrası BAYT BAYT AYNI çıktıyı üretti (fark yok) -
kullanıcının gerçek verisi/zeyrek'i hiç çalıştırılmadı.

V14 EKLEME: ÇOKLU SAYFA GİRİŞ / ÇIKIŞ DESTEĞİ (SEGMENTASYON KURALLARI
DEĞİL - SALT ALTYAPI DEĞİŞİKLİĞİ)
----------------------------------------------------------------------
KULLANICI RAPORU: kullanıcı EK1-EK24'ü "dondurup" tüm gerçek verisini
(yaklaşık 190.000 satır) işlemeye geçmek istiyor. Ancak Excel'in
satır sınırı (2^20 = 1.048.576 satır/sayfa) nedeniyle kendi ana girdi
dosyası (test3.xlsx olarak yeniden adlandırılacak) TEK sayfaya
sığmıyor; veri FARKLI İSİMLİ iki sayfaya yayılmış durumda.

KÖK SORUN: main() önceden SABİT bir SAYFA_ADI ("Cumleler_1") arayıp
SADECE o sayfayı okuyordu - girdi ikinci bir sayfaya taştığında o
sayfadaki veri tamamen SESSİZCE atlanırdı (hata bile vermezdi, çünkü
ilk sayfa var olduğu için "sayfa bulunamadı" hatası hiç tetiklenmezdi).
Ayrıca çıktı da her zaman TEK bir write_only sayfaya yazılıyordu; her
cümle 1'den fazla alt cümleye bölünebildiği için çıktı satır sayısı
girdiden DAHA FAZLA olabilir - yani girdi 2 sayfaya taşıyorsa çıktının
da aynı sınıra takılması, hatta TEK sayfada kalıp Excel'in sınırını
sessizce aşması mümkündü.

ÇÖZÜM:
1) Girdi tarafı: main() artık SABİT bir sayfa adı ARAMIYOR. Girdi
   dosyasındaki TÜM sayfalar (isimleri ne olursa olsun, kaç tane
   olursa olsun) sırayla okunuyor (bkz. get_input_headers,
   iter_input_data_rows). Başlık satırı sadece İLK dolu sayfadan
   alınıyor; sonraki her sayfanın kendi ilk satırı, başlıkla
   (boşluk/büyük-küçük harf farkı gözetmeksizin) karşılaştırılıyor -
   eşleşiyorsa "tekrarlanan başlık satırı" sayılıp atlanıyor,
   eşleşmiyorsa normal bir veri satırı olarak işleniyor. Böylece
   kullanıcının "başlık her sayfada tekrar ediyor mu yoksa sadece ilk
   sayfada mı var" sorusuna kod önceden bir varsayımda bulunmadan,
   otomatik doğru davranıyor.
2) Çıktı tarafı: çıktı da artık SAYFA_BASINA_MAKS_VERI_SATIRI
   (1.000.000, güvenlik payı ile) satırına ulaştığında OTOMATİK olarak
   yeni bir çıktı sayfası açıyor (SAYFA_ADI, SAYFA_ADI_2, SAYFA_ADI_3,
   ...) - kaynak dosyadaki sayfa sayısıyla ÇIKTIDAKİ sayfa sayısının
   birebir aynı olması ZORUNLU DEĞİL, ihtiyaç oldukça sayfa eklenir.

GÜVENLİK: bu değişiklik SADECE dosya okuma/yazma altyapısını
ilgilendiriyor - scan_sentence/classify_word/v9_split_scope_sentences/
v9_process_sentence_sequence gibi hiçbir cümle-içi ayrıştırma
fonksiyonuna DOKUNULMADI. Her satır, hangi sayfadan geldiğine
bakılmaksızın, önceden olduğu gibi TEK TEK, birbirinden bağımsız
işleniyor - sayfa sınırının ortasından geçen "yarım kalmış" bir cümle
riski yok, çünkü zaten girdi dosyasında her satır kendi başına tam bir
hücre/cümledir (sayfa geçişi bir satırı ikiye BÖLMEZ, sadece bir
sonraki satır başka bir sayfada devam eder).

AÇIK VARSAYIM (kullanıcıya bildirilecek): iki (veya daha fazla) girdi
sayfasının SÜTUN YAPISININ (sıra/isim) birebir aynı olduğu varsayılıyor
- sütun sırası sayfalar arasında farklıysa çıktı satırları yanlış
hizalanır. Kod bunu otomatik doğrulamıyor; kullanıcının kendi
dosyasında sayfaları bölerken sütunları değiştirmediğinden emin olması
gerekiyor.
"""

from pathlib import Path
from collections import Counter
from openpyxl import load_workbook, Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
import re
import time
import os
import logging

# V13 EK DÜZELTME 9: KÖK NEDEN - "APPENDING RESULT" TAŞMASI ZEYREK'İN
# KENDİ İÇİNDEN GELİYOR. Bizim kendi print() çağrılarımızı DEBUG_MODE
# ile sessizleştirmemize rağmen kullanıcı hâlâ yüzlerce/binlerce
# "APPENDING RESULT: ..." satırı görüyordu. Sebep bizim kodumuzda
# değil - zeyrek kütüphanesinin kendi iç morfoloji motoru
# (RuleBasedAnalyzer.search), her aday çözümleme yolunu
# logging.warning(...) ile (bilerek "warning" seviyesinde, bu
# zeyrek'in kendi tasarım hatası) logluyor. Python'da hiçbir logging
# yapılandırması yokken WARNING ve üstü seviye varsayılan olarak
# konsola (stderr) yazılır - bu yüzden zeyrek'i her çağırdığımızda
# (yani her kelime için) bu satır(lar) otomatik olarak taşıyordu.
# ÇÖZÜM: Zeyrek'in loglayıcısını (ve olası alt loglayıcılarını)
# susturuyoruz. logging.disable ek bir güvenlik ağı olarak WARNING
# seviyesinin tamamını process genelinde kapatıyor - biz kendi
# kodumuzda logging modülünü hiç kullanmadığımız (sadece print())
# için bu bizim çıktımızı ETKİLEMİYOR, sadece zeyrek gibi
# kütüphanelerin istenmeyen log gürültüsünü keser.
logging.getLogger("zeyrek").setLevel(logging.ERROR)
logging.disable(logging.WARNING)

# Hangi dosyanın gerçekten çalıştığını tartışmasız şekilde teyit etmek
# için sürüm damgası. main() başında yazdırılır.
SCRIPT_SURUM_DAMGASI = "V14-COKLU-SAYFA-GIRIS-CIKIS-2026-09-20"


# ============================================================
# AYARLAR
# ============================================================

KLASOR = Path(r"C:\absa\seg")

# TEST:
GIRIS_DOSYASI = KLASOR / "test3.xlsx"

# ANA DOSYAYA GEÇERKEN:
# GIRIS_DOSYASI = KLASOR / "temdegcum1.xlsx"

SOZLUK_DOSYASI = KLASOR / "sozlukler.xlsx"

# V11 EKLEME: sonuc_1.xlsx / sonuc_2.xlsx üzerine yazmamak için farklı isim.
CIKTI_DOSYASI = r"C:\absa\seg\sonuc_3.xlsx"

SAYFA_ADI = "Cumleler_1"

# V14 EKLEME: girdi tarafında bu artık "aranacak TEK sayfa adı" değil,
# sadece ÇIKTI sayfalarına verilecek taban ad (Cumleler_1, Cumleler_2,
# ...). Girdi dosyasındaki sayfalar isimleri ne olursa olsun sırayla
# OTOMATİK okunuyor (bkz. get_input_headers / iter_input_data_rows).
SAYFA_BASINA_MAKS_VERI_SATIRI = 1_000_000

# Test için 500.
# Ana dosyada None yap.
TEST_SAYISI = None

# --------------------------------------------------------
# DEBUG7 AYARLARI (bkz. aşağıdaki _debug7_process_conjunction)
# --------------------------------------------------------
# Eskiden bu teşhis bloğu HER cümledeki HER bağlaç için koşulsuz
# yazdırılıyordu - bu yüzden konsolda binlerce satır birikiyordu.
# Artık varsayılan olarak KAPALI. Yalnızca belirli kelimeleri
# içeren cümleleri incelemek istediğinde DEBUG_MODE'u True yap ve
# DEBUG_HEDEF_KELIMELER listesine o kelimeleri ekle (liste boşsa
# ve DEBUG_MODE True ise HER cümle için yazdırır - dikkat, çok
# satır üretir). ~190.000 satırlık ANA çalıştırmada DEBUG_MODE
# KESİNLİKLE False kalmalı.
DEBUG_MODE = False
DEBUG_HEDEF_KELIMELER = []


def _debug_hedef_aktif(text):
    """DEBUG_MODE açık VE (hedef listesi boş YA DA metin hedeflerden
    birini içeriyor) ise True döner. V13 EK DÜZELTME 13'te eklenen
    tek_ozne_coklu_yuklem_dagitimi iç teşhis çıktısı için kullanılır -
    bkz. extract_single_subject_multi_predicate_judgments ve
    demote_locative_and_sahip_object_subjects içindeki _dbg() çağrıları."""
    return DEBUG_MODE and (
        not DEBUG_HEDEF_KELIMELER
        or any(h in text for h in DEBUG_HEDEF_KELIMELER)
    )


# ============================================================
# BAĞLAÇLAR
# ============================================================

BAGLACLAR = [
    "ve",
    "ama",
    "fakat",
    "ancak",
    "ayrıca",
    "ilaveten",
    "bunun yanında",
    "bununla birlikte",
    "yine de",
    "buna rağmen",
    # V10 EKLEME: nedensellik bağlaçları.
    "bu yüzden",
    "bu nedenle",
    "bu sebeple",
    "dolayısıyla",
]

BAGLAC_SET = {x.casefold() for x in BAGLACLAR}

# V13 EK DÜZELTME 10: "hatta" gibi geçiş/vurgu kelimeleri BAGLACLAR'a
# EKLENMEDİ - çünkü BAGLAC_SET çok daha geniş yerlerde (cümle bölme,
# SentenceTree.conjunctions, paket blok sınırları) kullanılıyor ve
# "hatta"yı oraya eklemek istenmeyen geniş kapsamlı yan etkiler
# yaratabilirdi. Bunun yerine, YALNIZCA subjects_form_comma_list()
# içinde kullanılan DAR kapsamlı ayrı bir liste: "iki özne arasında
# bu kelimelerden biri geçiyorsa, aralarında virgül olsa bile bu
# GERÇEK bir düz liste sayılmaz" (bkz. subjects_form_comma_list).
# KÖK NEDEN ÖRNEĞİ: "Saat 10 civarında vardık ve her zaman şezlong
# bulabiliyorduk, hatta bazen denize daha da yakın." - "şezlong" ve
# "denize" arasında ',' var ama aralarındaki "hatta bazen" bunun
# gerçekte İKİ AYRI/BAĞIMSIZ düşünce olduğunu, düz bir liste
# olmadığını gösteriyor. "hatta" eski BAGLAC_SET kontrolünden
# kaçıyordu, bu yüzden general_single_predicate_distribution tüm
# cümledeki tek yüklemi ("yakın") her iki özneye de yanlışlıkla
# dağıtıp geri kalan içeriği (vardık/bulabiliyorduk kısmı) siliyordu.
LISTE_BOZUCU_GECIS_KELIMELERI = {
    "hatta",
    "üstelik",
    "dahası",
    "kaldı ki",
    "bir de",
}

# ============================================================
# V13 EK DÜZELTME 4: "vardık/vardım/vardın/vardınız/vardılar"
# GİBİ KİŞİ EKLİ FORMLAR HER ZAMAN "varmak" (gitmek/ulaşmak) FİİLİDİR,
# "var" (VARLIK) DEĞİL
# ============================================================
#
# Kullanıcı verisiyle bulunan örnek:
#   "Saat 10 civarında vardık ve her zaman şezlong bulabiliyorduk,
#    hatta bazen denize daha da yakın."
#   -> "şezlong vardık." / "denize vardık."  (kullanıcı: "bu kısım
#       yanlış")
#
# Sebep: zeyrek "vardık" için kök aday olarak "var" döndürüyor (çünkü
# "varmak" fiilinin gövdesi de yazı olarak "var"). Kod salt string
# eşleşmesi yaptığı için bunu VARLIK sözlüğündeki "var" (there is/are)
# ile karıştırıyor.
#
# Dilbilgisel gerçek: VARLIK anlamındaki "var" hiçbir zaman kişi eki
# almaz (özneyle kişi uyumu yapmaz) - sadece zaman/kip eki alır (var,
# vardı, varmış, varsa). Yani "vardım/vardın/vardık/vardınız/vardılar"
# gibi KİŞİ EKLİ bir biçim gördüğümüzde bu KESİNLİKLE "varmak" (gitmek/
# ulaşmak) fiilidir, VARLIK "var" OLAMAZ. Bu yüzden bu yüzey biçimleri
# için "varlik" sınıflandırması tamamen bastırılıyor (bkz. classify_word
# içindeki filtre).
VARMAK_KISISEL_GECMIS_FORMLARI = {
    "vardım",
    "vardın",
    "vardık",
    "vardınız",
    "vardılar",
}

# ============================================================
# V13 EK DÜZELTME 5: "yakınında/yakınına/yakınından" (İLGEÇ) VE
# "yakın olan" (SIFAT FİİL) HİÇBİR ZAMAN GERÇEK BİR YÜKLEM DEĞİLDİR
# ============================================================
#
# Kullanıcı "yakın"ı yüklem sözlüğüne ekledikten sonra ("Saat 10
# civarında vardık ... hatta bazen denize daha da yakın." gibi gerçek
# yüklem kullanımını yakalamak için) iki YENİ yanlış eşleşme ortaya
# çıktı:
#
#   1) "Otel, Kemer'in eteklerinde, Çalış Dağı ve ormanın yakınında
#       yer alıyor." -> "yer yakınında." (postposition/ilgeç
#       kullanımı - "X'in yakınında" = "X'e yakın bir yerde" - asla
#       cümle sonu bir yüklem değildir, iyelik+hal eki almış bir isim
#       gibi davranır)
#
#   2) "Balkona çıktığımda, tüm olanaklara bu kadar yakın olan Toros
#       Dağları'nın ihtişamına hayran kaldık!" -> "Dağları'nın
#       yakın." ("yakın olan" bir sıfat fiil/ilgi cümleciği yapısıdır
#       - "yakın" burada da cümle sonu bir yüklem değildir, hemen
#       ardından "olan" gelir)
#
# Kullanıcının onayladığı çözüm: bu iki örüntü de "vardık" ile aynı
# mantıkla dışlanıyor - YAKIN_ILGEC_FORMLARI (classify_word içinde,
# VARMAK_KISISEL_GECMIS_FORMLARI ile aynı yerde) ve demote_relative_
# clause_yakin (scan_sentence sonunda, demote_imperative_final_
# subjects ile aynı yerde) fonksiyonlarına bakınız. Çıplak "yakın"/
# "yakındı" (cümle sonu gerçek yüklem) hiç etkilenmiyor.
YAKIN_ILGEC_FORMLARI = {
    "yakınında",
    "yakınına",
    "yakınından",
    "yakınlarında",
    "yakınlarına",
    "yakınlarından",
}

# ============================================================
# V13 EK DÜZELTME 6: "-SİZ/-SIZ/-SUZ/-SÜZ" (YOKSUNLUK EKİ) KÖKÜN
# ANLAMINI TERSİNE ÇEVİRİR - KÖKÜN SÖZLÜK EŞLEŞMESİNİ MİRAS ALMAMALI
# ============================================================
#
# Kullanıcı verisiyle bulunan örnek:
#   "Ayrıca terlikler, ücretsiz kasa ve minibar da vardı."
#   -> "Ayrıca ücretsiz vardı."  (YANLIŞ satır)
#
# Kullanıcı: "ücretsiz sıfat bende" (yani "ücretsiz" onun SIFAT
# sayfasında - bu script sıfat sözlüğünü hiç yüklemiyor). Yani
# "ücretsiz" kelimesinin KENDİSİ hiçbir yüklü sözlükte (özne/yüklem/
# varlık/niteleyici) olamaz. Sorun: zeyrek "ücretsiz" için kök aday
# olarak "ücret" döndürüyor (ücret+siz), ve kullanıcının GERÇEK bir
# "ücret" (fee, isim) özne sözlük girdisi muhtemelen var - kod bunu
# körce eşleştirip "ücretsiz"i "ücret" sanıyor.
#
# Dilbilgisel gerçek: "-siz/-sız/-suz/-süz" bir YOKSUNLUK ekidir -
# kökün anlamını TERSİNE çevirir ("ücret" = fee ama "ücretsiz" = fee
# YOK, free). Bu ek eklendiğinde kökün sözlük anlamı ARTIK GEÇERLİ
# DEĞİLDİR - kelimeyi kendi başına (olduğu gibi) sözlükte aramalıyız,
# EKSİZ köküne asla geri düşmemeliyiz. Bu, aynı zamanda "sorunsuz"
# (= sorun YOK, problemsiz) gibi DUYGU YÖNÜNÜ TERSİNE ÇEVİREN
# kelimeler için de kritik bir koruma - "sorunsuz" kesinlikle "sorun"
# (özne) sayılmamalı.
#
# ÇÖZÜM: classify_word içinde, kelimenin kendisi bu eklerden biriyle
# bitiyorsa, aday listesi SADECE kelimenin kendisiyle (key(word)) VEYA
# yine aynı ekle biten adaylarla sınırlanır - eksiz/kısaltılmış kök
# adayları (ör. zeyrek'in döndürdüğü "ücret") tamamen elenir.
PRIVATIVE_SUFFIXES = ("siz", "sız", "suz", "süz")


def has_privative_suffix(word):
    w = key(word)
    return len(w) > 3 and w.endswith(PRIVATIVE_SUFFIXES)

# V10 EKLEME: BAGLACLAR içinde birden fazla kelimeden oluşan
# ifadeleri ayrıca tutuyoruz. scan_sentence, tek kelimelik bağlaçları
# zaten yakalıyordu ("ve", "ama" gibi) ama "bunun yanında",
# "bununla birlikte" ve şimdi eklenen "bu yüzden", "bu nedenle",
# "bu sebeple" gibi İKİ kelimelik ifadeler eskiden HİÇ
# yakalanmıyordu (kod sadece tek kelimeyi BAGLAC_SET içinde arıyordu).
# find_multiword_baglac_matches + scan_sentence içindeki kullanımı bu
# eksikliği gideriyor.
MULTI_WORD_BAGLAC = {b for b in BAGLACLAR if " " in b}
# NOT: burada key() değil .casefold() kullanılıyor, çünkü key()
# fonksiyonu dosyada henüz (aşağıda) tanımlanmamış olabilir - bu satır
# modül yüklenirken (fonksiyon içinde değil, doğrudan) çalışıyor.
# BAGLACLAR içindeki ifadeler zaten temiz/sabit metinler olduğu için
# casefold() burada key() ile aynı sonucu verir.
MULTI_WORD_BAGLAC_KEYS = {tuple(w.casefold() for w in b.split(" ")) for b in MULTI_WORD_BAGLAC}


# ============================================================
# NORMALİZASYON
# ============================================================

def norm(value):
    if value is None:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value)
        .replace("\r", " ")
        .replace("\n", " ")
    ).strip()


def key(value):
    return norm(value).casefold()


def clean_excel(value):
    if isinstance(value, str):
        return ILLEGAL_CHARACTERS_RE.sub("", value)
    return value


def find_column(headers, names):
    wanted = {key(x) for x in names}

    for i, header in enumerate(headers):
        if header is not None and key(header) in wanted:
            return i

    return None


# ============================================================
# V14 EKLEME: ÇOKLU SAYFA GİRİŞ DESTEĞİ
# ============================================================
#
# Excel'in ~1.048.576 satır/sayfa sınırı yüzünden kullanıcının ana
# girdi dosyası (test3.xlsx) artık FARKLI İSİMLİ birden fazla sayfaya
# yayılmış olabilir. Aşağıdaki iki yardımcı, main() içindeki eski
# "tek SAYFA_ADI ara" mantığının yerini alıyor - sayfa adlarıyla hiç
# ilgilenmiyorlar, girdi dosyasındaki TÜM sayfaları sırayla (kaç tane
# olursa olsun) okuyorlar. bkz. modül başındaki "V14 EKLEME" notu.

def _normalize_header_row(row):
    return tuple(
        (str(c).strip().casefold() if c is not None else "")
        for c in row
    )


def get_input_headers(in_wb):
    """
    Çalışma kitabındaki İLK dolu sayfayı bulur ve o sayfanın ilk
    satırını başlık (headers) olarak döndürür. Boş sayfalar atlanır.
    """
    for sheet_name in in_wb.sheetnames:
        ws = in_wb[sheet_name]
        rows = ws.iter_rows(values_only=True)

        try:
            first_row = list(next(rows))
        except StopIteration:
            continue

        return sheet_name, first_row

    raise Exception(
        "Girdi dosyasındaki hiçbir sayfada veri yok."
    )


def iter_input_data_rows(in_wb, headers):
    """
    Çalışma kitabındaki TÜM sayfalardaki veri satırlarını, sayfa
    sırasına göre TEK bir akış hâlinde verir.

    Her sayfanın kendi ilk satırı, 'headers' ile (boşluk/büyük-küçük
    harf farkı gözetmeksizin) karşılaştırılır: eşleşiyorsa
    TEKRARLANAN BAŞLIK SATIRI sayılıp atlanır, eşleşmiyorsa normal bir
    veri satırı olarak akışa dahil edilir. Böylece kullanıcının
    sayfaları bölerken başlığı her sayfada tekrar etmiş olması da,
    sadece ilk sayfada bırakmış olması da otomatik doğru işlenir.
    """
    header_key = _normalize_header_row(headers)

    for sheet_name in in_wb.sheetnames:
        ws = in_wb[sheet_name]
        rows = ws.iter_rows(values_only=True)

        try:
            first_row = list(next(rows))
        except StopIteration:
            print(f"  '{sheet_name}': sayfa boş, atlandı.")
            continue

        if _normalize_header_row(first_row) == header_key:
            print(f"  '{sheet_name}': başlık satırı (tekrar) atlandı.")
        else:
            yield first_row

        for row in rows:
            yield list(row)


# ============================================================
# SÖZLÜKLER
# ============================================================

# V13 EK DÜZELTME 20: "Resepsiyondaki herkes", "Havuzdaki personel",
# "Resepsiyondaki çalışanlar/görevliler" gibi "-deki/-daki" (bulunma
# hâli + "-ki" sıfat eki) ile biten bir özne kelimesinin hemen
# ardından İKİNCİ bir özne kelimesi geldiği cümleler.
#
# KULLANICI TALEBİ: kullanıcı gerçek verisinde bu kalıbın tek bir
# örnekle sınırlı olmadığını, "resepsiyondaki çalışanlar",
# "resepsiyondaki görevliler", "havuzdaki personel" gibi birçok
# varyantla karşılaşabileceğini belirtti.
#
# KÖK NEDEN: SentenceTree.subjects() sadece tur="ozne" token'ları
# özne sayıyor; iki bitişik (aralarında virgül/bağlaç olmayan) özne
# token'ı varsa extract_single_subject_multi_predicate_judgments()
# effective_subjects sayısının 1 olmasını şart koştuğu için (bkz.
# "len(effective_subjects) != 1: return None") kural TAMAMEN devre
# dışı kalıyor - cümle hiç bölünmüyor. Ayrıca "herkes/millet/
# insanlar" gibi tamamen GENEL (kategori taşımayan) toplu isim/
# zamirler kullanıcının gerçek ozne sayfasında hiç yok (openpyxl ile
# doğrulandı), yani bunlar zaten tur="ozne" olarak hiç
# ETİKETLENMİYOR - tek başlarına kullanıldıklarında (ör. "Herkes çok
# kibar ve yardımseverdi.") çoklu-yüklem zincir dağıtım kuralı da
# (all_subjects boşsa direkt None dönüyor) hiç çalışmıyor.
#
# ÇÖZÜM (kullanıcıyla birlikte tasarlandı):
#   1) Aşağıdaki GENEL kelimeler, kullanıcının gerçek sözlük dosyası
#      hiç değiştirilmeden, sadece bu kod içinde tur="ozne" olarak
#      tanınır hâle getiriliyor (bkz. load_dictionaries() içindeki
#      birleştirme). Not: "personel", "çalışan" zaten kullanıcının
#      gerçek ozne sayfasında var - bunlar için ekstra bir şey
#      gerekmiyor. "görevli/görevliler" ise ne bu genel kümede ne de
#      kullanıcının sözlüğünde var; bu AYRI bir sözlük-kapsamı
#      eksikliği (tıpkı "aile" gibi) - kullanıcıya ayrıca bildirilecek,
#      burada GENEL bir zamir/topluluk kelimesi OLMADIĞI için bilerek
#      bu listeye eklenmedi.
#   2) scan_sentence() içinde, tüm token türleri belirlendikten SONRA
#      (en son adım olarak) absorb_deki_topluluk_oznesi() çalışıyor:
#      "-deki/-daki" ekiyle biten bir özne token'ının (A) hemen
#      ardından (aralarında virgül/başka kelime olmadan) başka bir
#      özne token'ı (B) geliyorsa, ikisi TEK bir özne token'ına
#      indirgeniyor:
#        - A'nın sözlükteki "Boyut" sütunu "Personel" ise -> B
#          DÜŞÜRÜLÜR, birleşik metin sadece A'nın kendi yüzey
#          biçimidir (ör. "Resepsiyondaki herkes" -> "Resepsiyondaki";
#          "resepsiyon" zaten Personel kategorisinde olduğu için
#          "herkes" ek bir bilgi taşımıyor - kullanıcının kendi
#          "tüm personel" örneğindeki gerekçesiyle aynı mantık).
#        - Aksi hâlde (ör. "havuz" -> Rekreasyon/eğlence, Personel
#          DEĞİL) -> İKİSİ DE aynen korunur, ham metindeki hâliyle
#          birleştirilir (ör. "Havuzdaki personel") - aksi hâlde
#          "personel" bilgisi (kimden bahsedildiği) tamamen kaybolur.
#      Birleşik token'ın "start"/"end" aralığı HER ZAMAN A'nın
#      başlangıcından B'nin bitişine kadar tüm ham metni kapsar (B
#      metinden düşürülse bile) - aksi hâlde EK13'ün "edge_words"
#      mekanizması ham metinde hâlâ duran "herkes"i tekrar (ve
#      tutarsızca, sadece ilk satıra) yapıştırırdı - asıl "Resepsiyondaki
#      herkes" hatasının kök nedeni tam olarak buydu.
#
# DOĞRULAMA: harness_ek20_deki_emme.py (hem process_conjunction hem
# tam v9 giriş noktası üzerinden, sentetik/sahte sözlüklerle;
# kullanıcının gerçek verisi hiç çalıştırılmadı).
GENEL_TOPLULUK_OZNE_KELIMELERI = {"herkes", "millet", "insanlar"}


def has_deki_suffix(word):
    """
    "resepsiyondaki", "havuzdaki", "odadaki" gibi "-deki/-daki"
    (bulunma hâli + "-ki" sıfat-yapan eki) ile biten kelimeleri
    yakalar. has_locative_suffix()'ten FARKLI: o sadece çıplak
    bulunma hâlini ("-da/-de/-ta/-te") yakalıyor, "-ki" eklenmiş
    sıfat biçimini YAKALAMIYOR - "-deki/-daki" 4 harfli bir ek
    olduğu için yanlış pozitif riskini azaltmak amacıyla en az 6
    harfli kelimeler aranıyor (en az 2 harflik bir kök + ek).
    """
    w = key(word)

    if not w or len(w) < 6:
        return False

    return w.endswith("deki") or w.endswith("daki")


def load_ozne_boyut_haritasi():
    """
    ozne sayfasının "Boyut" sütununu ayrıca, kelime -> boyut
    eşlemesi olarak okur. SADECE V13 EK DÜZELTME 20'nin ("-deki"
    emme mekanizması) ihtiyacı için kullanılır; mevcut
    load_dictionaries()'in döndürdüğü düz kelime KÜMESİNİ hiç
    değiştirmez, tamamen ayrı/ek bir yapıdır. Sayfa veya "Boyut"
    sütunu bulunamazsa (kullanıcının dosyasında ileride farklı bir
    şema olursa) sessizce boş sözlük döner - emme mekanizması bu
    durumda güvenli tarafta kalıp her zaman "birleştir" (compose)
    davranışını uygular (bkz. absorb_deki_topluluk_oznesi).
    """
    try:
        wb = load_workbook(
            SOZLUK_DOSYASI,
            read_only=True,
            data_only=True
        )
    except Exception:
        return {}

    if "ozne" not in wb.sheetnames:
        wb.close()
        return {}

    ws = wb["ozne"]
    rows = ws.iter_rows(values_only=True)

    try:
        headers = list(next(rows))
    except StopIteration:
        wb.close()
        return {}

    word_col = find_column(headers, ["Özne", "Ozne", "Kelime", "kelime"])
    boyut_col = find_column(headers, ["Boyut", "boyut"])

    if word_col is None or boyut_col is None:
        wb.close()
        return {}

    result = {}

    for row in rows:
        if word_col < len(row):
            word = norm(row[word_col])
            boyut = ""

            if boyut_col < len(row):
                boyut = norm(row[boyut_col]) or ""

            if word:
                result[key(word)] = boyut

    wb.close()
    return result


def absorb_deki_topluluk_oznesi(text, tokens, ozne_boyut_haritasi):
    """
    V13 EK DÜZELTME 20 (bkz. yukarıdaki GENEL_TOPLULUK_OZNE_KELIMELERI
    açıklaması) + V13 EK DÜZELTME 22 (GENELLEŞTİRME). tokens
    listesindeki BİTİŞİK (aralarında sadece boşluk olan) İKİ özne
    token'ını TEK bir özne token'ına indirger.

    V13 EK DÜZELTME 22 - KULLANICI TALEBİ: "Aile süitimiz geniş ve
    rahattı." / "Geniş ve her gün temizlenen bir süit odamız vardı!"
    gibi cümlelerde, kullanıcı kendi sözlüğüne "süit"i de özne olarak
    ekleyince "Aile"+"süitimiz" ya da "süit"+"odamız" birbirine
    bitişik İKİ ayrı özne haline geldi - bu da (EK20'nin çözdüğü
    "Resepsiyondaki herkes" durumuyla AYNI kök nedenle)
    effective_subjects sayısının 1 olması şartını bozup kuralın hiç
    çalışmamasına yol açtı. Kullanıcı bu genel örüntüyü ("bitişik iki
    özneyi birleştir") ele almamızı istedi.

    GENELLEŞTİRME: önceden bu birleştirme SADECE ilk kelime "-deki/
    -daki" ile bitiyorsa çalışıyordu. Artık "-deki" eki ARANMIYOR -
    virgülsüz/bağlaçsız bitişik HERHANGİ İKİ özne token'ı birleştirme
    adayı. Karar mantığı AYNI kaldı:
      - İlk kelime HEM "-deki/-daki" ile bitiyor HEM DE sözlükteki
        Boyut'u "Personel" ise (ör. "Resepsiyondaki herkes") -> ikinci
        kelime DÜŞÜRÜLÜR, sadece ilk kelimenin kendi yüzey biçimi
        kalır.
      - AKSİ HÂLDE (ör. "-deki" eki yok - "Aile süitimiz", "süit
        odamız" gibi bir isim tamlaması/bileşik adayı - YA DA "-deki"
        var ama Boyut Personel değil - "Havuzdaki personel") -> İKİSİ
        DE ham metindeki hâliyle korunup birleştirilir.
    Yani "-deki" eki artık SADECE "ikinci kelimeyi düşür" kararının bir
    ön şartı, birleştirmenin GENEL tetikleyicisi değil.
    """
    ozne_boyut_haritasi = ozne_boyut_haritasi or {}

    ozne_tokens = sorted(
        (t for t in tokens if t.get("tur") == "ozne"),
        key=lambda t: t["start"]
    )

    to_remove_ids = set()
    to_add = []

    for i in range(len(ozne_tokens) - 1):
        a = ozne_tokens[i]
        b = ozne_tokens[i + 1]

        if id(a) in to_remove_ids or id(b) in to_remove_ids:
            continue

        between = text[a["end"]:b["start"]]

        # V13 EK DÜZELTME 22 (KRİTİK DÜZELTME): word_spans + clean_word
        # bitişik noktalama işaretini (',', ';') KELİMENİN KENDİ
        # aralığına dahil edebiliyor (ör. "Su," tek bir \S+ eşleşmesi -
        # token'ın "text" alanı temizlenip "Su" olsa da "end" konumu
        # virgülün DAHİL olduğu ham eşleşmeyi yansıtıyor). Bu yüzden
        # sadece a["end"]:b["start"] arasına bakmak YETMEZ - virgül bu
        # aralığın DIŞINDA, bir önceki/sonraki token'ın kendi sınırının
        # İÇİNDE "gizlenmiş" olabilir. Sınırın hemen öncesine/sonrasına
        # birer karakter payla bakarak bunu da yakalıyoruz. Bu düzeltme
        # OLMADAN "Su, limonata, dondurma ... mevcut." gibi virgüllü
        # GERÇEK listeler yanlışlıkla tek özneye birleştiriliyordu -
        # EK20'de bu hiç görünmüyordu çünkü o zaman birleştirme SADECE
        # "-deki" ekli kelimelerde deneniyordu.
        genis_kenar = text[
            max(0, a["end"] - 1): min(len(text), b["start"] + 1)
        ]

        if between.strip() or any(ch in genis_kenar for ch in ",;"):
            # Aralarında virgül/noktalı virgül ya da başka bir kelime
            # varsa (ör. "Resepsiyondaki, herkes" ya da "Resepsiyondaki
            # nazik herkes") güvenli tarafta kalıp BİRLEŞTİRMİYORUZ.
            continue

        a_deki_ekli = has_deki_suffix(a.get("text", ""))
        boyut = ""

        if a_deki_ekli:
            lemma_key = key(a.get("lemma") or "")
            boyut = ozne_boyut_haritasi.get(lemma_key, "")

            if not boyut:
                # Yedek: zeyrek "-deki" ekini indirgeyemediyse (lemma
                # hâlâ ham yüzey biçimiyse), ekleri elle kırpıp tekrar
                # dene.
                stripped = key(a.get("text", ""))

                for suf in ("deki", "daki"):
                    if stripped.endswith(suf):
                        stripped = stripped[:-len(suf)]
                        break

                boyut = ozne_boyut_haritasi.get(stripped, "")

        if a_deki_ekli and key(boyut) == key("Personel"):
            merged_text = norm(a.get("text", ""))
        else:
            merged_text = norm(
                f"{a.get('text', '')} {b.get('text', '')}"
            )

        merged = dict(a)
        merged["text"] = merged_text
        merged["lemma"] = key(merged_text)
        merged["end"] = b["end"]

        to_remove_ids.add(id(a))
        to_remove_ids.add(id(b))
        to_add.append(merged)

    if not to_add:
        return tokens

    result = [t for t in tokens if id(t) not in to_remove_ids]
    result.extend(to_add)

    result.sort(
        key=lambda x: (
            x["sira"],
            {
                "baglac": 0,
                "niteleyici": 1,
                "ozne": 2,
                "yuklem": 3,
                "varlik": 4,
            }.get(x["tur"], 9)
        )
    )

    return result


def load_dictionary(sheet_name, possible_columns):
    wb = load_workbook(
        SOZLUK_DOSYASI,
        read_only=True,
        data_only=True
    )

    if sheet_name not in wb.sheetnames:
        sheets = wb.sheetnames
        wb.close()
        raise Exception(
            f"Sözlük sayfası bulunamadı: {sheet_name}\n"
            f"Mevcut sayfalar: {sheets}"
        )

    ws = wb[sheet_name]
    rows = ws.iter_rows(values_only=True)

    try:
        headers = list(next(rows))
    except StopIteration:
        wb.close()
        return set()

    col = find_column(
        headers,
        possible_columns
    )

    if col is None:
        wb.close()
        raise Exception(
            f"{sheet_name} sayfasında kelime sütunu bulunamadı.\n"
            f"Sütunlar: {headers}"
        )

    result = set()

    for row in rows:
        if col < len(row):
            value = norm(row[col])

            if value:
                result.add(key(value))

    wb.close()
    return result


def load_dictionaries():
    print("Sözlükler yükleniyor...")

    ozne = load_dictionary(
        "ozne",
        ["Özne", "Ozne", "Kelime", "kelime"]
    )

    yuklem = load_dictionary(
        "yuklem",
        ["Yüklem", "Yuklem", "Kelime", "kelime"]
    )

    varlik = load_dictionary(
        "varlik",
        ["Varlık", "Varlik", "Kelime", "kelime"]
    )

    print(f"Özne   : {len(ozne):,}")
    print(f"Yüklem : {len(yuklem):,}")
    print(f"Varlık : {len(varlik):,}")
    print()

    # V13 EK DÜZELTME 20: "herkes/millet/insanlar" gibi kategori
    # taşımayan GENEL toplu isim/zamirler kullanıcının gerçek ozne
    # sayfasında yok - dosyaya hiç dokunmadan, sadece kod içinde
    # tur="ozne" olarak tanınmaları için kümeye ekleniyor (bkz.
    # GENEL_TOPLULUK_OZNE_KELIMELERI açıklaması yukarıda).
    ozne_eklenmis = ozne | {
        key(w) for w in GENEL_TOPLULUK_OZNE_KELIMELERI
    }

    yeni_eklenen = ozne_eklenmis - ozne

    if yeni_eklenen:
        print(
            f"[EK20] Genel topluluk öznesi olarak eklenen (sözlük "
            f"dosyası DEĞİŞTİRİLMEDİ): {sorted(yeni_eklenen)}"
        )
        print()

    return {
        "ozne": ozne_eklenmis,
        "yuklem": yuklem,
        "varlik": varlik,
        "ozne_boyut": load_ozne_boyut_haritasi(),
    }


# ============================================================
# NİTELEYİCİ KATMANI - V8
# ============================================================

# Niteleyici sözlüğü opsiyoneldir. sozlukler.xlsx içinde
# "niteleyici" adlı sayfa varsa kullanılır; yoksa program
# eski V6 davranışıyla çalışmaya devam eder.
NITELEYICI_SHEET_NAMES = ["niteleyici", "Niteleyici", "niteleyiciler", "Niteleyiciler"]

# V13 EK DÜZELTME 12: KULLANICININ GERÇEK SÖZLÜĞÜNDE "SIFAT" SAYFASI
# HİÇ YÜKLENMİYORDU
# ------------------------------------------------------------------
# KULLANICI RAPORU: V13 EK DÜZELTME 11'i ("tek özne + çoklu yüklem/
# niteleyici" dağıtımı) gerçek verisinde çalıştırdı; "Çocuk odasında
# ... yatak vardı." ve "Odalar çok modern, bakımlı ve geniş bir
# balkona sahip." gibi tam da bu kuralın hedeflediği cümleler ya
# HİÇ bölünmedi ya da beklenmedik/garip biçimde bölündü.
#
# KÖK NEDEN: Kullanıcının paylaştığı gerçek sözlukler.xlsx incelendi.
# "küçük", "bakımlı", "lezzetli", "nazik", "yakın" gibi bir çok
# gerçek sıfat, küçük (50 satırlık) "niteleyici" sayfasında DEĞİL,
# çok daha büyük ve zengin (147 satırlık) "sifat" sayfasında
# duruyor - ama bu sayfa kod tabanında (grep ile doğrulandı) HİÇBİR
# YERDE referans edilmiyor, yani hiç yüklenmiyordu. Bu yüzden bu
# sıfatlar tokenizasyona hiç girmiyor, dolayısıyla V13 EK DÜZELTME
# 11'in ihtiyaç duyduğu "zincir" (2+ niteleyici) hiç oluşamıyordu.
#
# ÇÖZÜM: "sifat" sayfası (varsa) niteleyici kümesine BİRLEŞTİRİLİYOR.
# Bu, mevcut niteleyici mekanizmasını (detect_qualifier_tokens,
# niteleyici_matches, enrich_subject_with_adjacent_qualifier) hiç
# DEĞİŞTİRMİYOR - sadece ona kullanıcının zaten kendi sözlüğünde
# hazır bulunan, ama şimdiye kadar hiç okunmayan ek kelimeler
# besliyor.
SIFAT_SHEET_NAMES = ["sifat", "Sifat", "sifatlar", "Sifatlar"]

# V13 EK DÜZELTME 18 (devamı): "davranisniyet" sayfası (kullanıcının
# GERÇEK sozlukler.xlsx dosyasında doğrulandı - 88 satır, "kelimeler"/
# "kutup"/"boyut"/"oncelik" sütunları) kodun HİÇBİR yerinde
# yüklenmiyordu. Bu sayfadaki kelimelerin çoğu çok kelimeli davranış/
# niyet öbeği (ör. "büyük çaba gösterdi", "asla tavsiye etmem") ve
# bunlar basit bir kelime kümesine doğru sığmaz - EK12/EK14/paket
# sistemine benzer, ayrı bir çok-kelimeli genişletme gerektirirler
# (AÇIK NOT olarak bir sonraki tur için bırakıldı). AMA sayfada 14
# tanesi GERÇEKTEN tek kelime (ör. "yardımsever", "güleryüzlü",
# "teşekkür", "dostça") - bunlar "sifat" sayfasıyla BİREBİR AYNI
# şekilde (tek kelime, aynı sütun şeması) güvenle yüklenebilir. Kök
# önem: "yardımsever" gibi SADECE bu sayfada bulunan bir kelime,
# şu ana kadar pipeline'a TAMAMEN görünmezdi - is_gercek_sifat_token
# hiçbir zaman onu "gerçek içerik" sayamıyordu, bu da EK17'nin
# "sahipsiz içerik" korumasının onu hiç YAKALAYAMAMASI anlamına
# geliyordu (bkz. "Otel sahibi ve personeli çok cana yakın,
# yardımsever ve misafirperverdi." - kullanıcının GERÇEK verisiyle
# doğrulandı). ÇÖZÜM: bu sayfanın SADECE tek kelimelik satırları
# (single_word_only=True) sifat sayfasıyla AYNI niteleyici/
# SIFAT_KELIME_KUMESI havuzuna ekleniyor.
DAVRANISNIYET_SHEET_NAMES = [
    "davranisniyet", "Davranisniyet", "davranışniyet", "DavranisNiyet",
    "davranis_niyet", "davranış_niyet",
]


def _load_word_set_from_sheet(sheet, possible_columns, single_word_only=False):
    """
    V13 EK DÜZELTME 18 (devamı): single_word_only=True verildiğinde,
    içinde boşluk geçen (çok kelimeli) hücreler ATLANIR. "davranisniyet"
    sayfası gibi çoğu çok kelimeli öbek (ör. "büyük çaba gösterdi")
    içeren sayfalar için, mevcut basit tek-kelime niteleyici mekanizmasına
    (paket/kalıp eşleştirmesi olmadan) sadece GERÇEKTEN tek kelimelik
    girdileri (ör. "yardımsever") güvenle eklemek için kullanılıyor -
    çok kelimeli öbekler EK12/EK14'teki gibi basit bir kelime kümesine
    doğru şekilde sığmaz, ayrı bir paket-genişletmesi gerektirir (bkz.
    modül başındaki AÇIK NOT).
    """
    rows = sheet.iter_rows(values_only=True)

    try:
        headers = list(next(rows))
    except StopIteration:
        return set()

    col = find_column(headers, possible_columns)

    if col is None:
        return set()

    result = set()

    for row in rows:
        if col < len(row):
            value = norm(row[col])

            if not value:
                continue

            if single_word_only and " " in value.strip():
                continue

            result.add(key(value))

    return result


# V13 EK DÜZELTME 14 (devamı - kullanıcının gerçek verisiyle
# bulundu): küçük "niteleyici" sayfası, tarihsel olarak "çok",
# "iki", "bir", "daha az" gibi GENEL pekiştirici/sayı kelimelerini
# barındırıyor (V8'deki "daha az personel var" tarzı ÖNEK dağıtımı
# için tasarlanmıştı) - bunlar GERÇEK, bağımsız bir yargı kurabilen
# sıfatlar DEĞİL. "sifat" sayfası ise (küçük, modern, bakımlı gibi)
# gerçek betimleyici sıfatları barındırıyor. İkisini AYNI niteleyici
# kümesine (yukarıdaki gibi) birleştirmek genel niteleyici tespiti
# için hâlâ doğru, AMA V13 EK DÜZELTME 11'in ("tek özne + çoklu
# yüklem/niteleyici" zinciri) SADECE "sifat" sayfasından gelen
# GERÇEK sıfatları zincire alması gerekiyor - yoksa "çok küçük ve
# kalitesiz" gibi bir dizide "çok" da zincire dahil olup aralarında
# bağlaç/',' aranınca ("çok" ile "küçük" arasında hiçbiri yok) kural
# tamamen iptal oluyordu. Bu yüzden "sifat" sayfasından gelen
# kelimeler AYRICA bu modül-seviyesi kümede tutuluyor; extract_
# single_subject_multi_predicate_judgments SADECE bu kümedeki
# niteleyici tokenları zincire kabul ediyor.
SIFAT_KELIME_KUMESI = set()


def load_optional_niteleyiciler():
    """
    Niteleyici sözlüğünü yükler. Sayfa yoksa boş küme döner.

    V13 EK DÜZELTME 12: "sifat" sayfası da (varsa) AYNI kümeye dahil
    edilir - bkz. yukarıdaki SIFAT_SHEET_NAMES açıklaması.
    V13 EK DÜZELTME 14: "sifat" sayfasından gelen kelimeler AYRICA
    modül seviyesindeki SIFAT_KELIME_KUMESI'ne kaydediliyor - bkz.
    yukarıdaki açıklama.
    """
    global SIFAT_KELIME_KUMESI

    wb = load_workbook(SOZLUK_DOSYASI, read_only=True, data_only=True)

    result = set()
    sifat_kelimeleri = set()

    davranisniyet_kelimeleri = set()

    for names, columns, is_sifat, single_word_only in (
        (NITELEYICI_SHEET_NAMES, ["Niteleyici", "niteleyici", "Kelime", "kelime"], False, False),
        (SIFAT_SHEET_NAMES, ["Sifat", "sifat", "Kelime", "kelime"], True, False),
        # V13 EK DÜZELTME 18 (devamı): bkz. DAVRANISNIYET_SHEET_NAMES
        # üzerindeki not - SADECE tek kelimelik satırlar yükleniyor.
        (DAVRANISNIYET_SHEET_NAMES, ["kelimeler", "Kelimeler", "Kelime", "kelime"], True, True),
    ):
        sheet = None

        for name in names:
            if name in wb.sheetnames:
                sheet = wb[name]
                break

        if sheet is None:
            continue

        words = _load_word_set_from_sheet(sheet, columns, single_word_only=single_word_only)
        result |= words

        if is_sifat:
            sifat_kelimeleri |= words

        if names is DAVRANISNIYET_SHEET_NAMES:
            davranisniyet_kelimeleri |= words

    wb.close()

    SIFAT_KELIME_KUMESI = sifat_kelimeleri

    if not result:
        print("Niteleyici: sayfa bulunamadı (opsiyonel, 0)")
    else:
        print(
            f"Niteleyici (niteleyici + sifat + davranisniyet[tek kelime] "
            f"sayfaları birleşik): {len(result):,} (bunun {len(sifat_kelimeleri):,} "
            f"tanesi sifat/davranisniyet sayfalarından - gerçek zincir öğesi "
            f"sayılacaklar; davranisniyet'ten gelen tek kelimelik: "
            f"{len(davranisniyet_kelimeleri):,})"
        )

    return result


def niteleyici_matches(word, niteleyiciler, lemma_cache=None):
    """Tek kelime ve kontrollü lemma adayları üzerinden niteleyici kontrolü."""
    if not niteleyiciler:
        return False

    candidates = [key(word)]
    if lemma_cache is not None:
        candidates.extend(lemma_cache.get(word))

    # Sadece sözlükte doğrulanmış adaylar kullanılır.
    return any(key(c) in niteleyiciler for c in candidates if c)


# V13 EK DÜZELTME 18: KÖK NEDEN - is_gercek_sifat_token/SIFAT_KELIME_
# KUMESI GERÇEKTE NEREDEYSE HİÇ EŞLEŞMİYORDU. Kullanıcının GERÇEK
# 3500+ satırlık verisinde EK17 hâlâ hedef cümleleri düzeltemiyordu
# (ör. "Yataklar çok rahattı, kahvaltı harikaydı ve personel çok cana
# yakın ve yardımseverdi." hâlâ garip parçalara bölünüyordu). Kök
# neden burada bulundu: detect_qualifier_tokens() bir niteleyici
# tokenının "lemma" alanına HER ZAMAN sadece key(word) (kelimenin HAM
# yüzey biçimi) yazıyordu - niteleyici_matches() içeride lemma_cache
# üzerinden "rahattı" -> "rahat" gibi bir İNDİRGEME ile eşleşme
# bulmuş olsa BİLE, token'ın kendi "lemma" alanı bu indirgenmiş biçimi
# HİÇ YANSITMIYORDU. Sonuç: is_gercek_sifat_token(t) - ki hem "text"
# hem "lemma" alanına bakıyor - geçmiş zaman ekli ("-tı/-ydı/-di" gibi
# doğrudan sıfat köküne yapışan hikaye birleşik zaman eki taşıyan,
# örn. "rahattı", "harikaydı") GERÇEK sıfatlar için SESSİZCE False
# dönüyordu (çünkü ne ham yüzey "rahattı" ne de "lemma" alanına
# yazılan yine "rahattı" SIFAT_KELIME_KUMESI'ndeki "rahat" ile
# eşleşiyordu) - oysa ek eki OLMAYAN ("geniş", "temiz", "modern" gibi,
# 3. tekil şahısta çıplak sıfat zaten yüklem olabildiği için) kelimeler
# hep DOĞRU çalışıyordu, bu yüzden hata önceki (daha basit) test
# cümlelerinde hiç ortaya çıkmamıştı. Bu, EK14/16/17'nin TAMAMININ
# (is_gercek_sifat_token'a dayanan HER koruma) geçmiş zaman ekli
# gerçek sıfatlarda SESSİZCE devre dışı kalması anlamına geliyordu -
# muhtemelen tek başına en yüksek etkili sistemik düzeltme bu.
#
# ÇÖZÜM: niteleyici_matched_form(), niteleyici_matches ile AYNI aday
# listesini üretip HANGİ adayın gerçekten sözlükte bulunduğunu (varsa)
# döndürüyor; detect_qualifier_tokens artık "lemma" alanına bunu
# yazıyor (bulunamazsa eskisi gibi key(word)'e düşüyor). Bu, is_gercek_
# sifat_token dahil "lemma" alanına bakan HİÇBİR başka mekanizmayı
# bozmuyor - sadece artık DOĞRU, indirgenmiş biçimi taşıyor.
def niteleyici_matched_form(word, niteleyiciler, lemma_cache=None):
    """
    niteleyici_matches ile birebir aynı aday listesini dener, ama
    SADECE True/False yerine GERÇEKTEN eşleşen adayı (varsa) döndürür.
    Eşleşme yoksa None döner.
    """
    if not niteleyiciler:
        return None

    candidates = [key(word)]
    if lemma_cache is not None:
        candidates.extend(lemma_cache.get(word))

    for c in candidates:
        if c and key(c) in niteleyiciler:
            return key(c)

    return None


def enrich_subject_with_adjacent_qualifier(tokens, niteleyiciler, lemma_cache):
    """
    V8 niteleyici dağıtım katmanı.

    Örnek:
        daha az personel ve tabak var

    Burada 'daha az' niteleyici paketi ise:
        daha az personel var
        daha az tabak var

    Önemli:
    - Mevcut V6 token sınıflandırmasını değiştirmez.
    - Bağlaçların iki tarafındaki özne sırasını korur.
    - Niteleyici yalnızca aynı taraftaki uygun özneye bağlanır.
    - Bu fonksiyon çıktı üretmez; sonraki segmentasyon katmanı için
      tokenlara niteleyici bilgisi ekler.
    """
    if not tokens or not niteleyiciler:
        return tokens

    result = [dict(t) for t in tokens]

    for i, token in enumerate(result):
        if token.get("tur") != "ozne":
            continue

        # Öznenin hemen önündeki token(lar) niteleyici ise zinciri kur.
        qualifiers = []
        j = i - 1

        while j >= 0 and result[j].get("tur") == "niteleyici":
            qualifiers.insert(0, result[j])
            j -= 1

        if qualifiers:
            token["niteleyiciler"] = [q["text"] for q in qualifiers]
            token["niteleyici_metin"] = norm(
                " ".join(q["text"] for q in qualifiers)
            )
        else:
            token["niteleyiciler"] = []
            token["niteleyici_metin"] = ""

    return result


def detect_qualifier_tokens(text, tokens, niteleyiciler, lemma_cache):
    """
    V6 tokenlarına dokunmadan, niteleyici kelimeleri ayrıca işaretler.

    Niteleyici sözlükte bulunuyorsa ve başka bir V6 sınıfı tarafından
    yakalanmamışsa 'niteleyici' olarak eklenir.

    V13 EK DÜZELTME 14 (kullanıcının gerçek verisiyle, EK13 teşhis
    çıktısıyla bulundu - KÖK NEDEN): "sira" alanı burada YANLIŞ
    hesaplanıyordu - `len(result) + 1`, yani "şu ana kadar listeye
    kaç token eklendi", GERÇEK kelime pozisyonu DEĞİL. scan_sentence
    ana döngüsü ise sira'yı gerçek kelime pozisyonuna göre veriyor
    (bkz. `enumerate(word_spans(text), start=1)`). Bu ikisi FARKLI
    sayaçlar olduğu için, bir cümlede yeterince fazla niteleyici
    varsa, sonradan eklenen niteleyici tokenların sira'sı, ondan
    SONRA gelen V6 tokenlarının (özne/yüklem/varlık) sira'sıyla
    ÇAKIŞIYORDU. Örnek (gerçek veri): "Odalar çok modern, bakımlı ve
    geniş bir balkona sahip." cümlesinde "geniş" (gerçek pozisyon 6)
    yanlışlıkla sira=8 alıyordu - "balkona"nın (gerçek pozisyon 8)
    GERÇEK sira'sıyla ÇAKIŞARAK. Bu, sira'ya dayanan HER ŞEYİ
    (all_before/all_after karşılaştırmaları, sıralama vb.) bozuyordu.
    ÇÖZÜM: burada da tıpkı scan_sentence'ın ana döngüsü gibi GERÇEK
    kelime pozisyonu (word_spans(text) üzerinde 1'den başlayan
    numaralandırma) kullanılıyor - artık iki katman AYNI sayaç
    şemasını paylaşıyor, çakışma imkansız.
    """
    if not niteleyiciler:
        return tokens

    result = [dict(t) for t in tokens]

    spans = list(word_spans(text))
    known_spans = {(t["start"], t["end"]) for t in result}

    for position, match in enumerate(spans, start=1):
        raw = match.group(0)
        word = clean_word(raw)
        if not word:
            continue

        # V6'nın mevcut eşleşmesine müdahale etme.
        if any(a <= match.start() and match.end() <= b
               for a, b in known_spans):
            continue

        # V13 EK DÜZELTME 18 (bkz. niteleyici_matched_form üzerindeki
        # tam açıklama): "lemma" alanına artık HAM yüzey biçimi
        # (key(word)) değil, eşleşmeyi GERÇEKTEN sağlayan indirgenmiş
        # aday yazılıyor (ör. "rahattı" -> "rahat") - bulunamazsa
        # (teorik olarak olmamalı, çünkü aşağıdaki if zaten bir eşleşme
        # bulmuş demektir) eskisi gibi key(word)'e düşülüyor.
        matched_form = niteleyici_matched_form(word, niteleyiciler, lemma_cache)

        if matched_form is not None:
            result.append({
                "sira": position,
                "text": word,
                "tur": "niteleyici",
                "lemma": matched_form,
                "start": match.start(),
                "end": match.end(),
                "kalip": False,
                "kalip_boyutu": 1,
                "oncelik": 0,
            })

    result.sort(key=lambda x: (x["start"], x["end"]))
    return result


# ============================================================
# KAPSAM (DAĞITICI) TOKEN KATMANI  -- YENİ (BUGFIX)
# ============================================================
#
# SORUN:
#   scan_sentence, bir kelimeyi yalnızca ozne/yuklem/varlik
#   sözlüklerinden biriyle eşleşirse token olarak üretiyordu.
#   "hepsi / tümü / bütün / tamamı" gibi kelimeler sadece KAPSAM
#   sözlüğünde bulunduğu için hiçbir zaman token olarak üretilmiyordu.
#   Böylece v9_distributor(tokens, kapsam_dict) bu kelimeleri hiç
#   göremiyor, dağıtıcı asla bulunamıyor ve dağıtım hiç çalışmıyordu.
#
# ÇÖZÜM:
#   niteleyici katmanıyla birebir aynı desende, kapsam sözlüğünde
#   (veya sabit yedek listede) geçen ve başka bir V6 sınıfı
#   tarafından yakalanmamış kelimeleri "kapsam" türünde token
#   olarak ekliyoruz. Bu, v9_distributor'ın onları görmesini sağlar.

KAPSAM_FALLBACK_WORDS = {
    "hepsi", "tümü", "tüm", "bütün", "bütünü", "tamamı", "bunlar",
}

# V10 EKLEME: kapsam sözlüğünde "dagit" davranışı OLMAYAN, yani
# KISITLAYICI/apozisyon işareti sayılan kelimeler için sabit bir
# yedek liste. Kapsam sözlüğünde bu kelimeler zaten var (davranis
# sütunu boş), burada sadece sözlük hiç yüklenemezse diye bir
# güvenlik ağı olarak tutuyoruz.
KAPSAM_KISITLAYICI_FALLBACK_WORDS = {
    "sadece", "yalnızca", "hariç", "dışında", "haricinde", "dahil",
}


def kapsam_matches(word, kapsam_dict):
    w = key(word)
    if not w:
        return False

    if w in KAPSAM_FALLBACK_WORDS:
        return True

    row = kapsam_dict.get(w) if kapsam_dict else None
    if row:
        davranis = v9_key(row.get("davranis", ""))
        if davranis in {"dagit", "dağıt"}:
            return True

    return False


def detect_kapsam_tokens(text, tokens, kapsam_dict):
    """
    V6/niteleyici tokenlarına dokunmadan, kapsam (dağıtıcı) kelimeleri
    ayrıca işaretler: hepsi / tümü / bütün / tamamı ...

    Bu fonksiyon olmadan "hepsi" gibi kelimeler tokens listesine hiç
    girmiyor ve v9_distributor onları asla bulamıyordu.
    """
    if not kapsam_dict and not KAPSAM_FALLBACK_WORDS:
        return tokens

    result = [dict(t) for t in tokens]

    spans = word_spans(text)
    known_spans = {(t["start"], t["end"]) for t in result}

    for match in spans:
        raw = match.group(0)
        word = clean_word(raw)
        if not word:
            continue

        # V6'nın veya niteleyicinin mevcut eşleşmesine müdahale etme.
        if any(a <= match.start() and match.end() <= b
               for a, b in known_spans):
            continue

        if kapsam_matches(word, kapsam_dict):
            result.append({
                "sira": len(result) + 1,
                "text": word,
                "tur": "kapsam",
                "lemma": key(word),
                "start": match.start(),
                "end": match.end(),
                "kalip": False,
                "kalip_boyutu": 1,
                "oncelik": 0,
            })

    result.sort(key=lambda x: (x["start"], x["end"]))
    return result


# ============================================================
# ZEYREK
# ============================================================

def create_analyzer():
    try:
        import zeyrek
    except ImportError:
        raise RuntimeError(
            "\nZeyrek kurulu değil.\n\n"
            "Önce şunu çalıştır:\n"
            "py -3.10 -m pip install zeyrek\n"
        )

    print("Zeyrek başlatılıyor...")
    analyzer = zeyrek.MorphAnalyzer()
    print("Zeyrek hazır.")
    print()

    return analyzer


class LemmaCache:
    """
    Her farklı kelimeyi yalnızca bir kez Zeyrek'e gönderir.
    """

    def __init__(self, analyzer):
        self.analyzer = analyzer
        self.cache = {}

    def get(self, word):
        w = key(word)

        if not w:
            return []

        if w in self.cache:
            return self.cache[w]

        try:
            analyses = self.analyzer.lemmatize(w)
        except Exception:
            analyses = []

        lemmas = []

        # Zeyrek'in çıktısını savunmacı şekilde okuyoruz.
        # Farklı sürümlerde çıktı yapısı değişebildiği için
        # doğrudan tek bir pozisyona bağımlı değiliz.
        for item in analyses or []:

            if isinstance(item, tuple):
                for part in item:
                    if isinstance(part, str):
                        candidate = key(part)

                        if (
                            candidate
                            and candidate != w
                            and candidate not in lemmas
                        ):
                            lemmas.append(candidate)

                    elif isinstance(part, (list, tuple)):
                        for sub in part:
                            if isinstance(sub, str):
                                candidate = key(sub)

                                if (
                                    candidate
                                    and candidate != w
                                    and candidate not in lemmas
                                ):
                                    lemmas.append(candidate)

            elif isinstance(item, str):
                candidate = key(item)

                if (
                    candidate
                    and candidate != w
                    and candidate not in lemmas
                ):
                    lemmas.append(candidate)

        # Orijinal biçim her zaman ilk adaydır.
        # Böylece tam sözlük eşleşmesi hiçbir zaman kaybolmaz.
        lemmas.insert(0, w)

        self.cache[w] = lemmas

        return lemmas


# ============================================================
# ÇOĞUL EKİ KONTROLÜ
# ============================================================

PLURAL_SUFFIXES = (
    "ları",
    "leri",
    "lar",
    "ler",
)


def plural_stems(word):
    """
    Sadece çoğul ekleri için kontrollü aday üretir.

    tatlılar  -> tatlı
    tatlıları -> tatlı

    Rastgele kök kesme yapılmaz.
    """

    w = key(word)

    for suffix in PLURAL_SUFFIXES:

        if not w.endswith(suffix):
            continue

        stem = w[:-len(suffix)]

        if len(stem) >= 2:
            yield stem

        # İlk uygun çoğul eki yeterlidir.
        break


# ============================================================
# KELİMEYİ SÖZLÜKLERE BAĞLA
# ============================================================

# ============================================================
# KALIP / PAKET TARAMA
# ============================================================

# Sözlük sayfalarında "öncelik" benzeri bir sütun bulunursa
# kullanılabilmesi için olası adlar.
PRIORITY_NAMES = [
    "Öncelik",
    "Oncelik",
    "öncelik",
    "oncelik",
    "Priority",
    "priority",
]

def load_dictionary_records(sheet_name, possible_columns):
    """
    Sözlükteki kelime/kavram ve varsa öncelik bilgisini okur.

    Dönen:
        {
            "ev eşya": 10,
            ...
        }

    Öncelik bulunamazsa 0 kullanılır.
    Bu yardımcı yapı mevcut sözlük yükleme fonksiyonunu bozmaz.
    """
    wb = load_workbook(
        SOZLUK_DOSYASI,
        read_only=True,
        data_only=True
    )

    if sheet_name not in wb.sheetnames:
        wb.close()
        return {}

    ws = wb[sheet_name]
    rows = ws.iter_rows(values_only=True)

    try:
        headers = list(next(rows))
    except StopIteration:
        wb.close()
        return {}

    word_col = find_column(
        headers,
        possible_columns
    )

    priority_col = find_column(
        headers,
        PRIORITY_NAMES
    )

    if word_col is None:
        wb.close()
        return {}

    result = {}

    for row in rows:
        if word_col >= len(row):
            continue

        value = norm(row[word_col])

        if not value:
            continue

        priority = 0

        if (
            priority_col is not None
            and priority_col < len(row)
            and row[priority_col] is not None
        ):
            try:
                priority = float(row[priority_col])
            except (TypeError, ValueError):
                priority = 0

        result[key(value)] = priority

    wb.close()
    return result



def load_kapsam_records():
    """
    Kapsam sözlüğünü kelime + davranış bilgisiyle yükler.

    Özellikle:
        hepsi -> dagit
        tümü  -> dagit
        bütün -> dagit
        tamamı -> dagit

    Türkçe ğ/ı vb. karakterler key() ile normalize edilmeden
    önce olduğu gibi okunur; karşılaştırmada casefold kullanılır.
    """
    wb = load_workbook(
        SOZLUK_DOSYASI,
        read_only=True,
        data_only=True
    )

    sheet = None
    for name in ("kapsam", "Kapsam", "KAPSAM"):
        if name in wb.sheetnames:
            sheet = wb[name]
            break

    if sheet is None:
        wb.close()
        return {}

    rows = sheet.iter_rows(values_only=True)

    try:
        headers = list(next(rows))
    except StopIteration:
        wb.close()
        return {}

    word_col = find_column(
        headers,
        ["Kelime", "kelime", "Kapsam", "kapsam"]
    )

    behavior_col = find_column(
        headers,
        ["davranis", "davranış", "Davranis", "Davranış"]
    )

    if word_col is None or behavior_col is None:
        wb.close()
        return {}

    result = {}

    for row in rows:
        if word_col >= len(row) or behavior_col >= len(row):
            continue

        word = norm(row[word_col])
        behavior = norm(row[behavior_col])

        if not word:
            continue

        result[key(word)] = {
            "davranis": behavior
        }

    wb.close()
    return result


def load_package_dictionaries():
    """
    Çok kelimeli kalıplar için ayrı kayıt yapısı.

    Mevcut sözlük setleri aynen korunur.
    Bu yapı yalnızca paket taramasında kullanılır.
    """
    result = {
        "ozne": load_dictionary_records(
            "ozne",
            ["Özne", "Ozne", "Kelime", "kelime"]
        ),
        "yuklem": load_dictionary_records(
            "yuklem",
            ["Yüklem", "Yuklem", "Kelime", "kelime"]
        ),
        "varlik": load_dictionary_records(
            "varlik",
            ["Varlık", "Varlik", "Kelime", "kelime"]
        ),
    }

    # Kapsam sözlüğü ayrı bir katmandır ve davranış bilgisi taşır.
    result["kapsam"] = load_kapsam_records()
    return result


def strip_plural_for_package(text):
    """
    Paket içindeki her kelimeden sadece:
        -ları
        -leri
        -lar
        -ler

    eklerini kontrollü olarak kaldırır.

    Örnek:
        ev       -> ev
        eşyaları -> eşya
        tatlılar -> tatlı
    """
    words = text.split()
    output = []

    for word in words:
        w = key(word)

        changed = False

        for suffix in PLURAL_SUFFIXES:
            if w.endswith(suffix) and len(w) - len(suffix) >= 2:
                w = w[:-len(suffix)]
                changed = True
                break

        output.append(w)

    return " ".join(output)


def package_candidate_forms(words, lemma_cache):
    """
    Bir 1/2/3 kelimelik paket için aday biçimleri üretir.

    Önce:
        orijinal paket
    sonra:
        lar/ler/ları/leri temizlenmiş paket
    sonra:
        temizlenmiş kelimelerin Zeyrek lemma adayları

    Burada kelimelerin sırası kesinlikle korunur.
    """
    original = " ".join(words)

    candidates = [key(original)]

    stripped_words = []

    for word in words:
        w = key(word)

        for suffix in PLURAL_SUFFIXES:
            if w.endswith(suffix) and len(w) - len(suffix) >= 2:
                w = w[:-len(suffix)]
                break

        stripped_words.append(w)

    stripped = " ".join(stripped_words)

    if stripped not in candidates:
        candidates.append(stripped)

    # Paket kelimelerinin lemma adaylarını çapraz çarpım yerine
    # sırayla ve sınırlı biçimde üretiriz. Maksimum 3 kelime olduğundan
    # performans kontrol altında kalır.
    lemma_lists = []

    for word, stripped_word in zip(words, stripped_words):
        options = [key(word)]

        for candidate in lemma_cache.get(word):
            if candidate not in options:
                options.append(candidate)

        if stripped_word not in options:
            options.append(stripped_word)

        for candidate in lemma_cache.get(stripped_word):
            if candidate not in options:
                options.append(candidate)

        lemma_lists.append(options[:8])

    if len(lemma_lists) == 1:
        for a in lemma_lists[0]:
            if a not in candidates:
                candidates.append(a)

    elif len(lemma_lists) == 2:
        for a in lemma_lists[0]:
            for b in lemma_lists[1]:
                candidate = f"{a} {b}"
                if candidate not in candidates:
                    candidates.append(candidate)

    elif len(lemma_lists) == 3:
        for a in lemma_lists[0]:
            for b in lemma_lists[1]:
                for c in lemma_lists[2]:
                    candidate = f"{a} {b} {c}"
                    if candidate not in candidates:
                        candidates.append(candidate)

    return candidates


def classify_package(
    words,
    lemma_cache,
    package_dictionaries
):
    """
    1-3 kelimelik paketi sözlüklerde arar.

    DÖNÜŞ:
        (tur, sözlük_kalibi, öncelik)
    veya None

    En yüksek öncelik kazanır.
    Eşit öncelikte daha uzun paket tercih edilir.
    """
    candidates = package_candidate_forms(
        words,
        lemma_cache
    )

    found = []

    for candidate in candidates:

        for tur in (
            "ozne",
            "yuklem",
            "varlik",
        ):

            records = package_dictionaries[tur]

            if candidate in records:
                found.append(
                    (
                        tur,
                        candidate,
                        records[candidate]
                    )
                )

    # V13 EK DÜZELTME 7: KÖK NEDEN BULUNDU (gerçek zeyrek çıktısıyla
    # doğrulandı). Tek kelimelik "paket"ler de classify_word ile TAM
    # AYNI morfolojik istisnalara tabi olmalı. Şu ana kadar bu üç
    # istisna (YAKIN_ILGEC_FORMLARI, VARMAK_KISISEL_GECMIS_FORMLARI,
    # PRIVATIVE_SUFFIXES) SADECE classify_word() içinde uygulanıyordu.
    # Ama load_package_dictionaries() aynı yuklem/ozne/varlik
    # sayfalarını AYRICA bu paket sistemine de yüklüyor ve
    # package_candidate_forms() kendi lemma-aday çapraz çarpımını
    # classify_word'den TAMAMEN BAĞIMSIZ üretiyor. Sonuç: "yakınında"
    # (ilgeç) ve "ücretsiz" gibi kelimeler tek-kelimelik paket olarak
    # tarandığında classify_word hiç devreye girmeden - PRIVATIVE_
    # SUFFIXES / YAKIN_ILGEC_FORMLARI filtreleri uygulanmadan - burada
    # yanlış eşleşiyordu. Gerçek zeyrek çıktısı: "yakınında" ->
    # [('yakınında', ['yakın'])], "ücretsiz" -> [('ücretsiz', ['ücret'])]
    # - varsayımım doğruydu, ama filtre yanlış yerdeydi.
    if found and len(words) == 1:
        own_word = words[0]
        own_key = key(own_word)

        if own_key in YAKIN_ILGEC_FORMLARI:
            found = [
                f for f in found
                if f[0] != "yuklem"
            ]

        if own_key in VARMAK_KISISEL_GECMIS_FORMLARI:
            found = [
                f for f in found
                if f[0] != "varlik"
            ]

        if has_privative_suffix(own_word):
            found = [
                f for f in found
                if f[1] == own_key or f[1].endswith(PRIVATIVE_SUFFIXES)
            ]

    if not found:
        return None

    # Öncelik yüksek olan kazanır.
    # Eşitlikte kelime sayısı yüksek olan tercih edilir.
    found.sort(
        key=lambda x: (
            x[2],
            len(x[1].split())
        ),
        reverse=True
    )

    return found[0]


def find_package_matches(
    text,
    lemma_cache,
    package_dictionaries
):
    """
    Cümleyi sınır bloklarına ayırıp her blok içinde:

        3'lü -> 2'li -> tekli

    adayları üretir.

    Virgül ve bağlaç paket sınırıdır.

    NOT:
    Bu fonksiyon henüz cümle segmentasyonu yapmaz.
    Sadece kalıpları belirler.
    """
    spans = word_spans(text)

    if not spans:
        return []

    # Önce yüzey kelimeleri ve noktalama sınırlarını çıkar.
    words = []

    for match in spans:
        raw = match.group(0)
        cleaned = clean_word(raw)

        if not cleaned:
            continue

        words.append(
            {
                "word": cleaned,
                "start": match.start(),
                "end": match.end(),
            }
        )

    if not words:
        return []

    # Virgül veya bağlaçtan sonra yeni paket bloğu.
    blocks = []
    current = []

    for item in words:

        current.append(item)

        raw_between = text[
            current[-2]["end"] if len(current) >= 2 else 0:
            item["start"]
        ] if len(current) >= 2 else ""

        # Bu kelime bağlaç ise kendisi pakete girmez.
        if key(item["word"]) in BAGLAC_SET:
            current.pop()

            if current:
                blocks.append(current)

            current = []
            continue

        # Bir sonraki kelimeye geçmeden önce bu kelimeden
        # sonra virgül var mı kontrolü aşağıdaki lookahead ile yapılır.

        # Şimdilik blok içi listeyi tutuyoruz.

    if current:
        blocks.append(current)

    # Virgül sınırlarını ikinci geçişte daha güvenli kur.
    final_blocks = []

    for block in blocks:
        start_index = 0

        for i in range(len(block)):
            if i == len(block) - 1:
                final_blocks.append(
                    block[start_index:i + 1]
                )
                continue

            between = text[
                block[i]["end"]:
                block[i + 1]["start"]
            ]

            if "," in between:
                part = block[start_index:i + 1]

                if part:
                    final_blocks.append(part)

                start_index = i + 1

    # Paketleri seç.
    matches = []

    for block in final_blocks:

        i = 0

        while i < len(block):

            selected = None

            # 3'lü önce
            for size in (3, 2, 1):

                if i + size > len(block):
                    continue

                package = block[i:i + size]
                package_words = [
                    x["word"] for x in package
                ]

                classified = classify_package(
                    package_words,
                    lemma_cache,
                    package_dictionaries
                )

                if classified:
                    selected = (
                        size,
                        package,
                        classified
                    )
                    break

            if selected is None:
                i += 1
                continue

            size, package, classified = selected

            matches.append(
                {
                    "start": package[0]["start"],
                    "end": package[-1]["end"],
                    "words": [x["word"] for x in package],
                    # BUGFIX: önceden burada text[start:end] ham dilimleme
                    # yapılıyordu. \S+ ile yakalanan kelime aralığı
                    # virgül/nokta gibi bitişik noktalama işaretlerini de
                    # içerdiği için "şampuanlar," gibi virgüllü yüzey
                    # biçimleri çıktıya ("Banyoda şampuanlar, vardı" gibi)
                    # sızıyordu. Artık zaten noktalamadan temizlenmiş
                    # kelimeler (clean_word) birleştirilerek kullanılıyor.
                    "surface": norm(
                        " ".join(x["word"] for x in package)
                    ),
                    "size": size,
                    "tur": classified[0],
                    "lemma": classified[1],
                    "priority": classified[2],
                }
            )

            # Kilitli paket içindeki kelimeler tekrar taranmaz.
            i += size

    return matches



def classify_word(
    word,
    lemma_cache,
    dictionaries
):
    """
    Bir yüzey kelimesini sözlük türlerine bağlar.

    DÖNÜŞ:
        [
            ("ozne", "tatlı"),
            ...
        ]

    Burada "tatlılar" yüzey biçimidir;
    "tatlı" karar verilen lemma biçimidir.
    """

    candidates = []

    # --------------------------------------------------------
    # AŞAMA 1:
    # Kelimenin kendisi
    # --------------------------------------------------------

    candidates.append(
        key(word)
    )

    # --------------------------------------------------------
    # AŞAMA 2:
    # Zeyrek lemma adayları
    # --------------------------------------------------------

    candidates.extend(
        lemma_cache.get(word)
    )

    # --------------------------------------------------------
    # AŞAMA 3:
    # Sadece lar/ler/ları/leri
    # --------------------------------------------------------

    for stem in plural_stems(word):

        candidates.append(stem)

        # Çıkan gövdenin lemma adayları da denenir.
        candidates.extend(
            lemma_cache.get(stem)
        )

    # Sıra korunarak benzersizleştir.
    unique_candidates = []

    for candidate in candidates:
        candidate = key(candidate)

        if (
            candidate
            and candidate not in unique_candidates
        ):
            unique_candidates.append(candidate)

    # V13 EK DÜZELTME 6: "ücretsiz" gibi yoksunluk ekli bir kelime
    # için, eki OLMAYAN kısaltılmış kök adaylarını (ör. zeyrek'in
    # döndürdüğü "ücret") ele - bkz. yukarıdaki PRIVATIVE_SUFFIXES
    # açıklaması. Kelimenin kendisi (eki dahil) hâlâ aday olarak
    # kalır, sadece ekin DÜŞÜRÜLDÜĞÜ biçimler elenir.
    if has_privative_suffix(word):
        own_key = key(word)
        unique_candidates = [
            c for c in unique_candidates
            if c == own_key or c.endswith(PRIVATIVE_SUFFIXES)
        ]

    result = []
    seen_types = set()

    # Aday sırasını koruyoruz:
    # tam kelime -> Zeyrek -> çoğul düşürülmüş biçim.
    for candidate in unique_candidates:

        for tur in (
            "ozne",
            "yuklem",
            "varlik",
        ):

            if (
                candidate in dictionaries[tur]
                and tur not in seen_types
            ):
                result.append(
                    (tur, candidate)
                )

                seen_types.add(tur)

    # V13 EK DÜZELTME 4: "vardık" gibi kişi ekli biçimler kesinlikle
    # "varmak" fiilidir, VARLIK "var" olamaz (bkz. yukarıdaki
    # VARMAK_KISISEL_GECMIS_FORMLARI açıklaması). Zeyrek'in kök
    # adayı olarak döndürdüğü "var" bu yüzden bu kelimeler için
    # varlık eşleşmesi üretmemeli.
    if key(word) in VARMAK_KISISEL_GECMIS_FORMLARI:
        result = [
            (tur, candidate) for (tur, candidate) in result
            if tur != "varlik"
        ]

    # V13 EK DÜZELTME 5: "yakınında/yakınına/yakınından" gibi ilgeç
    # (postposition) biçimleri kesinlikle bir yüklem değildir (bkz.
    # yukarıdaki YAKIN_ILGEC_FORMLARI açıklaması).
    if key(word) in YAKIN_ILGEC_FORMLARI:
        result = [
            (tur, candidate) for (tur, candidate) in result
            if tur != "yuklem"
        ]

    return result


# ============================================================
# KELİME SPANLARI
# ============================================================

def word_spans(text):
    return list(
        re.finditer(
            r"\S+",
            text,
            flags=re.UNICODE
        )
    )


def clean_word(raw):
    return raw.strip(
        " \t\r\n.,;:!?()[]{}\"'“”‘’"
    )


# ============================================================
# V10 EKLEME: ÇOK KELİMELİ BAĞLAÇ TARAMASI
# ============================================================
#
# scan_sentence, tek kelimelik bağlaçları ("ve", "ama", "ancak" ...)
# doğrudan yakalıyordu, ama BAGLACLAR listesindeki iki kelimelik
# ifadeler ("bunun yanında", "bununla birlikte" ve şimdi eklenen
# "bu yüzden", "bu nedenle", "bu sebeple") hiçbir zaman tek bir
# bağlaç tokeni olarak üretilmiyordu, çünkü kontrol sadece
# `key(kelime) in BAGLAC_SET` şeklinde TEK kelime üzerinden
# yapılıyordu. Bu fonksiyon, paket taramasıyla aynı mantıkla,
# metindeki ardışık kelime ikililerini tarayıp MULTI_WORD_BAGLAC
# içinde bulunanları tek bir "kalıp" bağlaç olarak işaretliyor.

def find_multiword_baglac_matches(text):
    if not MULTI_WORD_BAGLAC_KEYS:
        return []

    spans = word_spans(text)

    words = []
    for match in spans:
        cleaned = clean_word(match.group(0))
        if not cleaned:
            continue
        words.append({
            "word": cleaned,
            "start": match.start(),
            "end": match.end(),
        })

    matches = []
    i = 0
    while i < len(words) - 1:
        pair_key = (key(words[i]["word"]), key(words[i + 1]["word"]))

        if pair_key in MULTI_WORD_BAGLAC_KEYS:
            matches.append({
                "start": words[i]["start"],
                "end": words[i + 1]["end"],
                "surface": norm(f"{words[i]['word']} {words[i + 1]['word']}"),
            })
            # İki kelime birden kilitlendi, üstünden atla.
            i += 2
            continue

        i += 1

    return matches


# ============================================================
# CÜMLEYİ SOLDAN SAĞA OKU
# ============================================================

# ============================================================
# V12 EKLEME: SIFAT / YÜKLEM BAĞLAM AYRIMI
# ============================================================
#
# Kullanıcı kuralı (kelimesi kelimesine):
#   "eğer kelimenin sıfat olması için arkasından bir isim gelmeli.
#    yani. kirli ayna gibi. ama kirli bir isimden sonra geliyorsa
#    yada buradaki gibi kirli yapının sonunda ise yani , ile bittiği
#    sonu anlamına geliyor bu durumda yüklem olarak algılarız."
#
# Yani "kirli" gibi hem sıfat hem yüklem sözlüğünde bulunabilen bir
# kelime için:
#   - Hemen ardından (arada ',' OLMADAN) bir ÖZNE kelimesi geliyorsa
#     ("kirli ayna") -> SIFAT (niteleyici), yüklem SAYILMAZ.
#   - Kelime ',' ile bitiyorsa ("kirli,") YA DA ardından özne
#     gelmiyorsa (cümle/yapı sonu, başka bir kelime, bağlaç vb.)
#     -> YÜKLEM (predicate), eskisi gibi.
#
# Bu ayrım scan_sentence'ın en sonunda, TÜM tokenlar üretildikten
# SONRA yapılır (komşu tokenlara bakması gerektiği için).

def word_ends_with_comma(text, token):
    end = token.get("end", 0)
    return end > 0 and end <= len(text) and text[end - 1] == ","


def next_meaningful_token(tokens, token):
    later = [
        t for t in tokens
        if t["sira"] > token["sira"]
    ]

    if not later:
        return None

    return min(later, key=lambda t: t["sira"])


def acts_as_attributive_adjective(text, tokens, token):
    """
    Bu YÜKLEM tokenı, hemen ardından (arada ',' olmadan) bir ÖZNE
    geldiği için aslında sıradan bir SIFAT (niteleyici) mi?
    """
    if word_ends_with_comma(text, token):
        return False

    nxt = next_meaningful_token(tokens, token)

    if nxt is None:
        return False

    if nxt.get("tur") != "ozne":
        return False

    # Aradaki ham metinde ',' geçiyorsa bu bitişik bir sıfat-isim
    # ilişkisi sayılmaz (ör. "kirli, ayna" - ki zaten normalizasyonda
    # böyle bir şey beklenmiyor, ama güvenlik için kontrol ediyoruz).
    between = text[token["end"]:nxt["start"]]

    if "," in between:
        return False

    return True


def demote_attributive_yuklem_tokens(text, tokens):
    """
    "kirli ayna" gibi, hemen ardından özne gelen YÜKLEM tokenlarını
    NİTELEYİCİ'ye çevirir (artık predicate_entities'e girmezler).
    Bu tokenlar ayrıca "demoted_attributive" işaretiyle damgalanır ki
    extract_attributive_predicate_judgments() bunları bulup "ÖZNE
    SIFAT." şeklinde ayrı bir yargı üretebilsin.
    """
    for tok in tokens:
        if tok.get("tur") != "yuklem":
            continue

        if acts_as_attributive_adjective(text, tokens, tok):
            tok["tur"] = "niteleyici"
            tok["demoted_attributive"] = True

    return tokens


# ============================================================
# V13 EK DÜZELTME: "sorun" GİBİ İSİM/EMİR KİPİ EŞADLI (HOMONİM)
# KELİMELERİ CÜMLE SONU EMİR YAPISINDA ÖZNE SAYMAMA
# ============================================================
#
# Kullanıcı verisiyle bulunan örnek:
#   "Herhangi bir sorunuz varsa, lütfen sorun!"
# Burada "sorunuz" (sorun+iyelik eki, GERÇEK özne: "problem") ile
# cümle sonundaki "sorun" (aslında "sormak" fiilinin emir kipi -
# "ask!") YAZI OLARAK birebir aynı olduğu için özne sözlüğü ikisini
# de "sorun" (problem, özne) sanıyor. Sonra tek bir varlık kelimesi
# ("varsa") ikisine de dağıtılınca "sorunuz varsa." / "sorun varsa."
# gibi anlamsız, kullanıcının hiç yakalamak istemediği bir çift satır
# üretiliyor.
#
# Kullanıcının onayladığı DAR KAPSAMLI kural: bir özne kelimesi,
# cümle/parça sonunda '!' işaretinin HEMEN önünde duruyorsa VE ondan
# önce bir yerde "lütfen" gibi bir emir belirteci geçiyorsa, bu kelime
# özne SAYILMAZ (emir kipi olarak yorumlanır). Bu, "Otelde büyük bir
# sorun vardı." gibi GERÇEK özne kullanımlarına dokunmaz (orada ne
# '!' ne de bir emir belirteci var).

IMPERATIVE_MARKERS = {"lütfen", "sakın"}


def has_imperative_marker_before(text, token):
    prefix = text[:token["start"]]

    for m in word_spans(prefix):
        w = clean_word(m.group(0))

        if not w:
            continue

        if key(w) in IMPERATIVE_MARKERS:
            return True

    return False


def token_immediately_precedes_exclamation(text, token):
    # BUGFIX (aynı kök sebep, V13'teki ',' hatasıyla aynı aile):
    # word_spans() boşluksuz gelen '!' işaretini de kelimenin KENDİ
    # ham aralığına dahil ediyor (ör. "sorun!" -> token["end"]
    # zaten '!' işaretinden SONRAKİ pozisyon). Bu yüzden önce
    # kelimenin KENDİ ham aralığında '!' var mı bakılıyor, yoksa
    # hemen ardındaki ham metne bakılıyor.
    own_span = text[token["start"]:token["end"]]

    if "!" in own_span:
        return True

    tail = text[token["end"]:].lstrip()
    return tail.startswith("!")


def demote_imperative_final_subjects(text, tokens):
    """
    Cümle/parça sonunda '!' işaretinin hemen önünde duran VE öncesinde
    bir emir belirteci ("lütfen" gibi) geçen özne kelimelerini
    (muhtemelen aslında emir kipi bir fiil) özne olmaktan çıkarır.
    """
    for tok in tokens:
        if tok.get("tur") != "ozne":
            continue

        if not token_immediately_precedes_exclamation(text, tok):
            continue

        if not has_imperative_marker_before(text, tok):
            continue

        tok["tur"] = "niteleyici"

    return tokens


def demote_relative_clause_yakin(text, tokens):
    """
    V13 EK DÜZELTME 5: "yakın olan" (sıfat fiil/ilgi cümleciği)
    yapısındaki "yakın", hemen ardından "olan" geldiği için burada
    KESİNLİKLE cümle sonu bir yüklem değildir (bkz. modül başındaki
    YAKIN_ILGEC_FORMLARI açıklaması). Böyle bir "yakın" tokenı varsa
    niteleyiciye çevrilir (artık predicate_entities'e girmez).

    NOT: next_meaningful_token() kullanılamıyor, çünkü "olan" hiçbir
    sözlükte bulunmadığı için zaten bir TOKEN olarak üretilmiyor -
    bu yüzden doğrudan HAM METİNDE, "yakın" tokenının hemen
    ardındaki ilk kelimeye bakılıyor.
    """
    for tok in tokens:
        if tok.get("tur") != "yuklem":
            continue

        if key(tok.get("text", "")) != "yakın":
            continue

        tail = text[tok["end"]:]
        match = re.match(r"\s*(\S+)", tail)

        if not match:
            continue

        if key(clean_word(match.group(1))) != "olan":
            continue

        tok["tur"] = "niteleyici"

    return tokens


def scan_sentence(
    text,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler=None,
    kapsam_dict=None
):
    """
    Cümleyi soldan sağa okur.

    ÖNCE:
        3'lü / 2'li / tekli kalıp taraması yapılır.

    Bir kalıp sözlükte bulunduysa içindeki kelimeler KİLİTLENİR.
    Böylece:
        ev eşyaları
    bulununca:
        ev
        eşyaları
    ayrıca özne olarak tekrar üretilemez.

    Sonrasında kilitlenmemiş tek kelimeler sınıflandırılır.

    Orijinal yüzey biçimi korunur.
    Lemma yalnızca sözlük kararında kullanılır.
    """

    # --------------------------------------------------------
    # 1. Paketleri önce bul.
    # --------------------------------------------------------

    package_matches = find_package_matches(
        text,
        lemma_cache,
        package_dictionaries
    )

    # Aynı cümlede paket sözlüğünü her kelimede tekrar yüklememek
    # için gerçek uygulamada aşağıdaki fonksiyonun dışarıdan verilmesi
    # tercih edilir. Bu sürümde sonuç doğruluğu önceliklidir.
    #
    # Paketleri pozisyona göre sakla.
    locked_ranges = []

    for package in package_matches:
        locked_ranges.append(
            (
                package["start"],
                package["end"],
                package
            )
        )

    # V10 EKLEME: çok kelimeli bağlaçları da ayrıca bul ve kilitli
    # aralık olarak sakla (paket kilitlemesinden bağımsız bir katman).
    baglac_matches = find_multiword_baglac_matches(text)
    baglac_by_start = {m["start"]: m for m in baglac_matches}
    baglac_locked_ranges = [(m["start"], m["end"]) for m in baglac_matches]

    # --------------------------------------------------------
    # 2. Kelimeleri soldan sağa çıkar.
    # --------------------------------------------------------

    words = []

    for position, match in enumerate(
        word_spans(text),
        start=1
    ):
        raw = match.group(0)
        word = clean_word(raw)

        if not word:
            continue

        words.append(
            {
                "position": position,
                "word": word,
                "start": match.start(),
                "end": match.end(),
            }
        )

    tokens = []

    # --------------------------------------------------------
    # 3. Paketleri tek token olarak ekle.
    # --------------------------------------------------------

    package_by_start = {
        p["start"]: p
        for _, _, p in locked_ranges
    }

    used_package_starts = set()

    for item in words:

        # Bu kelime bir paket başlangıcı mı?
        package = package_by_start.get(
            item["start"]
        )

        if package is not None:

            used_package_starts.add(
                package["start"]
            )

            tokens.append(
                {
                    "sira": item["position"],
                    "text": package["surface"],
                    "tur": package["tur"],
                    "lemma": package["lemma"],
                    "start": package["start"],
                    "end": package["end"],
                    "kalip": True,
                    "kalip_boyutu": package["size"],
                    "oncelik": package["priority"],
                }
            )

            continue

        # Bu kelime daha önce başlayan bir paketin içindeyse
        # kesinlikle tekrar bağımsız olarak değerlendirilmez.
        inside_package = False

        for pstart, pend, package in locked_ranges:

            if (
                pstart < item["start"] < pend
            ):
                inside_package = True
                break

        if inside_package:
            continue

        # ----------------------------------------------------
        # V10 EKLEME: Çok kelimeli bağlaç başlangıcı mı?
        # ("bu yüzden", "bu nedenle", "bu sebeple",
        #  "bunun yanında", "bununla birlikte" ...)
        # ----------------------------------------------------

        baglac_match = baglac_by_start.get(item["start"])

        if baglac_match is not None:

            tokens.append(
                {
                    "sira": item["position"],
                    "text": baglac_match["surface"],
                    "tur": "baglac",
                    "lemma": key(baglac_match["surface"]),
                    "start": baglac_match["start"],
                    "end": baglac_match["end"],
                    "kalip": True,
                    "kalip_boyutu": 2,
                    "oncelik": 0,
                }
            )

            continue

        # Çok kelimeli bağlacın İKİNCİ kelimesiyse ayrıca tekrar
        # bağımsız bir kelime olarak işlenmemeli.
        inside_baglac = any(
            bstart < item["start"] < bend
            for bstart, bend in baglac_locked_ranges
        )

        if inside_baglac:
            continue

        # ----------------------------------------------------
        # 4. Bağlaç (tek kelimelik)
        # ----------------------------------------------------

        if key(item["word"]) in BAGLAC_SET:

            tokens.append(
                {
                    "sira": item["position"],
                    "text": item["word"],
                    "tur": "baglac",
                    "lemma": key(item["word"]),
                    "start": item["start"],
                    "end": item["end"],
                    "kalip": False,
                    "kalip_boyutu": 1,
                    "oncelik": 0,
                }
            )

            continue

        # ----------------------------------------------------
        # 5. Kilitlenmemiş tek kelime
        # ----------------------------------------------------

        classifications = classify_word(
            item["word"],
            lemma_cache,
            dictionaries
        )

        for tur, lemma in classifications:

            tokens.append(
                {
                    "sira": item["position"],
                    "text": item["word"],
                    "tur": tur,
                    "lemma": lemma,
                    "start": item["start"],
                    "end": item["end"],
                    "kalip": False,
                    "kalip_boyutu": 1,
                    "oncelik": 0,
                }
            )

    tokens.sort(
        key=lambda x: (
            x["sira"],
            {
                "baglac": 0,
                "niteleyici": 1,
                "ozne": 2,
                "yuklem": 3,
                "varlik": 4,
            }.get(x["tur"], 9)
        )
    )

    # V6 tokenlarını koruyarak niteleyici katmanını ayrıca uygula.
    tokens = detect_qualifier_tokens(
        text,
        tokens,
        niteleyiciler or {},
        lemma_cache
    )
    tokens = enrich_subject_with_adjacent_qualifier(
        tokens,
        niteleyiciler or {},
        lemma_cache
    )

    # BUGFIX: "hepsi / tümü / bütün / tamamı" gibi kapsam (dağıtıcı)
    # kelimeleri de token olarak işaretle. Bu olmadan bu kelimeler
    # tokens listesine hiç girmiyor ve v9_distributor onları asla
    # bulamıyordu.
    tokens = detect_kapsam_tokens(
        text,
        tokens,
        kapsam_dict or {}
    )

    # V13 EK DÜZELTME 5: "yakın olan" (sıfat fiil) yapısındaki
    # "yakın"ı yüklem olmaktan çıkar. Bkz. demote_relative_clause_
    # yakin tanımı yukarıda. ÖNEMLİ: bu, demote_attributive_yuklem_
    # tokens'tan ÖNCE çalışmalı - aksi halde "yakın olan Dağları'nın"
    # yapısında "olan" hiç token üretmediği için next_meaningful_
    # token onu atlayıp "Dağları'nın" (özne) üzerinden YANLIŞLIKLA
    # "kirli ayna" tipi bir sıfat/yüklem ayrımına giriyor ("Dağları'nın
    # yakın." gibi anlamsız bir yargı üretiyordu).
    tokens = demote_relative_clause_yakin(
        text,
        tokens
    )

    # V12 EKLEME: "kirli ayna" gibi hemen ardından özne gelen
    # YÜKLEM tokenlarını SIFAT (niteleyici) olarak yeniden damgala.
    # Bkz. demote_attributive_yuklem_tokens tanımı yukarıda.
    tokens = demote_attributive_yuklem_tokens(
        text,
        tokens
    )

    # V13 EK DÜZELTME: "sorun" (isim) / "sorun!" (emir kipi) gibi
    # eşadlı çakışmaları, cümle sonu emir yapısında özne saymayarak
    # engelle. Bkz. demote_imperative_final_subjects tanımı yukarıda.
    tokens = demote_imperative_final_subjects(
        text,
        tokens
    )

    # V13 EK DÜZELTME 20: "-deki/-daki" + bitişik ikinci özne
    # kelimesini (ör. "Resepsiyondaki herkes", "Havuzdaki personel")
    # tek bir özne token'ına indirger. Bkz. yukarıdaki
    # GENEL_TOPLULUK_OZNE_KELIMELERI / absorb_deki_topluluk_oznesi
    # açıklaması. En son adım olarak çalışıyor ki tüm diğer tur=ozne
    # kararları (demote'lar dahil) zaten kesinleşmiş olsun.
    tokens = absorb_deki_topluluk_oznesi(
        text,
        tokens,
        dictionaries.get("ozne_boyut", {})
    )

    return tokens


# ============================================================
# AĞAÇ
# ============================================================

class SentenceTree:

    def __init__(self, text, tokens):
        self.text = text
        self.tokens = tokens

        self.conjunctions = [
            x for x in tokens
            if x["tur"] == "baglac"
        ]

    def before(self, conjunction):
        return [
            x for x in self.tokens
            if x["sira"] < conjunction["sira"]
        ]

    def after(self, conjunction):
        return [
            x for x in self.tokens
            if x["sira"] > conjunction["sira"]
        ]

    @staticmethod
    def subjects(tokens):
        return [
            x for x in tokens
            if x["tur"] == "ozne"
        ]

    @staticmethod
    def predicate_entities(tokens):
        return [
            x for x in tokens
            if x["tur"] in (
                "yuklem",
                "varlik"
            )
        ]

    @staticmethod
    def has_predicate_entity(tokens):
        return any(
            x["tur"] in (
                "yuklem",
                "varlik"
            )
            for x in tokens
        )


# ============================================================
# YARDIMCI
# ============================================================

def surface_text(text, token):
    return norm(
        text[
            token["start"]:
            token["end"]
        ]
    )


def latest_predicate_entity(tokens):
    candidates = SentenceTree.predicate_entities(
        tokens
    )

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda x: x["sira"]
    )


def raw_left(text, conjunction):
    return norm(
        text[:conjunction["start"]]
    )


def raw_right(text, conjunction):
    return norm(
        text[conjunction["end"]:]
    )


# ============================================================
# ORTAK YÜKLEM / VARLIK DAĞITIMI
# ============================================================

# V13 EK DÜZELTME: HER ÖZNE KENDİ NİTELEYİCİSİNİ TAŞISIN
# ------------------------------------------------------------
# Kullanıcı verisiyle bulunan gerçek hata: eskiden shared_predicate_
# split, TEK bir "ortak önek" (ilk sol öznenin ÖNÜNDEKİ ham metin)
# hesaplayıp bunu TÜM öznelere (sol+sağ, kaç tane olursa olsun) aynen
# yapıştırıyordu.
#
#   "daha az personel ve tabak var" gibi basit 2 özneli durumlarda bu
#   doğruydu ("daha az" gerçekten ikisini de niteliyor).
#
#   Ama "Bir masa, iki sandalye ve bolca alan var." gibi HER öznenin
#   KENDİ farklı bir niteleyicisi olduğu durumlarda yanlış sonuç
#   veriyordu: "iki" ve "bolca" kaybolup hepsine "Bir" yapıştırılıyordu
#   -> "Bir masa var." / "Bir sandalye var." / "Bir alan var."
#
#   Daha ağır bir örnek: "Yulaf lapası, omlet, tatlılar, meyveler,
#   hamur işleri ve hayatın diğer zevkleri - BU OTELDE YOK." - burada
#   "Yulaf lapası" özne sözlüğünde olmadığı için ilk TANINAN özne
#   "omlet" oluyordu, ve "ortak önek" onun önündeki HAM METİN
#   ("Yulaf lapası," - virgülüyle birlikte!) oluyordu; bu da her
#   çıktıya yapıştırılıyordu -> "Yulaf lapası, omlet YOK." / "Yulaf
#   lapası, tatlılar YOK." / ...
#
# YENİ ALGORİTMA: özneler metindeki sırasına (sira) göre dizilir.
# İLK özne yine eskisi gibi "ilk öznenin önündeki metni" alır (bkz.
# common_prefix) - AMA bu önek ',' ile bitiyorsa (yani aslında ayrı,
# tanınmayan bir liste öğesiyse) hiç kullanılmaz, boş sayılır.
# Sonraki HER özne için, kendinden ÖNCEKİ öznenin bittiği yerden
# kendi başlangıcına kadar olan ham metne bakılır ("own_qualifier"):
#   - Bağlaç kelimeleri (ve/ama/fakat/...) ve ',' çıkarıldıktan sonra
#     geriye 1-3 kelimelik basit bir şey kalıyorsa (ör. "iki",
#     "bolca") -> bu, ÖZNENİN KENDİ niteleyicisi sayılır ve SADECE ona
#     uygulanır.
#   - Geriye HİÇBİR şey kalmıyorsa (ör. sadece "ve" ya da sadece ',')
#     -> bu öznenin kendine özgü bir niteleyicisi yok demektir, ilk
#     öznenin ortak önekini (common_prefix, geçerliyse) MİRAS alır -
#     "daha az personel ve tabak var" hâlâ eskisi gibi çalışır.
#   - Geriye 3 kelimeden FAZLA bir şey kalıyorsa (ör. sözlükte
#     tanınmayan başka liste öğeleri: "hamur işleri hayatın diğer
#     zevkleri - BU" gibi) -> bu güvenilir bir niteleyici SAYILMAZ,
#     hiçbir önek kullanılmaz (yanlış tahmin yapıp uydurma cümle
#     üretmektense önek eklenmeden bırakmak daha güvenli).

def _clean_gap_words(gap_text):
    words = []

    for raw_word in gap_text.replace(",", " ").split():
        w = clean_word(raw_word)

        if not w:
            continue

        if key(w) in BAGLAC_SET:
            continue

        words.append(w)

    return words


# V13 EK DÜZELTME 16: "sahip" ailesi (sahip/sahipler/...) genel bir
# "var/yok/mevcut" gibi PAYLAŞILABİLİR/DAĞITILABİLİR bir yüklem
# DEĞİLDİR - kendi TEK bir öznesi ve datif nesnesi olan bağımsız bir
# yargı kurar (ör. "geniş bir balkona sahip" = "geniş bir balkonu
# var" - ama "balkon" ile "sahip" arasındaki her kelime ayrı bir
# özneymiş gibi "sahip"e bağlanamaz). Bu sabit artık aşağıdaki HEM
# shared_predicate_split HEM general_single_predicate_distribution
# HEM de extract_single_subject_multi_predicate_judgments (EK11/14/15)
# tarafından ORTAK olarak kullanılıyor - üçü de aynı ilkeyi paylaşıyor.
SAHIP_YUKLEM_ONEKI = "sahip"


# V13 EK DÜZELTME 17: EK14'te extract_single_subject_multi_predicate_
# judgments İÇİNDE yerel bir fonksiyon olarak tanımlanan "gerçek sıfat
# mı?" testi, modül seviyesine taşındı - artık general_single_predicate_
# distribution VE shared_predicate_split de (bkz. aşağıdaki "İÇERİK
# KAYBI" korumaları) AYNI testi kullanıyor. "niteleyici" türündeki bir
# token SADECE "sifat" sayfasından (SIFAT_KELIME_KUMESI) geliyorsa
# "gerçek sıfat" (bağımsız bir yargı kurabilen, kaybedilirse anlam
# kaybına yol açan) sayılır; küçük "niteleyici" sayfasındaki "çok",
# "iki", "bir" gibi genel pekiştirici/sayı kelimeleri bu testten GEÇMEZ
# (zararsız dolgu kelimeleri sayılırlar, bkz. EK14 açıklaması).
def is_gercek_sifat_token(t):
    if t.get("tur") != "niteleyici":
        return False

    if not SIFAT_KELIME_KUMESI:
        return True

    return (
        key(t.get("text", "")) in SIFAT_KELIME_KUMESI
        or key(t.get("lemma", "")) in SIFAT_KELIME_KUMESI
    )


def shared_predicate_split(
    text,
    left_tokens,
    right_tokens,
    common
):
    """
    Sadece şu durumda çalışır:

        sol tarafta ÖZNE var
        sağ tarafta ÖZNE var
        ortak YÜKLEM/VARLIK sağ tarafta var

    Örnek:
        daha az personel ve tabak var

    Ancak sağ tarafta "tabak" özne olarak bulunmuyorsa
    hiçbir şekilde "var" tek başına çıkarılmaz.
    """

    left_subjects = SentenceTree.subjects(
        left_tokens
    )

    right_subjects = SentenceTree.subjects(
        right_tokens
    )

    # KRİTİK:
    # İki tarafta da özne olmadan bu kural çalışmaz.
    if not left_subjects:
        return None

    if not right_subjects:
        return None

    all_subjects = (
        left_subjects
        + right_subjects
    )

    if len(all_subjects) < 2:
        return None

    common_text = common["text"]
    clean_common = common_text.rstrip(" .")

    ordered_subjects = sorted(
        all_subjects,
        key=lambda x: x["sira"]
    )

    # V13 EK DÜZELTME 16 (bkz. SAHIP_YUKLEM_ONEKI'nin üzerindeki not):
    # "sahip" ailesi birden fazla özneye DAĞITILAMAZ - kendi TEK bir
    # yargısı vardır. Bu kural tetiklenirse (ör. sol/sağ tarafta
    # tesadüfen özne sözlüğünde bulunan başka kelimeler varsa), tüm
    # özneleri "sahip"e yapıştırmak yerine SADECE cümledeki ilk
    # (en soldaki, gerçek) özneyi alıp TEK bir "ÖZNE sahip." satırı
    # üretiyoruz - aradaki niteleyici/nesne öbeği olduğu gibi atılır.
    if key(clean_common).startswith(SAHIP_YUKLEM_ONEKI):
        first_subject = ordered_subjects[0]
        subject_text = norm(first_subject.get("text", "")) or surface_text(
            text, first_subject
        )

        if not subject_text:
            return None

        sentence = norm(f"{subject_text} {clean_common}.")

        return [sentence] if sentence else None

    # İlk öznenin önündeki metin - ',' ile bitiyorsa (ayrı, tanınmayan
    # bir öge olduğu anlamına gelir) geçersiz sayılır.
    first_subject = ordered_subjects[0]

    shared_prefix = norm(
        text[:first_subject["start"]]
    )

    if shared_prefix.endswith(","):
        shared_prefix = ""

    # V13 EK DÜZELTME 17 (bkz. general_single_predicate_distribution'daki
    # kardeş kontrol ve modül başındaki tam açıklama): aşağıdaki asıl
    # dağıtım döngüsü, iki özne arasındaki boşluk 3 kelimeden UZUNSA bu
    # boşluğun içeriğini sessizce ATIYOR (prefix = ""), ve son özne ile
    # ortak yüklem arasındaki boşluğu HİÇ kontrol etmiyor. Böyle bir
    # boşlukta başka bir yuklem/varlık ya da gerçek bir sıfat
    # (is_gercek_sifat_token) varsa, bu aslında o boşluğun kendi ayrı
    # bir yargı olduğunun işaretidir (ör. "Yataklar çok rahattı,
    # kahvaltı harikaydı ve personel çok cana yakın ve yardımseverdi."
    # - "rahattı"/"harikaydı" kayboluyordu). Böyle bir durumda dağıtımın
    # TAMAMI iptal ediliyor - içerik kaybı yerine "bölünmedi" tercih
    # ediliyor (bkz. V13 EK DÜZELTME 10).
    _all_local_tokens = list(left_tokens) + list(right_tokens)
    _ordered_subject_ids = {id(s) for s in ordered_subjects}
    _content_tokens = [
        t for t in _all_local_tokens
        if id(t) != id(common)
        and id(t) not in _ordered_subject_ids
        and (t.get("tur") in ("yuklem", "varlik") or is_gercek_sifat_token(t))
    ]

    def _content_token_in_range(a, b):
        return any(a <= t["start"] < b for t in _content_tokens)

    _prev_for_check = None

    for _s in ordered_subjects:
        if _prev_for_check is not None:
            _gap = text[_prev_for_check["end"]:_s["start"]]

            if (
                len(_clean_gap_words(_gap)) > 3
                and _content_token_in_range(_prev_for_check["end"], _s["start"])
            ):
                return None

        _prev_for_check = _s

    if _content_token_in_range(ordered_subjects[-1]["end"], common["start"]):
        return None

    # V13 EK DÜZELTME 17 (devamı): common, latest_predicate_entity(right)
    # ile SAĞ taraftaki EN SONDAKİ (sira'ya göre) yüklem/varlık olarak
    # seçiliyor - ama bu, common'dan SONRA (metinde daha ileride) başka
    # bir içerik tokenı KALAMAYACAĞI anlamına gelmez, çünkü right_tokens
    # sadece "sira" (bağlaç/dizin sırası) ile seçiliyor, mutlak metin
    # konumuyla değil. Gerçek örnek: "Otel sahibi ve personeli çok cana
    # yakın, yardımsever ve misafirperverdi." - "ve" ilk geçtiği yerden
    # bölününce sağ taraf "personeli çok cana yakın, yardımsever ve
    # misafirperverdi" oluyor; tek tanınan yüklem "yakın" oluyor (common),
    # ama "misafirperverdi" (gerçek bir sıfat, is_gercek_sifat_token)
    # common'dan SONRA duruyor ve sessizce çöpe atılıyordu -> "Otel
    # sahibi yakın." / "personeli yakın." (yardımsever/misafirperver
    # kayboluyordu). Bu yüzden common'ın BİTİMİNDEN metnin sonuna kadar
    # olan aralık da aynı şekilde kontrol ediliyor.
    if _content_token_in_range(common["end"], len(text)):
        return None

    outputs = []
    previous_subject = None

    for subject in ordered_subjects:

        # BUGFIX: önceden burada surface_text(text, subject) ile orijinal
        # metinden ham dilimleme yapılıyordu; bu, "şampuanlar," gibi
        # bitişik virgülleri de beraberinde taşıyıp çıktıya
        # ("Banyoda şampuanlar, vardı" gibi) sızdırıyordu.
        # subject["text"] zaten noktalamadan temizlenmiş yüzey biçimidir,
        # doğrudan onu kullanıyoruz.
        subject_text = norm(subject.get("text", "")) or surface_text(
            text,
            subject
        )

        if not subject_text:
            continue

        if previous_subject is None:
            prefix = shared_prefix
        else:
            gap = text[previous_subject["end"]:subject["start"]]
            own_words = _clean_gap_words(gap)

            if not own_words:
                # Aradaki metin sadece ',' ve/veya bağlaçtan ibaret -
                # bu öznenin kendine özgü bir niteleyicisi yok, ortak
                # öneki miras alır (ör. "tabak" -> "daha az").
                prefix = shared_prefix
            elif len(own_words) <= 3:
                # Kısa/basit bir niteleyici - sadece bu özneye uygulanır.
                prefix = norm(" ".join(own_words))
            else:
                # Aradaki metin çok uzun/karmaşık (muhtemelen sözlükte
                # tanınmayan başka liste öğeleri içeriyor) - tahmin
                # yürütmek yerine önek eklenmez.
                prefix = ""

        previous_subject = subject

        if prefix:
            sentence = norm(
                f"{prefix} "
                f"{subject_text} "
                f"{clean_common}."
            )
        else:
            sentence = norm(
                f"{subject_text} "
                f"{clean_common}."
            )

        if sentence:
            outputs.append(sentence)

    if len(outputs) >= 2:
        return outputs

    return None


# ============================================================
# V10 EKLEME: TEK YÜKLEM/VARLIK -> TÜM ÖZNELERE DAĞITIM
# ============================================================
#
# Kullanıcı kuralı (kelimesi kelimesine):
#   "sonuçta cümlede tek yüklem/varlık kelimesi varsa dağıtmalıyız."
#
# shared_predicate_split (yukarıdaki fonksiyon) sadece bir bağlacın
# SOL ve SAĞ tarafı ayrı ayrı belliyken çalışıyor (KURAL 2). Bu yeni
# fonksiyon ise bağlaç olsun ya da olmasın, TÜM cümle/alt-parça için
# çalışır: eğer tam olarak 1 yüklem/varlık ve 2+ özne varsa, o tek
# yüklem/varlığı öznelerin HEPSİNE dağıtır - öznenin/yüklemin
# cümlenin başında mı sonunda mı olduğuna bakmaz.
#
# Örnekler (kullanıcının işaretlediği gerçek veri satırlarından):
#   "Su, limonata, dondurma mevcut."
#       -> Su mevcut. | limonata mevcut. | dondurma mevcut.
#   "Biraz kum var, çoğunlukla çakıl taşları."
#       -> Biraz kum var. | çoğunlukla çakıl taşları var.
#
# İSTİSNA: kapsam sözlüğündeki KISITLAYICI kelimelerden biri
# (sadece, yalnızca, hariç, dışında, haricinde, dahil) cümlede
# geçiyorsa dağıtım YAPILMAZ - bu durumda virgülden sonraki kısım
# yeni bir öge değil, öncekinin açıklamasıdır. Örnek:
#   "Çok az salata sosu vardı, sadece birkaç temel sos."
#       -> DAĞITILMAZ, cümle olduğu gibi kalır.
#
# ÖNEMLİ: Bu fonksiyon, mevcut process_conjunction hiçbir şeyi
# bölemediğinde (yani cümle hâlâ TEK parça olarak durduğunda) bir
# YEDEK/EK katman olarak çalıştırılır (bkz. v9_process_sentence_sequence
# içindeki çağrı). "ve" ile zaten çalışan KURAL 2 mantığına dokunulmadı.

def contains_blocking_kapsam_word(tokens, text, kapsam_dict):
    """
    Cümlede/parçada, kapsam sözlüğünde "dagit" davranışı OLMAYAN
    (yani kısıtlayıcı/apozisyon işaretleyen) bir kelime var mı?

    Örnek kısıtlayıcı kelimeler: sadece, yalnızca, hariç, dışında,
    haricinde, dahil.

    "hepsi / tümü / bütün / tamamı" gibi DAĞITICI kelimeler burada
    engelleyici SAYILMAZ - onlar zaten ayrı bir mekanizmayla
    (v9_distribute) ele alınıyor.
    """
    kapsam_dict = kapsam_dict or {}

    for match in word_spans(text):
        word = clean_word(match.group(0))
        if not word:
            continue

        w = key(word)

        row = kapsam_dict.get(w)
        if row is not None:
            davranis = v9_key(row.get("davranis", ""))
            if davranis not in {"dagit", "dağıt"}:
                return True
            continue

        if w in KAPSAM_KISITLAYICI_FALLBACK_WORDS:
            return True

    return False


def subjects_form_comma_list(text, subjects):
    """
    V11 BUGFIX (kullanıcı talebi, gerçek veriyle bulundu):

    "yemek saatlerinde temiz tabak sıkıntısı var" gibi bir cümlede
    "yemek" VE "tabak" ikisi de özne sözlüğünde bulunuyor, ama bunlar
    ayrı ÖĞELER değil - aralarında ',' YOK, yani tek bir bileşik isim
    öbeğinin (kesintisiz bir yapının) içinde tesadüfen iki tane özne
    sözlüğü kelimesi geçiyor. Böyle bir durumda dağıtım YAPILMAMALI;
    "yemek var." / "tabak var." diye ikiye bölünmemeli.

    Buna karşılık "Su, limonata, dondurma mevcut." gerçek bir liste -
    her özne kendinden sonrakinden ',' ile ayrılıyor.

    Kullanıcının tarif ettiği algoritma (kelimesi kelimesine):
    "dizideki ilk özne ile yüklem/varlık kümesine kadar olan
    elemanları bir cümle olarak kesintisiz çıkarırsan bu iş çözülür"
    -> yani özneler arasında HER ADIMDA ',' yoksa, grup gerçek bir
    liste SAYILMAZ ve dağıtım hiç denenmez (metin olduğu gibi kalır).

    Dönüş: True  -> özneler gerçekten ',' ile ayrılmış bir liste.
           False -> aralarında en az bir yerde ',' yok (ya da bir
                    bağlaç kelimesi VAR), liste değil.

    V12 BUGFIX (kullanıcı verisiyle bulundu - "puf ve yıpranmış,
    lekeli bir kanepe" örneği): sadece "arada bir yerde ',' var mı"
    kontrolü yeterli değildi, çünkü "X ve Y, Z" gibi bir aralıkta HEM
    'yıpranmış,' kelimesinin virgülü HEM de gizli bir 've' aynı anda
    bulunabiliyordu ve eski kontrol bunu yanlışlıkla "liste" sanıyordu.
    Artık aradaki metinde bir BAĞLAÇ kelimesi (ve/ama/fakat/ancak/...)
    geçiyorsa, virgül olsa bile GERÇEK bir liste SAYILMIYOR.

    V13 BUGFIX (kullanıcı verisiyle bulundu - "Su, limonata, dondurma,
    tahıllar, tatlılar ve ev eşyaları mevcut." REGRESYONU): ',' arayışı
    yanlış yerde yapılıyordu. word_spans() boşluk olmadan bitişik
    gelen ',' işaretini kelimenin KENDİ ham aralığına dahil ediyor
    (ör. "Su," kelimesinin token["end"]'i virgülden SONRAKİ pozisyon,
    yani ',' zaten token["end"]'den ÖNCE, kelimenin kendi içinde).
    Bu yüzden text[a["end"]:b["start"]] (iki özne arasındaki "boşluk")
    çoğu zaman ',' işaretini hiç İÇERMİYORDU - virgül zaten a'nın
    kendi aralığının içinde "harcanmış" oluyordu. Artık ',' araması
    a'nın kendi BAŞLANGICINDAN başlayan daha geniş bir pencerede
    yapılıyor (text[a["start"]:b["start"]]) ki a'ya bitişik virgül de
    yakalansın; bağlaç kelimesi araması ise hâlâ SADECE gerçek "ara"
    metinde (text[a["end"]:b["start"]]) yapılıyor.
    """
    ordered = sorted(subjects, key=lambda x: x["sira"])

    for a, b in zip(ordered, ordered[1:]):
        comma_window = text[a["start"]:b["start"]]

        if "," not in comma_window:
            return False

        between = text[a["end"]:b["start"]]

        between_words = [
            clean_word(w)
            for w in between.split()
        ]

        if any(key(w) in BAGLAC_SET for w in between_words if w):
            return False

        # V13 EK DÜZELTME 10: "hatta" gibi geçiş kelimeleri de aynı
        # şekilde bu grubun GERÇEK bir düz liste olmadığını gösterir
        # (bkz. LISTE_BOZUCU_GECIS_KELIMELERI tanımı). Tek kelimelik
        # olanlar kelime bazında, "kaldı ki"/"bir de" gibi çok
        # kelimeliler ise normalize edilmiş ara metinde aranıyor.
        between_key = key(between)

        if any(
            key(w) in LISTE_BOZUCU_GECIS_KELIMELERI
            for w in between_words
            if w
        ):
            return False

        if any(
            f" {phrase} " in f" {between_key} "
            for phrase in LISTE_BOZUCU_GECIS_KELIMELERI
            if " " in phrase
        ):
            return False

    return True


def general_single_predicate_distribution(text, tokens, kapsam_dict):
    """
    2 veya daha fazla özne + tam olarak 1 yüklem/varlık varsa,
    o tek yüklem/varlığı TÜM öznelere dağıtır.

    V11 BUGFIX: bu dağıtım artık SADECE özneler gerçekten ',' ile
    ayrılmış bir liste oluşturuyorsa çalışır (bkz.
    subjects_form_comma_list). Değilse (',' olmadan art arda gelen
    özne-sözlüğü kelimeleri tek bir bileşik ifadenin parçasıysa)
    dağıtım YAPILMAZ, None döner ve metin bölünmeden kalır.

    Dönüş: liste (2+ satır) veya None (dağıtım yapılmadı).
    """
    subjects = SentenceTree.subjects(tokens)
    predicate_entities = SentenceTree.predicate_entities(tokens)

    if len(subjects) < 2:
        return None

    if len(predicate_entities) != 1:
        return None

    # V11 BUGFIX: özneler ',' ile ayrılmış gerçek bir liste değilse
    # (yani tek bir bileşik isim öbeğinin içindeyse) dağıtma.
    if not subjects_form_comma_list(text, subjects):
        return None

    # İSTİSNA: kısıtlayıcı kapsam kelimesi varsa dağıtma.
    if contains_blocking_kapsam_word(tokens, text, kapsam_dict):
        return None

    common = predicate_entities[0]
    common_text = norm(common.get("text", ""))

    if not common_text:
        return None

    clean_common = common_text.rstrip(" .")

    # V13 EK DÜZELTME 16 (kullanıcının GERÇEK verisiyle bulundu - bkz.
    # SAHIP_YUKLEM_ONEKI'nin üzerindeki not): "sahip" ailesi kendi TEK
    # bir yargısı olan bağımsız bir yüklemdir, "var/yok/mevcut" gibi
    # birden fazla özneye DAĞITILABİLİR bir yüklem DEĞİLDİR. Gerçek
    # veride şu tür cümleler bu fonksiyonu yanlışlıkla tetikliyordu:
    #   "Oda, çamaşırlarınızı kurutabileceğiniz küçük bir balkona
    #    sahip köşe bir oda." -> subjects_form_comma_list "Oda" ve
    #    cümle sonundaki "oda" kelimesini (AYNI kelimenin farklı bir
    #    tekrarı, gerçek bir liste öğesi DEĞİL) virgülle ayrılmış
    #    sanıp ikisine de "sahip" yapıştırıyordu: "Oda sahip." /
    #    "oda sahip." (anlamsız tekrar, "küçük bir balkona" kayboluyor)
    #   "Otel, pitoresk Toros Dağları, çam ormanları ve kristal
    #    berraklığında denizle çevrili çok avantajlı bir konum
    #    sahip." -> "Toros Dağları"/"çam ormanları"/"deniz" gibi özne
    #    sözlüğünde bulunan, ama aslında "konum"u betimleyen bir
    #    yan tümcenin (" ... ile çevrili") İÇİNDE kalan kelimeler
    #    yanlışlıkla bağımsız birer özne sanılıp hepsine "sahip"
    #    yapıştırılıyordu: "Otel sahip." / "pitoresk Toros Dağları
    #    sahip." / "çam ormanları sahip." / "kristal berraklığında
    #    denizle sahip." gibi 4 ayrı anlamsız satır.
    # ÇÖZÜM: "sahip" tespit edilirse dağıtım HİÇ denenmiyor - sadece
    # cümledeki İLK (en soldaki, gerçek) özne alınıp TEK bir "ÖZNE
    # sahip." satırı üretiliyor; aradaki niteleyici/nesne öbeği
    # (ör. "küçük bir balkona", "avantajlı bir konum") olduğu gibi
    # atılıyor - kullanıcının tarif ettiği genel kural: "özne +
    # niteleme sıfatı + nitelenen + sahip/var/yok/harika/yüklem"
    # yapısında ortadaki sıfat+nitelenen öbeğini almamak, tek ve
    # temiz bir "özne yüklem." yargısı elde etmek için yeterlidir.
    if key(clean_common).startswith(SAHIP_YUKLEM_ONEKI):
        first_subject = sorted(subjects, key=lambda x: x["sira"])[0]
        subject_text = norm(first_subject.get("text", ""))

        if not subject_text:
            return None

        sentence = norm(f"{subject_text} {clean_common}.")

        return [sentence] if sentence else None

    # V13 EK DÜZELTME 17 (kullanıcının 3500+ satırlık verideki 203
    # bölünmüş cümlenin TAMAMI incelenerek bulundu - bkz. modül
    # başındaki tam açıklama): bu fonksiyon "2+ özne + TEK ortak
    # yüklem/varlık" varsayımıyla çalışıyor, ama gerçek veride ÇOK sık
    # görülen bir başka yapı var: virgül/'ve' ile bağlı, HER BİRİNİN
    # KENDİ ayrı yüklemi/sıfatı olan BAĞIMSIZ cümlecikler (ör. "Yataklar
    # çok rahattı, kahvaltı harikaydı ve personel çok cana yakın ve
    # yardımseverdi." - burada "rahattı"/"harikaydı"/"yardımseverdi"
    # HER BİRİ kendi öznesine ait AYRI bir yargı, "yakın" hepsine
    # paylaştırılacak ORTAK bir yüklem DEĞİL). subjects_form_comma_list
    # bu ayrımı YAPAMAZ (sadece virgül/bağlaç dizilimine bakar, cümle
    # içeriğine bakmaz) - bu yüzden fonksiyon "yakın"ı TÜM öznelere
    # (Yataklar/kahvaltı/personel) yanlışlıkla dağıtıp geri kalan
    # sıfatları (rahattı/harikaydı/yardımseverdi) sessizce ÇÖPE atıyor,
    # üstelik garip birleşik parçalar (ör. "çok rahattı kahvaltı
    # yakın.") üretiyordu.
    #
    # ÇÖZÜM: dağıtım yapılmadan önce, cümlede/parçada özneler VE ortak
    # yüklem DIŞINDA başka bir gerçek "içerik" tokenı (başka bir yuklem,
    # başka bir varlık, ya da is_gercek_sifat_token() testinden geçen
    # gerçek bir sıfat) kalıp kalmadığı kontrol ediliyor. Böyle bir
    # "sahipsiz" içerik kelimesi varsa, bu aslında her öznenin KENDİ
    # yargısı olduğunun işaretidir - dağıtım YAPILMIYOR, kod projedeki
    # yerleşik ilkeyi (bkz. V13 EK DÜZELTME 10: "içerik kaybı yerine
    # 'bölünmedi' tercih ediliyor") burada da uyguluyor: cümle güvenli
    # şekilde bölünmeden kalıyor. "bir"/"çok"/"iki" gibi küçük
    # "niteleyici" sayfasından gelen genel dolgu kelimeleri bu kontrolü
    # TETİKLEMİYOR (is_gercek_sifat_token onları eleyip False döner) -
    # ör. "Bir masa, iki sandalye ve bolca alan var." hâlâ doğru
    # dağıtılıyor, çünkü "bir"/"iki"/"bolca" gerçek birer sıfat değil.
    claimed_ids = {id(s) for s in subjects} | {id(common)}

    unclaimed_content = [
        t for t in tokens
        if id(t) not in claimed_ids
        and (
            t.get("tur") in ("yuklem", "varlik")
            or is_gercek_sifat_token(t)
        )
    ]

    if unclaimed_content:
        return None

    # V13 EK DÜZELTME 24: "UZAK ÖZNE + TEK ORTAK SON YÜKLEM, TAM
    # KUYRUKLA" - bkz. modül başındaki tam açıklama. Kullanıcının
    # gerçek örneği: "Ailemizin dört üyesinden üçü, Çin temalı bir
    # akşam yemeğinden sonra, ayrılışımızın sondan bir önceki gününde
    # yemek zehirlenmesi geçirdi (seyahat ishali değil)." cümlesinde
    # üç ayrı özne adayı ("aile", "akşam yemeği", "yemek") aynı
    # UZAKTAKİ tek yüklemi ("geçirdi") paylaşıyor.
    #
    # Yukarıdaki TÜM güvenlik kontrolleri (subjects_form_comma_list,
    # contains_blocking_kapsam_word, "sahip" istisnası, unclaimed_
    # content taraması) DEĞİŞMEDEN aynen çalışıyor - SADECE çıktı
    # metninin nasıl kurulduğu değişti:
    #
    #   ESKİ: her özneye SADECE ortak yüklemin kendi çıplak kelimesi
    #   ("geçirdi") yapıştırılıyordu - özne ile yüklem arasındaki,
    #   sözlükte ayrı sınıflandırılmamış kelimeler (ör. "zehirlenmesi")
    #   VE yüklemden SONRAKİ olası ek içerik (ör. "(seyahat ishali
    #   değil)") sessizce kayboluyordu.
    #
    #   YENİ: ortak yükleme EN YAKIN olan (en sağdaki) özne için,
    #   kendi başlangıcından cümle sonuna kadar olan ham metin OLDUĞU
    #   GİBİ alınıyor (böylece "zehirlenmesi" ve parantez içi korunuyor,
    #   kullanıcının tarifi: "özne yüklem arasını doğrudan al mantığı
    #   olmalı"). DAHA UZAKTAKİ her özne için ise SADECE o öznenin
    #   kendi eşleşen yüzey metni + ortak yüklemin kendi başlangıcından
    #   cümle sonuna kadar olan kuyruk (ör. "geçirdi (seyahat ishali
    #   değil).") birleştiriliyor - aradaki alakasız kelimeler (ör.
    #   "Çin temalı bir ... sonra") bu uzak özneler için metne DAHİL
    #   EDİLMİYOR (kullanıcının kendi örneği: "Aile geçirdi." /
    #   "Akşam yemeği geçirdi." / "Yemek zehirlenmesi geçirdi.").
    #
    # GÜVENLİK: bu değişiklik SADECE zaten bu fonksiyonun tetiklenmesine
    # izin veren (yukarıdaki TÜM kontrollerden geçmiş) cümleleri
    # etkiler. Kuyrukta özne-yüklem arasında/yüklemden sonra GERÇEKTEN
    # ekstra ham metin yoksa (ör. "Bir masa, iki sandalye ve bolca
    # alan var." gibi önceden doğrulanmış listelerde en yakın özne
    # yükleme bitişiktir ve yüklem zaten cümlenin son kelimesidir) yeni
    # ve eski davranış BAYT BAYT AYNI sonucu üretir - fark SADECE
    # gerçekten ekstra ham metin olduğunda ortaya çıkar.
    #
    # EK GÜVENLİK KONTROLÜ (regresyon testiyle bulundu): unclaimed_
    # content taraması SADECE yuklem/varlik/gerçek-sıfat tokenlarını
    # yakalıyor - sözlükte HİÇ karşılığı olmayan (bu yüzden hiçbir tur
    # etiketi almamış) ham kelimeleri YAKALAYAMAZ. Gerçek örnek: "...,
    # meyveler, hamur işleri ve hayatın diğer zevkleri - BU OTELDE
    # YOK." cümlesinde "hamur işleri"/"zevkleri" sözlükte hiç yok, ama
    # aralarında ',' VE 've' var - bunlar aslında AYRI (sadece
    # sözlükte bulunmayan) liste öğeleri, en yakın öznenin ("meyveler")
    # "yüklem arasını olduğu gibi al" mantığıyla yanlışlıkla yutulmaya
    # çalışıldı. Bu yüzden zenginleştirilmiş kuyruk SADECE en yakın
    # öznenin sonundan cümle sonuna kadar ',' veya bir bağlaç kelimesi
    # (ve/ama/fakat/...) YOKSA uygulanır; varsa GÜVENLİ tarafta kalınıp
    # TÜM özneler için eski ("çıplak ortak yüklem") davranışa dönülür.
    ordered_subjects = sorted(subjects, key=lambda x: x["start"])
    en_yakin_ozne = ordered_subjects[-1]

    kontrol_alani = text[en_yakin_ozne["end"]:]
    kontrol_kelimeleri = [clean_word(w) for w in kontrol_alani.split()]

    zenginlestirme_guvenli = (
        "," not in kontrol_alani
        and not any(
            key(w) in BAGLAC_SET
            for w in kontrol_kelimeleri
            if w
        )
    )

    kuyruk = norm(text[common["start"]:]) if zenginlestirme_guvenli else ""

    if kuyruk and not kuyruk.endswith((".", "!", "?")):
        kuyruk = kuyruk + "."

    outputs = []

    for subject in ordered_subjects:
        subject_text = norm(subject.get("text", ""))

        if not subject_text:
            continue

        if zenginlestirme_guvenli and subject is en_yakin_ozne:
            sentence = norm(text[subject["start"]:])

            if sentence and not sentence.endswith((".", "!", "?")):
                sentence = sentence + "."
        elif zenginlestirme_guvenli and kuyruk:
            sentence = norm(f"{subject_text} {kuyruk}")
        else:
            sentence = norm(f"{subject_text} {clean_common}.")

        if sentence:
            outputs.append(sentence)

    if len(outputs) >= 2:
        return outputs

    return None


# ============================================================
# V13 EK DÜZELTME 11: TEK ÖZNE + BİRDEN FAZLA YÜKLEM/NİTELEYİCİ
# ============================================================
#
# Bkz. modül başındaki "V13 EK DÜZELTME 11" bölümü için tam
# açıklama/örnekler. Kısaca: general_single_predicate_distribution
# (yukarıda) ve KURAL 2 (shared_predicate_split) hep "BİRDEN FAZLA
# ÖZNE + TEK ortak yüklem/varlık" yönünde çalışıyor. Bu fonksiyon
# TAM TERSİNİ ele alır: "TEK ÖZNE + BİRDEN FAZLA (zincirlenmiş)
# yüklem/niteleyici" -> her biri için özneyi tekrarlayan ayrı satır.
#
# Bu fonksiyon SADECE kendi içinde kullanılan, DAR KAPSAMLI iki
# yardımcı istisna içerir (yer bildiren -da/-de/-ta/-te ekli özne,
# ve "... sahip" yapısının datif nesnesi) - bunlar pipeline'ın başka
# HİÇBİR yerini etkilemez.

LOCATIVE_CASE_SUFFIXES = ("nda", "nde", "nta", "nte", "da", "de", "ta", "te")


def has_locative_suffix(word):
    """
    "odasında", "otelde", "balkonda" gibi bulunma hâli ekli
    kelimeleri yakalamak için KABA (ama dar kapsamda kullanılan,
    dolayısıyla riski sınırlı) bir sezgisel kural. Yanlış pozitif
    riskini azaltmak için en az 4 harfli kelimeler aranıyor.
    """
    w = key(word)

    if not w or len(w) < 4:
        return False

    return any(w.endswith(suf) for suf in LOCATIVE_CASE_SUFFIXES)


def is_sahip_object(token, tokens):
    """
    "geniş balkona sahip" gibi bir yapıda "balkona" (datif ekli
    nesne), hemen ardından "sahip" ailesinden bir kelime geldiği
    için ayrı bir ÖZNE sayılmamalı - "sahip" ile birlikte TEK bir
    yüklem öbeği oluşturur.
    """
    nxt = next_meaningful_token(tokens, token)

    if nxt is None:
        return False

    return key(nxt.get("text", "")).startswith(SAHIP_YUKLEM_ONEKI)


def _chain_gap_analysis(text, prev_item, item):
    """
    İki zincir öğesi arasında GERÇEK bir liste bağlacı (',' veya
    've'/'ile' gibi bir bağlaç kelimesi) var mı kontrol eder, ve
    varsa aradan (bağlaç/',' dışında) kalan "dolgu" metni (ör.
    "geniş balkona") döner.

    ÖNEMLİ (bilinen bir kod tabanı tuhaflığı - bkz. subjects_form_
    comma_list yorumu): word_spans() bir kelimeye bitişik gelen ','
    işaretini o kelimenin KENDİ span'ına (["end"]) dahil ediyor. Bu
    yüzden ',' aranırken NAR dar pencere (prev_item["end"] ->
    item["start"]) değil, GENİŞ pencere (prev_item["start"] ->
    item["start"]) kullanılıyor - aksi halde "büyük, lezzetli" gibi
    bitişik virgüllü örneklerde ',' hiç görülemiyordu.

    Dönüş: (bağlaç_bulundu: bool, dolgu_metin: str)
    Ne ',' ne bağlaç kelimesi bulunamazsa (False, "") döner.
    """
    wide = text[prev_item["start"]:item["start"]]
    has_comma = "," in wide

    narrow = text[prev_item["end"]:item["start"]]
    narrow_words = [clean_word(w) for w in narrow.split()]
    narrow_words = [w for w in narrow_words if w]

    has_baglac = bool(narrow_words) and key(narrow_words[0]) in BAGLAC_SET

    if not (has_comma or has_baglac):
        return False, ""

    filler_words = narrow_words[1:] if has_baglac else narrow_words

    return True, " ".join(filler_words)


def extract_single_subject_multi_predicate_judgments(text, tokens, kapsam_dict):
    _dbg = _debug_hedef_aktif(text)

    if _dbg:
        print("  [EK13] extract_single_subject_multi_predicate_judgments çağrıldı.")
        print("  [EK13] gelen tüm tokenlar:",
              [(t.get("text"), t.get("tur"), t.get("sira")) for t in tokens])

    all_subjects = SentenceTree.subjects(tokens)

    if not all_subjects:
        if _dbg:
            print("  [EK13] HİÇ özne yok -> None dönüyor.")
        return None

    effective_subjects = [
        s for s in all_subjects
        if not has_locative_suffix(s.get("text", ""))
        and not is_sahip_object(s, tokens)
    ] or all_subjects

    if _dbg:
        print("  [EK13] all_subjects:", [s.get("text") for s in all_subjects])
        print("  [EK13] effective_subjects (yer/sahip filtresinden sonra):",
              [s.get("text") for s in effective_subjects])

    if len(effective_subjects) != 1:
        if _dbg:
            print(f"  [EK13] effective_subjects sayısı {len(effective_subjects)} (1 olmalıydı) -> None dönüyor.")
        return None

    subject = effective_subjects[0]

    # V13 EK DÜZELTME 11 (devamı - kullanıcının gerçek sözlüğüyle
    # ortaya çıktı): "sahip" kelimesi kullanıcının sözlüğünde YUKLEM
    # değil VARLIK sayfasında duruyor. Ama "sahip" ("... sahip")
    # dilbilgisel olarak "var/yok" gibi GENEL bir varoluş kopülası
    # DEĞİL - kendi datif nesnesini taşıyan bağımsız bir yargı
    # oluşturuyor (ör. "geniş balkona sahip"). Bu yüzden "sahip"
    # ailesi, tur="varlik" olsa bile HER ZAMAN kendi zincir öğesi
    # sayılır - asla diğer tüm satırlara yapıştırılan "ortak ek"
    # (shared_suffix) rolüne girmez. Aksi halde "Odalar çok modern,
    # bakımlı ve geniş balkona sahip." gibi bir cümle yanlışlıkla
    # "Odalar çok modern sahip." / "Odalar bakımlı sahip." gibi
    # anlamsız satırlar üretiyordu.
    def _is_sahip_word(t):
        return key(t.get("text", "")).startswith(SAHIP_YUKLEM_ONEKI)

    # V13 EK DÜZELTME 17: "gerçek sıfat mı?" testi artık modül
    # seviyesindeki is_gercek_sifat_token() içinde tanımlı (bkz.
    # SAHIP_YUKLEM_ONEKI'nin hemen altındaki açıklama) - general_
    # single_predicate_distribution VE shared_predicate_split de aynı
    # testi paylaşıyor. Buradaki yerel isim (_is_gercek_sifat) aşağıdaki
    # tüm çağrı yerlerini değiştirmemek için bir takma ad olarak
    # tutuluyor.
    _is_gercek_sifat = is_gercek_sifat_token

    varlik_tokens = [
        t for t in tokens
        if t.get("tur") == "varlik" and not _is_sahip_word(t)
    ]

    if len(varlik_tokens) > 1:
        if _dbg:
            print(f"  [EK13] {len(varlik_tokens)} varlık kelimesi var (en fazla 1 olmalıydı) -> None dönüyor.")
        return None

    # V13 EK DÜZELTME 15 (kullanıcının gerçek verisiyle bulundu - "bir"
    # kelimesi eklenince "Odalar çok modern, bakımlı ve geniş bir
    # balkona sahip." cümlesi hiç bölünmüyordu): "sahip" ailesinin
    # datif nesnesini NİTELEYEN bir sıfat (ör. "geniş balkona sahip"
    # içindeki "geniş") ayrı, bağımsız bir zincir öğesi DEĞİLDİR -
    # "sahip" ile birlikte TEK bir yargı oluşturur ("geniş bir
    # balkona sahip" = "geniş bir balkonu var"). Böyle bir sıfat
    # chain_candidates'a bağımsız bir öğe olarak girerse, kendisiyle
    # "sahip" arasında (aralarında sadece "bir" ve datif nesne
    # olduğu için) hiçbir ',' ya da bağlaç bulunamaz ve kural
    # yanlışlıkla tamamen iptal olurdu (bkz. _chain_gap_analysis).
    # ÇÖZÜM: bir sıfattan başlayıp (araya sadece "bir" gibi gerçek
    # sıfat SAYILMAYAN niteleyiciler ve/veya zaten yer_bilgisi'ne
    # demote edilmiş datif nesne girmiş olsa da) ARADA VİRGÜL OLMADAN
    # bir "sahip" kelimesine ulaşılabiliyorsa, bu sıfat chain_
    # candidates'tan ÇIKARILIYOR - ham metindeki asıl hâliyle zaten
    # "sahip" öğesinin dolgu/önek metnine (own_texts) doğal olarak
    # dahil oluyor (bkz. _chain_gap_analysis'in filler mekanizması).
    def _is_sahip_modifier(t):
        if not _is_gercek_sifat(t):
            return False

        later = sorted(
            (o for o in tokens if o["sira"] > t["sira"]),
            key=lambda o: o["sira"],
        )

        for other in later:
            other_tur = other.get("tur")
            if other_tur == "yer_bilgisi":
                continue
            if other_tur == "niteleyici" and not _is_gercek_sifat(other):
                continue
            if key(other.get("text", "")).startswith(SAHIP_YUKLEM_ONEKI):
                between = text[t["end"]:other["start"]]
                return "," not in between
            return False

        return False

    chain_candidates = [
        t for t in tokens
        if t.get("tur") == "yuklem"
        or (_is_gercek_sifat(t) and not _is_sahip_modifier(t))
        or (t.get("tur") == "varlik" and _is_sahip_word(t))
    ]

    if _dbg:
        elenen_niteleyiciler = [
            t.get("text") for t in tokens
            if t.get("tur") == "niteleyici" and not _is_gercek_sifat(t)
        ]
        sahip_niteleyenler = [
            t.get("text") for t in tokens
            if _is_gercek_sifat(t) and _is_sahip_modifier(t)
        ]
        print("  [EK13] varlik_tokens (ortak ek adayı):", [t.get("text") for t in varlik_tokens])
        print("  [EK13] chain_candidates (zincir adayları):",
              [(t.get("text"), t.get("tur")) for t in chain_candidates])
        print("  [EK13] 'gerçek sıfat' sayılmayıp zincirden ELENEN niteleyiciler:", elenen_niteleyiciler)
        print("  [EK15] 'sahip' nesnesini niteleyip zincirden ÇIKARILAN sıfatlar:", sahip_niteleyenler)

    if len(chain_candidates) < 2:
        if _dbg:
            print(f"  [EK13] chain_candidates sayısı {len(chain_candidates)} (en az 2 olmalıydı) -> None dönüyor.")
        return None

    if contains_blocking_kapsam_word(tokens, text, kapsam_dict):
        if _dbg:
            print("  [EK13] kısıtlayıcı kapsam kelimesi bulundu -> None dönüyor.")
        return None

    ordered = sorted(chain_candidates, key=lambda x: x["sira"])

    all_before = all(t["sira"] < subject["sira"] for t in ordered)
    all_after = all(t["sira"] > subject["sira"] for t in ordered)

    if _dbg:
        print(f"  [EK13] subject={subject.get('text')!r} sira={subject.get('sira')} | ordered={[(t.get('text'), t.get('sira')) for t in ordered]} | all_before={all_before} all_after={all_after}")

    if not (all_before or all_after):
        if _dbg:
            print("  [EK13] zincir öğeleri öznenin İKİ tarafına dağılmış (hepsi aynı tarafta olmalıydı) -> None dönüyor.")
        return None

    ignored_ids = {id(s) for s in all_subjects if s is not subject}
    exclude_ids = {id(t) for t in ordered} | {id(subject)} | ignored_ids

    if len(varlik_tokens) == 1:
        exclude_ids.add(id(varlik_tokens[0]))

    # NOT: bağlaç ('ve'/'ile') tokenları ve V13 EK DÜZELTME 11'in
    # kendi demote ettiği "yer_bilgisi" tokenları (ör. "balkona" ->
    # "geniş balkona sahip" içindeki datif nesne) burada "yabancı/
    # şüpheli" SAYILMAZ - bunlar zaten ya beklenen zincir ayracı ya
    # da bilerek yok sayılan, ham metin yoluyla ilgili öğeye dahil
    # edilecek dolgu kelimeleridir.
    #
    # V13 EK DÜZELTME 14: Üçüncü bir "aslında yabancı sayılmaz" kategorisi
    # daha var - "niteleyici" sayfasındaki GENEL nicelik/yoğunluk
    # kelimeleri ("çok", "iki", "bir" gibi - _is_gercek_sifat() bunları
    # ELER, çünkü "sifat" sayfasından gelmiyorlar). Gerçek veride:
    # "...çok küçük ve kalitesiz iki tek kişilik yatak vardı." cümlesinde
    # "iki" kelimesi zincir öğesi ("kalitesiz") ile özne ("yatak") arasında
    # kalıyor. Bu kelime zincire KATILMASA da (chain_candidates'tan
    # elendi), metinde öznenin hemen yanında durmasına rağmen cümleyi
    # "şüpheli/bozuk" hâle getirmiyor - sadece bir nicelik belirteci.
    # Bu yüzden burada da "baglac"/"yer_bilgisi" ile AYNI şekilde
    # yok sayılması gerekiyor; aksi hâlde chain_candidates filtresi
    # doğru çalışsa bile bu fonksiyon yanlışlıkla None döndürüp kuralı
    # iptal ediyordu.
    #
    # V13 EK DÜZELTME 15: Dördüncü bir kategori - _is_sahip_modifier()
    # tarafından chain_candidates'tan ÇIKARILAN, "sahip" nesnesini
    # niteleyen gerçek sıfatlar (ör. "geniş balkona sahip" içindeki
    # "geniş") de burada "yabancı" SAYILMAZ; bunlar da zaten "sahip"
    # öğesinin kendi dolgu/önek metnine ham metin yoluyla dahil olacak.
    def other_token_in_range(a, b):
        return any(
            a <= t["start"] < b
            for t in tokens
            if id(t) not in exclude_ids
            and t.get("tur") not in ("baglac", "yer_bilgisi")
            and not (t.get("tur") == "niteleyici" and not _is_gercek_sifat(t))
            and not (_is_gercek_sifat(t) and _is_sahip_modifier(t))
        )

    own_texts = {}
    prev_item = None
    prev_end = None

    for item in ordered:
        item_text = norm(item.get("text", ""))

        if prev_item is not None:
            if other_token_in_range(prev_end, item["start"]):
                if _dbg:
                    print(f"  [EK13] {prev_item.get('text')!r} ile {item.get('text')!r} arasında yabancı bir token var -> None dönüyor.")
                return None

            has_connector, filler = _chain_gap_analysis(text, prev_item, item)

            if not has_connector:
                if _dbg:
                    print(f"  [EK13] {prev_item.get('text')!r} ile {item.get('text')!r} arasında ',' ya da bağlaç YOK (ara metin: {text[prev_item['end']:item['start']]!r}) -> None dönüyor.")
                return None

            if filler and len(filler.split()) > 4:
                if _dbg:
                    print(f"  [EK13] {prev_item.get('text')!r} ile {item.get('text')!r} arasındaki dolgu çok uzun ({filler!r}) -> None dönüyor.")
                return None

            own_texts[id(item)] = (
                norm(f"{filler} {item_text}") if filler else item_text
            )
        else:
            own_texts[id(item)] = item_text

        prev_item = item
        prev_end = item["end"]

    if all_before:
        edge_start, edge_end = ordered[-1]["end"], subject["start"]
    else:
        edge_start, edge_end = subject["end"], ordered[0]["start"]

    if other_token_in_range(edge_start, edge_end):
        if _dbg:
            print(f"  [EK13] zincir-özne kenar boşluğunda ({text[edge_start:edge_end]!r}) yabancı bir token var -> None dönüyor.")
        return None

    edge_gap = text[edge_start:edge_end]
    edge_words = [w for w in (clean_word(w) for w in edge_gap.split()) if w]

    if len(edge_words) > 4:
        if _dbg:
            print(f"  [EK13] zincir-özne kenar boşluğu çok uzun ({edge_gap!r}) -> None dönüyor.")
        return None

    if all_after and edge_words:
        # Özne ile zincirin İLK öğesi arasındaki kelimeler (ör. "çok")
        # ilk öğenin kendi pekiştirici/niteleyicisi sayılır.
        first_id = id(ordered[0])
        own_texts[first_id] = norm(
            f"{' '.join(edge_words)} {own_texts[first_id]}"
        )
    # all_before durumunda kenar boşluğu (ör. "iki tek kişilik")
    # bilinçli olarak ATLANIR - bkz. modül başındaki açıklama.

    subject_text = norm(subject.get("text", "")) or surface_text(text, subject)

    if not subject_text:
        return None

    shared_suffix = ""

    if len(varlik_tokens) == 1:
        shared_suffix = norm(varlik_tokens[0].get("text", "")).rstrip(" .,")

    outputs = []

    for item in ordered:
        item_text = own_texts.get(id(item), "").rstrip(" .,")

        if not item_text:
            continue

        if all_before:
            parts = [item_text, subject_text]
        else:
            parts = [subject_text, item_text]

        if shared_suffix:
            parts.append(shared_suffix)

        sentence = norm(" ".join(parts) + ".")

        if sentence:
            outputs.append(sentence)

    if _dbg:
        print("  [EK13] ÜRETİLEN SATIRLAR:", outputs)

    if len(outputs) >= 2:
        return outputs

    if _dbg:
        print("  [EK13] 2'den az satır üretildi -> None dönüyor.")

    return None


# ============================================================
# İKİ BAĞIMSIZ TARAF
# ============================================================

def independent_split(
    text,
    left_tokens,
    right_tokens,
    conjunction
):
    left_subjects = SentenceTree.subjects(
        left_tokens
    )

    right_subjects = SentenceTree.subjects(
        right_tokens
    )

    left_complete = (
        bool(left_subjects)
        and SentenceTree.has_predicate_entity(
            left_tokens
        )
    )

    right_complete = (
        bool(right_subjects)
        and SentenceTree.has_predicate_entity(
            right_tokens
        )
    )

    if not (
        left_complete
        and right_complete
    ):
        return None

    left = raw_left(
        text,
        conjunction
    )

    right = raw_right(
        text,
        conjunction
    )

    if not left or not right:
        return None

    return [
        left,
        right,
    ]


# ============================================================
# V11 EKLEME: VİRGÜL, KURAL 1'İN EŞDEĞERİ OLARAK
# ============================================================
#
# Kullanıcı kuralı (kelimesi kelimesine):
#   "ve ile , türkçede iki ayrı cümleyi birleştiren bir görevi de
#    var. yani ve'de nasıl iki tarafta da özne ve yüklem varsa,
#    ,'de de varsa ayrılmalı."
#
# independent_split() zaten KURAL 1'i (bağlaç için) uyguluyordu.
# Bu yeni katman AYNI mantığı ',' pozisyonları için de çalıştırır:
# solda özne+PE VE sağda özne+PE tam yapı varsa, ',' noktasından
# ikiye böler.

def find_comma_positions(text):
    return [
        m.start()
        for m in re.finditer(",", text)
    ]


def tokens_before_char(tokens, pos):
    # pos + 1: ',' çoğunlukla kendinden önceki kelimeye bitişik gelir
    # (ör. "kirli,"). O kelimenin tokenı [start, end) aralığında
    # end == pos + 1 olur ve bu kelime ',' nin SOLU sayılmalıdır.
    return [
        x for x in tokens
        if x["end"] <= pos + 1
    ]


def tokens_after_char(tokens, pos):
    return [
        x for x in tokens
        if x["start"] > pos
    ]


def raw_left_char(text, pos):
    return norm(text[:pos])


def raw_right_char(text, pos):
    return norm(text[pos + 1:])


# ============================================================
# V13 EKLEME: "BUNLARIN/ONLARIN" GİBİ GÖNDERMELİ ZAMİRLERİ
# ÖNCEKİ ÖZNELERİN YERİNE KOYMA
# ============================================================
#
# Kullanıcı kuralı (kelimesi kelimesine):
#   "bu 'bunların' gibi kelimeler öndeki özneleri nitelemektedir.
#    bundan dolayı 'bunların' kelimesi kaldırılarak özne konulacak
#    ve cümlenin gerisi aynen kalacak."
#
# Örnek (kullanıcı verisi):
#   "Duvarlarda yaklaşık bir düzine priz ve anahtar var, bunların
#    yarısı çalışmıyor."
#   Kullanıcının onayladığı NİHAİ çıktı (4 satır - "daha az personel
#   ve tabak var" örneğindeki gibi sol taraf da dağıtılıyor):
#     "Duvarlarda yaklaşık bir düzine priz var."
#     "Duvarlarda yaklaşık bir düzine anahtar var."
#     "priz yarısı çalışmıyor."
#     "anahtar yarısı çalışmıyor."
#
# NEDEN AYRI/ERKEN BİR KURAL GEREKTİ: bu virgülü mevcut bağlaç
# döngüsüne (KURAL 0/1/2) bırakırsak, "priz ve anahtar" arasındaki
# "ve" KURAL 2'yi tetikliyor ve latest_predicate_entity, virgülün
# FARKINA VARMADAN sağdaki EN SONraki yüklemi ("çalışmıyor") ortak
# yüklem sanıp "var"ın yerine yanlışlıkla onu alıyor, ayrıca virgülden
# sonraki "bunların yarısı çalışmıyor" kısmı da tamamen KAYBOLUYORDU.
# Bu yüzden bu örüntü (virgül + hemen ardından göndermeli zamir + PE)
# bağlaç döngüsünden ÖNCE, ayrı ve öncelikli olarak kontrol ediliyor.

# V13 EK DÜZELTME: "hepsi" de eklendi.
#
# Kullanıcı verisiyle bulunan örnek: "Banyoda şampuanlar, duş
# jelleri, saç kremi, kalıp sabun ve duş başlıkları vardı ve hepsi
# yenilenmişti." - buradaki "hepsi" de tıpkı "bunların/onların" gibi
# öndeki özneleri (şampuanlar, duş jelleri, ...) göndermeli olarak
# nitelemektedir; farkı ',' değil 've' ile bağlanmış olmasıdır. Bu
# yüzden aşağıda hem ',' hem 've' (bağlaç) sınırlarını tarayan ORTAK
# bir çekirdek fonksiyon (_referential_split_core) kullanılıyor.
REFERENTIAL_PRONOUNS = {"bunların", "onların", "hepsi"}


def find_referential_pronoun_spans(text):
    spans = []

    for m in word_spans(text):
        w = clean_word(m.group(0))

        if not w:
            continue

        if key(w) in REFERENTIAL_PRONOUNS:
            spans.append(
                {"start": m.start(), "end": m.end()}
            )

    return spans


def _referential_split_core(
    text,
    tokens,
    left_text_raw,
    right_text_raw,
    left_tokens,
    right_tokens,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler,
    kapsam_dict
):
    """
    Bir sınır noktasının (',' ya da bir bağlaç) SOLUNDA ve SAĞINDA
    ham metin/token listesi verildiğinde, sağda göndermeli bir zamir
    ("bunların"/"onların"/"hepsi") + yüklem/varlık VE solda en az bir
    özne varsa, dağıtılmış sonucu üretir. Yoksa None döner.

    Hem find_referential_comma_split hem find_referential_conjunction_
    split tarafından ortak çekirdek olarak kullanılır.

    V13 EK DÜZELTME ("hepsi" eklenince bulundu): zamir sınır
    noktasının (',' ya da bağlaç) HEMEN sağında olmalı - sağ ham
    metnin İLK kelimesi olmalı. Aksi halde "... vardı ve hepsi
    yenilenmişti." gibi bir cümlede, "hepsi" aslında çok daha SONRA
    (başka bir bağlaçtan/virgülden sonra) geçtiği halde, ondan önceki
    ALAKASIZ bir virgül/bağlaç da (right_text_raw'ın İÇİNDE bir yerde
    "hepsi" geçtiği için) yanlışlıkla eşleşiyordu - bu da tamamen
    ilgisiz bir önceki cümle parçasını (ör. "kalıp sabun ve duş
    başlıkları vardı") zamirin kendi yüklemine ("yenilenmişti")
    yapıştırıyordu.
    """
    pronoun_spans = [
        s for s in find_referential_pronoun_spans(right_text_raw)
        if s["start"] == 0
    ]

    if not pronoun_spans:
        return None

    if not SentenceTree.has_predicate_entity(right_tokens):
        return None

    left_subjects = SentenceTree.subjects(left_tokens)

    if not left_subjects:
        return None

    if not left_text_raw:
        return None

    left_blocks, _, _ = process_conjunction(
        left_text_raw,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    ordered_left_subjects = sorted(
        left_subjects,
        key=lambda t: t["sira"]
    )

    right_outputs = []

    for subject in ordered_left_subjects:

        subject_text = norm(subject.get("text", ""))

        if not subject_text:
            continue

        replaced = right_text_raw

        for span in sorted(
            pronoun_spans,
            key=lambda s: s["start"],
            reverse=True
        ):
            replaced = (
                replaced[:span["start"]]
                + subject_text
                + replaced[span["end"]:]
            )

        replaced = norm(replaced)

        if replaced:
            right_outputs.append(replaced)

    if not right_outputs:
        return None

    result = [
        b for b in left_blocks if norm(b)
    ] + right_outputs

    return result if result else None


def find_referential_comma_split(
    text,
    tokens,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler,
    kapsam_dict
):
    """
    ',' pozisyonlarını sağdan sola tarar. Virgülün SAĞINDA bir
    göndermeli zamir ("bunların"/"onların"/"hepsi") VE bir yüklem/
    varlık varsa, virgülün SOLUNDAKİ özneleri bulur:
      - Sol taraf normal şekilde (recursive process_conjunction ile)
        işlenir - böylece "priz ve anahtar var" kendi başına zaten
        var olan KURAL 2 mantığıyla "priz var." / "anahtar var." diye
        ayrılır (bkz. "daha az personel ve tabak var" emsali).
      - Sağ taraftaki zamir, SOL taraftaki HER ÖZNE için AYRI AYRI o
        öznenin metniyle değiştirilir (dağıtım) - "priz yarısı
        çalışmıyor." / "anahtar yarısı çalışmıyor." gibi.

    Dönüş: liste (sol bloklar + sağ dağıtılmış bloklar) veya None.
    """
    for pos in sorted(find_comma_positions(text), reverse=True):

        result = _referential_split_core(
            text,
            tokens,
            raw_left_char(text, pos),
            raw_right_char(text, pos),
            tokens_before_char(tokens, pos),
            tokens_after_char(tokens, pos),
            lemma_cache,
            dictionaries,
            package_dictionaries,
            niteleyiciler,
            kapsam_dict
        )

        if result:
            return result

    return None


def find_referential_conjunction_split(
    text,
    tokens,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler,
    kapsam_dict
):
    """
    V13 EK DÜZELTME: find_referential_comma_split'in 've' (bağlaç)
    sürümü. "hepsi" gibi bir zamir her zaman ',' ardından gelmeyebilir
    - ör. "... vardı VE hepsi yenilenmişti." Burada zamirin hemen
    solundaki bağlaç sınır noktası olarak kullanılır. En SAĞDAKİ
    (metinde en son geçen) bağlaçtan başlanarak sola doğru taranır,
    böylece zamire en yakın/en anlamlı bağlaç önce denenmiş olur.
    """
    conjunctions = sorted(
        (t for t in tokens if t.get("tur") == "baglac"),
        key=lambda t: t["sira"],
        reverse=True
    )

    for conjunction in conjunctions:

        result = _referential_split_core(
            text,
            tokens,
            raw_left(text, conjunction),
            raw_right(text, conjunction),
            [t for t in tokens if t["sira"] < conjunction["sira"]],
            [t for t in tokens if t["sira"] > conjunction["sira"]],
            lemma_cache,
            dictionaries,
            package_dictionaries,
            niteleyiciler,
            kapsam_dict
        )

        if result:
            return result

    return None


def comma_independent_split(
    text,
    tokens,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler,
    kapsam_dict
):
    """
    ',' pozisyonlarını sağdan sola tarar (bağlaçlarla aynı öncelik
    sırası). İlk uygun pozisyonda (solda özne+PE VE sağda özne+PE
    tam yapı) metni ikiye böler ve HER İKİ parçayı da tekrar
    process_conjunction'dan geçirir - böylece zincirleme virgül/
    bağlaç durumları (ör. "A var, B var ve C var") da yakalanır.

    Dönüş: liste (2+ blok) veya None (uygun virgül bulunamadı).
    """
    for pos in sorted(find_comma_positions(text), reverse=True):

        left_tokens = tokens_before_char(tokens, pos)
        right_tokens = tokens_after_char(tokens, pos)

        left_subjects = SentenceTree.subjects(left_tokens)
        right_subjects = SentenceTree.subjects(right_tokens)

        left_complete = (
            bool(left_subjects)
            and SentenceTree.has_predicate_entity(left_tokens)
        )

        right_complete = (
            bool(right_subjects)
            and SentenceTree.has_predicate_entity(right_tokens)
        )

        if not (left_complete and right_complete):
            continue

        left_text = raw_left_char(text, pos)
        right_text = raw_right_char(text, pos)

        if not left_text or not right_text:
            continue

        left_blocks, _, _ = process_conjunction(
            left_text,
            lemma_cache,
            dictionaries,
            package_dictionaries,
            niteleyiciler,
            kapsam_dict
        )

        right_blocks, _, _ = process_conjunction(
            right_text,
            lemma_cache,
            dictionaries,
            package_dictionaries,
            niteleyiciler,
            kapsam_dict
        )

        result = [
            x for x in (left_blocks + right_blocks)
            if norm(x)
        ]

        if result:
            return result

    return None


# ============================================================
# V12 EKLEME: "ÖZNE SIFAT." YARGISINI AYIKLAMA
# ============================================================
#
# demote_attributive_yuklem_tokens() bir yüklem/varlık kelimesini
# ("kirli" gibi) hemen ardından özne geldiği için sıfata çevirdiyse,
# bu bilgiyi kaybetmeden ayrı bir yargı cümlesi olarak çıkarıyoruz:
# "kirli ayna" -> "ayna kirli."
#
# Örnek (kullanıcı verisi):
#   "... ve aynı kirli ayna, bir puf ve yıpranmış, lekeli bir
#    kanepe vardı."
#   -> "ayna kirli." (ayrı yargı)
#   -> "kirli" kelimesi ana metinden çıkarılır, geri kalan METIN
#      BÜTÜNSEL kalır ve normal akışa (KURAL 0/1/2, virgül, genel
#      dağıtım) oradan devam edilir (bkz. remove_token_spans).

def extract_attributive_predicate_judgments(tokens):
    results = []

    for tok in tokens:
        if not tok.get("demoted_attributive"):
            continue

        nxt = next_meaningful_token(tokens, tok)

        if nxt is None or nxt.get("tur") != "ozne":
            continue

        subject_text = norm(nxt.get("text", ""))
        adj_text = norm(tok.get("text", "")).rstrip(" .,")

        if not subject_text or not adj_text:
            continue

        sentence = norm(f"{subject_text} {adj_text}.")

        if sentence:
            results.append(sentence)

    return results


def remove_token_spans(text, tokens_to_remove):
    if not tokens_to_remove:
        return text

    spans = sorted(
        ((t["start"], t["end"]) for t in tokens_to_remove),
        reverse=True
    )

    result = text

    for start, end in spans:
        result = result[:start] + result[end:]

    return norm(result)


# V13 EK DÜZELTME 21: BAŞTAKİ "... OLDUĞU/OLDUĞUMUZ ... İÇİN," NEDEN
# CÜMLECİĞİNİN KIRPILMASI
# ------------------------------------------------------------------
# KULLANICI TALEBİ: "5 kişilik bir aile olduğumuz ve birbirine bağlı
# 2 odaya ihtiyacımız olduğu için, bu odalar sadece zemin katta
# mevcuttu ve gerçek bir manzarası yoktu." gibi cümlelerde, "aile"
# artık özne olarak tanındığı için (kullanıcı kendi sözlüğüne ekledi),
# nedeni açıklayan baştaki yan cümlecik ana cümleyle karışıp "5
# kişilik bir aile mevcuttu." gibi anlamsız satırlar üretiyordu. Bu,
# V13 EK DÜZELTME 12'nin modül başında "AÇIK SINIR" olarak bıraktığı
# ("içinli amaç cümleciğinin kırpılması ... bu turda YAPILMADI")
# eksikliğin tam olarak kendisi - "aile" eklenene kadar pratikte hiç
# görünmüyordu, kullanıcı bu turda bunu düzeltmemizi istedi.
#
# KAPSAM (bilinçli olarak DAR tutuldu): SADECE cümlenin/parçanın EN
# BAŞINDAN başlayıp, "... [fiil kökü]-diği/-dığı/-duğu/-düğü[iyelik
# eki] için," ile biten (yani klasik Türkçe NEDEN bildiren "-DIK
# için" yapısıyla kurulmuş ve hemen ardından ',' gelen) bir yan
# cümlecik kırpılıyor. "Bunun için", "senin için", "tatil için" gibi
# NEDEN bildirmeyen sıradan "için" kullanımları bu düzenli ifadeyle
# EŞLEŞMEZ (çünkü hemen önce -diği/-dığı/-duğu/-düğü ekli bir kelime
# ARANIYOR) - bu yüzden yanlış pozitif riski düşük. Cümle ORTASINDAKİ
# "için" yan cümlecikleri (bu turun kapsamı dışında) KIRPILMIYOR.
#
# NEREDE UYGULANIYOR: hem v9_process_sentence_sequence'ın her cümle
# parçasını işlemeye başladığı yerde (kapsam hafızası için topladığı
# özneler de doğru olsun diye) hem de process_conjunction'ın kendi
# başında (bu fonksiyon başka yerden - ör. harness'lardan - doğrudan
# çağrıldığında da aynı temizlik uygulansın diye). İkinci çağrı,
# metin zaten kırpılmışsa bir şey yapmaz (aynı desen bir daha
# eşleşmez).
#
# DOĞRULAMA: harness_ek21_neden_icin.py.
NEDEN_ICIN_DESENI = re.compile(
    r'^(.{0,300}?[dt][iıuü]ğ[iıuü][a-zA-ZçğıöşüÇĞİÖŞÜ]*\s+için)\s*,\s*(.+)$'
)


def strip_leading_neden_icin_clause(text):
    """
    Bkz. yukarıdaki V13 EK DÜZELTME 21 açıklaması. Eşleşme yoksa ya da
    kırpma sonrası anlamlı bir şey kalmıyorsa metni OLDUĞU GİBİ
    döndürür (güvenli tarafta kalınır).

    DÖNÜŞ: (yeni_metin, kırpılan_parça_veya_None)
    """
    match = NEDEN_ICIN_DESENI.match(text)

    if not match:
        return text, None

    kirpilan = norm(match.group(1))
    kalan = norm(match.group(2))

    if not kalan:
        return text, None

    return kalan, kirpilan


# V13 EK DÜZELTME 23: CÜMLE ORTASINDAKİ "..., ANCAK/AMA/FAKAT ...
# İÇİN[,] ..." YAPISININ İKİYE BÖLÜNMESİ
# ------------------------------------------------------------------
# KULLANICI TALEBİ: "Mükemmel soğutuyordu, ancak ayarlanabilir hava
# akışı olmadığı için oldukça gürültülüydü." gibi bir cümlede, "ancak
# ayarlanabilir hava akışı olmadığı için" ORTADAKİ bir istisna/neden
# cümleciği - EK21 bunu YAKALAMIYOR çünkü EK21 SADECE cümlenin EN
# BAŞINDAKİ böyle bir yapıyı arıyor. Kullanıcı bu cümlenin "Mükemmel
# soğutuyordu." / "Oldukça gürültülüydü." şeklinde İKİ AYRI yargıya
# bölünmesini, aradaki cümleciğin düşürülmesinde sakınca olmadığını
# belirtti.
#
# NEDEN AYRI BİR MEKANİZMA (EK21'in basit bir genişletmesi DEĞİL):
# Bu cümlenin iki tarafında da (ne "Mükemmel soğutuyordu" ne de
# "oldukça gürültülüydü") bir ÖZNE yok - ikisi de öznesiz, kendi
# başına tam birer yargı. Mevcut ikiye bölme kuralları (KURAL 1 /
# virgul_iki_tarafta_tam_yapi) HER İKİ TARAFTA DA özne+yüklem/varlık
# şartı arıyor, bu yüzden bu cümlede hiçbiri tetiklenmiyor - aradaki
# cümlecik düşürülse bile normal kurallar bunu ikiye bölmez. Bu yüzden
# bu türetme SADECE "ancak/ama/fakat ... için" ile bir aradaki
# cümleciği bilerek düşürdüğümüz an, doğrudan iki tarafı da ayrı birer
# yargı olarak (özne şartı ARANMADAN) döndürüyor - genel bir "öznesiz
# virgüllü cümleleri böl" kuralı DEĞİL, sadece bu spesifik düşürme
# işleminin doğal bir sonucu.
#
# KAPSAM: SADECE "ancak/ama/fakat" ile başlayan, klasik "-DIK için"
# NEDEN yapısıyla kurulmuş bir ara cümlecik. "için"den hemen sonra
# gelen ',' isteğe bağlı (bazı gerçek örneklerde var, bazılarında yok).
# Her iki tarafın metni de RECURSIVE olarak process_conjunction'a
# tekrar verilir - böylece kendileri de ayrıca bölünmesi gereken
# karmaşık cümleler olsalar bile doğru işlenir.
#
# DOĞRULAMA: harness_ek22_ek23_verify.py.
ORTADA_ANCAK_NEDEN_ICIN_DESENI = re.compile(
    r'^(.*?),\s*(?:ancak|ama|fakat)\s+.{0,300}?'
    r'[dt][iıuü]ğ[iıuü][a-zA-ZçğıöşüÇĞİÖŞÜ]*\s+için\s*,?\s*(.+)$'
)


def split_ortada_ancak_neden_icin(text):
    """
    Bkz. yukarıdaki V13 EK DÜZELTME 23 açıklaması. Eşleşme yoksa None
    döner. Eşleşirse (sol_yargi, sag_yargi) döner - sol_yargi'nın
    sonuna gerekiyorsa '.' eklenir, sag_yargi olduğu gibi bırakılır
    (zaten kendi noktalamasını taşıyor).
    """
    match = ORTADA_ANCAK_NEDEN_ICIN_DESENI.match(text)

    if not match:
        return None

    sol = norm(match.group(1))
    sag = norm(match.group(2))

    if not sol or not sag:
        return None

    if not sol.endswith((".", "!", "?")):
        sol = sol + "."

    return sol, sag


# ============================================================
# BAĞLAÇ İŞLEMİ
# ============================================================
#
# V12 EKLEME: process_conjunction artık ince bir SARMALAYICI
# (wrapper). Asıl iş _process_conjunction_core'da yapılıyor.
# Sarmalayıcının tek işi: "kirli ayna" gibi sıfata çevrilmiş
# (demoted_attributive) kelimeleri tespit edip önce "ÖZNE SIFAT."
# yargısı olarak ayırmak, metni temizlemek, sonra çekirdeğe
# devretmek ve sonuçları birleştirmek. Bu sayede iç içe (recursive)
# process_conjunction çağrılarının HER SEVİYESİNDE aynı temizlik
# otomatik olarak uygulanır.

def process_conjunction(
    text,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler=None,
    kapsam_dict=None
):
    text = norm(text)

    if not text:
        return [""], [], ""

    # V13 EK DÜZELTME 21: bkz. yukarıdaki strip_leading_neden_icin_
    # clause açıklaması - baştaki "... olduğu/olduğumuz ... için,"
    # neden cümleciği varsa kırpılır, geri kalan metin normal şekilde
    # işlenir.
    _debug_bu_cumle = _debug_hedef_aktif(text)
    text, _kirpilan_neden = strip_leading_neden_icin_clause(text)

    if _debug_bu_cumle and _kirpilan_neden:
        print(f"  [EK21] Baştaki neden cümleciği kırpıldı: {_kirpilan_neden!r}")
        print(f"  [EK21] Kalan metin: {text!r}")

    # V13 EK DÜZELTME 23: bkz. yukarıdaki split_ortada_ancak_neden_
    # icin açıklaması - "..., ancak/ama/fakat ...-diği için ..." ortada
    # geçiyorsa, iki tarafı ayrı birer yargı olarak recursive işleyip
    # doğrudan döndürüyoruz (normal özne-gerektiren bölme kuralları bu
    # örüntüyü yakalayamaz, çünkü iki tarafta da özne yok).
    _orta_sonuc = split_ortada_ancak_neden_icin(text)

    if _orta_sonuc:
        sol, sag = _orta_sonuc

        if _debug_bu_cumle:
            print(f"  [EK23] Ortadaki 'ancak/ama/fakat ... için' cümleciği bölündü.")
            print(f"  [EK23] SOL: {sol!r}")
            print(f"  [EK23] SAĞ: {sag!r}")

        sol_blocks, _, _ = process_conjunction(
            sol, lemma_cache, dictionaries, package_dictionaries,
            niteleyiciler, kapsam_dict
        )
        sag_blocks, _, _ = process_conjunction(
            sag, lemma_cache, dictionaries, package_dictionaries,
            niteleyiciler, kapsam_dict
        )

        combined = [b for b in sol_blocks if norm(b)] + [b for b in sag_blocks if norm(b)]

        return combined, [], "ortada_ancak_neden_icin_boldu"

    tokens = scan_sentence(
        text,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    # V13 EKLEME: ',' hemen ardından "bunların/onların" gibi
    # göndermeli bir zamir + yüklem/varlık varsa, bunu bağlaç
    # döngüsünden ÖNCE ve ayrı olarak ele al (bkz. yukarıdaki
    # find_referential_comma_split açıklaması - aksi halde KURAL 2
    # bu virgülü fark etmeden yanlış PE'yi yakalıyor ve virgülden
    # sonraki kısım tamamen kayboluyordu).
    referential_result = find_referential_comma_split(
        text,
        tokens,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    if referential_result:
        return referential_result, tokens, "gonderimli_zamir_boldu"

    # V13 EK DÜZELTME: "hepsi" gibi bir zamir ',' değil 've' ile
    # bağlanmış olabilir (ör. "... vardı ve hepsi yenilenmişti.").
    # Yukarıdaki ',' taraması bir şey bulamadıysa, aynı mantığı 've'
    # (bağlaç) sınırları için de dene.
    referential_conjunction_result = find_referential_conjunction_split(
        text,
        tokens,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    if referential_conjunction_result:
        return (
            referential_conjunction_result,
            tokens,
            "gonderimli_zamir_boldu"
        )

    # V12 EKLEME: "kirli ayna" gibi sıfata çevrilmiş (demoted_
    # attributive) kelimeler varsa, önce onları ayrı "ÖZNE SIFAT."
    # yargılarına çıkar, sonra bu kelimeleri metinden çıkarıp geri
    # kalanı YENİDEN tara (pozisyonlar kaydığı için tokens'ı da
    # yeniden hesaplamak gerekiyor). Böylece KURAL 0/1/2, virgül ve
    # genel dağıtım hep TEMİZLENMİŞ metin üzerinde çalışır.
    attributive_judgments = extract_attributive_predicate_judgments(
        tokens
    )

    if attributive_judgments:
        demoted_tokens = [
            t for t in tokens
            if t.get("demoted_attributive")
        ]

        cleaned_text = remove_token_spans(
            text,
            demoted_tokens
        )

        if cleaned_text and cleaned_text != text:
            text = cleaned_text
            tokens = scan_sentence(
                text,
                lemma_cache,
                dictionaries,
                package_dictionaries,
                niteleyiciler,
                kapsam_dict
            )

    blocks, tokens, rule = _process_conjunction_core(
        text,
        tokens,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    if attributive_judgments:
        blocks = attributive_judgments + [
            b for b in blocks if norm(b)
        ]

        if not rule:
            rule = "sifat_yuklem_ayrildi"

    return blocks, tokens, rule


def demote_locative_and_sahip_object_subjects(text, tokens):
    """
    V13 EK DÜZELTME 11 (devamı): yer bildiren (-da/-de/-ta/-te ekli)
    ve "... sahip" yapısının datif nesnesi olan özne-sözlüğü
    eşleşmelerini, SADECE cümlede/parçada BAŞKA (bu iki istisnaya
    girmeyen) bir özne de varsa "ozne" türünden çıkarır.

    NEDEN BURADA (ve sadece burada, _process_conjunction_core'un en
    başında) uygulanıyor: has_locative_suffix / is_sahip_object
    istisnaları başlangıçta SADECE yeni extract_single_subject_
    multi_predicate_judgments() içinde kullanılıyordu, ama KURAL 2
    (shared_predicate_split) gibi DAHA ÖNCE denenen kurallar "oda"yı
    (ör. "odasında") veya "balkona"yı (ör. "geniş balkona sahip")
    zaten kendi başlarına birer özne sanıp yanlış sonuç üretip
    kademeyi ERKEN sonlandırıyordu - yeni kural hiç sıraya
    gelemiyordu. Bu yüzden istisna, kademenin EN BAŞINA, TÜM
    kurallardan önce taşındı - böylece hem eski kurallar hem yeni
    kural AYNI (doğru) özne kümesini görür.

    GÜVENLİK: bu demotion SADECE 2+ özne varken VE en az biri (ama
    hepsi değil) bu istisnalara giriyorken devreye girer - yani TEK
    özneli hiçbir cümleyi ASLA etkilemez, ve zaten tüm özneler bu
    istisnaya giriyorsa (ör. cümlede başka özne yoksa) hiçbir şey
    değiştirilmez (bir özne kaybetmektense hiç dokunmamak tercih
    edilir).
    """
    subjects = SentenceTree.subjects(tokens)

    if _debug_hedef_aktif(text):
        print("  [EK13-DEMOTE] tüm özneler:",
              [(s.get("text"), s.get("sira")) for s in subjects])

    if len(subjects) < 2:
        if _debug_hedef_aktif(text):
            print("  [EK13-DEMOTE] 2'den az özne var, demote atlanıyor.")
        return tokens

    keepers = [
        s for s in subjects
        if not has_locative_suffix(s.get("text", ""))
        and not is_sahip_object(s, tokens)
    ]

    if _debug_hedef_aktif(text):
        print("  [EK13-DEMOTE] yer/sahip filtresinden geçen özneler:",
              [s.get("text") for s in keepers])

    if not keepers or len(keepers) == len(subjects):
        if _debug_hedef_aktif(text):
            print("  [EK13-DEMOTE] hiçbiri elenmedi ya da hepsi elendi, demote atlanıyor.")
        return tokens

    demote_ids = {id(s) for s in subjects if s not in keepers}

    if _debug_hedef_aktif(text):
        print("  [EK13-DEMOTE] demote edilen özneler:",
              [s.get("text") for s in subjects if id(s) in demote_ids])

    result = []

    for t in tokens:
        if id(t) in demote_ids:
            t = dict(t)
            t["tur"] = "yer_bilgisi"
            t["demoted_locative_or_sahip"] = True
        result.append(t)

    return result


def _process_conjunction_core(
    text,
    tokens,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler=None,
    kapsam_dict=None
):
    tokens = demote_locative_and_sahip_object_subjects(text, tokens)

    tree = SentenceTree(
        text,
        tokens
    )

    # ----------------------------------------------------
    # V11 BUGFIX: burada eskiden "if not tree.conjunctions:
    # return [text], tokens, ''" diye ERKEN bir çıkış vardı.
    # Bu, bağlaç (ör. "ve") YOKSA fonksiyonun aşağıdaki
    # virgül kontrolüne (comma_independent_split) VE V10'un
    # genel tek-yüklem dağıtımına (general_single_predicate_
    # distribution) HİÇ ULAŞAMAMASINA sebep oluyordu. Tam da
    # bu yüzden, "ve" ile ayrılan bir parçanın (ör. "Odalar
    # biraz kirli, ... var") kendisinde bağlaç olmadığından,
    # içindeki ',' hiçbir zaman kontrol edilmiyordu - kullanıcı
    # bunu gerçek veriyle test edip bize bildirdi.
    #
    # Artık bu erken çıkış YOK. "tree.conjunctions" boşsa
    # aşağıdaki "for" döngüsü zaten hiç dönmüyor (sorted([]) ->
    # 0 eleman) ve akış doğrudan virgül kontrolüne / V10 genel
    # dağıtımına / en sondaki "değişmeden döndür" satırına düşüyor.
    # Bağlaçlı durumlarda davranış TAMAMEN AYNI kalıyor.
    # ----------------------------------------------------

    # Birden fazla bağlaç varsa sağdan sola.
    for conjunction in sorted(
        tree.conjunctions,
        key=lambda x: x["sira"],
        reverse=True
    ):

        left = tree.before(
            conjunction
        )

        right = tree.after(
            conjunction
        )

        left_subjects = SentenceTree.subjects(
            left
        )

        right_subjects = SentenceTree.subjects(
            right
        )

        left_has_pe = SentenceTree.has_predicate_entity(
            left
        )

        right_has_pe = SentenceTree.has_predicate_entity(
            right
        )

        # ----------------------------------------------------
        # YENİ KURAL 0 - İKİ AYRI CÜMLEYİ AYIR
        #
        # Sol tarafta özne + yüklem/varlık var; sağ tarafta
        # özne yok ama yüklem/varlık var. Örnek:
        #   ... şampuanlar ... vardı ve hepsi yenilenmişti.
        #
        # Sağdaki PE soldaki PE'nin yerine geçmemelidir. Önce
        # iki yapıyı ayır, sonra her parçayı V8 mantığıyla
        # ayrı ayrı işle. Böylece 'vardı' korunur.
        # ----------------------------------------------------

        if (
            left_subjects
            and left_has_pe
            and not right_subjects
            and right_has_pe
        ):
            # V13 EK DÜZELTME 11: sağ tarafta özne YOK diye bu her
            # zaman "hepsi" tarzı göndermeli/eksiltili bağımsız bir
            # cümle anlamına gelmez - TEK öznenin birden fazla
            # yüklem/niteleyiciye bağlaçla bağlandığı basit bir
            # zincir de olabilir (ör. "personel ... yakın ve
            # naziktı." -> personel çok cana yakın. / personel
            # nazik.). Böyle bir eşleşme varsa KURAL 0'ın sağı
            # özneden koparıp bağımsız bir cümle gibi işlemesindense
            # (bu, öznesiz "naziktı." gibi anlamsız bir satır
            # üretirdi) YENİ kural önceliklidir.
            coklu_yuklem_erken = extract_single_subject_multi_predicate_judgments(
                text, tokens, kapsam_dict
            )

            if coklu_yuklem_erken:
                return (
                    coklu_yuklem_erken,
                    tokens,
                    "tek_ozne_coklu_yuklem_dagitimi"
                )

            left_text = raw_left(text, conjunction)
            right_text = raw_right(text, conjunction)

            left_blocks, _, _ = process_conjunction(
                left_text,
                lemma_cache,
                dictionaries,
                package_dictionaries,
                niteleyiciler,
                kapsam_dict
            )

            right_blocks, _, _ = process_conjunction(
                right_text,
                lemma_cache,
                dictionaries,
                package_dictionaries,
                niteleyiciler,
                kapsam_dict
            )

            result = [
                x for x in (left_blocks + right_blocks)
                if norm(x)
            ]

            if result:
                return (
                    result,
                    tokens,
                    "iki_yapi_sol_tam_sag_pe_oznesiz"
                )

        # ----------------------------------------------------
        # KURAL 1
        #
        # Sol:
        #   özne + yüklem/varlık
        #
        # Sağ:
        #   özne + yüklem/varlık
        #
        # -> iki ayrı yapı
        # ----------------------------------------------------

        if (
            left_subjects
            and left_has_pe
            and right_subjects
            and right_has_pe
        ):

            result = independent_split(
                text,
                left,
                right,
                conjunction
            )

            if result:
                # V11 EKLEME: KURAL 0'da olduğu gibi, KURAL 1'in
                # ürettiği HER İKİ parçayı da tekrar process_conjunction
                # üzerinden geçiriyoruz. Böylece bir bağlaçla (ör. "ve")
                # ayrılan parçanın İÇİNDE kalan bir ',' (bkz.
                # comma_independent_split) ya da başka bir bağlaç fark
                # edilmeden kaybolmuyor. Örnek (kullanıcı verisi):
                #   "Odalar biraz kirli, yemek saatlerinde temiz tabak
                #    sıkıntısı var ve personel yetersiz kalıyor."
                # "ve" önce böler: sol = "Odalar biraz kirli, ... var",
                # sağ = "personel yetersiz kalıyor". Bu düzeltme
                # olmadan sol parçanın içindeki ',' hiç işlenmiyordu.
                expanded = []

                for part in result:
                    part_blocks, _, _ = process_conjunction(
                        part,
                        lemma_cache,
                        dictionaries,
                        package_dictionaries,
                        niteleyiciler,
                        kapsam_dict
                    )
                    expanded.extend(
                        b for b in part_blocks if norm(b)
                    )

                if expanded:
                    return (
                        expanded,
                        tokens,
                        "iki_tarafta_tam_yapi"
                    )

        # ----------------------------------------------------
        # KURAL 2
        #
        # Sol:
        #   özne var
        #   yüklem/varlık yok
        #
        # Sağ:
        #   özne var
        #   yüklem/varlık var
        #
        # -> sağdaki ortak yüklem/varlık
        #    sol özneler için de kullanılır.
        # ----------------------------------------------------

        if (
            left_subjects
            and not left_has_pe
            and right_subjects
            and right_has_pe
        ):

            # V12 BUGFIX (kullanıcı verisiyle bulundu): shared_predicate_
            # split, TÜM sol+sağ öznelere tek bir "ortak önek" (common_
            # prefix - ilk sol öznenin önündeki metin) yapıştırıp ortak
            # yüklemi dağıtıyordu. Bu basit 2 özneli durumlarda doğru
            # ("daha az personel ve tabak var" -> "daha az personel
            # var." / "daha az tabak var." - "daha az" gerçekten ikisini
            # de niteliyor), AMA 3+ özneli, uzun/karmaşık cümlelerde
            # anlamsız/var olmayan cümleler üretiyordu, ör.:
            #   "Diğer mobilyalar arasında ... ve aynı ayna, bir puf ve
            #    ... bir kanepe vardı." -> "Diğer mobilyalar vardı." /
            #    "Diğer ayna vardı." / "Diğer puf vardı." / "Diğer
            #    kanepe vardı." (var olmayan cümleler)
            #
            # Kullanıcının "böyle kalıp sonuna vardı eklenmesi yeterli"
            # kuralı: özneler gerçekten ',' ile ayrılmış bir liste
            # DEĞİLSE (subjects_form_comma_list=False) VE toplam özne
            # sayısı 2'den fazlaysa, dağıtım hiç denenmez; metin
            # BÜTÜNSEL kalır (bu bağlaç bir pivot olarak reddedilir,
            # döngü diğer bağlaçları/kuralları denemeye devam eder).
            # Basit 2 özneli ("X ve Y ORTAK_YÜKLEM") durum eskisi gibi
            # çalışmaya devam eder.
            combined_subjects = left_subjects + right_subjects

            # V12 BUGFIX: kontrolü TÜM (sol+sağ) özneleri TEK bir
            # liste olarak birleştirip yapmıyoruz artık. Çünkü sol
            # taraftaki SON özne ile sağ taraftaki İLK özne arasında
            # zaten bu bağlacın kendisi (ör. "ve") var - bu, KURAL 2'yi
            # tetikleyen normal/beklenen sınır, bir "liste değil" işareti
            # DEĞİL. Bu yüzden sol ve sağ öznelerin KENDİ İÇLERİNDE
            # ayrı ayrı gerçek bir ',' listesi oluşturup oluşturmadığını
            # kontrol ediyoruz (ör. "Su, limonata, dondurma, tahıllar
            # ve ev eşyaları mevcut." - sol: Su,limonata,dondurma,
            # tahıllar hepsi ',' ile ayrılmış GERÇEK liste; sağ: tek
            # öğe (ev eşyaları) - ikisi de geçerli, KURAL 2 çalışır).
            kural2_gate_ok = (
                len(combined_subjects) <= 2
                or (
                    subjects_form_comma_list(text, left_subjects)
                    and subjects_form_comma_list(text, right_subjects)
                )
            )

            common = latest_predicate_entity(
                right
            ) if kural2_gate_ok else None

            if common is not None:

                result = shared_predicate_split(
                    text,
                    left,
                    right,
                    common
                )

                if result:
                    return (
                        result,
                        tokens,
                        "sag_ortak_yuklem_varlik_dagitildi"
                    )

    # ----------------------------------------------------
    # V11 EKLEME - VİRGÜL, KURAL 1'İN EŞDEĞERİ
    #
    # Hiçbir bağlaç kuralı sonuç üretmediyse (ya da cümlede/parçada
    # hiç bağlaç yoksa), ',' işaretinin solunda ve sağında ayrı ayrı
    # tam yapı (özne + yüklem/varlık) olup olmadığına bakılır. Varsa
    # aynı KURAL 1 mantığıyla ',' noktasından ikiye bölünür (bkz.
    # comma_independent_split). V10'daki genel tek-yüklem dağıtımından
    # ÖNCE denenir, çünkü bu daha spesifik/yapısal bir eşleşmedir
    # (mevcut bağlaç kurallarının önceliğiyle tutarlı).
    # ----------------------------------------------------

    virgul_sonuc = comma_independent_split(
        text,
        tokens,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    if virgul_sonuc:
        return (
            virgul_sonuc,
            tokens,
            "virgul_iki_tarafta_tam_yapi"
        )

    # V10 EKLEME - KURAL 3 (yedek katman):
    # Hiçbir bağlaç kuralı sonuç üretmediyse, cümlede/parçada
    # tam olarak 1 yüklem/varlık ve 2+ özne varsa (bağlaç olsun
    # ya da olmasın - örn. sadece virgülle ayrılmış bir liste),
    # o tek yüklem/varlığı tüm öznelere dağıtmayı dene.
    genel_dagitim = general_single_predicate_distribution(
        text, tokens, kapsam_dict
    )

    if genel_dagitim:
        return (
            genel_dagitim,
            tokens,
            "genel_tek_yuklem_dagitimi"
        )

    # V13 EK DÜZELTME 11 (yedek katman): yukarıdakinin TAM TERSİ -
    # tam olarak 1 özne + 2+ zincirlenmiş yüklem/niteleyici varsa,
    # özneyi her birine dağıt. Bkz. modül başındaki "V13 EK DÜZELTME
    # 11" açıklaması.
    tek_ozne_coklu_yuklem = extract_single_subject_multi_predicate_judgments(
        text, tokens, kapsam_dict
    )

    if tek_ozne_coklu_yuklem:
        return (
            tek_ozne_coklu_yuklem,
            tokens,
            "tek_ozne_coklu_yuklem_dagitimi"
        )

    # Hiçbir kural gerçekleşmediyse
    # ORİJİNAL CÜMLEYİ KORU.
    return [
        text
    ], tokens, ""


# ============================================================
# DEBUG7 - PROCESS_CONJUNCTION İÇİ TEŞHİS
# ============================================================

def _debug7_process_conjunction(
    text,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler=None,
    kapsam_dict=None
):
    """V8 algoritmasını değiştirmeden, bağlaç kararını ayrıntılı gösterir."""
    text = norm(text)

    # DÜZELTME: önceki teslimatta DEBUG_MODE/DEBUG_HEDEF_KELIMELER
    # sadece modül başında TANIMLANMIŞTI ama burada hiç KONTROL
    # EDİLMİYORDU - bu yüzden konsol yine her cümle/her bağlaç için
    # koşulsuz doluyordu. Şimdi gerçekten uygulanıyor: DEBUG_MODE
    # False ise (varsayılan) hiç ayrıntı yazdırmadan doğrudan orijinal
    # V8 fonksiyonuna geç. DEBUG_MODE True ama DEBUG_HEDEF_KELIMELER
    # doluysa, sadece o kelimelerden en az birini içeren cümlelerde
    # ayrıntı yazdır.
    hedef_eslesti = (
        not DEBUG_HEDEF_KELIMELER
        or any(h in text for h in DEBUG_HEDEF_KELIMELER)
    )

    if not (DEBUG_MODE and hedef_eslesti):
        return _process_conjunction_original(
            text, lemma_cache, dictionaries,
            package_dictionaries, niteleyiciler, kapsam_dict
        )

    tokens = scan_sentence(
        text, lemma_cache, dictionaries,
        package_dictionaries, niteleyiciler, kapsam_dict
    )
    tree = SentenceTree(text, tokens)

    print()
    print("=" * 70)
    print("DEBUG7 - PROCESS_CONJUNCTION İÇİ KARAR TEŞHİSİ")
    print("=" * 70)

    if not tree.conjunctions:
        print("BAĞLAÇ: [YOK]")
    else:
        for conjunction in sorted(tree.conjunctions, key=lambda x: x["sira"]):
            left = tree.before(conjunction)
            right = tree.after(conjunction)
            left_subjects = SentenceTree.subjects(left)
            right_subjects = SentenceTree.subjects(right)
            left_pe = SentenceTree.predicate_entities(left)
            right_pe = SentenceTree.predicate_entities(right)
            left_has_pe = SentenceTree.has_predicate_entity(left)
            right_has_pe = SentenceTree.has_predicate_entity(right)

            print(f"\nBAĞLAÇ [{conjunction['sira']}] '{conjunction.get('text', '')}'")
            print("  SOL TOKENLARI:")
            for t in left:
                print(f"    [{t.get('sira')}] {t.get('text')!r} tur={t.get('tur')} lemma={t.get('lemma')}")
            print("  SAĞ TOKENLARI:")
            for t in right:
                print(f"    [{t.get('sira')}] {t.get('text')!r} tur={t.get('tur')} lemma={t.get('lemma')}")

            print("  SOL ÖZNELER:", [t.get("text") for t in left_subjects] or "[YOK]")
            print("  SOL YÜKLEM/VARLIK:", [(t.get("text"), t.get("tur"), t.get("lemma")) for t in left_pe] or "[YOK]")
            print("  SOL has_predicate_entity:", left_has_pe)
            print("  SAĞ ÖZNELER:", [t.get("text") for t in right_subjects] or "[YOK]")
            print("  SAĞ YÜKLEM/VARLIK:", [(t.get("text"), t.get("tur"), t.get("lemma")) for t in right_pe] or "[YOK]")
            print("  SAĞ has_predicate_entity:", right_has_pe)

            print("  KURAL 1 (iki tarafta tam yapı):", bool(left_subjects and left_has_pe and right_subjects and right_has_pe))
            print("  KURAL 2 (sağ ortak yüklem/varlık):", bool(left_subjects and not left_has_pe and right_subjects and right_has_pe))

            # Özellikle 'vardı' için doğrudan takip.
            for side_name, side in (("SOL", left), ("SAĞ", right)):
                for t in side:
                    if key(t.get("text", "")).strip(".,;:!?()[]{}\"'“”‘’") == "vardı":
                        print(f"  >>> {side_name} 'vardı' PROCESS TOKENU OLARAK GÖRÜLDÜ: {t}")

            if left_pe:
                print("  SOL PE SON ELEMAN:", left_pe[-1])
            if right_pe:
                print("  SAĞ PE SON ELEMAN:", right_pe[-1])

    print("\n--- ŞİMDİ MEVCUT V8 PROCESS_CONJUNCTION AYNI HALİYLE ÇALIŞIYOR ---")
    result = _process_conjunction_original(
        text, lemma_cache, dictionaries,
        package_dictionaries, niteleyiciler, kapsam_dict
    )
    print("V8 SONUÇ:", result[0])
    print("V8 KURAL:", result[2] or "[YOK]")
    print("=" * 70)
    return result


# Orijinal V8 fonksiyonunu değiştirmiyoruz; debug7 yalnızca onun önüne rapor koyar.
_process_conjunction_original = process_conjunction
process_conjunction = _debug7_process_conjunction


# ============================================================
# POZİSYON RAPORU
# ============================================================

def position_summary(tokens):
    return " | ".join(
        (
            f'{x["sira"]}:'
            f'{x["text"]}'
            f'[{x["tur"]}'
            f'={x["lemma"]}]'
        )
        for x in tokens
    )


# ============================================================
# MORFOLOJİ TEST RAPORU
# ============================================================

def print_debug_examples(
    lemma_cache,
    dictionaries
):
    """
    Programın başında birkaç kritik kelimeyi gösterir.
    Böylece özellikle tatlılar problemini bağlaç kodundan
    bağımsız görebiliriz.
    """

    examples = [
        "tatlılar",
        "tatlıları",
        "mevcuttu",
        "mevcut",
    ]

    print("=" * 70)
    print("MORFOLOJİ / SÖZLÜK TESTİ")
    print("=" * 70)

    for word in examples:

        lemmas = lemma_cache.get(
            word
        )

        classifications = classify_word(
            word,
            lemma_cache,
            dictionaries
        )

        print()
        print(f"Kelime       : {word}")
        print(
            f"Lemma adayları: "
            f"{', '.join(lemmas)}"
        )
        print(
            f"Eşleşmeler   : "
            f"{classifications}"
        )

    print()
    print("=" * 70)
    print()


# ============================================================
# ANA PROGRAM
# ============================================================

# ============================================================
# V9 KAPSAM HAFIZASI + DAĞITIM KATMANI
# ============================================================

def v9_key(s):
    return key(str(s or "").strip(" \t\r\n.,;:!?()[]{}\"'“”‘’"))

def v9_scope_entries(tokens):
    result = []
    for tok in tokens:
        if tok.get("tur") == "ozne":
            w = tok.get("text", "").strip()
            if w and w not in result:
                result.append(w)
    return result

def v9_distributor(tokens, kapsam_dict):
    """
    Token dizisinde kapsam sözlüğündeki dağıtıcı kelimeyi bulur.

    Sözlükte davranış "dagit" veya "dağıt" yazılmış olsa da
    aynı davranış kabul edilir.
    """
    for i, tok in enumerate(tokens):
        w = v9_key(tok.get("text", ""))
        row = kapsam_dict.get(w)

        # Dağıtıcı kararı öncelikle kapsam sözlüğünden gelir.
        # Sözlükte davranış alanı boş/uyumsuz okunmuşsa, temel dağıtıcı
        # terimleri güvenli bir yedek olarak tanırız.
        if row:
            davranis = v9_key(row.get("davranis", ""))
            if davranis in {"dagit", "dağıt"}:
                return i, w

        if w in {"hepsi", "tümü", "tüm", "bütün", "tamamı", "bunlar"}:
            return i, w

    return None, None

def v9_distribute(previous_subjects, tokens, kapsam_dict):
    """
    Dağıtıcı kapsam yapısını yalnızca iki şart birlikte sağlanıyorsa
    çalıştırır:

      1) Kapsam sözlüğünde dağıtıcı (dagit) bulunur.
      2) Kapsam hafızasında önceki cümlenin özneleri vardır ve
         dağıtıcının ardından yüklem/varlık/niteleyici bulunur.

    Dağıtıcının arkasındaki hedef ifade ayrı bir hafızada tutulur:
    ``dagitim_hafizasi``. Böylece ``vardı`` ile ``yenilenmişti``
    birbirinin çıktısını ezmez.

    DÖNÜŞ (BUGFIX): artık 4 değer döner:
        (distributor_index, distributor_word, dagitim_hafizasi, distributed)
    Önceden yalnızca ``distributor_word`` (kelimenin kendisi) dönüyordu ve
    çağıran taraf bunu token INDEX'i sanıp ``tokens[distributor]`` ile
    erişmeye çalışıyordu -- bu bir TypeError'a yol açıyordu (dağıtım hiç
    tetiklenmediği için bu hata daha önce hiç ortaya çıkmamıştı).
    """
    i, distributor = v9_distributor(tokens, kapsam_dict)
    if distributor is None:
        return None, None, None, []

    # Kullanıcı kuralı: kapsam hafızası + dağıtıcı TRUE +
    # yüklem/varlık/niteleyici varsa dağıtım yapılır.
    if not previous_subjects:
        return i, distributor, None, []

    following_tokens = []
    target_started = False
    stop_words = {
        "ve", "ayrica", "üstelik", "hemde", "hem de"
    }

    for tok in tokens[i + 1:]:
        w = norm(tok.get("text", ""))
        if not w:
            continue

        wk = v9_key(w)
        if wk in stop_words:
            break

        tur = tok.get("tur")

        # Dağıtılacak hafızanın başlangıcı PE veya niteleyicidir.
        if tur in {"yuklem", "varlik", "niteleyici"}:
            target_started = True

        if target_started:
            # Dağıtıcı zamirin kendisini değil, arkasındaki hedef ifadeyi
            # hafızaya alıyoruz.
            following_tokens.append(w)

    if not following_tokens:
        return i, distributor, None, []

    dagitim_hafizasi = " ".join(following_tokens).strip()

    # Çıktıyı kullanıcı formatına uygun şekilde nokta ile bitir:
    # "şampuan vardı." / "şampuan yenilenmişti."
    hedef_temiz = dagitim_hafizasi.rstrip(" .")
    distributed = [
        f"{norm(s)} {hedef_temiz}.".strip()
        for s in previous_subjects
    ]

    return i, distributor, dagitim_hafizasi, distributed


def v9_split_scope_sentences(
    text,
    lemma_cache,
    dictionaries,
    package_dictionaries,
    niteleyiciler=None,
    kapsam_dict=None
):
    """
    Tek bir Excel hücresindeki yapıyı kapsam katmanının okuyabileceği
    mantıksal cümlelere ayırır.

    KRİTİK KURAL:
    "ve" her görüldüğünde bölünmez.

    Sadece:
        SOL = özne + yüklem/varlık
        SAĞ = öznesiz + yüklem/varlık
    ise gerçek cümle sınırı kabul edilir.

    Böylece:
        Banyoda ... vardı ve hepsi yenilenmişti.

    şu iki mantıksal cümle olur:
        1) Banyoda ... vardı
        2) hepsi yenilenmişti.

    Buna karşılık:
        şampuanlar ... sabun ve duş başlıkları vardı

    liste bağlacı olarak kalır.
    """
    text = norm(text)
    if not text:
        return []

    tokens = scan_sentence(
        text,
        lemma_cache,
        dictionaries,
        package_dictionaries,
        niteleyiciler,
        kapsam_dict
    )

    conjunctions = [
        t for t in tokens
        if v9_key(t.get("text", "")) in {
            "ve",
            "üstelik",
            "hemde",
            "hem de",
        }
    ]

    # Soldan sağa ilk gerçek cümle sınırını bul.
    for conjunction in conjunctions:
        left = [
            t for t in tokens
            if t["sira"] < conjunction["sira"]
        ]
        right = [
            t for t in tokens
            if t["sira"] > conjunction["sira"]
        ]

        left_subjects = SentenceTree.subjects(left)
        left_pe = SentenceTree.has_predicate_entity(left)
        right_subjects = SentenceTree.subjects(right)
        right_pe = SentenceTree.has_predicate_entity(right)

        # Gerçek cümle sınırı:
        # önceki tarafta tamamlanmış yapı,
        # sonraki tarafta öznesiz yüklem/varlık yapısı.
        if (
            left_subjects
            and left_pe
            and not right_subjects
            and right_pe
        ):
            left_text = norm(text[:conjunction["start"]])
            right_text = norm(text[conjunction["end"]:])

            if left_text and right_text:
                # Sağ tarafta başka gerçek cümle sınırları da olabilir.
                right_parts = v9_split_scope_sentences(
                    right_text,
                    lemma_cache,
                    dictionaries,
                    package_dictionaries,
                    niteleyiciler,
                    kapsam_dict
                )

                return [left_text] + (
                    right_parts if right_parts else [right_text]
                )

    return [text]


def v9_process_sentence_sequence(sentence_parts, lemma_cache, dictionaries,
                                  package_dictionaries, niteleyiciler, kapsam_dict):
    """
    Cümleleri sırayla işler.

    TEMEL KURAL:
    - kapsam_dizisi = önceki tamamlanmış cümlenin özneleri.
    - dagitim_hafizasi = dağıtıcı kapsamın arkasındaki yüklem/varlık/niteleyici.
    - V8 çıktıları hiçbir zaman dağıtım işlemi tarafından silinmez.
    - Dağıtım için ``vardı`` aranmaz. Tek şart:
          dagitici_kapsam == True
          + kapsam_dizisi dolu
          + dağıtıcıdan sonra hedef (yuklem/varlik/niteleyici) var.
    """
    kapsam_dizisi = []
    dagitim_hafizasi = None
    final_blocks = []

    # V13 EK DÜZELTME 8: KÖK NEDEN - GERÇEK KONSOL TAŞMASI BURADAYMIŞ.
    # DEBUG7 bloğunu DEBUG_MODE'a bağladıktan SONRA bile kullanıcı hâlâ
    # "çok satır çıkıyor" diye bildirdi - çünkü asıl konsolu dolduran bu
    # AYRI fonksiyondu (v9_process_sentence_sequence), her cümle grubu
    # için KOŞULSUZ ayrıntılı kapsam/dağıtım hafızası dökümü yazdırıyordu.
    # Artık DEBUG7 ile AYNI DEBUG_MODE/DEBUG_HEDEF_KELIMELER anahtarına
    # bağlı: DEBUG_MODE False iken (varsayılan) tamamen sessiz.
    _debug_active = (
        DEBUG_MODE
        and (
            not DEBUG_HEDEF_KELIMELER
            or any(
                h in " ".join(sentence_parts)
                for h in DEBUG_HEDEF_KELIMELER
            )
        )
    )

    def _p(*args, **kwargs):
        if _debug_active:
            print(*args, **kwargs)

    _p()
    _p("=" * 70)
    _p("V9 KAPSAM HAFIZASI + DAĞITIM HAFIZASI")
    _p("=" * 70)

    for cno, sentence in enumerate(sentence_parts, 1):
        sentence = norm(sentence)
        if not sentence:
            continue

        # V13 EK DÜZELTME 21: kapsam hafızasına yazılacak özneler de
        # kırpılmış metne göre hesaplansın diye, process_conjunction'a
        # gitmeden ÖNCE burada da uygulanıyor (bkz. strip_leading_
        # neden_icin_clause). process_conjunction kendi başında aynı
        # kırpmayı bir daha dener ama zaten kırpılmış metinde bir şey
        # değişmez (aynı desen ikinci kez eşleşmez).
        sentence, _ = strip_leading_neden_icin_clause(sentence)

        tokens = scan_sentence(
            sentence, lemma_cache, dictionaries,
            package_dictionaries, niteleyiciler, kapsam_dict
        )

        _p()
        _p(f"CÜMLE {cno}: {sentence}")
        _p("  KAPSAM HAFIZASI (GİRMEDEN ÖNCE):", kapsam_dizisi or "[BOŞ]")
        _p("  DAĞITIM HAFIZASI (GİRMEDEN ÖNCE):", dagitim_hafizasi or "[BOŞ]")

        # ----------------------------------------------------
        # 1) Cümledeki özne + PE bilgisini ayrı tut.
        # ----------------------------------------------------
        current_subjects = v9_scope_entries(tokens)
        current_pe = [
            t for t in tokens
            if t.get("tur") in {"yuklem", "varlik", "niteleyici"}
        ]

        # ----------------------------------------------------
        # 2) Önce dağıtıcı kapsamı ve arkasındaki hedefi bul.
        #    Burada V8 çıktısı henüz hafızadan silinmez.
        # ----------------------------------------------------
        # BUGFIX: v9_distribute artık 4 değer döndürüyor:
        # (distributor_index, distributor_word, dagitim_hafizasi, distributed).
        # Önceden yalnızca kelimenin kendisi dönüyordu ve aşağıda
        # tokens[distributor] ile INDEX gibi kullanılmaya çalışılıyordu;
        # bu bir TypeError'a yol açıyordu.
        distributor_index, distributor, dagitim_hafizasi_yeni, distributed = v9_distribute(
            kapsam_dizisi, tokens, kapsam_dict
        )

        dagitici_kapsam = distributor is not None
        hedef_var = dagitim_hafizasi_yeni is not None

        _p("  BU CÜMLE ÖZNELERİ:", current_subjects or "[YOK]")
        _p("  BU CÜMLE YÜKLEM/VARLIK/NİTELEYİCİ:",
              [t.get("text") for t in current_pe] or "[YOK]")
        _p("  DAĞITICI KAPSAM:", dagitici_kapsam)
        _p("  DAĞITIM HEDEFİ:", dagitim_hafizasi_yeni or "[YOK]")

        # ----------------------------------------------------
        # 3) Dağıtıcı + kapsam hafızası + hedef varsa:
        #    önceki öznelerin TAMAMINA dağıt.
        # ----------------------------------------------------
        if dagitici_kapsam and kapsam_dizisi and hedef_var:
            dagitim_hafizasi = dagitim_hafizasi_yeni

            _p("  >>> DAĞITIM ŞARTLARI SAĞLANDI <<<")
            _p("  DAĞITIM HAFIZASINA ALINDI:", dagitim_hafizasi)
            _p("  KAPSAM HAFIZASI KORUNDU:", kapsam_dizisi)

            for out in distributed:
                _p("    DAĞIT ->", out)
                final_blocks.append(out)

            # NOT (kullanıcı isteği): "hepsi" gibi dağıtıcı kelimenin
            # kendi cümlesi ("hepsi yenilenmişti.") artık çıktıya EKLENMİYOR.
            # Çünkü "hepsi"nin görevi zaten önceki öznelere dağıtım yapmaktı
            # (yukarıdaki for döngüsü) ve bu tamamlandıktan sonra "hepsi"
            # ifadesinin kendisinin ayrıca bir çıktı satırı olarak kalması
            # gereksiz/yanlış kabul ediliyor.
            #
            # Böylece sonuç sadece şu satırları içerir:
            #   1) şampuanlar vardı
            #   2) duş vardı
            #   ...
            #   6) şampuanlar yenilenmişti
            #   7) duş yenilenmişti
            #   ...
            # ("hepsi yenilenmişti" satırı YOK)

            # DAĞITIMDAN SONRA KAPSAM HAFIZASI TEMİZLENMEZ.
            # Bu cümle dağıtıcı cümledir; sonraki cümle için mevcut
            # kapsamın korunması gerekiyorsa burada aynen bırakılır.
            continue

        # ----------------------------------------------------
        # 4) Dağıtım yapılmadıysa normal V8 çalışır.
        # ----------------------------------------------------
        blocks, _, rule = process_conjunction(
            sentence, lemma_cache, dictionaries,
            package_dictionaries, niteleyiciler, kapsam_dict
        )

        _p("  V8 ÇIKTISI:")
        for b in blocks:
            _p("    +", b)
        _p("  V8 KURALI:", rule or "[YOK]")
        final_blocks.extend(blocks)

        # ----------------------------------------------------
        # 5) Bu cümle yeni kapsam cümlesiyse:
        #    ÖNCE eski kapsamı temizle, SONRA yeni özneleri yaz.
        # ----------------------------------------------------
        if not dagitici_kapsam:
            kapsam_dizisi.clear()
            dagitim_hafizasi = None
            kapsam_dizisi.extend(current_subjects)

            _p("  ESKİ KAPSAM HAFIZASI TEMİZLENDİ.")
            _p("  YENİ KAPSAM HAFIZASI:", kapsam_dizisi or "[BOŞ]")
        else:
            _p("  DAĞITIM TAMAMLANMADI -> KAPSAM HAFIZASI KORUNDU.")

    _p()
    _p("SON KAPSAM HAFIZASI:", kapsam_dizisi or "[BOŞ]")
    _p("SON DAĞITIM HAFIZASI:", dagitim_hafizasi or "[BOŞ]")
    _p("=" * 70)
    return final_blocks, kapsam_dizisi


def main():

    started = time.time()

    print("=" * 70)
    print("CSEGV9 - V8 ÇIKTILARI + KAPSAM HAFIZASI + DAĞITIM (V10 EKLEMELİ)")
    print("=" * 70)
    print()

    print(f"Girdi : {GIRIS_DOSYASI}")
    print(f"Sözlük: {SOZLUK_DOSYASI}")
    print(
        "Sayfa : (girdi dosyasındaki TÜM sayfalar, isim/sayı fark "
        "etmeksizin, sırayla işlenecek - V14)"
    )
    print(f"Test  : {TEST_SAYISI}")
    print(f"Çıktı : {CIKTI_DOSYASI}")
    print()

    if not GIRIS_DOSYASI.exists():
        raise FileNotFoundError(
            f"Girdi dosyası bulunamadı:\n{GIRIS_DOSYASI}"
        )

    if not SOZLUK_DOSYASI.exists():
        raise FileNotFoundError(
            f"Sözlük dosyası bulunamadı:\n{SOZLUK_DOSYASI}"
        )

    dictionaries = load_dictionaries()
    package_dictionaries = load_package_dictionaries()
    niteleyiciler = load_optional_niteleyiciler()

    analyzer = create_analyzer()

    lemma_cache = LemmaCache(
        analyzer
    )

    # Önce küçük morfoloji kontrolü (yalnızca DEBUG_MODE açıkken -
    # sabit birkaç örnek kelime olduğu için tek başına konsol
    # taşmasının sebebi değildi, ama tutarlılık için o da aynı
    # anahtara bağlandı).
    if DEBUG_MODE:
        print_debug_examples(
            lemma_cache,
            dictionaries
        )

    in_wb = load_workbook(
        GIRIS_DOSYASI,
        read_only=True,
        data_only=True
    )

    sheet_list = in_wb.sheetnames

    print(
        f"Girdi dosyasındaki sayfalar ({len(sheet_list)} adet, "
        f"sırayla işlenecek): {sheet_list}"
    )
    print()

    try:
        header_sheet_name, headers = get_input_headers(in_wb)
    except Exception:
        in_wb.close()
        raise

    headers = list(headers)

    print(f"Başlık satırı '{header_sheet_name}' sayfasından alındı.")
    print("Sütunlar:")
    print(headers)
    print()

    sentence_col = find_column(
        headers,
        [
            "yr",
            "Cümle",
            "cumle",
            "Cümle Metni",
        ]
    )

    if sentence_col is None:
        in_wb.close()

        raise Exception(
            "Cümle sütunu bulunamadı.\n"
            f"Sütunlar: {headers}"
        )

    print(
        f"İşlenecek cümle sütunu: "
        f"{headers[sentence_col]}"
    )
    print()

    # V14 EKLEME: girdi satırları artık TEK bir sayfadan değil, girdi
    # dosyasındaki TÜM sayfalardan (tekrarlanan başlık satırları
    # otomatik atlanarak) sırayla akıyor. bkz. iter_input_data_rows.
    rows = iter_input_data_rows(in_wb, headers)

    out_column_headers = headers + [
        "Orijinal Cümle",
        "Bağlaç Alt Cümle",
        "Alt Cümle No",
        "Toplam Alt Cümle",
        "Pozisyon Yapısı",
        "Bağlaç Kuralı",
        "Kalıp Yapısı",
    ]

    out_wb = Workbook(
        write_only=True
    )

    # V14 EKLEME: girdi Excel sınırı yüzünden birden fazla sayfaya
    # bölünebildiği gibi, çıktı da (her cümle 1'den fazla alt cümleye
    # bölünebildiği için girdiden DAHA FAZLA satır üretebilir) aynı
    # sınıra takılabilir. Bu yüzden çıktı da SAYFA_BASINA_MAKS_VERI_
    # SATIRI'na ulaşınca otomatik olarak yeni bir sayfaya geçiyor.
    def yeni_cikti_sayfasi_ac(sayac):
        ad = SAYFA_ADI if sayac == 1 else f"{SAYFA_ADI}_{sayac}"
        ws = out_wb.create_sheet(ad)
        ws.append(out_column_headers)
        print(f"Yeni çıktı sayfası açıldı: '{ad}'")
        return ws

    out_sheet_sayaci = 1
    out_sheet_satir_sayaci = 0
    out_ws = yeni_cikti_sayfasi_ac(out_sheet_sayaci)

    stats = Counter()

    processed = 0
    output_rows = 0

    for row_no, row in enumerate(
        rows,
        start=1
    ):

        if (
            TEST_SAYISI is not None
            and row_no > TEST_SAYISI
        ):
            break

        processed += 1

        row = list(row)

        text = norm(
            row[sentence_col]
            if sentence_col < len(row)
            else ""
        )

        # Kapsam sözlüğünü package_dictionaries içinden al.
        # BUGFIX: bu artık split çağrısından ÖNCE tanımlanıyor,
        # çünkü split fonksiyonu artık "hepsi" gibi kelimeleri
        # tanıyabilmek için kapsam_dict'e ihtiyaç duyuyor.
        kapsam_dict = package_dictionaries.get("kapsam", {})

        # Önce tek hücre içindeki gerçek cümle sınırlarını belirle.
        # Liste bağlacı olan "ve" bölünmez; yalnızca
        # tamamlanmış yapı + öznesiz sonraki yapı sınırı bölünür.
        sentence_parts = v9_split_scope_sentences(
            text,
            lemma_cache,
            dictionaries,
            package_dictionaries,
            niteleyiciler,
            kapsam_dict
        )

        # Asıl üretim: V8 çıktıları + kapsam dağıtımı birlikte,
        # cümle cümle yürütülür. "vardı" ve "yenilenmişti" ayrı
        # çıktı dallarıdır; biri diğerini silmez.
        blocks, kapsam_hafizasi = v9_process_sentence_sequence(
            sentence_parts,
            lemma_cache,
            dictionaries,
            package_dictionaries,
            niteleyiciler,
            kapsam_dict
        )

        # Excel pozisyon bilgisi için bütün mantıksal parçaların
        # tokenlarını birlikte göster.
        all_tokens = []
        for part in sentence_parts:
            all_tokens.extend(
                scan_sentence(
                    part,
                    lemma_cache,
                    dictionaries,
                    package_dictionaries,
                    niteleyiciler,
                    kapsam_dict
                )
            )

        package_matches = find_package_matches(
            text,
            lemma_cache,
            package_dictionaries
        )

        package_info = " | ".join(
            (
                f'{m["surface"]}'
                f'[{m["tur"]}'
                f'={m["lemma"]}'
                f';öncelik={m["priority"]}]'
            )
            for m in package_matches
        )

        if len(blocks) > 1:
            stats["bolunen"] += 1
        else:
            stats["bolunmeyen"] += 1

        stats["alt_cumle"] += len(blocks)

        position_info = position_summary(all_tokens)

        # Cümle dizisi için tek satırlık birleşik kural bilgisi.
        rule = "v9_kapsam_hafizasi"

        for i, block in enumerate(
            blocks,
            start=1
        ):
            if out_sheet_satir_sayaci >= SAYFA_BASINA_MAKS_VERI_SATIRI:
                out_sheet_sayaci += 1
                out_ws = yeni_cikti_sayfasi_ac(out_sheet_sayaci)
                out_sheet_satir_sayaci = 0

            out_ws.append(
                row + [
                    clean_excel(text),
                    clean_excel(block),
                    i,
                    len(blocks),
                    clean_excel(position_info),
                    clean_excel(rule),
                    clean_excel(package_info),
                ]
            )

            out_sheet_satir_sayaci += 1
            output_rows += 1

        if row_no % 50 == 0:
            print(
                f"{row_no} satır işlendi | "
                f"{output_rows} çıktı"
            )

    in_wb.close()

    # --------------------------------------------------------
    # İSTATİSTİK
    # --------------------------------------------------------

    stat = out_wb.create_sheet(
        "Istatistik"
    )

    stat.append(
        ["CSEGV13 İSTATİSTİK"]
    )

    stat.append([])

    stat.append(
        ["İşlenen cümle", processed]
    )

    stat.append(
        ["Bölünen cümle", stats["bolunen"]]
    )

    stat.append(
        ["Bölünmeyen cümle", stats["bolunmeyen"]]
    )

    stat.append(
        ["Toplam alt cümle", stats["alt_cumle"]]
    )

    stat.append([])

    stat.append(
        ["Kural", "Açıklama"]
    )

    stat.append(
        [
            "iki_tarafta_tam_yapi",
            "Bağlacın iki tarafında da özne + yüklem/varlık varsa ayrılır."
        ]
    )

    stat.append(
        [
            "sag_ortak_yuklem_varlik_dagitildi",
            "Sağdaki ortak yüklem/varlık, iki tarafta da özne bulunuyorsa sol öznelere de atanır. V12'de düzeltildi: özneler ',' ile ayrılmış GERÇEK bir liste değilse VE toplam özne sayısı 2'den fazlaysa artık hiç dağıtılmıyor (bkz. subjects_form_comma_list) - eskiden 'ortak önek' tüm öznelere körce yapıştırılıp var olmayan cümleler üretiyordu (ör. 'Diğer ayna kirli.'). V13 EK DÜZELTME: subjects_form_comma_list artık her iki tarafı (sol/sağ özneler) AYRI AYRI kontrol ediyor - aradaki 've' bağlacı yanlışlıkla 'liste değil' sayılmıyor. Ayrıca fonksiyonun kendisindeki kök hata düzeltildi: kelimenin kendi ham aralığı (word_spans) bitişik ',' işaretini zaten içine alıyordu, bu yüzden ',' araması yanlış pencerede yapılıyordu (bkz. subjects_form_comma_list yorumu). V13 EK DÜZELTME 2: shared_predicate_split artık TEK bir ortak önek yerine HER özne için KENDİ niteleyicisini hesaplıyor (bkz. modül başındaki 'ORTAK ÖNEK HATASI' notu) - ör. 'Bir masa, iki sandalye ve bolca alan var.' artık 'Bir masa var.' / 'iki sandalye var.' / 'bolca alan var.' veriyor, eskiden hepsine 'Bir' yapıştırılıyordu. V13 EK DÜZELTME 16 (kullanıcının 57 bölünmüş cümleyi tek tek incelemesiyle bulundu): 'sahip' ailesi artık burada da (tıpkı EK11/14/15'teki yeni kuralda olduğu gibi) çoklu özneye DAĞITILMIYOR - ortak yüklem 'sahip' ise sadece İLK özne alınıp TEK bir 'ÖZNE sahip.' satırı üretiliyor, aradaki niteleyici/nesne öbeği atılıyor. V13 EK DÜZELTME 17 (3500 satırlık verideki 203 bölünmüş cümlenin TAMAMI incelenerek bulundu - satır bazlı değil SİSTEMİK bir düzeltme): bu fonksiyon artık dağıtımdan ÖNCE 'sahipsiz içerik' kontrolü yapıyor - özneler arasındaki UZUN (>3 kelime) boşluklarda, son özne ile ortak yüklem arasında, YA DA ortak yüklemin kendisinden SONRA başka bir yuklem/varlik ya da gerçek bir sıfat (is_gercek_sifat_token) varsa dağıtımın TAMAMI iptal ediliyor. Gerçek örnek: 'Otel sahibi ve personeli çok cana yakın, yardımsever ve misafirperverdi.' eskiden 'Otel sahibi yakın.' / 'personeli yakın.' üretip 'yardımsever'/'misafirperverdi'yi kaybediyordu; artık güvenli şekilde bölünmeden kalıyor. 'Bir masa, iki sandalye ve bolca alan var.' gibi GERÇEK listeler (sahipsiz içerik yok) bu değişiklikten ETKİLENMEDİ. V13 EK DÜZELTME 18 (kritik kök neden): EK17'nin 'sahipsiz içerik' kontrolü, kullanıcının GERÇEK verisinde 'rahattı'/'harikaydı' gibi geçmiş zaman ekli sıfatlarda hiç çalışmıyordu, çünkü is_gercek_sifat_token'ın baktığı 'lemma' alanı bu tür kelimelerde HİÇ indirgenmiyordu (bkz. modül başındaki tam açıklama, niteleyici_matched_form). Bu düzeltmeyle artık bu tür kelimeler de doğru tanınıyor."
        ]
    )

    stat.append(
        [
            "sifat_yuklem_ayrildi",
            "V12 EKLEME: 'kirli ayna' gibi hem sıfat hem yüklem sözlüğünde olabilen bir kelime, hemen ardından (arada ',' olmadan) bir özne geldiğinde SIFAT sayılır; ayrı bir 'ÖZNE SIFAT.' yargısı üretilir (ör. 'ayna kirli.') ve kelime ana metinden çıkarılıp geri kalan metin bütünsel işlenir."
        ]
    )

    stat.append(
        [
            "gonderimli_zamir_boldu",
            "V13 EKLEME: ',' sonrasında 'bunların/onların' gibi göndermeli bir zamir + yüklem/varlık varsa, zamir virgülden ÖNCEKİ HER ÖZNE için ayrı ayrı o öznenin metniyle değiştirilir (dağıtım) - ör. 'Duvarlarda ... priz ve anahtar var, bunların yarısı çalışmıyor.' -> 'priz var.' / 'anahtar var.' / 'priz yarısı çalışmıyor.' / 'anahtar yarısı çalışmıyor.' V13 EK DÜZELTME 2: 'hepsi' de bu kümeye eklendi ve artık ',' yanında bir BAĞLAÇ ('ve') sonrasında da tanınıyor (ör. '... vardı ve hepsi yenilenmişti.'); ayrıca zamir artık sınırın HEMEN sağındaki İLK kelime olmak zorunda - aksi halde cümlenin çok gerisindeki bir zamir, ondan önceki alakasız bir virgülü/bağlacı da yanlışlıkla eşleştiriyordu."
        ]
    )

    stat.append(
        [
            "emir_kipi_ozne_bastirildi",
            "V13 EK DÜZELTME 3: 'sorun' gibi hem isim (özne) hem emir kipi fiil olabilen bir kelime, cümle/parça sonunda '!' işaretinin HEMEN önünde duruyorsa VE öncesinde 'lütfen/sakın' gibi bir emir belirteci geçiyorsa artık özne SAYILMAZ (bkz. IMPERATIVE_MARKERS, demote_imperative_final_subjects) - ör. 'Herhangi bir sorunuz varsa, lütfen sorun!' eskiden 'sorunuz varsa.' / 'sorun varsa.' diye anlamsız bir çifte bölünüyordu, artık bölünmeden kalıyor. 'Otelde büyük bir sorun vardı.' gibi gerçek kullanımlara dokunmaz."
        ]
    )

    stat.append(
        [
            "genel_tek_yuklem_dagitimi",
            "V10 EKLEME (V11'de düzeltildi): bağlaç olsun olmasın, 2+ özne + tam olarak 1 yüklem/varlık varsa hepsine dağıtılır - AMA ARTIK SADECE özneler birbirinden ',' ile ayrılmış GERÇEK bir liste oluşturuyorsa (bkz. subjects_form_comma_list). Özneler ',' olmadan art arda geliyorsa (tek bir bileşik isim öbeğinin parçasıysa) dağıtım YAPILMAZ, metin bölünmeden kalır. V13 EK DÜZELTME: subjects_form_comma_list'teki kök hata düzeltildi (bkz. yukarısı) - bu sayede 'Su, limonata, dondurma, tahıllar, tatlılar ve ev eşyaları mevcut.' gibi gerçek virgüllü listeler artık yanlışlıkla 'liste değil' sayılıp bölünmeden kalmıyor. V13 EK DÜZELTME 10 (kullanıcı verisiyle bulundu): 'Saat 10 civarında vardık ve her zaman şezlong bulabiliyorduk, hatta bazen denize daha da yakın.' cümlesinde 'şezlong' ve 'denize' arasında ',' vardı ama aradaki 'hatta bazen' bunun gerçekte bağımsız/ayrı bir düşünce olduğunu gösteriyordu - eski kod bunu GERÇEK bir liste sanıp tek yüklemi ('yakın') her iki özneye de dağıtarak cümlenin geri kalanını (vardık/bulabiliyorduk kısmını) siliyordu. Bu, kullanıcının 'vardık' hatasını düzeltmemin ortaya çıkardığı bir yan etkiydi (eskiden 'vardık' yanlışlıkla varlık sayıldığı için cümlenin sol tarafına tesadüfen bir yüklem kazandırıyor, bu da doğru virgül kuralının tetiklenmesini sağlıyordu). ÇÖZÜM: subjects_form_comma_list'e 'hatta/üstelik/dahası/kaldı ki/bir de' gibi GEÇİŞ kelimelerini de bağlaç kelimeleri gibi 'liste bozucu' sayan dar kapsamlı bir kontrol eklendi (bkz. LISTE_BOZUCU_GECIS_KELIMELERI). Artık böyle bir geçiş kelimesi araya girdiğinde dağıtım hiç denenmiyor, cümle güvenli şekilde bölünmeden kalıyor (içerik kaybı yerine 'bölünmedi' tercih ediliyor). V13 EK DÜZELTME 16 (kullanıcının 57 bölünmüş cümleyi tek tek incelemesiyle bulundu - bkz. modül başındaki tam açıklama): 'sahip' ailesi bu fonksiyonda da artık çoklu özneye DAĞITILMIYOR. Gerçek örnekler: 'Oda, ... küçük bir balkona sahip köşe bir oda.' (aynı 'oda' kelimesinin iki tekrarı yanlışlıkla iki ayrı özne sanılıyordu) ve 'Otel, pitoresk Toros Dağları, çam ormanları ve kristal berraklığında denizle çevrili çok avantajlı bir konum sahip.' (betimleyici bir yan tümce içindeki özne-sözlüğü kelimeleri yanlışlıkla bağımsız özne sanılıyordu) artık ikisi de TEK, temiz bir 'Oda sahip.' / 'Otel sahip.' satırı üretiyor - eskiden 2-4 tane anlamsız/tekrarlı satır üretiyordu. 'var/yok/mevcut' gibi gerçekten paylaşılabilir yüklemler bu değişiklikten etkilenmedi. V13 EK DÜZELTME 17 (3500 satırlık verideki 203 bölünmüş cümlenin TAMAMI incelenerek bulundu - satır bazlı değil SİSTEMİK bir düzeltme): bu fonksiyon da artık dağıtımdan ÖNCE, özneler VE ortak yüklem DIŞINDA başka bir yuklem/varlik ya da gerçek bir sıfat (is_gercek_sifat_token) kalıp kalmadığını kontrol ediyor - kalıyorsa dağıtım hiç yapılmıyor. Gerçek örnek: 'Yataklar çok rahattı, kahvaltı harikaydı ve personel çok cana yakın ve yardımseverdi.' gibi HER öznenin KENDİ AYRI yüklemi olduğu cümlelerde eskiden tek bir yüklem ('yakın') hepsine yapıştırılıp diğerleri ('rahattı'/'harikaydı') kayboluyordu; artık bu fonksiyon devreye girmiyor ve cümle ya bölünmeden kalıyor ya da (bu örnekte olduğu gibi) altta yatan doğru bir başka kural devreye girip temiz bir bölünme üretebiliyor. V13 EK DÜZELTME 18: bu ÖRNEĞİN KENDİSİ, EK17'den SONRA GERÇEK veride hâlâ AYNEN bozuk çıkmaya devam etti - kök neden EK17'nin kendisinde değil, is_gercek_sifat_token'ın dayandığı niteleyici 'lemma' alanının hiç indirgenmemesindeydi (bkz. modül başındaki tam açıklama). Bu düzeltmeyle örnek artık güvenli şekilde bölünmeden kalıyor."
        ]
    )

    stat.append(
        [
            "tek_ozne_coklu_yuklem_dagitimi",
            "V13 EK DÜZELTME 11 (1100 satırlık inceleme sonrası kullanıcıyla cümle cümle onaylanan kural): genel_tek_yuklem_dagitimi'nin TAM TERSİ - tam olarak 1 özne + 2 veya daha fazla zincirlenmiş ('ve'/',' ile bağlı) yüklem/niteleyici varsa, özne HER birine tekrar yapıştırılarak ayrı satırlar üretilir (ör. '... personel çok cana yakın ve naziktı.' -> 'personel çok cana yakın.' / 'personel nazik.'; 'Odalar çok modern, bakımlı ve geniş balkona sahip.' -> 'odalar çok modern.' / 'odalar bakımlı.' / 'odalar geniş balkona sahip.'). Cümlede AYRICA tek bir VARLIK kelimesi (var/vardı ailesi) varsa, bu listenin bir üyesi sayılmaz - her satırın SONUNA ortak ek olarak eklenir (ör. 'Çocuk odasında çok küçük ve kalitesiz iki tek kişilik yatak vardı.' -> 'küçük yatak vardı.' / 'kalitesiz yatak vardı.'). Bu kuralın çalışabilmesi için iki dar kapsamlı istisna eklendi (SADECE bu fonksiyon içinde geçerli, pipeline'ın başka yerini etkilemez): (1) bulunma hâli ekli (-da/-de/-ta/-te) bir özne kelimesi, başka bir özne de varsa tek özne sayımından hariç tutulur (ör. 'odasında' değil 'yatak' özne sayılır, 'Çocuk odasında' hiçbir çıktıya sızmaz); (2) '... sahip' yapısının hemen önündeki datif ekli nesne (ör. 'balkona') ayrı özne sayılmaz, 'sahip' ile birlikte tek bir yüklem öbeği kalır. Bu, sürecin EN SONUNDA, genel_tek_yuklem_dagitimi'nin hemen ardından denenir - mevcut, gerçek veriyle doğrulanmış hiçbir davranışı değiştirmez, sadece önceden 'bölünmeden kalan' cümlelere yeni bir seçenek ekler. V13 EK DÜZELTME 12 (kullanıcının GERÇEK verisiyle bulundu): (a) kullanıcının 'sifat' sayfası (küçük/bakımlı/lezzetli/nazik/yakın gibi bir çok gerçek sıfatı barındırıyor) hiç yüklenmiyordu - artık niteleyici kümesine dahil ediliyor (bkz. SIFAT_SHEET_NAMES, load_optional_niteleyiciler); bu olmadan zincir neredeyse hiç oluşamıyordu. (b) kullanıcının sözlüğünde 'sahip' YUKLEM değil VARLIK sayfasında - eski mantık bunu her satıra yapıştırılan 'ortak ek' sanıyor, 'Odalar çok sahip.' / 'Odalar modern bakımlı ve geniş bir sahip.' gibi anlamsız satırlar üretiyordu; artık 'sahip' ailesi tur'u ne olursa olsun HER ZAMAN kendi zincir öğesi sayılıyor. NOT: 'kalitesiz', 'modern' ve tek başına 'büyük' kullanıcının hiçbir sözlük sayfasında bulunmuyor - bu bir kod eksikliği değil, doldurulması gereken bir sözlük boşluğu; eklenene kadar bu kelimelerin geçtiği zincirler eksik/yedek davranışla (dolgu olarak bir sonraki öğeye yapışma) sonuçlanır. AÇIK SINIR: içinli amaç cümleciği kırpma, koşul cümleciği kırpma, 'çünkü' sınırı ve yer/sahip istisnalarının pipeline geneline yayılması bu turda YAPILMADI, bir sonraki tur için bekliyor. V13 EK DÜZELTME 14 (kullanıcının DEBUG_MODE çıktısıyla bulundu): iki ayrı kök neden daha düzeltildi - (a) küçük 'niteleyici' sayfasındaki 'çok'/'iki' gibi GENEL nicelik kelimeleri (gerçek sıfat değil) zincire karışıp aralarında bağlaç/virgül olmadığı için kuralın tamamen iptal olmasına yol açıyordu; artık SIFAT_KELIME_KUMESI ve _is_gercek_sifat() ile SADECE 'sifat' sayfasından gelen gerçek sıfatlar zincir öğesi sayılıyor. (b) detect_qualifier_tokens() içindeki önceden var olan bir hata, niteleyici tokenlarına metindeki gerçek kelime pozisyonu yerine 'listeye ekleme sırası'nı sira olarak veriyordu; bu, V6'nın kendi tokenlarıyla sira ÇAKIŞMASINA yol açıp tüm sıralama mantığını bozuyordu - artık gerçek pozisyon kullanılıyor. Kullanıcının 1. hedef cümlesi ('Çocuk odasında ... yatak vardı.') EK14 ile GERÇEK verisinde doğru bölünmeye başladı. V13 EK DÜZELTME 15 (kullanıcının GERÇEK sonuc_3.xlsx çıktısıyla bulundu): 2. hedef cümle ('Odalar çok modern, bakımlı ve geniş bir balkona sahip.') EK14'ten SONRA da hâlâ hiç bölünmüyordu - kök neden, 'sahip'in datif nesnesini ('balkona') niteleyen sıfatın ('geniş') artık bağımsız bir zincir öğesi sayılması, oysa 'geniş bir balkona sahip' aslında TEK bir bütün yargı. Yeni _is_sahip_modifier() kontrolü, böyle bir sıfatı (araya 'bir' gibi dolgu kelimeler girse de) chain_candidates'tan çıkarıp 'sahip' öğesinin kendi önek metnine doğal olarak dahil ediyor. Artık her iki hedef cümle de kullanıcının GERÇEK verisinde doğru bölünüyor; mevcut tüm regresyon testleri değişmeden geçti. V13 EK DÜZELTME 18/19: bu fonksiyonun dayandığı is_gercek_sifat_token, niteleyici tokenların hiç indirgenmeyen 'lemma' alanı yüzünden geçmiş zaman ekli gerçek sıfatlarda (ör. 'rahattı') sessizce çalışmıyordu - artık düzeltildi (bkz. niteleyici_matched_form). Ayrıca 'davranisniyet' sayfasının tek kelimelik girdileri (ör. 'yardımsever') artık sifat sayfasıyla aynı havuza yükleniyor, önceden tamamen görünmezdi."
        ]
    )

    stat.append(
        [
            "virgul_iki_tarafta_tam_yapi",
            "V11 EKLEME: ',' işaretinin solunda ve sağında ayrı ayrı özne+yüklem/varlık tam yapı varsa, tıpkı 've' bağlacındaki KURAL 1 gibi ',' noktasından ikiye bölünür. KURAL 1 (bağlaçlı) artık ürettiği parçaları da tekrar işlediği için, bir bağlaçla ayrılan parçanın içinde kalan ',' de bu şekilde yakalanır."
        ]
    )

    stat.append(
        [
            "morfoloji",
            "Kelime Zeyrek ile lemma adaylarına dönüştürülür. V13 EK DÜZELTME 4: 'vardım/vardın/vardık/vardınız/vardılar' gibi kişi ekli biçimler artık VARLIK 'var' ile karıştırılmıyor - bunlar dilbilgisel olarak KESİNLİKLE 'varmak' (gitmek/ulaşmak) fiilidir, çünkü VARLIK 'var' hiçbir zaman kişi eki almaz (bkz. VARMAK_KISISEL_GECMIS_FORMLARI). Örnek: 'Saat 10 civarında vardık ve her zaman şezlong bulabiliyorduk...' artık 'şezlong vardık.' gibi anlamsız bir satır üretmiyor. V13 EK DÜZELTME 5: 'yakınında/yakınına/yakınından' (ilgeç) artık yüklem sayılmıyor, 'yakın olan' (sıfat fiil) yapısındaki 'yakın' da niteleyiciye çevriliyor - ikisi de kullanıcı 'yakın'ı yüklem sözlüğüne ekledikten sonra ortaya çıkan yeni yanlış eşleşmelerdi (bkz. YAKIN_ILGEC_FORMLARI, demote_relative_clause_yakin). V13 EK DÜZELTME 6: '-siz/-sız/-suz/-süz' (yoksunluk eki) alan bir kelime artık ekSİZ kökünün sözlük anlamını miras almıyor (ör. 'ücretsiz' artık 'ücret' özne girdisiyle karışmıyor) - bu ek kökün anlamını TERSİNE çevirdiği için (bkz. PRIVATIVE_SUFFIXES). Aynı düzeltme 'sorunsuz' gibi duygu yönünü tersine çeviren kelimeleri de otomatik olarak koruyor. V13 EK DÜZELTME 7 (KÖK NEDEN): V13 EK5/EK6 düzeltmeleri önceki sürümde SADECE classify_word() içinde uygulanıyordu; ama load_package_dictionaries() aynı ozne/yuklem/varlik sayfalarını 1-3 kelimelik 'paket' tarama sistemine de AYRICA yüklüyor ve classify_package()/package_candidate_forms() classify_word'den TAMAMEN bağımsız kendi lemma-aday listesini üretiyordu - bu yüzden 'yakınında' ve 'ücretsiz' gibi kelimeler tek-kelimelik paket olarak eşleştiğinde EK5/EK6 filtreleri hiç devreye girmiyordu ve gerçek kullanıcı verisinde hata sürüyordu. Artık classify_package() de aynı üç filtreyi (YAKIN_ILGEC_FORMLARI, VARMAK_KISISEL_GECMIS_FORMLARI, PRIVATIVE_SUFFIXES) tek kelimelik paketlere uyguluyor. Kullanıcının gerçek zeyrek çıktısıyla doğrulandı: 'yakınında' -> ['yakın'], 'ücretsiz' -> ['ücret']."
        ]
    )

    stat.append(
        [
            "cogul",
            "lar/ler/ları/leri ayrıca kontrollü biçimde düşürülür."
        ]
    )

    stat.append(
        [
            "surface_word",
            "Çıktıda kelimenin gerçek yüzey biçimi korunur."
        ]
    )

    stat.append(
        [
            "tek_basina_yuklem_varlik",
            "Yüklem/varlık tek başına çıktı oluşturamaz."
        ]
    )

    stat.append(
        [
            "virgul",
            "V10: sadece 'tek yüklem/varlık + 2+ özne' durumunda, kısıtlayıcı kapsam kelimesi yoksa dağıtım tetikleyicisi olarak kullanılıyor (bkz. genel_tek_yuklem_dagitimi). Diğer virgül durumları (parantez, yanlış pozitif özne) henüz ele alınmadı."
        ]
    )

    stat.append(
        [
            "paketleme",
            "Sınır bloklarında 3'lü, 2'li ve tekli kalıplar aranır; ekler temizlenerek sözlük doğrulaması yapılır."
        ]
    )

    stat.append(
        [
            "paket_kilitleme",
            "Eşleşen paket içindeki kelimeler aynı taramada tekrar bağımsız kalıp olarak aranmaz."
        ]
    )

    stat.append(
        [
            "cok_kelimeli_baglac",
            "V10 EKLEME: 'bu yüzden', 'bu nedenle', 'bu sebeple', 'bunun yanında', 'bununla birlikte' gibi 2 kelimelik bağlaçlar artık tek bir bağlaç tokeni olarak tanınıyor."
        ]
    )

    stat.append(
        [
            "emoji",
            "Bu sürümde kullanılmaz."
        ]
    )

    print()
    print("Çıktı kaydediliyor...")

    out_wb.save(
        CIKTI_DOSYASI
    )

    elapsed = (
        time.time() - started
    ) / 60

    print()
    print("=" * 70)
    print("CSEGV10 TAMAMLANDI")
    print("=" * 70)
    print(
        f"İşlenen cümle : {processed:,}"
    )
    print(
        f"Çıktı satırı   : {output_rows:,}"
    )
    print(
        f"Bölünen        : {stats['bolunen']:,}"
    )
    print(
        f"Bölünmeyen     : {stats['bolunmeyen']:,}"
    )
    print(
        f"Süre            : {elapsed:.1f} dakika"
    )
    print(
        f"Çıktı           : {CIKTI_DOSYASI}"
    )

    # --------------------------------------------------------
    # TEŞHİS DAMGASI - bilerek EN SONA konuldu ki cmd ekranında
    # kaybolmasın, kaydırmaya gerek kalmadan görülebilsin.
    # --------------------------------------------------------
    print()
    print("=" * 70)
    print("TEŞHİS BİLGİSİ (lütfen bu 3 satırı olduğu gibi ilet)")
    print("=" * 70)
    print(f"ÇALIŞAN DOSYA    : {os.path.abspath(__file__)}")
    print(f"SÜRÜM DAMGASI    : {SCRIPT_SURUM_DAMGASI}")
    print(
        "PRIVATIVE_SUFFIXES yüklü mü: "
        f"{'PRIVATIVE_SUFFIXES' in globals()}"
    )
    print("=" * 70)


if __name__ == "__main__":
    main()
