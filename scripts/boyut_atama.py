"""
boyut_atama.py

BOYUT ATAMA MODÜLÜ (V2 - ZEYREK LEMMA EŞLEŞTİRMESİ EKLENDİ)
=======================================================================

V2 EKLEME (bu sürümde): "Oda kirli." ile "Oda kirliydi." AYNI anlama
gelmesine rağmen V1'in salt YÜZEY BİÇİMİ eşleştirmesi "kirliydi"yi
sözlükteki bare "kirli" ile eşleştiremiyordu (kullanıcı raporu, gerçek
V1 test çıktısıyla doğrulandı). Çözüm: debug_c_13.py'nin segmentasyon
aşamasında ZATEN kullanıcının gerçek zeyrek kurulumuyla doğrulanmış olan
create_analyzer()/LemmaCache deseni BU DOSYAYA DA (import edilmeden,
aynı mantıkla yeniden yazılarak) eklendi. Zeyrek artık TEK KELİMELİK
sözlük kayıtları için (ozne/sifat/duygu/davranisniyet/yuklem'in tek
kelimelik satırları + kapsam/dagit tetikleyicileri) hem sözlük kelimesini
hem fragmandaki her token'ı lemma'larına indirger ve lemma üzerinden de
eşleştirme yapar - YÜZEY eşleşmesi başarısız olursa devreye giren bir
İKİNCİL/yedek katmandır, birincil YÜZEY eşleşmesini DEĞİŞTİRMEZ.

NEDEN SADECE TEK KELİMELİK KAYITLAR İÇİN (çok kelimeli öbekler için
DEĞİL)? Sözlükte bazı çok kelimeli yüklem kayıtları BİLEREK ayrı ayrı
girilmiş ve BİRBİRİNE ZIT anlamlar taşıyor - örn. "aç kaldık" (negatif)
ile "aç kalmadık" (pozitif) yüzey olarak farklı ama zeyrek'in kök/lemma
indirgemesi ikisini de aynı "kal-" fiil köküne götürebilir, bu da
OLUMSUZLUK ekini kaybedip anlamı tersine çevirir. Kullanıcının önceki
segmentasyon çalışmasında ZATEN belgelenmiş, gerçek veriyle doğrulanmış
buna benzer tuzaklar var (bkz. PRIVATIVE_SUFFIXES ve aşağıdaki not) - bu
yüzden V2, riski en çok fayda sağlayan ve en az anlam kayması riski
taşıyan yere (tek kelimelik sıfat/isim/yüklem kökleri) BİLEREK sınırladı.
Çok kelimeli öbeklerde çekim sorunu yaşanırsa (test sonuçlarına göre)
birlikte değerlendirip kapsamı genişletebiliriz.

BİLİNEN ZEYREK TUZAKLARI (kullanıcının önceki segmentasyon çalışmasından
miras alınan, gerçek veriyle doğrulanmış dersler - V2 bunları da dikkate
alıyor):
  - "-siz/-sız/-suz/-süz" (yoksunluk eki) kökün anlamını TERSİNE çevirir
    ("ücretsiz" != "ücret"). Zeyrek bu ekleri atıp çıplak kökü lemma
    olarak önerebiliyor. Bu yüzden bir token bu ekle bitiyorsa, lemma
    yedek eşleştirmesi YAPILMAZ - sadece o token'ın kendisi (aynen,
    yüzey biçimiyle) sözlükte aranır (bkz. has_privative_suffix).
  - Kişi ekli bazı fiil biçimleri (ör. "vardık") başka, alakasız bir
    kelimeyle (ör. "var") aynı köke indirgenebiliyor. Bu script'in
    sözlüklerinde böyle bilinen bir çakışma YOK (varlık sayfası zaten
    boyut atamaya dahil değil), ama gerçek veride benzer bir çakışma
    çıkarsa aynı yöntemle (özel bir dışlama kümesiyle) düzeltiriz.
  - Zeyrek BİRDEN FAZLA lemma adayı döndürebilir (belirsiz ayrıştırma) -
    tüm adaylar denenir, hiçbiri filtrelenmeden elenmez (aynı
    LemmaCache deseni).

V3 EKLEMELERİ/DÜZELTMELERİ (kullanıcının ~250 satırlık gerçek test
çalıştırması + satır satır elle etiketlediği "Görüşüm" geri bildirimi
sonrası):
  1) ÖNCELİK SIRASI DÜZELTİLDİ: temizlik EN BASKIN, Personel İKİNCİ
     BASKIN (kullanıcı onayı) - V1/V2'de yanlışlıkla ters sıradaydı
     (Personel önce kontrol ediliyordu).
  2) SÖZLÜKTEKİ İSİMSİZ EK SÜTUNLAR (bir ara) OKUNMAZ YAPILMIŞTI, SONRA
     GERİ ALINDI - bkz. aşağıdaki V4 notu, madde 1.
  3) TEŞHİS METNİ GENİŞLETİLDİ: artık sadece boyut sayımını değil, o
     karara katkı veren HER kelime/öbeğin hangi boyuta, hangi yolla
     (yüzey/lemma) eşleştiğini de gösteriyor (ör. "[eşleşenler:
     üst->Personel(yuzey), ...]") - "bu boyut nereden çıktı" sorusunun
     dosya tekrar incelenmeden, doğrudan çıktıdan cevaplanabilmesi için.

V4 EKLEMELERİ/DÜZELTMELERİ (kullanıcının V3 çıktısını satır satır tekrar
etiketlemesi sonrası - "Yorum" sütunu):
  1) V3'TEKİ "SADECE İSİMLİ EK SÜTUNLAR" KISITLAMASI GERİ ALINDI: V3'te
     "isimsiz ek sütunlar örnek cümle listesi/gürültü" varsayımıyla
     yoksayılmıştı. Gerçek dosyanın TAM SATIRLARI incelenince bunun YANLIŞ
     bir varsayım olduğu anlaşıldı - bu sütunlar aslında aynı satırın
     kelimesinin/öbeğinin alternatif KİŞİ/ÇEKİM biçimlerini tutuyor (bkz.
     madde 3'teki ayrıntılı not). V3'ün bunu yoksaması "güleryüzlü"
     satırının "güler yüzlü"/"güler yüzlüydü" alternatif yazımlarını
     kaybetmesine yol açmıştı (kullanıcı: "güler yüzün kaçırılmaması
     lazım"). V4 artık V1/V2'deki gibi TÜM ek sütunları (Kategori/Kutup
     hariç) okuyor.
  2) ZEYREK LEMMA EŞLEŞTİRMESİ ARTIK yuklem VE davranisniyet SAYFALARI
     İÇİN KAPALI (kullanıcı onayı: "bence yüklem davranışları lemmaya
     sokmadan bir deneyelim"). GERÇEK KÖK NEDEN BULUNDU: zeyrek, olumsuz
     fiil çekimlerinin ("gelmedi", "yapmadı") "-me-/-ma-" olumsuzluk ekini
     atıp ÇIPLAK KÖKE ("gel", "yap") indirgiyor; cümledeki TAMAMEN ZIT
     ANLAMLI olumlu çekimler ("geleceğim", "yaptım") de AYNI köke
     indirgenince ikisi yanlışlıkla eşleşiyordu (kullanıcı örnekleri: "et"
     kelimesinin/kökünün "etmek" yardımcı fiilinden gelen "et" köküyle
     karışması, "gel" kökünün olumsuz "gelmedi"den gelen Personel etiketiyle
     karışması). SOZLUK_SAYFA_SEMASI'na eklenen "lemma_kullan" bayrağı ile
     artık sayfa bazında kontrol ediliyor - ozne/sifat/duygu için hâlâ
     AÇIK, yuklem/davranisniyet için KAPALI.
  3) ÜZRET ÜÇÜNCÜ BASKIN BOYUT OLDU (bkz. UZRET_KANONIK, karar
     algoritmasındaki e2 maddesi) - kullanıcı onayı: "ucuz, para, pahalı,
     ücret, ek ücret, ek para, dolar/tl/euro gibi ifadeler doğrudan baskın
     olarak ücrete gitsin". Bu, "Ucuz hizmet." gibi net bir ücret sinyalinin
     çok genel bir sabit kelimeyle ("hizmet"->otel genel) eşitliğe düşüp
     İncelenecek'e gitmesini önlüyor.
  4) ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU artık VARSAYILAN True (kullanıcı
     onayı: "Tek kelimeyle mükemmel!"/"Muhteşem!!" gibi cümlelerde özne/
     yüklem yok, sadece yüklem gibi kullanılmış bir sıfat var ve sözlükte
     bağlamsız olduğu için hiç eşleşme yok - "bu durumda otel genel
     koyalım").

V5 EKLEMELERİ/DÜZELTMELERİ (kullanıcının V4 çıktısını "kişi kişi" tekrar
etiketlemesi sonrası - "onlarca satır" yeni "Yorum" geri bildirimi):
  1) ÇOK KISA ZEYREK LEMMA ADAYLARI (2-3-4 harf) ARTIK GÜVENİLMEZ SAYILIYOR
     (bkz. MIN_LEMMA_UZUNLUGU, lemma_guvenilir_mi). GERÇEK KÖK NEDEN: kısa
     Türkçe kökler zeyrek'te son derece alakasız kelimelere çarpıyor -
     kullanıcının gerçek çıktıda bulduğu örnekler: "ederseniz/etti/edecek"
     (etmek yardımcı fiili) -> "et" (yiyecek) ile karışıyor; "sağlanıyor",
     "sağdaki" -> "sağlık" (temizlik) ile karışıyor; "pisti" (dans pisti)
     -> "pis" (temizlik) ile karışıyor; "ek" (ek bir yatak) -> "ekip"
     (Personel) ile karışıyor; "gözle" (dört gözle beklemek) -> "gözleme"
     (yiyecek içecek) ile karışıyor. Kullanıcı kararı: bunları tek tek
     sözlükte/istisna listesinde düzeltmek yerine (milyonlarca satırı elle
     kontrol etmek mümkün değil) GENEL bir kural: MIN_LEMMA_UZUNLUGU'ndan
     (5 harf) KISA hiçbir lemma adayı eşleştirme için kullanılmaz - bu
     istisnasız TÜM sözlük sayfaları için geçerli (ozne/sifat/duygu dahil).
     NOT: "oda" (3 harf) gibi bazı KISA AMA GÜVENİLİR kökler de bu kuralın
     kapsamına girip lemma yoluyla artık yakalanamayabilir - kullanıcı
     bunu BİLEREK kabul etti ("genel kurallar yazmalıyız"); bu kelimeler
     çoğu cümlede zaten YÜZEY biçimiyle de (ör. "oda", "odada") ayrıca
     yakalanabiliyor, bu filtre sadece LEMMA (çekim indirgeme) yolunu
     kapatıyor, yüzey eşleşmesini ETKİLEMİYOR. Bu filtre kapsam/dagit
     ("tüm/tümü" gibi) kelimelerini ETKİLEMİYOR - o ayrı bir mekanizma.
  2) TEMİZLİK/PERSONEL/ÜZRET ÖNCELİĞİ ARTIK MUTLAK DEĞİL (bkz.
     _baskin_boyut_kazanir_mi). GERÇEK KÖK NEDEN: bu 3 boyut MUTLAK
     öncelikli olduğu için, tek bir (bazen zayıf/parantez içi/tek kelimelik)
     eşleşme bile fragmanın geri kalanındaki çok daha güçlü bir sinyali
     tamamen eziyor - kullanıcı örneği: "...sızdıran bir banyo tuvaleti/
     duşu (personel, suyun nereden geldiğini tespit edemedi)..." cümlesinde
     "personel" sadece parantez içinde 1 kez geçerken oda konforuyla ilgili
     çok daha fazla terim (banyo/oda/lamba/tuvalet/duş) var, yine de
     Personel kazanıyordu. Kullanıcı kararı: bu 3 boyut artık SADECE kendi
     sabit sayımı diğer TÜM boyutların en yükseğinden KESİN OLARAK DÜŞÜK
     DEĞİLSE (eşitse ya da üstünse) otomatik kazanıyor; başka bir boyut
     kesin olarak daha fazla sabit kelimeye sahipse öncelik iptal olup
     fragman artık TÜM 7 boyut arasında yapılan normal çoğunluk oylamasına
     (madde f) düşüyor. Gerçek eşitlik/tam baskınlık durumunda (kullanıcının
     orijinal "temizlik/personel en baskın" kuralı) davranış AYNEN korunuyor
     - sadece "azınlıkta kalan tek kelimelik baskınlık" durumu yumuşatıldı.
  3) BAĞLAM MİRASI (aynı kişinin/Sıra No'nun bir önceki fragmanından):
     kullanıcı örnekleri - "Zemin katta." (kendi başına eşleşme yok) bir
     önceki fragman "Oda." (odakonforu) idi, oda konforuna gitmeliydi;
     "Hortumu yok..." bir önceki fragman duş başlığından bahsediyordu
     (odakonforu); özne içermeyen "teşekkür ederiz" gibi bir fragman bir
     önceki fragmanda bahsedilen çalışanlara (Personel) yönelikti. Kullanıcı
     kararı: bir fragmanda HİÇ sözlük eşleşmesi yoksa (madde h'nin normalde
     doğrudan "otel genel"e düşürdüğü durum), önce AYNI Sıra No'ya (aynı
     kişiye) ait BİR ÖNCEKİ fragmana atanan (tekil, somut) boyut miras
     alınmaya çalışılır; o da yoksa (ilk fragmansa, önceki fragman da
     eşleşmesizse, ya da Sıra No sütunu dosyada bulunamadıysa) yine
     ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU ayarına göre davranılır. Bu miras
     SADECE "hiç eşleşme yok" durumunda çalışır - "İncelenecek" (gerçek
     eşitlik) durumunda ÇALIŞMAZ (kullanıcı onayı: daha güvenli ilk adım).
     Broadcast (dağıt) ve İncelenecek satırları miras kaynağı olarak
     KULLANILMAZ (yalnızca tekil/somut bir boyuta atanmış fragmanlar
     miras bırakır) - bkz. main() içindeki onceki_boyut/onceki_sira_no_
     anahtari takibi.

V6 EKLEMESİ (kullanıcının V5 çıktısını gerçek verisiyle çalıştırıp
"zeyrek_kontrol.py" ile GERÇEK zeyrek çıktısını doğrudan doğrulaması
sonrası): V5'teki kısa-lemma-adayı filtresi (madde 1) YETERSİZ ÇIKTI -
kısa bir sözlük kelimesinin KENDİSİ değil ama zeyrek'in o kelime için
ürettiği DİĞER (5+ harfli) adaylardan biri alakasız bir kelime ailesine
ait olabiliyor, bu da filtreyi es geçiyordu. GERÇEK KANIT (kullanıcının
zeyrek_kontrol.py çıktısı):
  - "et" (2 harf, sözlükte yiyecek) -> zeyrek: ['etmek', 'et']. "etmek"
    tam 5 harf olduğu için V5 filtresinden kaçıyor, bu yüzden "ziyaret
    etmek/tavsiye etmek/rezerve etmek/teşvik etmek" gibi HERHANGİ bir
    "etmek" çekimi geçen cümle hâlâ yanlışlıkla "et"e (yiyecek içecek)
    eşleşiyordu - hatta bazı cümlelerde bu sahte eşleşme GERÇEK bir
    eşitlik yaratıp gereksiz "İncelenecek" bile üretiyordu (ör. "Ziyaret
    etmenizi tavsiye etmiyorum." gibi net otel-genel cümleleri).
  - "yer" (3 harf, sözlükte otel genel) -> zeyrek: ['yer', 'yemek',
    'yermek']. "yemek"/"yermek" (5-6 harf) aynı şekilde kaçıp "yer"i HER
    yemek/yiyecek cümlesiyle (yiyebileceğiniz, yediğimiz, ...) yanlışlıkla
    eşleştiriyor, yiyecek içecek sayımını yapay olarak şişiriyordu.
  - Kontrol örneği - "sağlık" (6 harf, KISA DEĞİL) -> zeyrek: ['sağlık',
    'Sağlık', 'sağ'] - burada sadece kısa "sağ" adayı zaten V5'in kısalık
    filtresiyle eleniyor, "sağlık" kelimesinin KENDİSİ kısa olmadığı için
    kural gereksiz yere devreye girmiyor ve doğru çalışmaya devam ediyor.
Kullanıcı kararı/genel kural (istisna listesi GEREKMEDİ - ör. "etmek" için
özel bir kural yazmaya gerek kalmadı): bir sözlük kelimesinin KENDİSİ zaten
kısaysa (MIN_LEMMA_UZUNLUGU'ndan az), zeyrek'in bu kelime için ürettiği
TÜM ek adaylar (uzunluklarına bakılmaksızın) güvenilmez sayılır ve HİÇ
hesaplanmaz - bu kelime artık SADECE yüzey biçimiyle eşleşir (bkz.
_lemma_adaylari_hesapla). "sağlık" gibi kelimenin kendisi uzun olduğu
sürece bu yeni kural hiç etkilemiyor, sadece kendi kısa adayı (madde 1'in
filtresiyle) elenmeye devam ediyor.

V7 EKLEMESİ (kullanıcının "yemek yiyebilirsiniz gibi cümlede iki tane mi
sayıyor?" sorusu sonrası kod incelemesiyle bulundu - gerçekte ikiden de
fazlaydı): sözlükte "yemek", "yiyecek", "yenilebilir" gibi EŞANLAMLI ayrı
kayıtlar var; zeyrek'e göre üçü de birbirinin lemma adayı olduğundan
(yiyecek->['yemek','yiyecek'], yenilebilir->['yenmek','yemek']) lemma
indeksinde "yemek" anahtarının altında HER ÜÇÜ birden kayıtlı. Sonuç:
fragmandaki TEK bir kelime (ör. "yiyebilirsiniz") zeyrek'te "yemek"
lemmasına indiğinde, bu TEK kelime index'teki 3 kaydı BİRDEN tetikliyor
ve boyut_karari_ver() üçünü de AYRI AYRI sayıyordu (+ "yemek" yüzeyde de
geçiyorsa +1 daha) - gerçek çıktıda "sayım={'yiyecek içecek': 4}" gibi
yapay şekilde şişmiş sayılar buradan geliyordu. Bu şişkinlik, V5'teki
esnek baskınlık kuralında temizlik/Personel/ücret'in TEK ve gerçek bir
eşleşmesini haksız yere eziyordu (ör. kullanıcının "temizlik önceliğinden
dolayı doğru" dediği sonuçların otel genel/yiyecek içecek'e kayması).
Kullanıcı kararı/genel kural: AYNI kelime POZİSYONUNDAN (aynı kökten)
tetiklenen kayıtlar, hepsi AYNI boyuta düşüyorsa SADECE 1 kez sayılır;
cümlede GERÇEKTEN FARKLI kelimeler/pozisyonlar varsa (ör. hem "yemek" hem
ayrıca "yiyebilirsiniz" aynı cümlede) bunlar yine AYRI AYRI sayılıp
toplanır. Uygulama: boyut_karari_ver() artık sayım için eslesenler
listesini (pozisyon, boyut) çiftine göre dedupe ediyor (bkz.
sayim_icin_eslesenler); teşhis metnindeki ham "eşleşenler" listesi ise
hangi kelimelerin aynı köke indiği hâlâ görülebilsin diye DEDUPE
EDİLMEDEN gösterilmeye devam ediyor.

V8 EKLEMESİ (kullanıcının V7 gerçek çıktısını tekrar sarı yorumlarla
karşılaştırması sonrası bulundu): V7'nin "aynı kökten 1 kez say" kuralı
GERÇEKTEN farklı kelimeleri birleştirmiyor - ama kullanıcının "temizlik/
ücret önceliğinden dolayı doğru" dediği bazı sonuçlar (örn. "...sade ama
temiz bir otel." / "...beş yıldızlı bir otel menüsünü tercih ederlerdi,
ama bu biraz daha pahalıya mal olurdu!") hâlâ "otel genel"e dönüyordu -
çünkü "liman", "deniz", "otel", "atmosfer", "tatil" gibi GERÇEKTEN farklı
ama hepsi "otel genel"e düşen genel/yer-adı kelimeleri tek cümlede kolayca
2-3'e çıkıp V5'in esnek baskınlık kuralında temizlik/ücret'in TEK ve
gerçek eşleşmesini eziyordu. Kök neden V7'nin çözdüğünden FARKLI: "otel
genel" zaten hiçbir spesifik boyut yoksa düşülen geniş bir varsayılan/
çöp-kutusu boyut olduğu için, kendi sayımı ne kadar yüksek olursa olsun
temizlik/Personel/ücret'i TEK BAŞINA alt edecek kadar güçlü bir sinyal
sayılmamalı. Kullanıcı kararı/genel kural: esnek baskınlık kuralındaki
rakip sayımı hesaplanırken "otel genel" artık HARİÇ TUTULUYOR (bkz.
_baskin_boyut_kazanir_mi) - temizlik/Personel/ücret sadece DİĞER spesifik
boyutlardan (odakonforu, rekreasyon, yiyecek içecek) birine karşı KESİN
düşükse iptal oluyor.

GELECEK İÇİN NOT (kod değişikliği YAPILMADI - sadece kayıt altına alınıyor,
kullanıcı isteği): gerçek veride bulunan örnek - "Devasa açık büfe salonu
CEHENNEM!" cümlesinde "açık büfe" (2 kelimelik öbek, yiyecek içecek) ile
"salonu" (çekimli, zeyrek'te "salon" lemmasına inip sözlükteki AYRI ve
TEK KELİMELİK "salon" kaydını -otel genel- bulan) birbirinden BAĞIMSIZ
iki eşleşme üretip yapay bir "İncelenecek" eşitliği yaratmıştı - oysa
"açık büfe salonu" aslında TEK bir isim tamlaması, "salon" burada ayrı
bir yargı değil. Kullanıcı kararı: bu örneği ÖZNE sözlüğüne "açık büfe
salonu" olarak (tek, çok kelimeli bir kayıt) EKLEYECEK - bu, kodda değil
sözlükte çözülen bir durum. AMA benzer örnekler birikirse (özne/kelimeye
İYELİK EKİ almış bitişik bir kelime, ayrı bir sözlük kaydına lemma
yoluyla YANLIŞLIKLA bağımsız bir yargı gibi düşüyorsa), o zaman genel bir
kural düşünülebilir: "bir çok-kelimelik sözlük öbeği eşleşmesinin hemen
BİTİŞİĞİNDEKİ, iyelik eki almış (ör. -ı/-i/-u/-ü, -sı/-si/-su/-sü) bir
kelimeyi lemma eşleştirmesine SOKMA" tarzı bir filtre. ŞİMDİLİK
UYGULANMADI - kullanıcı önce birkaç örnek daha birikmesini bekliyor
("bu aklında olsun" kararı, 2026-09-24).

V9 EKLEMESİ (727 satırlık genişletilmiş test verisinde kullanıcının 51
yorumluk ikinci tur incelemesi sonrası, 2026-09-24): V8, "otel genel"i
SADECE öncelik-veto adımında (temizlik/Personel/ücret'in TEK BAŞINA
kazanıp kazanamayacağına karar veren _baskin_boyut_kazanir_mi) rakip
sayımından çıkarmıştı. Ama gerçek veride (satır 236, 290, 291, 313, 340,
398, 496, 563, 569 gibi) "otel genel" hâlâ NORMAL çoğunluk oylamasında
(hiçbir öncelikli boyut devrede değilken) odakonforu/rekreasyon/yiyecek
içecek gibi SPESİFİK bir boyutla sayıca EŞİT çıkıp gereksiz yere
"İncelenecek" üretiyor ya da bazı örneklerde spesifik boyutun kazanması
gerekirken otel genel'e gidiyordu. Kullanıcı kararı/genel kural: "tüm
kategorilerde eşitlik durumunda otel genel kazanmasın, bariz üstünlüğü
varsa kazansın" - yani "otel genel" artık genel çoğunluk oylamasında da
(boyut_karari_ver'in "f" adımı) zayıf sayılıyor: sabit sayımların en
yükseğinde (kazananlar) otel genel BAŞKA bir boyutla birlikte EŞİT
sayıda çıkıyorsa, otel genel bu eşitlikten ELENİYOR ve geriye kalan
boyut(lar) yarışa devam ediyor (tek kaldıysa direkt kazanır; birden
fazla kaldıysa mevcut değişken-destek/gerçek-eşitlik akışı ONLAR
arasında işler). "otel genel" SADECE tüm boyutlar arasında kimseyle eşit
olmayan, TEK BAŞINA en yüksek sabit sayıma sahipse (bariz üstünlük)
kazanmaya devam ediyor - bu durumda kazananlar zaten tek elemanlı olduğu
için yeni eleme adımı hiç devreye girmiyor. Not: bu, otel genel'in
kirlenmiş sayımlarını (ör. "deneyim" kelimesinin olası "de/da" ile
karışması gibi ayrı, henüz doğrulanan bir zeyrek şüphesi) DOĞRUDAN
düzeltmiyor - ama pratikte etkisini büyük ölçüde SÖNDÜRÜYOR, çünkü artık
otel genel bu tür sahte +1'lerle bile spesifik bir boyutla eşitliği
kazanamıyor, sadece eşitliği bozmadan geride kalıyor.

V10 EKLEMESİ (kullanıcının zeyrek_kontrol.py'yi GERÇEK zeyrek kurulumunda
çalıştırıp ham çıktıyı paylaşması sonrası, 2026-09-24 - V9 ile aynı gün):
V9'daki "deneyim"/"de" şüphesi ve V8'den beri bilinen "çalışan"/
"anlayışlı" şüphesi GERÇEK zeyrek çıktısıyla TAM OLARAK DOĞRULANDI:
"çalışan" -> ['çalışmak'], "anlayışlı" -> ['anlayış','anlamak'],
"deneyim" -> ['de','deneyim','demek','deney']. Bu üç sözlük kelimesinin
KENDİSİ uzun olduğu için (V6'nın "kelime kısaysa" kuralı devreye
girmiyor) ve ürettikleri "çalışmak"/"anlamak"/"demek" adayları da TAM 5+
harf olduğu için (V5/V6'nın uzunluk filtresini GEÇİYORLAR), bu üç aday
lemma indeksine giriyor ve gerçek veride "çalışıyor(du)/çalışmıyor"
(cihaz çalışması), "anlıyorum/anladım/anlayamıyorsunuz" (nötr "anlamak"),
ve en ciddisi "de/dedi/diyorum/derim/demiş" (bağlaç "de" + konuşma fiili
"demek" - cümlede HER YERDE geçebilir) gibi tamamen alakasız ama son
derece sık çekimler bu kayıtları (Personel/Personel/otel genel) YANLIŞ
tetikliyor - kullanıcının çalıştırdığı gerçek zeyrek çıktısıyla birebir
doğrulandı. Kullanıcı kararı: bu üç kelime "et kökünde davrandığımız
gibi" tedavi edilsin - SADECE yüzey biçimiyle eşleşsinler, lemma yedeği
hiç hesaplanmasın. Uygulama: yeni bir kanıta dayalı istisna kümesi
(LEMMA_YEDEGI_KAPALI_KELIMELER = {"çalışan", "anlayışlı", "deneyim"})
eklendi; _lemma_adaylari_hesapla artık bu kümedeki kelimeler için erken
çıkıp boş liste döndürüyor (kelimenin kendisi ne kadar uzun olursa olsun).
Bu, V6'daki genel uzunluk kuralının KAPSAMADIĞI ama aynı sınıftan
(zeyrek'in çok yaygın bir fiile belirsiz indirgemesi) bir sorun için,
kod olarak has_privative_suffix guard'ıyla aynı mantıkta (dilbilimsel,
tekrar kullanılabilir bir istisna kuralı - veri satırı yaması değil)
ikinci bir mekanizma. Bilinen ödünleşim: bu üç kelimenin GERÇEK çekimli
hallerinin ("deneyimliydi" gibi) artık lemma yoluyla YAKALANAMAMASI -
"et" örneğinde zaten kabul edilmiş aynı ödünleşim.

V11 DÜZELTMESİ (V10'un KELİME bazlı istisnası, kullanıcının V10'dan hemen
sonra sözlüğe eklediği YENİ bir kelimeyle gerçek veride REGRESYONA yol
açtı - aynı 727 satırlık turda bulundu, 2026-09-24): kullanıcı "her şey
çalışıyordu" tipi cümleleri yakalamak için sözlüğe "çalışıyor" (odakonforu)
kelimesini ekledi. Ama bu YENİ kelimenin KENDİSİ de zeyrek'te AYNI
"çalışmak" lemma'sına iniyor - yani V10'un SADECE "çalışan" kelimesini
hariç tutan istisnası bu YENİ kelimeyi kapsamıyordu, ve "çalışmak" kökü
lemma indeksine bu kez "çalışıyor"(odakonforu) üzerinden GERİ girdi.
Sonuç: GERÇEK personel bahisleri ("çalışanların çoğu...", "bütün
çalışanlardan...") artık YANLIŞLIKLA odakonforu'na düşmeye başladı (satır
585, 603 - önceden doğru Personel'diler). Kök neden: "çalışmak" kökü
GERÇEKTEN İKİ AYRI, birbirini DIŞLAYAN anlam taşıyor (insanın çalışması=
Personel / cihazın çalışması=odakonforu) ve zeyrek bunları morfolojik
olarak ayırt edemiyor - kelimeyi hangi sözlük kaydı/boyut kullanırsa
kullansın, bu kök HER ZAMAN belirsiz kalacak. Kullanıcı kararı/genel
kural (istisna artık KELİME değil LEMMA/KÖK bazında): TEHLIKELI_LEMMA_
KOKLERI = {"çalışmak", "anlamak", "demek"} kümesindeki bir kök, hangi
sözlük kelimesinden/boyuttan gelirse gelsin, artık eslesme_indeksi_kur
içinde İNDEKSE HİÇ GİRMİYOR - bu hem daha GENEL (gelecekte eklenecek
herhangi bir kelime bu köklerden biriyle çakışırsa otomatik korunuyor,
istisna listesini elle güncellemeye gerek kalmıyor) hem daha İSABETLİ
("anlayışlı"nın DİĞER adayı "anlayış" ve "deneyim"in DİĞER adayı "deney"
artık YANLIŞLIKLA engellenmiyor, V10'a göre RECALL bile arttı). Bilinen
ödünleşim: "çalışmak" kökünü kullanan HİÇBİR sözlük kelimesi (ne "çalışan"
ne "çalışıyor") artık çekimli hallerini lemma yoluyla yakalayamıyor -
kullanıcı "çalışıyordu/çalışmıyor" gibi çekimleri yakalamak isterse
bunları AYRI, YÜZEY (birebir) sözlük kayıtları olarak eklemeli.

V12 EKLEMESİ (kullanıcı kararı - satır 523 "yenilenmiş yakın." tartışması
sonrası, 2026-09-24): bazı DEĞİŞKEN sözlük kelimeleri doğası gereği
hiçbir zaman SABİT yapılamaz, çünkü hangi boyuta ait oldukları TAMAMEN
ÖZNEYE bağlıdır - kullanıcının verdiği örnek: "yenilenmiş"/"yıpranmış"/
"yenilenmemiş" hem "oda yenilenmiş" (odakonforu) hem "otel yenilenmiş"
(otel genel) anlamında eşit derecede meşru şekilde kullanılabilir; bu
kelimeyi TEK bir boyuta sabitlemek diğer anlamı hep yanlış sınıflandırır.
Kullanıcı kararı/genel kural: böyle bir DEĞİŞKEN kelimenin BİTİŞİĞİNDEKİ
(hemen önceki YA DA hemen sonraki, araya başka kelime girmemiş) kelime
zaten SABİT bir boyuta sahipse VE bu boyut değişkenin kendi adayları
(birincil boyut + alternatifler) arasındaysa, değişken kelime artık genel
değişken-destek/serbest-oy mekanizmasına düşmeden DOĞRUDAN o bitişik
sabit boyutun sayımına katılır (sanki o boyutta sabit bir eşleşmeymiş
gibi) - bkz. boyut_karari_ver içindeki yeni bitişik-çözümleme bloğu.
Örnek: "Oda yenilenmiş." -> "oda"(sabit, odakonforu) hemen bitişiğinde
"yenilenmiş"(değişken, adaylar=[odakonforu, otel genel]) var ->
"yenilenmiş" artık odakonforu sayımına +1 katılır, sanki iki ayrı
odakonforu sinyali varmış gibi (daha güçlü, daha güvenilir bir sonuç).
Bitişikte uygun bir sabit YOKSA (ör. öznesiz/izole "yenilenmiş yakın."
gibi bir fragman - burada bitişik kelime "yakın" evet sabit ama boyutu
otel genel, ki bu zaten değişkenin adaylarından biri, bu durumda
"yenilenmiş" otel genel'e bitişik-çözümlenir; gerçek "oda" bağlamı bu KISA
fragmanın içinde hiç yoksa bu beklenen bir sonuçtur), değişken kelime
eskisi gibi genel destek/serbest-oy mekanizmasına düşmeye devam eder -
davranış DEĞİŞMEZ. Kelimenin sözlükteki birincil/alternatif sırası ÖNEMLİ
DEĞİL (kullanıcı: "bunun tersi de olabilirdi [otel genel birincil,
odakonforu alternatif] önemli değil") - hangi taraf bitişikte sabitse o
kazanır. Bu, geçen turda "açık büfe salonu" tartışmasında ertelenen fikrin
("bitişikteki kelimeye bakma" - o zaman İYELİK EKİ odaklıydı, kullanıcı
"aklında olsun" demişti) GENELLEŞTİRİLMİŞ, kullanıcı onaylı hâli - artık
iyelik ekiyle sınırlı değil, herhangi bir DEĞİŞKEN kaydın bitişik SABİT
komşusuna bakıyor. Bilinçli olarak DAR tutuldu: SADECE tek bir bitişik
kelime kontrol ediliyor (araya giren "çok/gayet" gibi zarflar bu turda
KAPSANMIYOR) - kullanıcının "önceki YA DA sonraki kelimesine baksın"
talimatına birebir sadık kalındı; daha geniş bir pencere (2-3 kelime)
gerekirse ayrı bir kanıt/karar turu ile genişletilebilir.

V13 EKLEMESİ (6c98757e-boyutayirma.xlsx üzerinde gözlenen gerçek veri
bulgusu, satır 570, 2026-09-24): kullanıcı "ilgili" kelimesini sözlükten
sildikten sonra bile satır 570 hâlâ yanlışlıkla Personel'e gidiyordu, ama
teşhis artık FARKLI bir kaynak gösteriyordu: "ilgili->Personel(yuzey)"
yerine "ilgisiz->Personel(lemma)". Kök neden: has_privative_suffix
guard'ı ("-siz/-sız/-suz/-süz" ekinin kökün anlamını TERSİNE çevirdiği
için lemma yedeğine güvenilemeyeceği kuralı, bkz. has_privative_suffix
tanımı) o zamana kadar SADECE fragman/metin tarafında (fragmani_esle
içinde) uygulanıyordu - SÖZLÜK kelimesinin KENDİSİ bu ekle bitiyorsa
(kullanıcının Personel sayfasına eklediği "ilgisiz" gibi), o kelimenin
KENDİ lemma adayları hâlâ normal şekilde (guard'sız) hesaplanıyordu.
Zeyrek'in bu tür olumsuzluk ekli kelimelere ürettiği belirsiz ayrıştırma
(bu projede tekrar tekrar görülen genel desen - bkz. et/etmek, yer/yemek,
çalışan/çalışmak) "ilgisiz" için "ilgili" gibi anlamca TAM TERS bir
kelimeyi lemma adayı olarak üretebiliyor; bu durumda "ilgisiz" (Personel)
lemma indeksine "ilgili" anahtarıyla da giriyor, ve cümledeki sıradan
"ilgili" kelimesi kendi trivial öz-adayı üzerinden (lemma_cache.get() her
zaman kelimenin kendisini de döndürür, bkz. V10 notu) bu girişle eşleşip
yanlışlıkla Personel'e gidiyordu - "ilgili" sözlükten silinse bile, aynı
kirlenme TERS YÖNDEN ("ilgisiz" üzerinden) geri geliyordu. Genel/simetrik
çözüm: _lemma_adaylari_hesapla artık has_privative_suffix kontrolünü de
yapıyor - SÖZLÜK kelimesi "-siz/-sız/-suz/-süz" ile bitiyorsa, tıpkı
fragman tarafında olduğu gibi, o kelime için hiç lemma adayı
hesaplanmıyor (sadece yüzey biçimiyle eşleşiyor). İstisna listesi değil,
genel bir kural - "ilgisiz" için doğrulandı, ama gelecekte eklenecek
HERHANGİ bir "-siz" sözlük kelimesini (ör. "ücretsiz", "düzensiz",
"ilgisiz") otomatik olarak aynı riskten korur. NOT: bu düzeltme satır
570'i teorik olarak kapatıyor, ama "ilgisiz"in zeyrek'teki GERÇEK aday
listesi kullanıcı tarafından ayrıca (zeyrek_kontrol.py benzeri bir
diagnostik ile) doğrulanmadı - hipotez, mevcut teşhis kanıtından (kaynak=
"lemma", kelime="ilgisiz") ve bu projede tekrarlanan zeyrek belirsizliği
kalıbından güçlü şekilde destekleniyor, ama %100 kesin değil. Düzeltme
YİNE DE güvenli: sadece lemma eşleştirmesini KISITLIYOR (hiçbir zaman
YENİ/YANLIŞ bir eşleşme EKLEMİYOR), bu yüzden hipotez tam isabetli
olmasa bile geriye dönük risk yok.

V14 EKLEMESİ (804d1e30-boyutayirma.xlsx üzerinde gözlenen gerçek veri
bulgusu, satır 415/433, 2026-09-24): "Oda iyi temizlenmişti." gibi AÇIKÇA
temizlik konulu cümleler yanlışlıkla Personel'e gidiyordu. Kök neden: tam
olarak çalışmak/anlamak/demek ile AYNI desen - "temizlenmişti"/
"temizlendiği" çekimleri zeyrek'in belirsiz ayrıştırmasıyla "temizleyici"
(sözlükte sabit Personel) kelimesine lemma yoluyla düşüyor. Kullanıcı
onayı: "temizleyici çok az kullanılan bir terim, kodda kural
ekleyebiliriz" - yani V11'deki gibi KELİME değil LEMMA (kök) bazında bir
istisna tercih edildi. Çözüm: "temizleyici" TEHLIKELI_LEMMA_KOKLERI
kümesine eklendi - artık hiçbir sözlük kelimesinin lemma indeksinde
anahtar olarak bulunmuyor, bu yüzden "temizlenmişti/temizlendiği" gibi
çekimler artık ona sızamıyor. Kelimenin kendisi ("temizleyici") METİNDE
BİREBİR geçtiğinde hâlâ normal şekilde Personel'e eşleşmeye devam ediyor
(bilinen, kabul edilmiş ödünleşim: bu kelimenin ÇEKİMLİ hallerini artık
lemma yoluyla yakalayamıyoruz - kullanıcı bunu önemsiz bulduğu için kabul
etti).

=======================================================================

V15 EKLEMESİ (20032877-boyutayirma.xlsx üzerinde gözlenen gerçek veri
bulgusu, satır 943, 2026-09-25): "Ara kattaki ısıtma korkunç; nefes almak
için resepsiyondan bir vantilatör ödünç almak zorunda kaldık." gibi AÇIKÇA
oda konforu (ısıtma) konulu bir cümle yanlışlıkla Personel'e gidiyordu.
Kök neden: tam olarak temizleyici ile AYNI desen ama tetikleyici çekim eki
bu sefer daha da sıradan - "resepsiyondan" basitçe "resepsiyon"(isim) +
"-dan"(hal eki), zeyrek'in lemma'sı zaten "resepsiyon"un kendisi. Sözlükte
"resepsiyon" sabit Personel olduğu için, MEKANDAN bahseden ("resepsiyona
gittik", "resepsiyondan anahtar aldık" gibi personelin davranışıyla hiç
ilgisi olmayan) her cümle de otomatik Personel'e sızıyordu. Kullanıcı
onayı: "bu kötü bu kısımda yüzey eşleştirmesi uygulayalım" - yani V11/V14
ile AYNI çözüm: "resepsiyon" TEHLIKELI_LEMMA_KOKLERI kümesine eklendi.
Kelimenin kendisi ("resepsiyon") METİNDE BİREBİR geçtiğinde hâlâ normal
şekilde Personel'e eşleşmeye devam ediyor (bilinen, kabul edilmiş
ödünleşim: "resepsiyonda/resepsiyondan/resepsiyona" gibi çekimli halleri
artık lemma yoluyla yakalayamıyoruz).

=======================================================================

V16 EKLEMESİ (7cfec8cf-boyutayirma.xlsx üzerinde gözlenen gerçek veri
bulgusu, 2026-09-25): V15'ten SONRA bile satır 415/433/737/1016/1166/
1228/1313 gibi satırlar TEKRAR "temizleyici->Personel(lemma)" ile yanlış
eşleşmeye devam etti - kod düzeyinde "temizleyici" hâlâ kümede olduğu
doğrulandığı hâlde sızıntı sürdü. Kullanıcının açıklaması: sözlükteki
gerçek/orijinal kayıt "temizlikçi" (temizlik personeli anlamında, meşru
bir Personel kelimesi) - "temizleyici" ise zeyrek'in "temizlikçi"
kelimesinin KENDİSİ için ürettiği belirsiz lemma adaylarından biri (tıpkı
"temizlenmişti"nin "temiz"/"temizleyici" adaylarını üretmesi gibi, bu kez
kaynak sözlük kelimesi "temizlikçi" olsa da zeyrek onu ayrıca
"temizleyici" köküne de indirgeyebiliyor). V14 sadece "temizleyici"
string'ini korumaya almıştı; gerçek sözlük kelimesi "temizlikçi" ise hiç
korunmuyordu. Çözüm (aynı GENEL desen, kelime değil KÖK bazında):
"temizlikçi" de TEHLIKELI_LEMMA_KOKLERI kümesine eklendi - artık ne
"temizleyici" ne de "temizlikçi" hiçbir sözlük kelimesinin lemma
indeksinde anahtar olarak bulunmuyor. Her iki kelime de METİNDE BİREBİR
(yüzey) geçtiğinde hâlâ normal şekilde Personel'e eşleşmeye devam ediyor.

=======================================================================

V17 EKLEMESİ (61ee3cfe-sozlukler.xlsx üzerinde kullanıcının doğrudan
sorularıyla bulunan gerçek boşluk, 2026-09-26): "Tüm mobilyalar çizikti."
gibi bir cümlede "mobilya" (sözlükte Değişir/Değişken, Boyut=odakonforu,
AK1=temizlik) ile "çizikti" (sifat sayfasında Değişken, Boyut=yiyecek
içecek, alternatif=[Oda Konforu, otelgenel]) sözlükte İKİSİ DE değişken -
sabit hiçbiri değil (kullanıcı düzeltmesi: "tabak sabit değil ki,
değişken"). Eski davranışta, hiç sabit yokken çalışan "serbest değişken
oyu" mekanizması her kelimenin SADECE kendi BİRİNCİL boyutuna 1 oy
veriyordu (alternatifler hiç sayılmıyordu) - bu yüzden "mobilya"
(birincil=odakonforu) ile "çizikti" (birincil=yiyecek içecek, odakonforu
sadece ALTERNATİFİ) arasındaki gerçek örtüşme hiç görülmüyor, ikisi ayrı
ayrı 1'er oy alıp yapay bir eşitliğe (İncelenecek) düşüyordu - oysa
"çizikti"nin odakonforu alternatifi "mobilya"nın birincili ile açıkça
aynı konuyu (mobilyanın durumu) anlatıyor. Kullanıcı onayı: "o değişkenin
[başka bir kelimenin] boyutuyla örtüşen bir alternatif boyutu varsa [bu
boyut] kazansın, aksi halde kendi birincil/alternatif boyutlarına
bakılsın". Çözüm (genel kural): `degisken_serbest_oy_sayimi` artık önce
TÜM değişken kayıtların TAM aday kümeleri (birincil+alternatifler)
arasında en az 2 farklı kaydın PAYLAŞTIĞI bir boyut var mı diye bakıyor;
varsa bu "anlaşmaya" dahil olan kayıtlar kendi birincilleri yerine
ANLAŞILAN boyuta oy veriyor (mobilya+çizikti örneğinde: odakonforu artık
net 2 oyla kazanıyor). Örtüşme YOKSA (tek başına bir değişken kelime ya da
birbiriyle hiç örtüşmeyen değişken kelimeler), fonksiyon TAMAMEN ESKİ
davranışa dönüyor - önceki TÜM doğrulanmış satırlar (V1-V16 regresyon
testleri dahil) değişmeden korunuyor.

=======================================================================

V18 EKLEMESİ (68ecef6c-boyutayirma.xlsx üzerinde bulunan gerçek REGRESYON,
2026-09-26): V17'nin ilk hâli bir boyutu SADECE iki kaydın ALTERNATİFİNDE
geçmesiyle bile (hiçbirinin gerçek birincili olmasa da) "anlaşma" sayıyordu.
GERÇEK ÖRNEK (satır 536): "Üç havuz vardı: *Sessiz havuz - çocuklara izin
verilmez" - V17 ÖNCESİ doğru sonuç (rekreasyon, 2-1) V17 SONRASI "otel
genel"e (3 oy) döndü, çünkü "otel genel" hem "sessiz"in birincili hem
"havuz"un HER İKİ tekrarının da alternatifiydi. Aynı desen satır 541'de
"temizlik" ile de görüldü (ne "havuz"un ne "havlu"nun birincili temizlik
değildi, ikisinin de sadece alternatifiydi). Kullanıcı kararı: "rakipsiz
kaldıklarında kazansınlar". Çözüm: `degisken_serbest_oy_sayimi` artık (a)
bir boyutun anlaşmayı kazanabilmesi için katılımcılardan EN AZ BİRİNİN
kendi GERÇEK birincili olmasını şart koşuyor (salt alternatif-alternatif
çakışması artık yetmiyor), (b) "otel genel" özel olarak, uygun bir rakibi
varsa (V8/V9'daki AYNI ilke) anlaşmayı kazanamıyor, sadece tek başına
(rakipsiz) kalırsa kazanabiliyor. Bu, satır 536 ve 541'i eski doğru
davranışlarına geri döndürürken, orijinal V17 bulgusunu (mobilya+çizikti,
odakonforu mobilya'nın kendi birincili olduğu için hâlâ kazanıyor) bozmadan
koruyor.

=======================================================================

V19 EKLEMESİ (kullanıcının gerçek yorum örneği, 2026-09-26): "havuzlar
toplam alana göre nispeten küçük (suyun içindeki palmiye ağaçları güzel
ama biraz gereksiz)." ve "Küçük bir dezavantajı, denize biraz yürüyerek
ulaşmak gerekmesi olabilir (en kısa yol yaklaşık 20 dakika)." satırlarında
"küçük" (sifat sayfası, Tur=Değişken, Boyut=Oda Konforu) sırasıyla "havuz"
(ozne sayfası, Boyut=Rekreasyon) ve "deniz" (ozne sayfası, Boyut=otel
genel) ile aynı fragmanda geçtiğinde, sabit hiç yokken serbest oy
mekanizması "küçük"ün kendi birincili (odakonforu) ile "havuz"/"deniz"in
kendi birincilini EŞİT sayıp gereksiz yere İncelenecek'e düşürüyordu.
Kullanıcının kararı (gerçek alıntı): "ben şunu diyorum deniz ve havuz
burada özne statüsünde bu durumda öznenin önceliği olmalı... küçük bir
sıfat tek başına boyut belirlemesi için temiz kirli gibi çok kesin bir
anlamı olmalı. ama burada özneyi vurguluyor bundan dolayı özneye kayması
gerekiyor boyutun." Yani: temiz/kirli gibi KESİN (Sabit) sıfatlar zaten bu
fonksiyona hiç girmeden kendi başlarına kazanıyor (sabit_sayim üzerinden);
ama küçük/büyük gibi GÖRECELİ (Değişken) bir sıfat, cümlede net bir ÖZNE
(ozne sayfası kökenli bir kayıt) varsa, kendi bağımsız oyunu bırakıp
ÖZNENİN boyutuna oy vermeli. Çözüm: `SozlukKaydi.kaynak_sayfa` alanı
kullanılarak `degisken_kayitlar` artık (birincil_boyut, [adaylar],
kaynak_sayfa) 3'lüsü olarak tutuluyor; `degisken_serbest_oy_sayimi`
içinde, kaynak_sayfa="ozne" olan kayıtlar arasında net bir tek kazanan
varsa (kendi aralarında eşitlik yoksa), kaynak_sayfa="sifat" olan TÜM
kayıtlar kendi birincilleri yerine bu özne boyutuna oy veriyor. Özne
kayıtları kendi aralarında da eşitse, ya da hiç özne ya da hiç sifat
kaydı yoksa, bu kural devre dışı kalıp V17/V18 anlaşma mantığına
(değişmeden) devam ediliyor. duygu/davranisniyet/yuklem gibi başka
sayfalardan gelen değişken kayıtlar bu kuralın kapsamı dışında, eskisi
gibi kendi birincillerine oy veriyor.

=======================================================================

V20 EKLEMESİ (kullanıcının gerçek yorum örneği, 2026-09-26): "Oda günlük
olarak temizleniyordu, ancak her zaman tam olarak değil; bazen yerlerde
lekeler vardı ve banyo bir haftadır temizlenmemişti." gibi AÇIKÇA temizlik
konulu bir cümle, "temizleniyordu"/"temizlenmemişti" (temizlemek fiilinin
çekimleri) zeyrek'te "temizlemek" köküne indirgendiğinde, sözlükteki
"temizleyici" (Personel) kaydının KENDİ lemma adaylarından biri de
"temizlemek" olduğu için oraya köprüleniyordu (teşhis: sabit=yok,
"Personel önceliği" ile 4x temizleyici->Personel(lemma) - cümledeki 2
çekim x sözlükteki 2 kayıt). Kullanıcı onayı (gerçek alıntı): "temizlik
önceliklidiydi." V14/V16 sadece "temizleyici"/"temizlikçi" YÜZEY
string'lerini korumaya almıştı; bu köprü bir kök DAHA derindeydi
("temizlemek" fiilinin kendisi, "temizleyici" kelimesinin KENDİ lemma
adaylarından biri). Çözüm (aynı GENEL desen, bir kök daha derinde
tekrarı): "temizlemek" de TEHLIKELI_LEMMA_KOKLERI kümesine eklendi -
artık "temizleyici"/"temizlikçi" sözlük kayıtları "temizlemek" kökü
üzerinden de hiçbir çekimli fiile (temizlendi/temizleniyor/
temizlenmemiş/vb.) köprülenmiyor. "temizleyici"/"temizlikçi" kelimeleri
METİNDE BİREBİR (yüzey) geçtiğinde hâlâ normal şekilde Personel'e
eşleşmeye devam ediyor.

=======================================================================

V21 EKLEMESİ (kullanıcının 558 satırlık ikinci tur elle etiketlemesi
sonrası - "işaretlediklerinin altına kendi düşüncelerini yazdığı" tur,
2026-10-01): iki ayrı, bağımsız düzeltme içeriyor.

1) "Bütün gün bir şeyler yaparak, bir yerlere giderek geçirdik." (satır
   133) gibi cümlelerde "bütün" kelimesi kapsam sözlüğünde "dagit"
   (7 boyuta birden yazma) tetikleyicisi olarak işaretli, ama burada
   ZAMAN ifadesi ("bütün gün") olarak kullanılmış - hiçbir boyutu
   dağıtma anlamı taşımıyor. Kullanıcı onayı: "sadece otel genelde
   olmalıydı". Çözüm: `fragmani_esle` artık "tüm/bütün/hepsi/tamamı"
   gibi bir kelimenin HEMEN ARDINDAN bir zaman ismi (gün/hafta/ay/yıl/
   sene/saat/dakika - bkz. ZAMAN_ISIMLERI_DAGIT_ISTISNASI) geldiğini
   görürse, o TEK geçişi broadcast tetikleyicisi SAYMIYOR (fragmanda
   başka, zaman ifadesi olmayan bir dagit kelimesi varsa o yine normal
   çalışır). Ayrıca aynı yerde, ileride sözlüğe "her şey" gibi İKİ
   kelimelik bir kapsam kaydı eklenirse onu da yakalayabilecek bir
   ikili-kombinasyon kontrolü eklendi (şu an sözlükte böyle bir kayıt
   yoksa bu kontrol hiçbir şeyi değiştirmez).

2) En sık tekrarlanan tek hata kalıbı: bir çalışana İSMİYLE teşekkür
   edilen/onun davranışından bahsedilen cümleler ("Derya...her şeyi
   yapıyorlar", "Koray tarafından çok iyi hizmet aldık", "Süleyman
   tarafından...karşılandık", "Djamel'e özel teşekkürler", "Ercan
   Abi'ye şahsen çok teşekkür ederim" gibi kullanıcının 20'den fazla
   örnek bulduğu bir kalıp) sözlükte isim diye bir kavram OLMADIĞI için
   hiç eşleşme üretmiyor, ya "otel genel"e düşüyor ya da yanlış bir
   fragmandan MİRAS alıyor. Kullanıcı kararı ("dene, test et"): tam bir
   isim listesi tutmak yerine GENEL bir yüzey deseni denendi - bkz.
   `isim_davranis_personel_sinyali_var_mi`: fragmanda (a) BÜYÜK HARFLE
   başlayan, bilinen bir bağlaç/zamir/jenerik otel kelimesi OLMAYAN bir
   kelime (muhtemelen özel isim; cümlenin İLK kelimesi hariç tutulur,
   çünkü Türkçe'de her cümle zaten büyük harfle başlar ve bu konumda
   tek başına hiçbir isim sinyali taşımaz - "X tarafından" kalıbı bu
   kuralın TEK istisnası, çünkü "tarafından" kelimesi kendisinden önceki
   kelimeyi gramer olarak KESİN bir özne/fail yapar) VE (b) bir kişisel
   davranış/hizmet fiili ipucu (teşekkür, karşıladı, ilgilendi, yardımcı
   oldu, hizmet verdi/aldı, seçimleriydi, götürdü, yönlendirdi - bkz.
   PERSONEL_DAVRANIS_FIIL_IPUCLARI) aynı fragmanda birlikte geçiyorsa,
   fragman Personel'e yönlendiriliyor. Bu kural SADECE sözlükte HİÇBİR
   eşleşme yoksa devreye giriyor (var olan gerçek bir sözlük eşleşmesini
   ASLA ezmiyor) ve miras denemesinden ÖNCE kontrol ediliyor (somut bir
   yerel sinyal, başka bir fragmandan gelen zayıf bir mirastan daha
   güvenilir). BİLİNEN RİSK (kullanıcıya açıkça bildirildi, gerçek
   veride izlenmesi gerekiyor): yer adları ve marka isimleri de (Kemer,
   Asteria, Girit, Club Med, TUI, Héliade, Grand Ring gibi) büyük harfle
   başladığı için teorik olarak yanlış pozitif üretebilir - bunun
   gerçek etkisi ilk büyük çalıştırmadan sonra birlikte değerlendirilip
   gerekirse BUYUK_HARF_ISTISNALARI kümesi genişletilecek.

V22 EKLEMESİ (kullanıcının V21+sözlük-eklemeleri sonrası gerçek veride
yaptığı 90 satırlık karşılaştırma, 2026-10-01): V21'in isim+davranış
kuralı SADECE sözlükte "hiçbir eşleşme yoksa" çalışacak şekilde
yazılmıştı. Gerçek veride tam da bu kuralın hedeflediği örneklerin
çoğunda ("Gulnara'ya çok teşekkürler!", "Koray tarafından çok iyi hizmet
aldık.", "Süleyman tarafından...karşılandık.") kuralın hiç tetiklenmediği
görüldü - çünkü bu cümlelerde "teşekkürler" (otel genel sabit kelime),
"hizmet" (Değişken, birincili otel genel) veya "büyük" (Değişken,
birincili odakonforu) kelimesinin KENDİSİ zaten tek başına bir sözlük
eşleşmesi üretiyor, "eşleşme yok" şartı hiç sağlanmıyor ve isim+davranış
sinyaline hiç bakılmadan sözlüğün kendi (yanlış) kararı kullanılıyor.
Kullanıcı kararı: "davranış + isim varsa mutlaka personelde olsun" - bu
bir SÖZLÜK değişikliğiyle çözülemez, çünkü "bilinmeyen büyük harfli
kelime = muhtemel özel isim" tespiti zaten sadece kodda var, sözlükte
"isim" diye bir kavram tanımlı değil (tanımlı olsaydı zaten "bilinmeyen"
olmazdı). Çözüm kodda: artık isim+davranış sinyali, eşleşme TAMAMEN boş
olmasa bile, eşleşen kayıt sayısı TAM OLARAK 1 ise (yani tek, zayıf bir
sözlük sinyali varsa - ister tek bir sabit kelime olsun ister sabit hiç
yokken tek bir değişkenin serbest oyu olsun) ve mevcut karar zaten
Personel değilse, bu zayıf sinyali ezip Personel'e çeviriyor. Bilinçli
olarak DAR tutuldu: eşleşen kayıt sayısı 2 veya daha fazlaysa (ör. satır
395'teki "Djamel'e...teşekkürlerimizi sunuyoruz" cümlesinde "otel",
"konaklama", "sorun" gibi 4 ayrı kelime otel genel'e işaret ediyor) kural
devreye GİRMİYOR - çünkü orada sözlüğün kararı artık "zayıf" değil, çok
kelimeli gerçek bir çoğunluk; bunu da ezmek çok daha riskli yanlış
pozitifler üretebilirdi. Bu sınır nedeniyle satır 395 gibi birkaç örnek
hâlâ düzelmiyor - bu bilinen, kasıtlı bir sınırlama.

V23 EKLEMESİ (558 satırlık karşılaştırmanın "hâlâ yanlış" grubunun
gruplandırılması, 2026-10-01): "hizmet", "hizmetçi", "anlayışlı",
"bilgili" kelimeleri TEHLIKELI_LEMMA_KOKLERI kümesine eklendi - zeyrek bu
kelimelerin ilgisiz çekimlerini (hizmeti, hizmetleri, anlayışı,
bilgilere vb.) yanlışlıkla bu sözlük kayıtlarına köprülüyordu (detaylar
için bkz. TEHLIKELI_LEMMA_KOKLERI tanımının yanındaki V23 yorumu).

V24 EKLEMESİ (kullanıcının "56 hâlâ yanlış" grubunu tartıştığımız tur,
2026-10-01): iki ayrı, bağımsız değişiklik içeriyor.

A) Miras mimarisi artık İKİ YÖNLÜ (sandviç doldurma). V5'ten beri aynı
kişinin (Sıra No) bir fragmanı eşleşme üretmediğinde SADECE GERİYE
(önceki somut fragmana) bakılıyordu. Gerçek veride "2=Personel,
3=belirsiz, 4=Personel" gibi dizilerde 3. fragmanın da açıkça Personel
olması gerektiği, ama "2=Personel, 3=belirsiz, 4=yiyecek içecek" gibi
ÇELİŞEN komşularda ise daha şüpheci davranılması gerektiği görüldü.
Kullanıcı kararı (tam alıntı): "kişinin örneğin 2 satırdaki yorumu
personelle ilgili olsun, 3.sü belirsiz olsun, 4.sü de personelle ilgili
olsun, bu durumda mutlaka 3'e de personel konulsun" + "2 personel 3
belirsiz 4 yiyecek içecek - burada şüpheci davransın ama üstteki satıra
uydursun" + "2 personel 3 belirsiz 4 belirsiz ise 5'e de baksın, o da
personelse ikisinde de personel yapsın". Netleştirme soruları sonrası
("şüpheci" ne demek, uyuşmazlık DEVAM ederse ne olsun) kullanıcı: düşük
güvenli atamalarda İncelenecek işaretlenmesin, sadece Teşhis metnine not
düşülsün; sonraki fragman uyuşmazsa da AYNI (üstteki/önceki) kurala
devam edilsin - ayrı bir özel durum yaratılmasın.

Uygulama: `main()`'in satır-satır akan işleme döngüsü, aynı kişinin TÜM
fragmanlarını önce bir grupta toplayıp (bkz. `_grubu_kapat`), sonra
`_grubu_doldur` ile SOLDAN SAĞA dolduracak, en son `_grubu_yaz` ile
çıktıya yazacak şekilde yeniden yapılandırıldı (write_only Workbook geriye
dönük satır düzenlemeyi desteklemediği için bir grubun hiçbir satırı, o
grup tamamen karara bağlanmadan yazılmaz). Her "belirsiz" fragman hem
GERİYE (zaten işlenmiş/doldurulmuş NİHAİ hale bakarak) hem İLERİYE (henüz
işlenmemiş ORİJİNAL hale bakarak - ileride DOLDURULACAK bir "belirsiz"
henüz somut sayılmaz, atlanıp daha ileri bakılır) taranır: önceki VE
sonraki SOMUT fragman AYNI boyuta sahipse yüksek güvenle o boyuta
doldurulur (sandviç); sadece önceki varsa (ya da sonraki FARKLIYSA) yine
önceki boyuta doldurulur ama farklıysa Teşhis'e "DÜŞÜK GÜVEN" notu
düşülür; önceki hiç yoksa (grubun başı) V23-öncesi davranış aynen
korunur (varsayılan otel genel). Broadcast, boş ve gerçek-eşitlik
(İncelenecek) satırları hem geriye hem ileriye taramada V5'teki gibi
ŞEFFAF sayılır (zincir üzerlerinden atlanır). Doldurulan bir belirsizlik,
kendisinden SONRAKİ belirsizlikler için de somut bir çapa sayılır - V5
zaten "miras alınan boyut da ileri taşınır" diyordu, bu ilke korunuyor,
sadece artık iki yönlü çalışıyor.

B) Yeni, daha basit bir ikinci sinyal eklendi: `ikinci_sahis_duygu_sinyali_var_mi`
- fragmanda bir ikinci şahıs zamiri ("sizi/seni/size/sana") VE bir
sevgi/duygu fiili ("seviyorum", "özledim", "unutmayacağız" vb.) birlikte
geçiyorsa, isim aramadan DOĞRUDAN Personel sinyali sayılır (kullanıcı:
"Sizi seviyorum!" gibi cümleler "insana yakışır ifadeler", muhtemelen
personele yönelik). `isim_davranis_personel_sinyali_var_mi` ile BİRLİKTE
`ek_personel_sinyali_var_mi` içinde (OR) kontrol ediliyor - hem V21'in
"eşleşme yok" dalında hem V22'nin "tek zayıf eşleşme" ezme mantığında TEK
bir çağrı noktası.

Kullanıcıya AYRICA iletildi (kod DEĞİŞİKLİĞİ değil, sözlük önerisi):
"insan", "kız", "kişi" gibi genel insan-adı kelimelerinin ozne sayfasına
Değişken (birincil=Personel, alternatif=otel genel) olarak eklenmesi -
"Harika insanlarla tanıştım!", "Bu kız." gibi örnekler bu yolla,
mevcut serbest-değişken-oyu mekanizması üzerinden, hiçbir kod
değişikliği gerekmeden çözülebilir.

V25 EKLEMESİ (gerçek V24 çalıştırmasının (c6830cd5-boyutayirma.xlsx)
90 vakalık karşılaştırmasında bulundu, 2026-10-01): V23'te "anlayışlı" ve
"bilgili" için "hizmetçi" ile AYNI sorun geçerli DEĞİL varsayılıp daha
basit bir çözüm uygulanmıştı (sadece kelimenin kendisini bloke etmek).
Gerçek veri bu varsayımı çürüttü: satır 492-494/497 V22'den V24'e HİÇ
değişmeden hâlâ "anlayışlı->Personel(lemma)"/"bilgili->Personel(lemma)"
ile yanlış veriyordu - yani bu ikisi de aslında hizmet/hizmetçi'yle AYNI
(paylaşılan kök) desene sahipmiş. Çözüm: "anlayış" ve "bilgi" kökleri de
TEHLIKELI_LEMMA_KOKLERI'ne eklendi (detaylar için bkz. kümenin yanındaki
V25 yorumu). Bu turun 90 vakalık genel sonucu: düzeldi 17->20 (+3: satır
47 artık yeni ikinci-şahıs+duygu sinyaliyle, 213 ve 496 artık düzeltilmiş
hizmet/hizmetçi köprüsüyle doğru), hâlâ yanlış 56->53, confirm_ok/
confirm_bozuldu sayıları DEĞİŞMEDİ (confirm_bozuldu'daki 2 satır -351,
403- V22'den beri zaten böyleydi, V24'ün YENİ bir regresyonu değil). 90
vaka DIŞINDA GÖZLENEN 3 satır daha değişti (28, 296, 382) - 296 ve 382
sözlüğün kendi "hizmet"=otel genel tanımına artık doğru uyuyor (gerçek
düzelme); 28 ("...yönetici Rafik'e çok minnettarız") hâlâ yanlış ama bu
V24'ün YARATTIĞI bir sorun değil, önceden hizmet/hizmetçi hatasının
TESADÜFEN maskelediği, "yönetici" kelimesinin sözlükte/sinyal listesinde
olmaması gibi AYRI, önceden beri var olan bir boşluğun artık görünür hale
gelmesi - ayrı bir tur olarak ele alınmalı.

V26 EKLEMESİ (6fdd699c-boyutayirma.xlsx - 999 satırlık yeni/büyük test
setinin etiketsiz doğruluk incelemesi sırasında bulundu, kullanıcı
talebiyle doğrulandı, 2026-10-01): "para" (4 harf) MIN_LEMMA_UZUNLUGU=5
eşiğinin altında kaldığı için hiçbir zaman lemma köprüsü kurmuyordu -
"Paranın karşılığını fazlasıyla veriyor!!!" gibi açıkça ücret konulu bir
cümle, çekimli "Paranın" kelimesi sözlükteki "para" (ücret) kaydına hiç
bağlanamadığı için bazen yanlışlıkla varsayılan otel genel'e düşüyordu.
Kullanıcı: "para için lemmaya girmesin önemli bir kelime, yine tl euro
avro dolar gibi kelimelerde girmesin, bunların tümü ücret ile ilgili" -
yani bu döviz/para birimi kelimeleri kısalık filtresinden MUAF
tutulmalı. Çözüm: yeni LEMMA_UZUNLUK_ISTISNASI kümesi ({"para", "tl",
"euro", "avro", "dolar"}) eklendi, lemma_guvenilir_mi artık önce bu
kümeyi kontrol ediyor (detaylar için bkz. kümenin yanındaki V26 yorumu).
"et"/"yer" gibi DİĞER kısa kelimeler (V5/V6'nın asıl koruduğu, yaygın
fiil köklerine çarpan riskli adaylar) bu istisnadan ETKİLENMEDİ, hâlâ
normal şekilde elenmeye devam ediyor - sadece bu 5 döviz/para kelimesi
istisna.

V27 DÜZELTMESİ (aynı 1K'lık doğruluk incelemesi sırasında, kullanıcının
"hangi satırları nasıl etikettin" sorusuna cevap hazırlarken bulundu,
2026-10-01): V21'in "bütün/tüm/hepsi/tümü/tamamı + zaman ismi (gün/
hafta/ay/...)" broadcast istisnası (bkz. ZAMAN_ISIMLERI_DAGIT_ISTISNASI)
SADECE yüzey (birebir metin) taramasında uygulanıyordu. Gerçek veride
TAM OLARAK V21'in kendi örnek cümlesi (satır 133: "Bütün gün bir şeyler
yaparak, bir yerlere giderek geçirdik.") hâlâ YANLIŞLIKLA broadcast
oluyordu - yani bu istisna GERÇEK zeyrek üzerinde hiç işe yaramamıştı
(V23'ün "anlayışlı/bilgili" ve V25'in aynı deseniyle AYNI tür hata:
teorik/izole testte doğru görünen bir düzeltme, gerçek veride eksik
kalmış). Kök neden: kapsam/dagit kelimeleri sözlük kaydı SAYILMADIĞI
için "bütün" token'ı tuketildi[] olarak işaretlenmiyor - yüzey taraması
istisnayı uygulayıp dagit_bulundu'yu False bıraktıktan SONRA, aynı
"bütün" token'ı ikinci kez LEMMA yedek döngüsünde de işleniyor; zeyrek'in
"bütün" için ürettiği öz-referans lemma adayı yine dagit_kelimeleri
kümesinde bulunduğu için, bu döngü istisna kontrolü OLMADAN doğrudan
dagit_bulundu = True yapıp yüzey seviyesindeki istisnayı sessizce
eziyordu. Çözüm: lemma yedek döngüsündeki dagit kontrolüne de AYNI
zaman-ismi istisnası eklendi (bkz. fragmani_esle içindeki V27 yorumu) -
artık yüzey ve lemma yolları tutarlı. Kullanıcının sözlüğüyle (gerçek
kapsam sayfası) izole test edilip doğrulandı: "Bütün gün ..." ve "Tüm
hafta ..." artık broadcast OLMUYOR, "Her şey mükemmeldi, tüm personel
harikaydı." ve "Hepsi müthişti!" gibi GERÇEK kapsayıcı ifadeler hâlâ
normal şekilde broadcast oluyor (regresyon yok).

V28 EKLEMESİ (kullanıcının 1K'lık rapor dosyasına satır bazında yorum
yazması üzerine, 2026-10-01): satır 153 örneği - "...öncelikle
resepsiyondan [isim] hanım bizi odalar hazırlanırken hemen öğle yemeği
salonuna yönlendirdi." - kullanıcı: "personele atamalısın" dedi. Bu
cümlede 'oda'/'yemek' GERÇEK EŞİTLİK yaratıyor (ikisi de 1'er sabit oy),
ama V22'nin "2+ kayıt varsa isim sinyaline dokunulmuyor" kuralı bu GERÇEK
EŞİTLİK durumunu da (yanlışlıkla) kapsıyordu - oysa bir eşitlikte zaten
KAZANAN bir çoğunluk yok, korunacak bir şey yok. Çözüm: isim+davranış/
ikinci-şahıs+duygu sinyali artık GERÇEK EŞİTLİK (incelenecek_mi=True)
durumunu da ezebiliyor - NET bir çoğunluk kararına (incelenecek_mi=False)
hâlâ dokunulmuyor (V22'nin asıl amacı korundu, izole testle doğrulandı).

ÖNEMLİ NOT (satır 153'ün KENDİSİ bu düzeltmeyle hâlâ çözülmüyor,
kullanıcıya ayrıca bildirildi): isim_davranis_personel_sinyali_var_mi
büyük harfle başlayan bir özel isim adayı arıyor (bkz.
_ozel_isim_adayi_mi), ama satır 153'teki "elif" KÜÇÜK harfle yazılmış
(ham/özensiz veri girişi) - bu yüzden isim sinyali bu satırda hiç
tetiklenmiyor, V28 devreye bile girmiyor. Büyük harf şartını gevşetmek
(küçük harfli kelimeleri de isim adayı saymak) çok daha geniş çaplı yanlış
pozitif riski taşır (BUYUK_HARF_ISTISNALARI listesi zaten her yaygın
kelimeyi kapsayamaz) - bu yüzden şimdilik YAPILMADI, kullanıcının kararına
bırakıldı (bkz. kullanıcıya iletilen rapor).

V29 EKLEMESİ (kullanıcı onayı, "bence belirsizlerde önceki özneye
bakabiliriz", 2026-10-01 - satır 417 "Bu da gerekliydi." örneği):
bir fragman İŞARET ZAMİRİYLE ("bu/şu/bunlar/şunlar") BAŞLIYORSA, bu
dilbilgisel olarak AÇIKÇA önceki fragmana/cümleye gönderme yapıyor
demektir - rastgele bir "eşleşme yok" durumundan temelde farklı, kasıtlı
bir referans. Bu yüzden _grubu_doldur artık böyle bir fragmanı normal
'belirsiz' bir fragmandan DAHA YÜKSEK güvenle ele alıyor: geriye dönük
çapa (önceki somut fragmanın boyutu) bulunduğunda, ileri çapa farklı
olsa DA, hiç olmasa DA, artık "DÜŞÜK GÜVEN" notu düşülmüyor - bunun
yerine "V29: fragman işaret zamiriyle başlıyor, önceki fragmana AÇIKÇA
gönderme yapıyor" notuyla yüksek güvenle dolduruluyor (bkz.
onceki_cumleye_atif_var_mi ve _grubu_doldur içindeki V29 yorumu). Yeni
bir sayaç (atif_miras_sayisi) ile ayrıca raporlanıyor.

BİLİNÇLİ SINIRLAMA: sadece "bu/şu/bunlar/şunlar" ile BAŞLAYAN fragmanlar
kapsanıyor - "o/onlar" kasıtlı olarak DIŞARIDA BIRAKILDI (bkz.
ONCEKI_CUMLEYE_ATIF_KELIMELERI tanımındaki not) çünkü bunlar Türkçe'de
çok daha sık bir KİŞİYE işaret eder, önceki fragmanın KONUSUNA değil.
Ayrıca bu, kullanıcının önerdiği "önceki cümlenin öznesini algoritmaya
sokma" fikrinin TAM/genel hali değil - gerçek bir özne/referans çıkarımı
yapmıyor, sadece işaret zamiri sinyalini DÜŞÜK GÜVEN etiketini bastırmak
için kullanıyor (daha büyük bir özne-takip mimarisi ayrı bir tur olarak
ele alınabilir).

V30 EKLEMESİ (kullanıcı kararı, 2026-10-01 - 3K'lık test setindeki GERÇEK
EŞİTLİK örnekleriyle doğrulandı): "minibar" ve "buzdolabı" kelimeleri artık
görüldüklerinde DOĞRUDAN odakonforu'na gidiyor. Kök neden: bu iki kelime
sözlükte odakonforu altında SABİT kayıtlı olsa da, aynı fragmanda tek bir
rakip kelime (ör. "su"->yiyecek içecek, "restoran"->yiyecek içecek lemma)
geçtiğinde 1-1 EŞİT sayıma düşüp "incelenecek"e kayıyorlardı - örn. "Eksik
olan tek şey su dolu bir buzdolabı." ve "...minibar hiç doldurulmadı)))
suyu restorandan kendimiz taşıdık." ikisi de GERÇEK EŞİTLİK üretiyordu.
Kullanıcı kararı: "minibar görünce doğrudan oda konforuna koy, buzdolabı
gördüğünde doğrudan oda konforuna koy." Uygulama temizlik/Personel/ücret
ile AYNI "öncelik" mantığını (bkz. _baskin_boyut_kazanir_mi: kendi sabit
sayımı rakiplerinden KESİN OLARAK düşük değilse kazanır) kullanıyor, ama
BÜTÜN odakonforu boyutuna değil, SADECE bu iki kelime sabit eşleştiğinde
devreye giren dar kapsamlı bir kural (bkz. ODAKONFORU_DOGRUDAN_KELIMELERI,
_odakonforu_dogrudan_tetiklendi_mi, boyut_karari_ver içindeki e3 adımı) -
odakonforu'nun geneli (oda/yatak/vb.) hâlâ normal çoğunluk oylamasına tabi.

V31 EKLEMESİ (kullanıcı kararı, 2026-10-01 - gerçek örnek: "Votka ve Sprite
minik bardaklarda servis ediliyor." cümlesinde bardak(odakonforu) ile
servis(yiyecek içecek) GERÇEK EŞİTLİK üretiyordu): "bardak" kelimesi artık,
fragmanda BAŞKA bir kelimeden gelen sabit bir yiyecek-içecek eşleşmesi
varsa (yani "içilecek/yenilecek bir şeyle" birlikte geçiyorsa), konumdan/
bitişiklikten TAMAMEN bağımsız olarak doğrudan yiyecek içecek sayımına
dahil ediliyor. Kullanıcı kararı: "bardak kelimesi de genelde içilecek
şeyle bir arada olursa doğrudan yiyecek içeceğe aktarılsın." V12'nin
"bitişiklik" şartından (hemen önceki/sonraki kelime, arada başka kelime
girmemiş) daha GENİŞ: V12 sadece "temiz bardaklar" gibi TAM bitişik
durumları yakalıyordu, "bardak" ile içecek kelimesi arasına başka
kelime(ler) girdiğinde (gerçek örnekteki gibi) hiç tetiklenmiyordu. Bu yeni
kural, V12'nin bitişiklik çözümünden ÖNCE kontrol ediliyor - yani fragmanda
hem bitişik bir "temiz" (temizlik) HEM DE ayrı bir yiyecek-içecek kelimesi
varsa (ör. row 1414: "Servis veya temiz bardaklar..."), artık yiyecek
içecek kazanıyor; bu durum zaten önceden de İKİ boyuta (temizlik/yiyecek
içecek) gerçekçi şekilde değinen ŞÜPHELİ/sınırda bir cümleydi, kesin bir
gerilemeye yol açmıyor. Ayrı bir "içecek kelimeleri" listesi TUTULMUYOR -
tetikleyici sinyal zaten sözlüğün yiyecek-içecek sayfasından geliyor (bkz.
BARDAK_KELIMESI, boyut_karari_ver içindeki V31 notu).

V32 EKLEMESİ (kullanıcı kararı, 2026-10-01 - alt_cumle_bolme.py'nin V32
değişikliğine alternatif mimari): kullanıcı, boşluksuz nokta ("...var.sahuna
türk hamamı..." gibi) sorununun alt_cumle_bolme.py'de (segmentasyondan SONRA,
BAĞIMSIZ bir aşama) çözülmesi yerine, doğrudan BU dosyada - boyut atama
sırasında - çözülmesini istedi. Gerekçe: alt_cumle_bolme.py 2.7 milyon
satırlık GERÇEK veri setinde zaten saatlerce süren bir aşama ve kullanıcı
"bu yine saatlerce sürebilir mi?" diye haklı bir performans endişesi taşıdı;
ardından "bence bunu yapmayalım, başka fikrim var" diyip bu alternatif
mimariyi önerdi. Kullanıcının kendi kelimeleriyle: "boyut ayırma esnasında
ilk önce boşluksuz nokta ya da noktalar olup olmadığını kontrol edelim.
eğer varsa her bir noktaya kadar olan kısmın, yani iki nokta arasındaki
kısmı boyut atama için gerekli işlemlere tabi tutalım, ardından diğer iki
nokta arasını. yani mesela üç nokta olsun boşluksuz, ilk önce bunları
tespit edip 4 ayrı dizi haline getirsin ve her bir diziyi kendi içinde
hangi boyut diye tespit etsin ve ilgili sütuna boyuta yerleştirsin daha
temiz."

Uygulama: _ham_karar_hesapla fonksiyonunun EN BAŞINA (boş-fragman
kontrolünden hemen sonra, her şeyden ÖNCE) bir boşluksuz-nokta kontrolü
eklendi (bkz. _BOSLUKSUZ_NOKTA_DESENI / _boslukusuz_nokta_parcala - regex
ve parantez-güvenliği mantığı alt_cumle_bolme.py'nin V32 kuralıyla BİREBİR
AYNI, kod burada bağımsız bir kopya olarak tutuldu çünkü bu dosya
alt_cumle_bolme.py'yi import ETMİYOR, bkz. yukarıdaki AMAÇ bölümü). Eğer
fragmanda böyle bir sınır bulunursa, fragman N parçaya bölünüp HER PARÇA
KENDİ BAŞINA, _ham_karar_hesapla'ya YENİDEN (recursive) verilerek TAM
bağımsız bir boyut kararına (dagit/belirsiz/karar hepsi dahil) kavuşturulur
- yeni bir "coklu" tur tipi olarak döner: {"tur": "coklu", "fragman": ...,
"parcalar": [(parça_metni, parça_ham), ...]}. _grubu_yaz bu yeni türü
işleyip HER PARÇANIN kendi kararını KENDİ sütununa yazar - aynı sütuna
düşen birden fazla parça " | " ile birleştirilir (bkz. _coklu_hucreye_ekle).

Kapsam dışı bırakılan/basitleştirilen noktalar (kullanıcıya sonuçla birlikte
açıkça bildirilecek):
  - Parça içinde eşleşme YOKSA ("belirsiz"), bu satırın Sıra No grubundaki
    KOMŞU SATIRLARDAN miras alma (V5/V24 mekanizması) kasıtlı olarak
    devreye GİRMİYOR - sadece boyut_karari_ver([])'in kendi varsayılanına
    (ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU=True ise "otel genel") düşülüyor.
    Sebep: miras mekanizması SATIRLAR ARASI (aynı kişinin ayrı fragmanları)
    tasarlandı, bir TEK fragmanın kendi İÇİNDEKİ parçaları arası miras
    kullanıcı tarafından istenmedi ve ek karmaşıklık/risk getirirdi.
  - Bir parça GERÇEK EŞİTLİK (incelenecek) üretirse, o PARÇANIN metni HİÇBİR
    sütuna yazılmaz ama satırın genel İncelenecek bayrağı 1'e çekilir (diğer
    parçaların kendi sütunlarına yazılmasını ENGELLEMEZ) - yani bir satırda
    hem dolu boyut sütunları hem İncelenecek=1 birlikte görülebilir; bu,
    V31'e kadarki "İncelenecek=1 ise hiçbir sütun dolu olmaz" davranışından
    BİLEREK sapıyor çünkü artık "satır" değil "parça" birimi karar veriyor.
  - "dagit" (broadcast - "her şeyi güzeldi" tarzı) üreten bir parça, TÜM 7
    sütuna kendi metnini ekler (diğer parçaların kendi sütunlarına yazdığı
    metinle " | " ile birleşir) - standart dagit davranışının parça
    seviyesindeki doğal uzantısı.
  - _somut_mu (V24 miras çapası) "coklu" türünü "karar" saymadığı için
    (tur != "karar"), bu satır başka bir komşu satırın miras ÇAPASI olarak
    KULLANILMIYOR - tıpkı "dagit"/"bos"/incelenecek gibi. Ek bir kod
    değişikliği gerekmedi, _somut_mu zaten bunu kendiliğinden sağlıyor.
  - alt_cumle_bolme.py'deki V32 değişikliği (aynı boşluksuz-nokta kuralı)
    KASITLI OLARAK GERİ ALINMADI/dokunulmadı - kullanıcı onayı bekleniyor;
    ileride tam bir yeniden-segmentasyon çalıştırılırsa hâlâ faydalı
    olabilir, ama 2.7 milyon satırlık mevcut üretim akışı için ARTIK
    gerekli DEĞİL çünkü aynı sonuç burada, segmentasyonu tekrar çalıştırmaya
    gerek kalmadan elde ediliyor.

NOT (V33 ile ilişkisi): yukarıdaki "bir parça GERÇEK EŞİTLİK üretirse o
parçanın metni hiçbir sütuna yazılmaz" davranışı hâlâ GEÇERLİ, ama V33'ten
sonra çok daha SEYREK tetikleniyor - aşağıdaki V33 notuna bakınız: GERÇEK
EŞİTLİK artık önce kullanıcının öncelik sırasıyla çözülmeye çalışılıyor,
sadece o sırada YER ALMAYAN boyutlar arasında bir eşitlik kalırsa (pratikte
neredeyse hiç olmuyor) incelenecek'e düşülüyor.

V33 EKLEMESİ (kullanıcı kararı, 2026-10-01 - "bence ardaki bir parçanın
herhangi bir boyutta olmadığını otel genele koyabiliriz [ONAYLANDI, V32'de
zaten böyleydi, değişiklik gerekmedi] diğer durumlarda gerçek eşitlikleri
bence artık temizlik personel yiyecek içecek oda konforu ücret gibi
sıralamayla koyalım üstünlük sırasını yazdım sana. artık defalarca
incelemek istemiyorum."): boyut_karari_ver'in GERÇEK EŞİTLİK ürettiği İKİ
nokta da (f adımındaki "sabit sayım eşit" ve g adımındaki "değişken oyları
eşit" durumları) artık doğrudan incelenecek'e düşmeden ÖNCE kullanıcının
verdiği SABİT öncelik sırasına bakıyor: temizlik > Personel > yiyecek
içecek > odakonforu > ücret (bkz. GERCEK_ESITLIK_ONCELIK_SIRASI,
_esitligi_oncelikle_coz). Eşit kalan boyutlardan bu sırada EN ÖNCE geçeni
kazanır. Not: temizlik/Personel/ücret zaten d/e/e2 öncelik adımlarında
("_baskin_boyut_kazanir_mi") bu noktaya gelmeden ÖNCE kazanıyor olduğundan
(bir boyut kendi sabit sayımıyla eşitliğe ortak olduğunda zaten orada
kazanır), bu beş boyutluk liste PRATİKTE en çok yiyecek içecek/odakonforu
arasındaki (ve serbest değişken oyu durumunda nadiren temizlik/Personel/
ücret arasındaki) eşitlikleri çözüyor - rekreasyon ve otel genel listede
YOK, yani ikisi sırada olan herhangi bir boyutla eşitse kaybediyor (otel
genel zaten V9/V18'den beri eşitlik kazanamıyordu). Sıradaki boyutlardan
HİÇBİRİ eşit kalan kümede yoksa (ör. sadece rekreasyon kendi başına kalmış
olabilir ama bu zaten tek kazanan demektir, gerçek "hiçbiri yok" durumu
pratikte oluşmuyor), eski incelenecek=True davranışı GÜVENLİK AMACIYLA
aynen korunuyor - yani kullanıcı artık GERÇEK EŞİTLİK satırlarını NEREDEYSE
HİÇ görmeyecek, ama script hiçbir zaman "zorla" bir karar uydurmuyor.

V33 DÜZELTMESİ (gerçek 1K veri karşılaştırması, 2026-10-01, satır 153
örneği - "29agistos 3 Eylül tarihleri arasında.öncelikle resepsiyondan [isim]
hanım bizi odalar hazırlanırken hemen öğle yemeği salonuna yönlendirdi."):
ilk V33 sürümü, öncelik sırasını boyut_karari_ver'in KENDİ İÇİNDE, V22/V28
isim+davranış sinyali kontrolünden ÖNCE uyguluyordu - bu da GERÇEK EŞİTLİK'i
incelenecek_mi=False ile ERKEN kapatıp, _ham_karar_hesapla'daki V28 kontrolü
("gerçek eşitlik + isim/davranış sinyali -> Personel") hiç devreye giremeden
"[isim] hanım...yönlendirdi" gibi AÇIKÇA Personel'e işaret eden bir cümleyi
yiyecek içecek/odakonforu önceliğine kaptırıyordu - yani V33, V28'in zaten
çözdüğü bir sınıf vakayı "çalıyordu". Düzeltme: boyut_karari_ver artık
opsiyonel bir fragman parametresi alıyor (sadece _ham_karar_hesapla'nın asıl
çağrısında geçiliyor) ve HER İKİ V33 bloğu da önce "bu fragmanda isim+
davranış/ikinci-şahıs+duygu sinyali var mı" diye bakıyor - varsa öncelik
sırası hiç uygulanmıyor, GERÇEK EŞİTLİK olduğu gibi yukarı (V28'e) iletiliyor
ve orada Personel'e çevriliyor; yoksa V33 öncelik sırası eskisi gibi
çalışıyor. Sonuç: satır 153 artık doğru şekilde (sinyal üzerinden) ele
alınıyor, V33'ün asıl amacı (gerçek eşitliklerin çoğunu otomatik çözmek)
bozulmadan korunuyor.

=======================================================================

V34 EKLEMESİ (kullanıcı bulgusu + kararı, 2026-10-01 - "su parkındaki
aktivitelerden tam olarak yararlanamadık" örneği): ÇOK KELİMELİ sözlük
kayıtları (ör. "su parkı") BUGÜNE KADAR SADECE birebir yüzey biçimiyle
eşleşiyordu (bkz. yukarıdaki V2 notu ve "AÇIK VARSAYIMLAR" bölümündeki
ilgili madde) - "su parkındaki" gibi ÇEKİMLİ bir hali eşleşmiyordu, çünkü
2 kelimelik yüzey araması "su parkı" ile "su parkındaki" birebir aynı
olmadığı için başarısız oluyor, bu da döngünün hemen 1 kelimelik katmana
düşmesine ve "su" kelimesinin TEK BAŞINA (sözlükte ayrıca yiyecek içecek
anlamında kayıtlı) yanlış bir eşleşme vermesine yol açıyordu - kullanıcı
bunu "öncelik sırası sorunu" sandı ama kök neden farklıydı, kullanıcıya
ayrıca açıklandı.

Kullanıcıya SORULDU: bunun nedeni, çok kelimeli kayıtlar için zeyrek lemma
eşleştirmesinin TAMAMEN KAPALI olması (kod içinde
`if len(kelime_str.split()) != 1: return []` satırı, sayfa bazlı
lemma_kullan bayrağından BAĞIMSIZ, HER sayfa için geçerli bir blanket
kısıtlama). Bu kısıtlamanın asıl gerekçesi SADECE fiil kalıbı sayfalarını
(davranisniyet/yuklem - "aç kaldık"/"aç kalmadık" gibi birbirine ZIT
anlamlı kayıtların lemma üzerinden yanlışlıkla birbirine karışması riski)
ilgilendiriyordu - ama bu sayfaların zaten KENDİ ayrı güvenlik anahtarı
var (SOZLUK_SAYFA_SEMASI içinde lemma_kullan=False). ozne/sifat/duygu
sayfalarının çok kelimeli kayıtları (ör. "su parkı") bu riski TAŞIMIYOR,
yine de aynı blanket kısıtlamaya takılıyordu. Kullanıcıya iki seçenek
sunuldu: (A) sadece "su+park" için dar, özel bir bitişik-kelime kuralı
(bardak/minibar örneğindeki gibi), (B) GENEL: lemma_kullan=True olan
sayfalardaki (ozne/sifat/duygu) TÜM çok kelimeli kayıtlar için lemma
eşleştirmesini aç, davranisniyet/yuklem dışarıda kalmaya devam etsin.
Kullanıcı kararı: "genel kapsamlı olanı yapalım" (seçenek B). Kullanıcı
ayrıca sordu: "bu durumda sözlükte su park şeklinde mi yer almalı" -
HAYIR, sözlükte hiçbir değişiklik gerekmiyor, düzeltme tamamen algoritmik
(sözlükteki "su parkı" yazımı AYNEN kalıyor).

UYGULAMA:
- `SozlukKaydi`'ye yeni bir alan eklendi: `obek_lemmalari` - 2+ kelimelik
  bir kaydın HER kelimesi için AYRI birer zeyrek lemma-adayı kümesi
  (liste içinde set, kelime sırasına göre). Tek kelimelik kayıtlarda
  (kelime_sayisi==1) hep None - onlar zaten mevcut `lemma_adaylari`
  alanını kullanmaya devam ediyor, bu alan DEĞİŞMEDİ.
- Bu yeni alan, `_lemma_adaylari_hesapla` ile AYNI sayfa-bazlı güvenlik
  anahtarına (`_lemma_bu_sayfada_aktif`, yani sema["lemma_kullan"]) bağlı
  - davranisniyet/yuklem sayfalarında bu alan hep None kalmaya devam
  ediyor, V4'teki orijinal kısıtlama BOZULMADI.
- ÖNEMLİ FARK: `_lemma_adaylari_hesapla`'nın aksine, bu yeni hesaplama
  `lemma_guvenilir_mi` (kısalık) filtresini HİÇ uygulamaz - ham zeyrek
  adayları olduğu gibi saklanır. Neden: "su parkı" kaydının ikinci
  kelimesi "parkı" (5 harf, kendisi filtreyi geçiyor) zeyrek'te muhtemelen
  "park" (4 harf) köküne iniyor - "park" tek başına MIN_LEMMA_UZUNLUGU=5
  eşiğinin altında kalıp filtrelenirdi. Kısalık filtresinin asıl amacı
  (bkz. V5/V6/V10 notları) tek bir İZOLE kısa kökün rastgele, alakasız
  çekimlere sahte köprü kurmasını önlemekti - bu risk, öbeğin DİĞER
  kelimesi (burada "su") fragmanda ZATEN BİREBİR/yüzey olarak eşleştiğinde
  (bir "ÇAPA" oluştuğunda) büyük ölçüde ortadan kalkıyor, çünkü artık tek
  başına değil, komşu kelimeyle birlikte bağlamsallaşmış bir eşleşme söz
  konusu. Bu yüzden güvenlik, kısalık filtresi yerine EŞLEŞTİRME ANINDA
  "ÇAPA ŞARTI"na taşındı (aşağıya bakın) - "-siz/-sız/-suz/-süz" olumsuzluk
  eki kontrolü (has_privative_suffix) ve TEHLIKELI_LEMMA_KOKLERI listesi
  ise HER pozisyonda, değişmeden, hâlâ uygulanıyor.
- `fragmani_esle` içindeki ana döngü (uzunluktan kısaya doğru yüzey
  taraması) genişletildi: bir pencerede (uzunluk>1) TAM yüzey eşleşmesi
  BULUNAMAZSA, aynı pencere şimdi YENİ `_obek_penceresi_lemma_esle`
  fonksiyonu ile de denenir - bu fonksiyon, pencerenin HER token'ının
  zeyrek lemma adaylarını, aynı uzunluktaki `obek_lemmalari` dolu sözlük
  kayıtlarının KENDİ kelime-bazlı lemma kümeleriyle karşılaştırır.
  GÜVENLİK ŞARTI (yukarıdaki not): pencerede EN AZ BİR pozisyon sözlük
  kelimesiyle BİREBİR/yüzey eşleşmelidir (ör. "su"=="su") - bu "çapa"
  olmadan (yani öbeğin TÜM kelimeleri aynı anda çekimliyse) eşleşme
  REDDEDİLİR, kısa/belirsiz lemma köklerinin çift taraflı çakışma riski
  büyümesin diye. Bu kontrol, uzundan kısaya giden mevcut katman sırasını
  KORUYOR - yani "su parkındaki" önce 2 kelimelik katmanda (yüzey
  başarısız -> lemma denenir, "su"=çapa + "parkındaki"~"parkı" lemma
  üzerinden eşleşir) yakalanıyor, bu yüzden hiçbir zaman yanlış "su"
  tek-kelime yüzey eşleşmesine düşmüyor. Sözlükte bu türden bir kayıt
  olmayan HİÇBİR fragman/kelime bu yeni yoldan ETKİLENMİYOR (zararsız -
  sadece YENİ bir eşleşme imkânı ekliyor, var olan hiçbir davranışı
  değiştirmiyor).
- Yeni kaynak etiketi: eslesenler listesine "obek_lemma" kaynağıyla
  eklenen kayıtlar, Teşhis metninde "[öbek lemma ile bulundu: ...]" olarak
  ayrı bir not düşer (mevcut "yuzey"/"lemma" etiketleriyle karışmasın
  diye) - bkz. main() içindeki teşhis oluşturma bloğu.

BİLİNEN ÖDÜNLEŞİM / RİSK (kullanıcıya açıkça bildirilecek): çapa şartı
gevşek bir güvenlik önlemi - teorik olarak "su" gibi KISA bir çapa
kelimesinin HEMEN yanında, TAMAMEN ALAKASIZ bir kelimenin lemma'sı
tesadüfen bir sözlük öbeğinin diğer kelimesine denk gelirse yanlış
pozitif üretebilir. Ancak çok kelimeli sözlük kayıtları (davranisniyet/
yuklem hariç) sayıca az ve özenle seçilmiş olduğu için bu risk düşük
görülüyor; gerçek veride beklenmedik bir çakışma görülürse ilgili kayıt
için seçenek A'daki gibi dar bir istisna eklenebilir.

=======================================================================

V35 EKLEMESİ (kullanıcı kararı, 2026-10-02): V33/V34'ten sonra gerçek
3028 satırlık veri setinde SADECE 2 İncelenecek satırı kalmıştı, ikisi de
AYNI kalıp - rekreasyon ile otel genel GERÇEK EŞİTLİK üretiyordu (bkz.
V33 EKLEMESİ'nin sonundaki soru). Kullanıcıya soruldu: "bunu burada da
uygulayıp (otel genel kaybetsin, rekreasyon kazansın) bu son 2 satırı da
otomatik çözebilirim. İster misin?" - kullanıcı kararı: "evet".

Uygulama: `_esitligi_oncelikle_coz`, GERCEK_ESITLIK_ONCELIK_SIRASI'nda
(temizlik/Personel/yiyecek içecek/odakonforu/ücret) hiçbir eşleşme
bulamazsa artık İKİNCİ bir adım deniyor - projede ZATEN var olan "otel
genel hiçbir eşitlikte kazanamaz" ilkesinin (bkz. V8/V9'daki sabit
çoğunluk/esnek baskınlık notu, V18'deki değişken anlaşma notu) ÜÇÜNCÜ bir
uygulanışı: tied kümeden "otel genel" çıkarıldığında GERİYE TEK bir boyut
kalıyorsa (ör. {rekreasyon, otel genel} -> {rekreasyon}) o boyut kazanır.
2+ spesifik boyut hâlâ eşit kalıyorsa (gerçekten birden fazla boyut
arasında belirsizlik varsa) hiçbir şey değişmiyor, eski incelenecek
davranışı korunuyor - bu adım sadece "tek spesifik boyut + otel genel"
ikilisini çözüyor, GERÇEK çok-boyutlu belirsizliği gizlemiyor.

Bu değişiklik, sabit çoğunluk eşitliğinde (madde f) fiilen HİÇ devreye
girmiyor çünkü orada otel genel zaten DAHA ÖNCE (V9, bu fonksiyona hiç
gelmeden) eleniyor - etkisi sadece serbest değişken oyu eşitliğinde
(madde g) görülüyor, çünkü orada böyle bir ön-eleme yoktu. `_esitligi_
oncelikle_coz` artık (secilen_boyut, sebep) tuple'ı dönüyor - sebep
Teşhis metninde "V33: kullanıcının öncelik sırasına göre" ile "V35: otel
genel bu eşitlikte kazanamadığı için elendi" arasında ayrım yapabilmek
için ("oncelik_sirasi" / "otel_genel_elendi"). Her iki çağrı noktası
(boyut_karari_ver içindeki f ve g maddeleri) bu yeni dönüş biçimine göre
güncellendi; isim+davranış sinyali guard'ı (V33 DÜZELTMESİ) DEĞİŞMEDİ -
hâlâ _esitligi_oncelikle_coz'un HİÇ çağrılmamasını sağlayarak V28'e
öncelik tanıyor.

V35 PERFORMANS DÜZELTMESİ (tam veri setine - 1,47M-2,7M satır - geçme
kararından ÖNCE, kod incelemesi + mikro-benchmark ile tespit edildi,
2026-10-02): V34'ün öbek-lemma eşleştirmesi, bir pencerede tam yüzey
eşleşmesi bulunamadığında, o uzunluktaki TÜM obek_lemmalari dolu
kayıtları LİNEER olarak tarıyordu - gerçekçi ölçekli bir mikro-benchmark'ta
(20.000 fragman, 300 çok-kelimeli sözlük kaydı) bu, fragman başına fark
edilir bir maliyet olduğunu gösterdi. Çözüm: {(pozisyon, kelime):
{kayıt,...}} şeklinde bir TERS İNDEKS (_obek_indeksi_kur, main() içinde
BİR KEZ kurulup fragmani_esle'ye/​_ham_karar_hesapla'ya opsiyonel bir
parametre olarak iletiliyor) - artık bir pencere için sadece GERÇEKTEN
çapa olma potansiyeli olan (en az bir pozisyonda pencereyle TAM eşleşen)
kayıtlar değerlendiriliyor, geri kalanı O(1) olarak elenir. Aynı
mikro-benchmark'ta bu, ~21x toplam hızlanma sağladı (bkz.
bench_obek_indeksi.py, scratchpad). Parametre verilmezse (eski testler,
main() dışı çağrılar) fragmani_esle aynı ters-indeks yöntemini fragman
başına kurar - sonuç HER İKİ yolda da BİREBİR AYNI, davranış/karar hiç
değişmedi, sadece gerçek main() çalıştırması çok daha hızlı.

V36 EKLEMESİ (kullanıcı bulgusu + kararı, 2026-10-02 - 92K çalıştırmasının
"temizlik az geldi" incelemesi sonrası): kullanıcı, gerçek 92K çıktısında
temizlik boyutunun az geldiğini fark etti. İnceleme (kirli/kirliydi/paslı/
paslıydı/temiz/tertemiz/temizdi/temizlediler/temizlemiyorlar/temizlik
kelimeleri için 92K'nın TAMAMI tek tek sayıldı, bkz. scratchpad/
temizlik_kelime_bazli.py) iki ayrı kök neden ortaya çıkardı: (1) "kirli"
%68,5 oranında doğru temizlik'e giderken, dilbilgisel olarak BİREBİR AYNI
yapıdaki "kirliydi" (sadece "-ydi" eki farklı) sadece %7,2'ye düşüyor -
oysa AYNI yapıdaki "temizdi" hiç sorun yaşamıyor (%89,9) - zeyrek
"kirliydi"yi "kirli" lemma'sına hiç indirgeyemiyor; (2) "temizlemek"
fiilinin çekimleri (temizliyorlar/temizlediler/vb.) TEHLIKELI_LEMMA_
KOKLERI'ndeki "temizlemek" engeli yüzünden (V20, "temizleyici"/
"temizlikçi" Personel kelimelerini korumak için eklenmişti) hiçbir boyuta
hiç bağlanamıyor.

Kullanıcı bunun üzerine KESİN bir kural verdi: hijyenik/kirli/küflü/
lekeli/leş/paslı/pırıl pırıl/pis/temiz/tertemiz/tertipli/tozlu/tozsuz/
leke/pas kelimelerinden biri (ya da ÇEKİMLİ/İYELİKLİ bir hali) ve
"temizlemek" fiilinin HERHANGİ bir çekimi görüldüğü an, RAKİP BOYUTLARIN
SAYIMI NE OLURSA OLSUN doğrudan temizlik atanmalı - "sağlıklı"/"sağlıksız"
kullanıcının AÇIK kararıyla bu kuralın DIŞINDA (genel sağlık anlamında da
kullanılma ihtimali yüksek). 3 maddelik bir netleştirme turuyla (AskUser-
Question) şunlar da netleşti: (a) bu MUTLAK bir kural - mevcut temizlik/
Personel/ücret "_baskin_boyut_kazanir_mi" önceliğinden (rakipten düşük
olmasın şartı) bile daha güçlü, hiçbir koşula bağlı DEĞİL; (b) "temizlik
personeli/ekibi/görevlisi/temizlikçi" gibi KİŞİYİ işaret eden ifadeler
BİLEREK bu kuralın dışında tutuldu, mevcut Personel önceliğiyle Personel'e
gitmeye devam ediyorlar; (c) "temizlemek" fiili sadece kullanıcının örnek
verdiği "temizleniyor"/"temizlenmiyor" değil, TÜM çekimlerini (temizliyor/
temizlediler/temizlenecek/temizlenmiş/vb.) kapsayacak şekilde genişletildi.

Kullanıcının asıl sorusu ("çekimli/iyelikli halleri de listeye tek tek
eklemeli miyim?") YANITLANDI: HAYIR - (1)'deki bulgu zaten zeyrek lemma'sına
körü körüne güvenmenin yetersiz olduğunu kanıtladığı için, tek tek elle
liste genişletmek yerine _temizlik_dogrudan_tetiklendi_mi ÜÇ KATMANLI bir
kontrol kuruldu: yüzey/birebir eşleşme -> zeyrek lemma kesişimi (varsa) ->
YETERİNCE UZUN (>=5 harf) kökler için basit ÖNEK (prefix) eşleşmesi (zeyrek
başarısız olduğunda son çare, tam olarak "kirliydi" sorununu çözüyor). Kısa
kökler ("pas", "leş", "pis", "leke") çakışma riski yüzünden (ör. "pas"
öneki "paspas"/"pasta"/"pasif"/"paslanmaz" gibi alakasız kelimeleri de
yakalardı) öneke dahil EDİLMEDİ, sadece birebir/lemma ile çalışırlar - bkz.
TEMIZLIK_DOGRUDAN_KELIMELERI/TEMIZLIK_DOGRUDAN_ONEK_KOKLERI tanımlarının
yanındaki V36 notu. Bu kontrol _ham_karar_hesapla'nın EN BAŞINDA (dagit,
miras, GERÇEK EŞİTLİK, mevcut temizlik önceliği dahil HER ŞEYDEN önce)
çalışır - bkz. _temizlik_dogrudan_tetiklendi_mi.
=======================================================================

AMAÇ
----
Segmentasyon aşamasının (debug_c_13.py, artık DONMUŞ/tamamlanmış) ürettiği
çıktı dosyasındaki her "Bağlaç Alt Cümle" fragmanını okuyup, sözlükler.xlsx
içindeki kelime->boyut eşlemelerine göre 7 sabit boyuttan (Personel, ücret,
temizlik, odakonforu, rekreasyon, yiyecek içecek, otel genel) HANGİSİNE ait
olduğuna karar verir ve fragman metnini o TEK sütuna (ya da "her şey" tarzı
kapsayıcı ifadelerde 7 sütunun HEPSİNE) yazar.

Bu dosya debug_c_13.py'yi import ETMEZ, ondan hiçbir fonksiyon kullanmaz -
kullanıcının açık talimatı: "debug c 13 dosyasını hiç kullanma sıfırdan
yazalım". Sadece aynı genel desenler (find_column, çoklu sayfa giriş/çıkış
güvenliği) fikir olarak tekrar kullanıldı, kod olarak değil.

KULLANICIYLA NETLEŞEN KURALLAR (bu dosyanın mantığının dayandığı kaynak)
-------------------------------------------------------------------------
1) Sözlük sayfaları ve rolleri (sozlukler.xlsx içinde):
   - "ozne"          : Ozne, Boyut, Kategori, Bağlam, Öncelik, AK1, AK2, ...
   - "sifat"         : Sifat, Boyut, Kutup, Tur, Öncelik, alternatif,
                        alternatif 2, A2Ozellik, A3Ozellik, A4Ozellik
   - "duygu"         : Sozcuk, Kutup, Boyut, Tur, Öncelik
   - "davranisniyet"  : kelimeler, kutup, boyut, oncelik  (BAĞLAM SÜTUNU YOK
                        -> kullanıcı onayı: bu sayfadaki her satır SABİT
                        kabul edilir)
   - "yuklem"        : kelime, kutup, boyut, boylam, oncelik, ...
   - "kapsam"        : kelime, tur, davranis  ("tüm"/"bütün" gibi kelimelerin
                        davranis sütununda "dagit" yazması -> "her şeyi
                        harikaydı" tarzı cümlelerde metni 7 boyut sütununun
                        HEPSİNE birden yazma / broadcast tetikleyicisi)
   "Kategori" ve "Kutup" (Pozitif/Negatif) sütunları BU AŞAMADA HİÇ
   KULLANILMIYOR - kullanıcı onayı: Kutup ileride duygu/sentiment puanı
   hesabında, Kategori ise ileride bir boyutun İÇİNDEKİ alt-etiketleme için
   ayrılmış; boyut atama kararına girmiyorlar.

2) Bağlam / Tur / Boylam sütunu (adı sayfaya göre değişiyor, anlamı aynı):
   - "Sabit"                -> kelime/öbek DAİMA kendi Boyut'una gider.
   - "Değişir" / "Değişken" -> aynı şey, iki farklı sayfa iki farklı kelime
     kullanmış (kullanıcı onayı). Böyle bir kelimenin gerçek boyutu,
     CÜMLEDEKİ DİĞER KELİMELERE göre belirlenir (bkz. madde 5).
   - BOŞ (hem Boyut hem Bağlam boş, örn. "şok edici", "avantaj", "berbat")
     -> kelime HİÇBİR boyuta işaret etmez, boyut sayımına HİÇ girmez
     (kullanıcı onayı). Sadece Kutup'u üzerinden ileride duygu puanına
     katkısı olabilir - bu script'in ilgi alanı dışında.
   - Bağlam sütunu olmayan sayfa (davranisniyet) -> her satır SABİT.

3) AK1/AK2 (ozne), alternatif/alternatif 2/A2Ozellik/A3Ozellik/A4Ozellik
   (sifat) VE ozne/duygu/davranisniyet/yuklem sayfalarındaki DİĞER
   BAŞLIKSIZ ek sütunların TAMAMI ÇİFT ANLAMLI (kullanıcı onayı ile
   netleşti):
   - Kelime SABİT ise: bu ek sütunlar o kelimenin ALTERNATİF YAZIM/ÇEKİM
     biçimlerini (örn. "aşçı" -> "ahçı"; "güleryüzlü" -> "güler yüzlü",
     "güler yüzlüydü"; "aç kaldık" -> "aç kaldım") tutar -> ayrı birer
     eşanlamlı YÜZEY BİÇİMİ olarak indekslenir (aynı boyut/bağlam ile).
   - Kelime DEĞİŞKEN/DEĞİŞİR ise: bu ek sütunlar o kelimenin taşınabileceği
     ALTERNATİF BOYUTLARI tutar (örn. "banyo" -> Boyut: Oda Konforu,
     Değişir, AK1: temizlik -> alternatif boyut temizlik).
   Ayrım otomatik yapılıyor: bir ek hücre değeri bilinen bir boyut koduna
   normalize oluyorsa VE kelime değişkense -> alternatif boyut; aksi halde
   -> alternatif yüzey biçimi (yeni bir eşanlamlı kayıt).

   [V3'te BİR ARA "sadece isimli sütunlar (AK1/AK2, alternatif/alternatif
   2) kullanılsın, diğer başlıksız sütunlar tamamen yoksayılsın" şeklinde
   bir kısıtlama denendi (varsayım: bu sütunların "örnek cümle listesi"
   olduğu ve yanlış eşleşmelere yol açtığıydı). V4'te bu kısıtlama GERİ
   ALINDI: gerçek dosyanın TAM SATIRLARI incelendiğinde bu başlıksız
   sütunların aslında o satırın kelimesinin/öbeğinin farklı KİŞİ/ÇEKİM
   biçimlerini tuttuğu görüldü (ör. davranisniyet'te "buraya geri
   döneceğiz" satırının yanında "buraya geri döneceğim", "buraya tekrar
   döneceğim" gibi değerler - hepsi AYNI niyetin farklı çekimleri; sifat'ta
   A2Ozellik "küflü"->"küflüydü" gibi). V3'ün bunları yoksaması gerçek bir
   veri kaybına yol açtı (davranisniyet'teki "güleryüzlü" satırının
   alternatif yazımları "güler yüzlü"/"güler yüzlüydü" kayboldu, "güler
   yüzlü hizmet" gibi cümleler artık Personel'i hiç yakalayamadı - kullanıcı
   tarafından fark edildi: "güler yüzün kaçırılmaması lazım"). Bu yüzden
   V4, kelime/boyut/bağlam/öncelik/Kategori-Kutup DIŞINDA kalan HER sütunu
   yeniden tarıyor - V1/V2'deki orijinal davranışa dönüş. Gerçek "isimsiz
   sütun = kaynağı belirsiz yanlış eşleşme" teorisi YANLIŞ ÇIKTI; o
   yanlış eşleşmelerin gerçek kaynağı aşağıdaki V4 notunda açıklanan
   zeyrek lemma kök çakışması idi.]

4) Öncelik sütunu bir boyut çakışma çözücüsü DEĞİL - ifade UZUNLUĞU
   eşleştirme sırası (kullanıcı onayı, önceki segmentasyon çalışmasıyla
   AYNI mantık): 3 kelimelik öbekler önce denenir (öncelik 1), sonra 2
   kelimelik (öncelik 2), sonra tek kelime (öncelik 3); bir kelime daha
   uzun bir öbek tarafından tüketildiyse tek başına TEKRAR
   değerlendirilmez. Bu script, Öncelik sütununun sayısal değerine değil,
   doğrudan sözlük kaydının KELİME SAYISINA göre (büyükten küçüğe) sıralar
   - bu, 3/2/1 kuralını otomatik olarak genelleştirir ve olası 4+ kelimelik
   öbekleri de doğru sıraya koyar.

5) KARAR ALGORİTMASI (bir fragman için, sırasıyla):
   a) Kapsam sözlüğünde "dagit" davranışlı bir kelime fragmanda geçiyorsa
      (örn. "her şey", "tüm", "bütün", "tamamı") -> fragman metni 7 boyut
      sütununun HEPSİNE yazılır, algoritmanın geri kalanı atlanır.
   b) Fragmandaki tüm sözlük eşleşmeleri (SABİT ve DEĞİŞKEN) toplanır.
   c) DEĞİŞKEN bir kelime, adaylarından (birincil boyut + alternatif
      boyut(lar)) HANGİSİ cümlede bir SABİT kelime tarafından da işaret
      ediliyorsa o boyuta 1 oy verir (kullanıcı onayı). Hiçbiri sabit
      kelimelerle örtüşmüyorsa, bu kelime "serbest" değişken oyu olarak
      ADAYLARININ HEPSİNE (primary + alternatifler) birer oy verir - bu
      oylar sadece SABİT hiç yoksa (madde f) ya da eşitlik bozmak için
      (madde e) kullanılır.
   d) SABİT eşleşmelerden temizlik sayısı > 0 İSE VE bu sayı diğer TÜM
      boyutların en yükseğinden kesin olarak düşük DEĞİLSE -> kesin olarak
      "temizlik" atanır (EN BASKIN boyut, kullanıcı kuralı: "temizlik
      boyutu en baskındır"). [V5 DÜZELTMESİ: bkz. aşağıdaki not - artık
      MUTLAK değil, bkz. _baskin_boyut_kazanir_mi.]
   e) Aksi halde SABİT eşleşmelerden Personel sayısı > 0 İSE VE aynı
      şekilde diğer boyutlardan düşük değilse -> kesin olarak "Personel"
      atanır (İKİNCİ EN BASKIN boyut, kullanıcı kuralı: "personel boyutu
      ikinci baskındır").
   [V3 düzeltmesi: bu iki maddenin sırası DÜZELTİLDİ - önceki sürümde
   (V1/V2) yanlışlıkla Personel önce kontrol ediliyordu; bu, aynı
   fragmanda hem sabit Personel hem sabit temizlik eşleşmesi olduğunda
   yanlış boyutun seçilmesine yol açabiliyordu.]
   e2) [V4 EKLEMESİ] Aksi halde SABİT eşleşmelerden ücret sayısı > 0 İSE
      VE diğer boyutlardan düşük değilse -> kesin olarak "ücret" atanır
      (ÜÇÜNCÜ baskın boyut, kullanıcı kuralı: "ucuz, para, pahalı, ücret,
      ek ücret, ek para, dolar/tl/euro gibi ifadeler doğrudan baskın olarak
      ücrete gitsin" - böylece "Ucuz hizmet." gibi bir cümlede çok genel bir
      sabit kelime olan "hizmet" (otel genel) ile eşitliğe düşüp
      "İncelenecek"e gitmek yerine net ücret sinyali doğrudan kazanır).

   [V5 EKLEMESİ - baskınlık artık MUTLAK değil: d/e/e2'deki temizlik/
   Personel/ücret öncelikleri artık "varsa otomatik kazanır" değil, "kendi
   sabit sayımı diğer TÜM boyutların (kalan 6) en yükseğinden KESİN OLARAK
   DÜŞÜK değilse (eşit ya da üstünse) kazanır" şeklinde çalışıyor - bkz.
   modül başındaki V5 notu, madde 2. Üçü de bu şekilde rakibinden kesin
   olarak düşük kalıp elenirse, fragman aşağıdaki madde f'ye TÜM 7 boyutla
   birlikte (artık sadece "kalan 4" değil) düşer.]

   f) Aksi halde (ya baştan hiçbir baskın boyut sabit eşleşmesi yoktu, ya da
      hepsi rakibinden düşük kalıp elendi) TÜM boyutlar arasında SABİT
      sayımına göre en çok sabit kelimeye sahip boyut kazanır. [V5: bu adım
      artık sadece odakonforu/rekreasyon/yiyecek içecek/otel genel ile
      SINIRLI DEĞİL - temizlik/Personel/ücret de baskınlık kazanamadıysa
      burada normal birer aday olarak yarışır.]
      - Eşitlik varsa: sadece eşit olan adaylar arasında DEĞİŞKEN destek
        sayısına (madde c) bakılır, en çok destekleyen kazanır (kullanıcı
        onayı: "sabitler eşitse değişkenlerin sayısına bakılabilir").
      - Hâlâ eşitse -> "İncelenecek" olarak işaretlenir, 7 sütun boş
        bırakılır (kullanıcı onayı: toplu iş olduğu için anlık soramayız,
        bunun yerine ayrı bir sütunda toplanıp sana sunulacak).
   g) Hiç SABİT eşleşme yoksa (0-0-0-0-0) ama DEĞİŞKEN eşleşme varsa ->
      DEĞİŞKEN kelimelerin TÜM adaylarının (primary+alternatif) oy
      sayımına bakılır, en çok oy alan boyut kazanır (kullanıcı onayı:
      "sabitler hiç yoksa değişkende olsa onların sayısına bakabiliriz").
      Eşitlik varsa yine "İncelenecek".
   h) Hiç eşleşme yoksa (ne sabit ne değişken) -> [V5 EKLEMESİ, main()
      içinde boyut_karari_ver ÇAĞRILMADAN ÖNCE denenir] önce aynı Sıra
      No'ya (aynı kişiye) ait BİR ÖNCEKİ fragmana atanmış somut/tekil bir
      boyut varsa O miras alınır (bkz. modül başındaki V5 notu, madde 3).
      Miras alınacak bir şey yoksa (ilk fragman, önceki de eşleşmesiz, ya
      da Sıra No sütunu yoksa) -> [V4: artık VARSAYILAN "otel genel"]
      ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU = True yapıldı (kullanıcı onayı:
      "Tek kelimeyle mükemmel!", "Kısacası muhteşem!", "Muhteşem!!" gibi
      cümlelerde özne/yüklem yok, sadece "muhteşem/harika/süper" gibi bir
      sıfat SIFAT DEĞİL YÜKLEM olarak kullanılmış ve sözlükte bağlamsız/
      boyutsuz oldukları için hiç eşleşme üretmiyorlar - "bu durumda otel
      genel koyalım"). Ayarı False'a çevirip 7 sütunu boş bırakmaya geri
      dönmek istersen tek satırlık bir değişiklik.

AÇIK VARSAYIMLAR / KULLANICIYA NOTLAR (test ederken kontrol edilmeli)
-----------------------------------------------------------------------
- (V2 ile kısmen giderildi, V34 ile GENİŞLETİLDİ) Birincil eşleştirme
  hâlâ YÜZEY BİÇİMİ (literal metin) üzerinden yapılıyor; zeyrek lemma
  eşleştirmesi TEK KELİMELİK kayıtlar için İKİNCİL/yedek katman olarak
  devrede (bkz. modül başındaki V2 notu). Çok kelimeli öbekler (ör. "su
  parkı") artık (V34) lemma_kullan=True olan sayfalarda (ozne/sifat/
  duygu) ÇAPA ŞARTIYLA çekimli hallerini de yakalayabiliyor - bkz. modül
  başındaki V34 notu. davranisniyet/yuklem sayfalarındaki çok kelimeli
  kalıplar (ör. "aç kaldık" gibi) HÂLÂ salt yüzey biçimiyle aranıyor -
  bilerek, çünkü bu tür öbeklerin bazıları BİRBİRİNE ZIT anlamlar için
  ayrı ayrı girilmiş (aç kaldık/aç kalmadık) ve bu sayfaların lemma_kullan
  bayrağı hâlâ False (V4, V34 ile DEĞİŞMEDİ). Test sonuçlarında ozne/
  sifat/duygu dışındaki sayfalarda da çekim/eşleşme sorunu görülürse
  kapsamı birlikte genişletebiliriz.
- "her şey" ifadesinin "dagit" tetikleyicisi olması için kapsam sayfasında
  BUNA karşılık gelen bir satır (örn. "her şey" ya da "her") olması
  gerekir - dosyada şu an sadece "tüm"/"bütün"/"tamamı" gibi TEK KELİMELİK
  kelimeler görüldü (bunlar artık çekimli halleriyle de -"tümü" gibi-
  zeyrek yedeğiyle yakalanabiliyor). "her şey" gibi ÇOK KELİMELİ bir
  kapsam ifadesi çekimli geçerse (ör. "her şeyi") V2'nin kapsamı dışında
  kalır - bu SÖZLÜK içeriği eksikliği/tasarım sınırı, kod hatası değil.
- Bir kelimenin/öbeğin birden fazla sözlük sayfasında (örn. hem ozne hem
  sifat) FARKLI boyutlarla geçmesi durumunda HER İKİ kayıt da ayrı birer
  "eşleşme" olarak sayılır (aynı kelime iki kez oy kullanmış gibi
  davranır). Bunun istenip istenmediğini ilk gerçek çalıştırmadan sonra
  birlikte gözden geçirelim.
- Zeyrek entegrasyonu bu sandbox'ta GERÇEK zeyrek ile test EDİLEMEDİ
  (proje kısıtı: zeyrek sadece kullanıcının Windows makinesinde var).
  LemmaCache/create_analyzer deseni debug_c_13.py'deki, kullanıcının
  gerçek zeyrek çıktısıyla zaten doğrulanmış koddan BİREBİR alındığı
  için API uyumluluğu konusunda yüksek güven var; buna rağmen kod sahte
  bir analyzer nesnesiyle test edildi (gerçek zeyrek'in kendisi değil).
  İlk gerçek çalıştırmada zeyrek'ten beklenmeyen bir hata/çıktı biçimi
  gelirse (LemmaCache savunmacı olduğu için muhtemelen sessizce boş
  liste döner, script çökmez) konsol çıktısını paylaş, birlikte
  düzeltelim.

ÇIKTI FORMATI
-------------
Girdi dosyasındaki TÜM sütunlar olduğu gibi kopyalanır, sonuna şu sütunlar
eklenir: 7 boyut sütunu (BOYUT_SUTUNLARI sırasıyla) + "İncelenecek"
(1 = çakışma/eşitlik nedeniyle otomatik karar verilemedi) + "Teşhis"
(hangi kelimelerin nasıl bir kararı tetiklediğinin kısa açıklaması - hata
ayıklama ve senin örnekler üzerinden değerlendirmen için).

Girdi dosyası V14'teki gibi ÇOKLU SAYFAYA yayılmış olabilir (Excel satır
sınırı nedeniyle) - bu script bunu otomatik algılar. Çıktı da aynı
sebeple gerekirse birden fazla sayfaya bölünür.
"""

from pathlib import Path
from openpyxl import load_workbook, Workbook
import re
import sys
import logging

# debug_c_13.py'de de uygulanan AYNI düzeltme: zeyrek kütüphanesinin
# kendi iç morfoloji motoru, her analiz çağrısında konsola (stderr)
# gürültülü uyarı/log satırları yazabiliyor - bu bizim çıktımızı
# ETKİLEMİYOR (sadece zeyrek'in kendi iç tasarımı), ama okunabilirliği
# bozduğu için susturuluyor.
logging.getLogger("zeyrek").setLevel(logging.ERROR)


# =====================================================================
# AYARLAR - kendi dosya yollarına göre düzenle
# =====================================================================

KAYNAK_DOSYASI = Path(r"C:\absa\seg\test5.xlsx")   # alt cümle bölme çıktısından
# alınan ~558 satırlık yeni test örneği - artık başlık satırı VAR ve sütun
# adları ("Sıra No", "Bağlaç Alt Cümle" vb.) bu script'in zaten aradığı
# isimlerle birebir eşleşiyor. "Bağlaç Alt Cümle" sütunu, cümle parçalanmış
# olsun olmasın HER satırda dolu (kullanıcı tarafından doğrulandı, 558/558
# satırda boş değil) - bu yüzden ayrı bir "kaynak sütuna düş" (fallback)
# mantığına gerek YOK, mevcut kod olduğu gibi çalışıyor.
SOZLUK_DOSYASI = Path(r"C:\absa\seg\sozlukler.xlsx")
CIKTI_DOSYASI = Path(r"C:\absa\seg\boyutayirma.xlsx")

SAYFA_ADI = "BoyutAtama"
SAYFA_BASINA_MAKS_VERI_SATIRI = 1_000_000

# Hiç eşleşme (ne sabit ne değişken) bulunamayan fragmanlar için:
# False -> 7 sütun boş kalır
# True  -> "otel genel"e düşer
# V4 (kullanıcı onayı): "Tek kelimeyle mükemmel!", "Kısacası muhteşem",
# "Muhteşem!!" gibi cümlelerde özne/yüklem yok, sadece "muhteşem/harika/
# süper" gibi sıfat SIFAT DEĞİL YÜKLEM olarak kullanılmış ve sözlükte
# bağlamsız (boyutsuz) oldukları için hiç eşleşme üretmiyorlar - kullanıcı
# onayı: "bu durumda otel genel koyalım" -> artık True.
ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU = True

# V2: zeyrek ile lemma yedek eşleştirmesi. Kullanıcı talebiyle eklendi
# ("kodlamaya zeyreği monte edelim"). True ise main() zeyrek'i başlatır
# (kurulu değilse net bir hata mesajıyla durur - debug_c_13.py'deki
# create_analyzer() ile AYNI davranış). Test/geliştirme ortamında zeyrek
# kurulu olmayabileceği için main() DIŞINDAKİ fonksiyonlar lemma_cache
# parametresini None alabilir (bu durumda sadece yüzey eşleştirmesi
# yapılır, hata vermez) - bkz. sozluk_yukle/eslesme_indeksi_kur/
# fragmani_esle imzaları.
ZEYREK_KULLAN = True

BAGLAC_ALT_CUMLE_SUTUN_ADLARI = ["Bağlaç Alt Cümle", "Baglac Alt Cumle"]

# V5 EKLEMESİ: bağlam mirası için - aynı kişinin (Sıra No) fragmanlarını
# birbirinden ayırt etmekte kullanılır (bkz. modül başındaki V5 notu,
# madde 3). Bulunamazsa bağlam mirası devre dışı kalır, davranış V4 ile
# AYNI kalır (main() bunu bir uyarıyla bildirir).
SIRA_NO_SUTUN_ADLARI = ["Sıra No", "Sira No", "SıraNo", "SiraNo", "sıra no"]

# 7 çıktı boyutu - sıra çıktı dosyasındaki sütun sırasını belirler
BOYUT_SUTUNLARI = [
    "Personel", "ücret", "temizlik", "odakonforu",
    "rekreasyon", "yiyecek içecek", "otel genel",
]

# Sözlükteki ham "Boyut" kodlarını yukarıdaki 7 kanonik isme eşleme.
# Anahtar: boyut_normalize_key() ile normalize edilmiş hal (boşluksuz,
# Türkçe-duyarlı küçük harf). Gerçek dosyada başka yazımlar çıkarsa
# main() çalışırken "TANINMAYAN BOYUT DEĞERİ" uyarısı basılır - o zaman
# bu tabloya eklenmesi gerekir.
BOYUT_KANONIK_ESLEME = {
    "yiyecekicecek": "yiyecek içecek",
    "personel": "Personel",
    "ucretperformans": "ücret",
    # V36 (kullanıcı düzeltmesi, 2026-10-02): "üzret" kullanıcının kendi
    # tabiriyle "yanlış yazılmış, doğrusu ücret" - bu yüzden kanonik boyut
    # adının KENDİSİ "üzret"ten "ücret"e çevrildi (bkz. UZRET_KANONIK ve
    # BOYUT_SUTUNLARI - artık çıktı dosyasındaki sütun başlığı da "ücret").
    # Gerçek 92K çalıştırmasında sözlükte Boyut hücresine DÜZ "ücret" yazan
    # en az bir satır bulundu ve BOYUT_KANONIK_ESLEME'de karşılığı
    # olmadığı için tamamen ATLANMIŞTI (konsol uyarısı: "Sözlükte
    # BOYUT_KANONIK_ESLEME tablosunda karşılığı olmayan Boyut değerleri
    # bulundu: 'ücret'"). Bu satır o boşluğu kapatıyor - artık sözlükte
    # düz "ücret" yazan satırlar da doğru şekilde tanınıyor.
    "ucret": "ücret", "ücret": "ücret",
    "odakonforu": "odakonforu",     # "Oda Konforu" boşluksuz+küçük hal
    "temizlik": "temizlik",
    "otelgenel": "otel genel",
    "rekreasyon": "rekreasyon",
}

PERSONEL_KANONIK = "Personel"
TEMIZLIK_KANONIK = "temizlik"
# V4 (kullanıcı onayı): "ucuz, para, pahalı, ücret, ek ücret, ek para,
# dolar/tl/euro gibi ifadeler doğrudan baskın olarak ücrete gitsin" ->
# ücret de artık temizlik/Personel gibi ÜÇÜNCÜ baskın boyut (bkz.
# boyut_karari_ver: temizlik > Personel > ücret > kalan 4 boyut arası
# çoğunluk).
UZRET_KANONIK = "ücret"

# V8 (kullanıcı onayı): "otel genel", doğası gereği yer adı/genel tasvir
# kelimelerinin (liman, deniz, atmosfer, otel, tatil...) toplandığı geniş
# bir "çöp kutusu" boyut - bu yüzden esnek baskınlık kuralında (V5)
# temizlik/Personel/ücret'in TEK ve gerçek bir eşleşmesini haksız yere
# ezebiliyordu (bkz. modül başındaki V8 notu). Artık bu üç öncelikli
# boyut, rakip sayımı hesaplanırken "otel genel" HARİÇ TUTULARAK
# karşılaştırılıyor - bkz. _baskin_boyut_kazanir_mi.
OTEL_GENEL_KANONIK = "otel genel"

ODAKONFORU_KANONIK = "odakonforu"

# V30 (kullanıcı kararı, 2026-10-01, 3K'lık test setinde GERÇEK EŞİTLİK
# örnekleriyle doğrulandı): "minibar" ve "buzdolabı" sözlükte odakonforu
# altında SABİT kayıtlı, ama tek başlarına diğer boyutlardaki tek bir
# rakip kelimeyle (ör. "su"->yiyecek içecek, "restoran"->yiyecek içecek)
# eşit sayıma düşüp "incelenecek"e kayıyorlardı. Gerçek örnekler:
#   - "Eksik olan tek şey su dolu bir buzdolabı." -> su(yiyecek içecek):1
#     vs buzdolabı(odakonforu):1 -> GERÇEK EŞİTLİK
#   - "...minibar hiç doldurulmadı))) suyu restorandan kendimiz
#     taşıdık." -> minibar(odakonforu):1 vs restoran(yiyecek içecek,
#     lemma):1 -> GERÇEK EŞİTLİK
# Kullanıcı kararı: "minibar görünce doğrudan oda konforuna koy, buzdolabı
# gördüğünde doğrudan oda konforuna koy." Bu, temizlik/Personel/ücret'le
# AYNI "öncelik" mantığıyla (bkz. _baskin_boyut_kazanir_mi) uygulanıyor -
# yani bu iki kelimeden biri sabit eşleştiğinde, odakonforu kendi sabit
# sayımı rakiplerinden KESİN OLARAK düşük değilse (eşit ya da üstünse)
# otomatik kazanır. DİKKAT: bu DAR KAPSAMLI bir öncelik - odakonforu'nun
# GENELİ (oda/yatak/vb. diğer tüm kelimeler) hâlâ normal çoğunluk
# oylamasına tabi, SADECE bu iki kelime sabit olarak eşleştiğinde devreye
# girer (bkz. ODAKONFORU_DOGRUDAN_KELIMELERI, boyut_karari_ver içindeki
# e3 adımı).
ODAKONFORU_DOGRUDAN_KELIMELERI = {"minibar", "buzdolabı"}

# V31 (kullanıcı kararı, 2026-10-01): "bardak" kelimesi aynı fragmanda
# BAŞKA bir kelimeden gelen sabit bir yiyecek-içecek eşleşmesi varsa
# (içilecek/yenilecek bir şeyle birlikte geçiyorsa) doğrudan yiyecek
# içecek sayımına dahil edilir - bkz. boyut_karari_ver içindeki V31 notu.
BARDAK_KELIMESI = "bardak"

# V36 (kullanıcı kararı, MUTLAK kural - 92K çalıştırmasının "temizlik az
# geldi" incelemesi sonrası, 2026-10-02, 3 soruluk netleştirme turuyla
# onaylandı): kullanıcının kendi hijyen/temizlik kelime listesi - bu
# kelimelerden biri (ya da ÇEKİMLİ/İYELİKLİ bir hali) fragmanda
# geçtiğinde, RAKİP BOYUTLARIN SAYIMI NE OLURSA OLSUN (mevcut temizlik/
# Personel/ücret "_baskin_boyut_kazanir_mi" önceliğinden bile daha güçlü,
# hiçbir "rakipten düşük olmasın" şartına bağlı DEĞİL - bkz.
# _temizlik_dogrudan_tetiklendi_mi ve _ham_karar_hesapla'nın en başındaki
# çağrı) doğrudan temizlik atanır. Kullanıcının açık kararı: "sağlıklı"/
# "sağlıksız" bu kuralın DIŞINDA (genel sağlık anlamında da kullanılabilme
# ihtimali çok yüksek, salt temizlik sinyali sayılamaz). "Temizlik
# personeli/ekibi/görevlisi/temizlikçi" gibi KİŞİYİ işaret eden ifadeler
# de BİLEREK dışarıda tutuldu (bkz. _temizlik_dogrudan_tetiklendi_mi
# içindeki "temizlik" ön-ekli token hariç tutma güvenliği) - onlar mevcut
# Personel önceliğiyle Personel'e gitmeye devam ediyor.
#
# GERÇEK VERİ BULGUSU (92K çalıştırması, ffa6ab16-boyutayirma.xlsx,
# 2026-10-02): "kirli" tek başına %68,5 oranında doğru temizlik'e
# gidiyor, ama DİLBİLGİSEL OLARAK BİREBİR AYNI yapıdaki "kirliydi"
# ("-ydi" geçmiş zaman eki EKLENMESİ dışında fark yok) sadece %7,2'ye
# düşüyor - oysa AYNI yapıdaki "temizdi" (temiz+idi) hiç bu sorunu
# yaşamıyor (%89,9). Bu, zeyrek'in "kirliydi"yi "kirli" lemma'sına HİÇ
# indirgeyemediğini gösteriyor (mevcut tek-kelimelik lemma yedek
# mekanizması zaten "kirli" için ayrıca çalışıyor olmasına rağmen) - yani
# SADECE zeyrek lemma'sına güvenmek bu kuralı YETERSİZ bırakırdı. Bu
# yüzden _temizlik_dogrudan_tetiklendi_mi ÜÇ KATMANLI çalışıyor: (1)
# yüzey/birebir eşleşme, (2) zeyrek lemma kesişimi (varsa - çalıştığı
# durumlarda ekstra çekimleri de yakalar), (3) YETERİNCE UZUN (>=5 harf)
# kökler için basit ÖNEK (prefix) eşleşmesi - "kirliydi".startswith
# ("kirli") gibi, zeyrek'in başarısız olduğu durumlar için son çare.
# (3) KISA köklere ("pas", "leş", "pis", "leke") BİLEREK UYGULANMIYOR -
# çakışma riski var, ör. "pas" öneki "paspas"/"pasta"/"pasif"/
# "pasaport"/"paslanmaz" (İRONİK: paslanmaz = PASLANMAYAN/rust-PROOF,
# yani temizlik açısından OLUMLU) gibi TAMAMEN alakasız kelimeleri de
# yakalardı. Bu kısa kökler sadece birebir/lemma eşleşmesiyle çalışır,
# çekimli halleri (ör. "pastı", "leşti") şimdilik yakalanamayabilir -
# bilinen, kabul edilmiş bir kapsam sınırı.
#
# "temizlemek" fiilinin TÜM çekimleri (temizliyor/temizlediler/
# temizlenecek/temizlenmiş/temizleyen/vb. - kullanıcı sadece "temizleniyor"/
# "temizlenmiyor"nu örnek vermişti, 3. netleştirme sorusunda TÜM çekimlere
# genişletilmesi onaylandı) de bu MUTLAK kurala dahil - ama BİLEREK
# TEHLIKELI_LEMMA_KOKLERI'nden BAĞIMSIZ, ayrı bir kontrol (bkz.
# _temizlik_dogrudan_tetiklendi_mi): o küme sadece sözlüğün GENEL lemma
# indeksini (temizleyici/temizlikçi'nin yanlış çekimlere köprülenmesini
# önleyerek) korur, bu MUTLAK kural kendi ayrı yolunu kullanır ve o
# korumadan etkilenmez.
TEMIZLIK_DOGRUDAN_KELIMELERI = {
    "hijyenik", "kirli", "küflü", "lekeli", "leş", "paslı", "pis",
    "temiz", "tertemiz", "tertipli", "tozlu", "tozsuz", "leke", "pas",
    "temizdi",
}
# Önek (prefix) güvenliğiyle genişletilecek (>=5 harf) kökler - kısa ve
# çakışma riski yüksek olanlar ("pas", "leş", "pis", "leke") bilerek
# DIŞARIDA bırakıldı, bkz. yukarıdaki V36 notu.
TEMIZLIK_DOGRUDAN_ONEK_KOKLERI = {
    k for k in TEMIZLIK_DOGRUDAN_KELIMELERI if len(k) >= 5
}
# "pırıl pırıl" (parıl parıl parlayan/çok temiz anlamında) - reduplike bir
# ikileme, bitişik iki token olarak ayrıca kontrol edilir.
TEMIZLIK_DOGRUDAN_OBEK = ("pırıl", "pırıl")
# "temizlemek" fiilinin kökü - yukarıdaki V36 notuna bkz.
TEMIZLIK_DOGRUDAN_FIIL_KOKLERI = {"temizlemek"}

# Sözlük sayfalarının şeması: (sayfa_adı_adaylari, kelime_sütun_adaylari,
# boyut_sütun_adaylari, bağlam_sütun_adaylari veya None, öncelik_sütun_adaylari)
# bağlam_sütun_adaylari None ise sayfadaki HER satır SABİT kabul edilir
# (davranisniyet için kullanıcı onayı).
SOZLUK_SAYFA_SEMASI = [
    dict(
        sayfa=["ozne", "Ozne"],
        kelime=["Ozne", "ozne", "Kelime", "kelime"],
        boyut=["Boyut", "boyut"],
        baglam=["Bağlam", "baglam", "Baglam"],
        oncelik=["Öncelik", "oncelik", "Öncelik "],
        yoksay=["Kategori", "kategori"],
        lemma_kullan=True,
    ),
    dict(
        sayfa=["sifat", "Sifat"],
        kelime=["Sifat", "sifat", "Kelime", "kelime"],
        boyut=["Boyut", "boyut"],
        baglam=["Tur", "tur", "Tür", "tür"],
        oncelik=["Öncelik", "oncelik"],
        yoksay=["Kutup", "kutup"],
        lemma_kullan=True,
    ),
    dict(
        sayfa=["duygu", "Duygu"],
        kelime=["Sozcuk", "Sözcük", "sozcuk", "Kelime", "kelime"],
        boyut=["Boyut", "boyut"],
        baglam=["Tur", "tur", "Tür", "tür"],
        oncelik=["Öncelik", "oncelik"],
        yoksay=["Kutup", "kutup"],
        lemma_kullan=True,
    ),
    dict(
        sayfa=["davranisniyet", "Davranisniyet", "davranışniyet", "DavranisNiyet"],
        kelime=["kelimeler", "Kelimeler", "kelime", "Kelime"],
        boyut=["boyut", "Boyut"],
        baglam=None,  # sütun yok -> her satır SABİT
        oncelik=["oncelik", "Öncelik"],
        yoksay=["kutup", "Kutup"],
        # V4 (kullanıcı onayı: "bence yüklem davranışları lemmaya sokmadan
        # bir deneyelim"): bu sayfadaki kayıtlar zeyrek lemma indeksine HİÇ
        # dahil edilmiyor - bkz. modül başındaki V4 notu (olumsuz/olumlu
        # fiil çekimlerinin aynı köke inip birbirine karışması sorunu).
        lemma_kullan=False,
    ),
    dict(
        sayfa=["yuklem", "Yuklem"],
        kelime=["kelime", "Kelime"],
        boyut=["boyut", "Boyut"],
        baglam=["boylam", "Boylam", "bağlam", "Bağlam"],
        oncelik=["oncelik", "Öncelik"],
        yoksay=["kutup", "Kutup"],
        # V4: aynı nedenle (bkz. davranisniyet) bu sayfa da lemma
        # indeksine dahil edilmiyor.
        lemma_kullan=False,
    ),
]


# =====================================================================
# NORMALİZASYON - debug_c_13.py'deki norm()/key() İLE BİREBİR AYNI
# (kod olarak import edilmedi, ama kullanıcının gerçek zeyrek çıktısıyla
# zaten doğrulanmış bu normalizasyonla TUTARLI olması bilerek tercih
# edildi - farklı bir normalizasyon şeması, zeyrek'ten gelen lemma'larla
# sözlük kelimelerini karşılaştırırken tutarsızlık yaratabilirdi.)
# =====================================================================

def norm(deger):
    if deger is None:
        return ""
    return re.sub(r"\s+", " ", str(deger).replace("\r", " ").replace("\n", " ")).strip()


def key(deger):
    return norm(deger).casefold()


def boyut_normalize_key(deger):
    """Boyut kodlarını karşılaştırmak için: boşluksuz + küçük harf."""
    if not deger:
        return ""
    return key(deger).replace(" ", "")


def kanonik_boyut(ham_deger, bilinmeyen_kayit_seti=None):
    """Ham bir Boyut hücresini 7 kanonik isimden birine çevirir.
    Eşleşmezse None döner ve (varsa) bilinmeyen_kayit_seti'ne ekler."""
    if ham_deger is None:
        return None
    anahtar = boyut_normalize_key(ham_deger)
    if not anahtar:
        return None
    sonuc = BOYUT_KANONIK_ESLEME.get(anahtar)
    if sonuc is None and bilinmeyen_kayit_seti is not None:
        bilinmeyen_kayit_seti.add(str(ham_deger))
    return sonuc


def find_column(headers, names):
    """Başlık listesinde, verilen isim adaylarından ilk eşleşenin
    sütun indeksini döner (boşluk/case toleranslı)."""
    normalized_headers = [key(h) if h else "" for h in headers]
    for name in names:
        n = key(name)
        for i, h in enumerate(normalized_headers):
            if h == n:
                return i
    return None


# =====================================================================
# ZEYREK (V2 EKLEME) - debug_c_13.py'nin create_analyzer()/LemmaCache
# deseninin AYNISI, bu dosyaya bağımsız olarak yeniden yazıldı.
# =====================================================================

PRIVATIVE_SUFFIXES = ("siz", "sız", "suz", "süz")

# V21 (kullanıcı bulgusu, satır 133 - "Bütün gün bir şeyler yaparak,
# bir yerlere giderek geçirdik."): kapsam sözlüğündeki "tüm/bütün/hepsi/
# tamamı" gibi bir kelime hemen ardından bu zaman isimlerinden biri
# geldiğinde (zaman ifadesi anlamında kullanılmış demektir, 7 boyutu
# dağıtan bir "her şey" anlamı TAŞIMAZ) broadcast tetiklenmez - bkz.
# fragmani_esle içindeki kullanım.
ZAMAN_ISIMLERI_DAGIT_ISTISNASI = {
    "gün", "gun", "hafta", "ay", "yıl", "yil", "sene", "saat", "dakika", "dk",
}


def has_privative_suffix(word):
    """'-siz/-sız/-suz/-süz' (yoksunluk eki) kökün anlamını TERSİNE
    çevirir (ör. 'ücretsiz' != 'ücret'). Zeyrek bu ekleri atıp çıplak
    kökü lemma olarak önerebildiği için, böyle biten bir token için
    lemma yedek eşleştirmesi YAPILMAZ - sadece yüzey biçimiyle aranır.
    (debug_c_13.py'de gerçek veriyle doğrulanmış aynı koruma.)"""
    w = key(word)
    return len(w) > 3 and w.endswith(PRIVATIVE_SUFFIXES)


# V5 (kullanıcı kararı - gerçek ~266 satırlık test çıktısındaki "Yorum"
# geri bildirimi sonrası): çok KISA zeyrek lemma adayları (2-3-4 harf)
# güvenilmez - alakasız kelimelere çarpıyor. Örnekler: "ederseniz/etti/
# edecek" (etmek yardımcı fiili) -> "et" (yiyecek) ile karışıyor;
# "sağlanıyor"/"sağdaki" -> "sağlık" (temizlik) ile karışıyor; "pisti"
# (dans pisti) -> "pis" (temizlik) ile karışıyor; "ek" -> "ekip"
# (Personel) ile karışıyor; "gözle" (dört gözle beklemek) -> "gözleme"
# (yiyecek içecek) ile karışıyor. Kullanıcı: "genel kurallar yazmalıyız" -
# milyonlarca satırı tek tek kontrol edip istisna eklemek yerine, TÜM
# sözlük sayfaları için GEÇERLİ, istisnasız bir eşik konuldu. Bu eşik
# SADECE lemma (çekim indirgeme) eşleştirmesini etkiler - bir kelime
# METİNDE AYNEN (yüzey biçimiyle) geçiyorsa, kısa olsa bile normal şekilde
# eşleşir (bkz. eslesme_indeksi_kur/fragmani_esle - gruplu_indeks yüzey
# eşleştirmesi bu eşikten ETKİLENMEZ, sadece lemma_indeksi etkilenir).
# Kapsam/dagit ("tüm/tümü" gibi) kelimelerini de ETKİLEMEZ - o ayrı bir
# mekanizma (dagit_kelimeleri kümesi, bu eşikle filtrelenmiyor).
MIN_LEMMA_UZUNLUGU = 5

# V26 (kullanıcı talebi, 6fdd699c-boyutayirma.xlsx üzerindeki 1000+
# satırlık yeni test setinin incelenmesi sonrası, 2026-10-01): "para"
# (4 harf) MIN_LEMMA_UZUNLUGU=5 eşiğinin altında kaldığı için hiçbir
# zaman lemma köprüsü kurmuyordu - gerçek veride "Paranın karşılığını
# fazlasıyla veriyor!!!" gibi AÇIKÇA ücret konulu bir cümle, "Paranın"
# kelimesi sözlükteki "para" kaydına (ücret) hiç bağlanamadığı için
# bazen varsayılan otel genel'e düşüyordu. Kullanıcı net onayı: "para
# için lemmaya girmesin önemli bir kelime, yine tl euro avro dolar gibi
# kelimelerde girmesin, bunların tümü ücret ile ilgili" - yani bu döviz/
# para birimi kelimeleri KISALIK filtresinden MUAF tutulmalı.
# NOT (V5/V6/V10 notlarıyla tutarlılık için açıkça kaydedildi): kısalık
# filtresinin asıl amacı "et/yer" gibi YAYGIN, morfolojik olarak aşırı
# belirsiz Türkçe fiil köklerinin rastgele çekimlere sahte köprü
# kurmasını engellemekti. para/tl/euro/avro/dolar bu riski taşımıyor:
# hiçbiri yaygın bir fiilin kökü değil (tl/euro/avro zaten yabancı/
# kısaltma kökenli, zeyrek'in başka bir kelimeyi yanlışlıkla bu köklere
# indirgemesi beklenmiyor) - yine de gerçek veride beklenmedik bir
# çarpışma görülürse (ör. başka bir kelimenin lemma adaylarından biri
# yanlışlıkla bu istisna kümesindeki bir köke iniyorsa) bu istisna geri
# alınabilir ya da daraltılabilir.
LEMMA_UZUNLUK_ISTISNASI = {"para", "tl", "euro", "avro", "dolar"}


def lemma_guvenilir_mi(lemma):
    """Bir zeyrek lemma adayının eşleştirme için yeterince UZUN (güvenilir)
    olup olmadığını döner - bkz. yukarıdaki V5 notu. V26: para/tl/euro/
    avro/dolar (ücretle ilgili döviz/para kelimeleri) bu kısalık
    filtresinden MUAF - bkz. yukarıdaki V26 notu."""
    if not lemma:
        return False
    if key(lemma) in LEMMA_UZUNLUK_ISTISNASI:
        return True
    return len(lemma) >= MIN_LEMMA_UZUNLUGU


# V10 (kullanıcının GERÇEK zeyrek_kontrol.py çıktısıyla doğrulanan bulgu,
# 727 satırlık ikinci tur inceleme): V6'nın "kelimenin kendisi kısaysa
# tüm ek adaylar güvenilmez" genel kuralı, kelimenin KENDİSİ UZUN ama
# zeyrek'in ürettiği (UZUN, yani MIN_LEMMA_UZUNLUGU filtresini de geçen)
# bir aday GENİŞ ÇAPLI, alakasız bir fiile denk geldiğinde işe yaramıyor.
# Kullanıcının çalıştırdığı GERÇEK zeyrek çıktısı üç somut örnek verdi:
#   çalışan   -> ['çalışmak']              (8 harf kendisi, 8 harf aday - ikisi de "uzun")
#   anlayışlı -> ['anlayış', 'anlamak']    (10 harf kendisi, adaylar 7-7 harf - hepsi "uzun")
#   deneyim   -> ['de','deneyim','demek','deney']  ('de' kısa filtrelenir
#                ama 'demek' TAM 5 harf olduğu için V5/V6 filtresinden KAÇAR)
# Bu üç aday ("çalışmak", "anlamak", "demek") Türkçe'nin EN YAYGIN
# fiillerinden - fragmanlarda "çalışıyor/çalışıyordu/çalışmıyor" (cihazın
# ÇALIŞMASI, Personel'le hiç ilgisi yok), "anlıyorum/anladım/
# anlayamıyorsunuz" (nötr "anlamak" fiili) ve hatta "de/dedi/diyorum/
# derim/demiş" (bağlaç "de/da" ve normal konuşma fiili "demek" - cümlede
# NEREDEYSE HER YERDE geçebilir) gibi tamamen alakasız, son derece sık
# çekimler zeyrek'te BİREBİR AYNI bu lemma'lara iniyor (kullanıcının
# çalıştırdığı gerçek zeyrek çıktısıyla doğrulandı) ve sözlükteki
# çalışan/anlayışlı/deneyim kayıtlarını YANLIŞLIKLA tetikliyor - özellikle
# "deneyim"in "demek" adayı üzerinden AŞIRI YAYGIN "de" bağlacına
# bulaşması, projede şimdiye kadar bulunan EN GENİŞ ÇAPLI kirlilik riski.
#
# V11 DÜZELTMESİ (V10'un İLK sürümü gerçek veride REGRESYONA yol açtı,
# aynı gün/tur içinde bulunup düzeltildi): V10, istisnayı KELİME bazında
# uyguluyordu (LEMMA_YEDEGI_KAPALI_KELIMELER = {"çalışan", ...}) - yani
# SADECE "çalışan" kelimesinin kendisi lemma yedeğinden çıkarılıyordu.
# Ama kullanıcı V10'dan hemen sonra, "her şey çalışıyordu" gibi cihaz
# çalışması cümlelerini YAKALAMAK için sözlüğe YENİ bir kelime ekledi:
# "çalışıyor" (odakonforu). GERÇEK sonuçta (satır 585, 603) görüldü ki bu
# YENİ kelimenin KENDİSİ de zeyrek'te AYNI "çalışmak" lemma'sına iniyor -
# yani "çalışıyor"(odakonforu) sözlük kaydı da "çalışmak" adayını lemma
# indeksine sokuyor, ve bu sefer TERSİNE bir kirlilik oluştu: GERÇEK
# personel bahisleri ("çalışanların çoğu...", "bütün çalışanlardan...")
# artık YANLIŞLIKLA odakonforu'na düşmeye başladı (önceden doğru
# Personel'diler). Kök neden: "çalışmak" kökü GERÇEKTEN İKİ AYRI, birbirini
# DIŞLAYAN anlam taşıyor (insanın çalışması=Personel / cihazın
# çalışması=odakonforu) ve zeyrek bu ikisini morfolojik olarak AYIRT
# EDEMİYOR - kelimeyi hangi sözlük kaydı/boyut sokarsa soksun, bu kök HER
# ZAMAN belirsiz kalacak. Bu yüzden istisna artık KELİME bazında değil,
# LEMMA (kök) bazında uygulanıyor: TEHLIKELI_LEMMA_KOKLERI kümesindeki bir
# kök, HANGİ sözlük kelimesinden/boyuttan gelirse gelsin, lemma indeksine
# HİÇ girmiyor (bkz. eslesme_indeksi_kur). Bu hem daha GENEL (gelecekte
# eklenecek herhangi bir kelime bu kökle çakışırsa otomatik korunuyor,
# kullanıcının her seferinde yeni bir kelimeyi ayrıca istisna listesine
# eklemesi gerekmiyor) hem daha İSABETLİ (ör. "anlayışlı"nın DİĞER adayı
# "anlayış" ve "deneyim"in DİĞER adayı "deney" artık YANLIŞLIKLA
# engellenmiyor - bunlar tehlikeli kök DEĞİL, indekste kalmaya devam
# ediyor, bu da "deneyimliydi/deneyimlerimiz" gibi meşru türevlerin
# YAKALANMA ORANINI V10'a göre bile ARTIRDI).
#
# BİLİNEN ÖDÜNLEŞİM (kullanıcıya açıkça bildirildi): "çalışmak" kökü artık
# HİÇBİR sözlük kelimesi için lemma köprüsü olarak kullanılamıyor - yani
# "çalışıyor" (odakonforu) sözlük kaydı da SADECE birebir "çalışıyor"
# yazılırsa eşleşiyor, "çalışıyordu/çalışmıyor/çalışacak" gibi çekimli
# hallerini YAKALAYAMIYOR. Bu kaçınılmaz: aynı kök iki farklı boyut için
# ZATEN çelişkili kullanılıyor, hangi yönde "güvenilir" sayılsa diğer yön
# bozulurdu. Kullanıcı bu çekimleri yakalamak isterse, HER BİRİNİ ayrı
# birer YÜZEY (birebir) sözlük kaydı olarak eklemesi gerekiyor (ör.
# "çalışıyordu", "çalışmıyor" - lemma'ya güvenmeden).
TEHLIKELI_LEMMA_KOKLERI = {
    "çalışmak",
    "anlamak",
    "demek",
    # V14 (804d1e30-boyutayirma.xlsx üzerinde gözlenen gerçek veri bulgusu,
    # satır 415/433, 2026-09-24): "temizlenmişti"/"temizlendiği" gibi
    # TEMİZLİK'le ilgili çekimler, zeyrek'in belirsiz ayrıştırmasıyla
    # "temizleyici" (sözlükte sabit Personel) kelimesine lemma yoluyla
    # düşüyor - "Oda iyi temizlenmişti." gibi AÇIKÇA temizlik konulu bir
    # cümle yanlışlıkla Personel'e gidiyordu. Kullanıcı onayı: "temizleyici
    # çok az kullanılan bir terim, kodda kural ekleyebiliriz" - yani kelime
    # YÜZEY (birebir) olarak hâlâ Personel'e eşleşmeye devam ediyor (ör.
    # biri gerçekten "temizleyici" yazarsa), sadece LEMMA köprüsü (başka
    # çekimlerin buraya yanlışlıkla düşmesi) kapatılıyor - tam olarak
    # çalışmak/anlamak/demek ile AYNI ödünleşim deseni.
    "temizleyici",
    # V15 (20032877-boyutayirma.xlsx üzerinde gözlenen gerçek veri bulgusu,
    # satır 943, 2026-09-25): "Ara kattaki ısıtma korkunç; nefes almak için
    # resepsiyondan bir vantilatör ödünç almak zorunda kaldık." gibi AÇIKÇA
    # oda konforu/ısıtma konulu bir cümle, "resepsiyondan" kelimesi zeyrek'te
    # "resepsiyon" (sözlükte sabit Personel) lemma'sına indiği için
    # yanlışlıkla Personel'e gidiyordu (teşhis: resepsiyon->Personel(lemma)).
    # Kök neden tam olarak temizleyici ile AYNI desen: "resepsiyon" basit bir
    # isim + hal eki (resepsiyon+dan) olduğu için zeyrek'in lemma'sı zaten
    # "resepsiyon"un kendisi - yani HER "resepsiyonda/resepsiyona/
    # resepsiyondan" çekimi otomatik olarak Personel'e sızıyordu, oysa bu
    # kelime çoğu zaman sadece bir MEKANDAN bahsediyor (personelin
    # davranışıyla ilgisi olmayabilir). Kullanıcı onayı: "bu kötü bu kısımda
    # yüzey eşleştirmesi uygulayalım" - yani V11/V14 ile AYNI ödünleşim:
    # "resepsiyon" TEHLIKELI_LEMMA_KOKLERI kümesine eklendi, artık hiçbir
    # sözlük kelimesinin lemma indeksinde anahtar olarak bulunmuyor. Kelimenin
    # kendisi ("resepsiyon") METİNDE BİREBİR geçtiğinde hâlâ normal şekilde
    # Personel'e eşleşmeye devam ediyor (bilinen, kabul edilmiş ödünleşim:
    # "resepsiyonda/resepsiyondan/resepsiyona" gibi çekimli halleri artık
    # lemma yoluyla yakalayamıyoruz - kullanıcı bunları da yakalamak isterse,
    # her birini ayrı birer YÜZEY sözlük kaydı olarak eklemesi gerekir, tıpkı
    # oda/bar/plaj çekimlerinde yapıldığı gibi).
    "resepsiyon",
    # V16 (7cfec8cf-boyutayirma.xlsx üzerinde gözlenen gerçek veri bulgusu,
    # 2026-09-25): V15'ten SONRA bile satır 415/433/737/1016/1166/1228/1313
    # gibi satırlar TEKRAR "temizleyici->Personel(lemma)" ile yanlış
    # eşleşmeye devam etti - kod düzeyinde "temizleyici" hâlâ kümede
    # olduğu doğrulandığı hâlde sızıntı sürdü. Kullanıcının açıklaması:
    # sözlükteki gerçek/orijinal kayıt "temizlikçi" (temizlik personeli
    # anlamında, meşru bir Personel kelimesi) - "temizleyici" ise zeyrek'in
    # "temizlikçi" kelimesinin KENDİSİ için ürettiği belirsiz lemma
    # adaylarından biri (tıpkı "temizlenmişti"nin "temiz"/"temizleyici"
    # adaylarını üretmesi gibi, bu kez kaynak sözlük kelimesi "temizlikçi"
    # olsa da zeyrek onu ayrıca "temizleyici" köküne de indirgeyebiliyor).
    # V14 sadece "temizleyici" string'ini korumaya almıştı; gerçek sözlük
    # kelimesi "temizlikçi" ise hiç korunmuyordu. Çözüm (aynı GENEL desen,
    # kelime değil KÖK bazında): "temizlikçi" de TEHLIKELI_LEMMA_KOKLERI
    # kümesine eklendi - artık ne "temizleyici" ne de "temizlikçi" hiçbir
    # sözlük kelimesinin lemma indeksinde anahtar olarak bulunmuyor. Her iki
    # kelime de METİNDE BİREBİR (yüzey) geçtiğinde hâlâ normal şekilde
    # Personel'e eşleşmeye devam ediyor. NOT: kullanıcıya sözlükte Ozne
    # sütununda tam olarak hangi yazımın kayıtlı olduğu ayrıca soruldu -
    # ikisi de artık guard'da olduğu için hangisi olursa olsun korunuyor.
    "temizlikçi",
    # V20 (gerçek örnek, kullanıcı onayı "temizlik önceliklidiydi", 2026-09-26):
    # "Oda günlük olarak temizleniyordu, ancak her zaman tam olarak değil;
    # bazen yerlerde lekeler vardı ve banyo bir haftadır temizlenmemişti."
    # gibi AÇIKÇA temizlik konulu bir cümle, "temizleniyordu"/
    # "temizlenmemişti" (temizlemek fiilinin çekimleri) zeyrek'te
    # "temizlemek" köküne indirgendiğinde, sözlükteki "temizleyici"
    # (Personel) kaydının KENDİ lemma adayları arasında da "temizlemek"
    # bulunduğu için oraya köprüleniyordu (teşhis: 4x temizleyici->
    # Personel(lemma) - 2 çekim x sözlükteki 2 kayıt). Yani V14/V16
    # sadece "temizleyici"/"temizlikçi" YÜZEY string'lerini korumaya
    # almıştı; bu köprü ise bir kök DAHA derindeydi ("temizlemek" fiilinin
    # kendisi). Çözüm (aynı GENEL desen, bir kök daha derinde tekrarı):
    # "temizlemek" de TEHLIKELI_LEMMA_KOKLERI kümesine eklendi - artık
    # "temizleyici"/"temizlikçi" sözlük kayıtları "temizlemek" kökü
    # üzerinden de hiçbir çekimli fiile (temizlendi/temizleniyor/
    # temizlenmemiş/vb.) köprülenmiyor. "temizleyici"/"temizlikçi"
    # kelimeleri METİNDE BİREBİR (yüzey) geçtiğinde hâlâ normal şekilde
    # Personel'e eşleşmeye devam ediyor.
    "temizlemek",
    # V23 (kullanıcının 558 satırlık ikinci tur karşılaştırması, "56 hala
    # yanlış" grubunun gruplandırılması sonrası bulunan GERÇEK örnekler,
    # 2026-10-01): "😍 Otelin hizmeti." ve "5 yıldızlı bir otelin hangi
    # hizmetleri sunması gerektiği..." gibi AÇIKÇA otel-genel-konulu
    # cümlelerde, "hizmeti"/"hizmetleri" kelimesi zeyrek'te HEM "hizmet"
    # (doğru, Değişken/otel genel) HEM DE sözlükteki sabit Personel kaydı
    # "hizmetçi"ye AYNI ANDA köprüleniyordu (teşhis: hizmet->otel
    # genel(lemma), hizmetçi->Personel(lemma) - TEK bir "hizmeti"
    # kelimesinden). Gerçek zeyrek analiz zincirine (sadece teşhis
    # metninden) tam olarak nüfuz edilemediği için zehirlenmenin iki olası
    # yolu var: (a) "hizmetçi" kaydının KENDİ belirsiz lemma adayları
    # arasında "hizmet" de bulunuyor ve bu da "hizmetçi"yi "hizmet"
    # kelimesinin KENDİ (paylaşılan) anahtarına kaydediyor olabilir, YA DA
    # (b) fragmandaki "hizmeti" kelimesinin kendi lemma adayları zaten
    # hem "hizmet" hem "hizmetçi"yi ayrı ayrı içeriyor olabilir. Her iki
    # ihtimale karşı da korumalı olmak için İKİSİ BİRDEN
    # TEHLIKELI_LEMMA_KOKLERI kümesine eklendi: "hizmet" VE "hizmetçi".
    # BİLİNEN ÖDÜNLEŞİM (resepsiyon ile AYNI desen - V15): her iki kelime
    # de METİNDE BİREBİR geçtiğinde (yüzey) hâlâ normal şekilde eşleşmeye
    # devam ediyor; ama "hizmeti/hizmetleri/hizmetinden" gibi "hizmet"in,
    # "hizmetçiler/hizmetçiye" gibi "hizmetçi"nin çekimli hâlleri artık
    # LEMMA yoluyla hiçbir sözlük kaydına köprülenmiyor. Bu, "hizmet"in
    # otel genel'e katkısını biraz azaltabilir, ama otel genel zaten çok
    # sayıda başka sinyalden (neredeyse her cümlede en az bir tane) beslendiği
    # için bu kaybın etkisinin düşük olması bekleniyor - gerçek veride
    # izlenmesi gereken bilinen bir ödünleşim.
    #
    # Aynı taramada İKİ AYRI (daha temiz görünen) örnek daha bulundu:
    # "Grand Ring anlayışı açısından..." cümlesinde "anlayışı" kelimesi
    # sözlükteki sabit Personel kaydı "anlayışlı"ya, "...bu bilgilere sahip
    # değilim." cümlesinde de "bilgilere" kelimesi sabit Personel kaydı
    # "bilgili"ye yanlışlıkla köprüleniyordu (teşhis: tek başına
    # "anlayışlı->Personel(lemma)", "bilgili->Personel(lemma)" - paylaşılan
    # bir ortak kelime YOKMUŞ gibi görünüyordu). V23'te bu yüzden "hizmetçi"
    # ile aynı sorun geçerli DEĞİL varsayılıp V14/V16 ile AYNI basit çözüm
    # uygulandı: sadece "anlayışlı" ve "bilgili" kelimelerinin KENDİLERİ
    # TEHLIKELI_LEMMA_KOKLERI kümesine eklendi.
    #
    # V25 DÜZELTMESİ (c6830cd5-boyutayirma.xlsx üzerinde gözlenen GERÇEK V24
    # çalıştırması, 2026-10-01): V23'ün bu varsayımı YANLIŞ çıktı - gerçek
    # veride satır 492-494/497 hâlâ (V22'deki GİBİ, hiç değişmeden)
    # "anlayışlı->Personel(lemma)" / "bilgili->Personel(lemma)" ile yanlışlıkla
    # Personel'e gidiyordu, yani V23'ün "anlayışlı"/"bilgili" bloğu GERÇEK
    # zeyrek üzerinde hiçbir şey değiştirmemiş. Demek ki bu ikisi de aslında
    # TAM OLARAK "hizmet"/"hizmetçi" ile AYNI (paylaşılan kök) desenine sahip:
    # "anlayışlı" kelimesinin KENDİ belirsiz lemma adayları muhtemelen hem
    # "anlayışlı" hem de kökü "anlayış"ı içeriyor (zeyrek "-lı" sıfat ekini
    # ayırıp kökü de ayrı bir aday olarak üretiyor), "bilgili" için de aynı
    # şekilde kökü "bilgi". "anlayışlı"/"bilgili" string'ini bloke etmek
    # sadece BİR anahtarı kapatıyordu; kayıt, PAYLAŞILMAYAN ama yine de açık
    # kalan "anlayış"/"bilgi" anahtarı üzerinden indekse sızmaya devam etti.
    # Çözüm (hizmet/hizmetçi ile AYNI çifte-blok deseni): "anlayış" ve
    # "bilgi" kökleri de kümeye eklendi. Sözlükte bu iki kökü TEK BAŞINA
    # (başka bir boyutla) kullanan ayrı bir kayıt YOK (kontrol edildi:
    # sözlükte sadece "anlayışlı" ve "bilgili"/"bilgisiz" var, "anlayış"/
    # "bilgi" standalone kaydı yok) - yani bu ek blok başka hiçbir meşru
    # eşleşmeyi kesmiyor, bilinen bir ödünleşim yaratmıyor. "anlayışlı" ve
    # "bilgili" kelimeleri METİNDE BİREBİR geçtiğinde hâlâ normal şekilde
    # Personel'e eşleşmeye devam ediyor.
    "hizmet",
    "hizmetçi",
    "anlayışlı",
    "bilgili",
    "anlayış",
    "bilgi",
}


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
    """Her farklı kelimeyi yalnızca bir kez Zeyrek'e gönderir (1.47M
    satırlık gerçek veride performans için kritik - aynı kelime binlerce
    kez tekrar edecektir). debug_c_13.py'deki LemmaCache ile AYNI
    savunmacı ayrıştırma mantığı: zeyrek'in çıktı yapısı sürümden
    sürüme değişebildiği için tek bir sabit pozisyona bağımlı değiliz."""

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

        for item in analyses or []:
            if isinstance(item, tuple):
                for part in item:
                    if isinstance(part, str):
                        candidate = key(part)
                        if candidate and candidate != w and candidate not in lemmas:
                            lemmas.append(candidate)
                    elif isinstance(part, (list, tuple)):
                        for sub in part:
                            if isinstance(sub, str):
                                candidate = key(sub)
                                if candidate and candidate != w and candidate not in lemmas:
                                    lemmas.append(candidate)
            elif isinstance(item, str):
                candidate = key(item)
                if candidate and candidate != w and candidate not in lemmas:
                    lemmas.append(candidate)

        # Orijinal biçim her zaman ilk adaydır - tam sözlük eşleşmesi
        # hiçbir zaman kaybolmaz.
        lemmas.insert(0, w)

        self.cache[w] = lemmas
        return lemmas


_KELIME_REGEX = re.compile(
    r"[A-Za-zçÇğĞıİöÖşŞüÜ0-9]+(?:['’][A-Za-zçÇğĞıİöÖşŞüÜ0-9]+)*"
)


def tokenlara_ayir(metin):
    """Bir fragmanı, noktalamadan arındırılmış kelime token'larına ayırır.
    Türkçe karakterleri korur, kesme işaretli ekleri (otel'in gibi) tek
    token sayar."""
    if not metin:
        return []
    return _KELIME_REGEX.findall(str(metin))


# =====================================================================
# SÖZLÜK KAYITLARI
# =====================================================================

class SozlukKaydi:
    """Tek bir kelime/öbek kaydı: hangi boyuta ait, sabit mi değişken mi,
    değişkense hangi alternatif boyutlara taşınabilir."""

    __slots__ = ("kelime", "kelime_sayisi", "boyut", "sabit_mi",
                 "alternatifler", "kaynak_sayfa", "lemma_adaylari",
                 "obek_lemmalari")

    def __init__(self, kelime, boyut, sabit_mi, alternatifler, kaynak_sayfa,
                 lemma_adaylari=None, obek_lemmalari=None):
        self.kelime = kelime  # key() ile normalize edilmiş, boşluklarla ayrılmış
        self.kelime_sayisi = len(kelime.split())
        self.boyut = boyut
        self.sabit_mi = sabit_mi
        self.alternatifler = alternatifler or []
        self.kaynak_sayfa = kaynak_sayfa
        # V2: SADECE tek kelimelik kayıtlar için doldurulur (bkz. modül
        # docstring - çok kelimeli öbeklerde lemma eşleştirmesi bilerek
        # yapılmıyor). Bu kelimenin KENDİSİNİN zeyrek lemma adayları -
        # fragmandaki bir token'ın lemma'sı BUNLARDAN biriyle eşleşirse
        # de bu kayıt "bulunmuş" sayılır (bkz. eslesme_indeksi_kur).
        self.lemma_adaylari = lemma_adaylari or []
        # V34: SADECE 2+ kelimelik kayıtlar için doldurulur (bkz. modül
        # docstring - V34 EKLEMESİ). Kelime sayısı kadar uzunlukta bir
        # liste, her eleman o pozisyondaki kelimenin HAM (kısalık
        # filtresi UYGULANMAMIŞ) zeyrek lemma-adayı kümesi (set). Tek
        # kelimelik kayıtlarda ve/veya lemma_kullan=False sayfalarda
        # (davranisniyet/yuklem) hep None kalır.
        self.obek_lemmalari = obek_lemmalari

    def __repr__(self):
        return (f"SozlukKaydi({self.kelime!r}, boyut={self.boyut!r}, "
                f"sabit={self.sabit_mi}, alt={self.alternatifler}, "
                f"kaynak={self.kaynak_sayfa!r}, lemma={self.lemma_adaylari}, "
                f"obek_lemma={self.obek_lemmalari})")


def _satirdan_kayit_uret(row, headers, sema, bilinmeyen_boyutlar, lemma_cache=None):
    """Bir sözlük sayfasındaki TEK satırı, 0+ SozlukKaydi nesnesine çevirir
    (birincil kelime + varsa alternatif yazım kayıtları)."""
    kelime_col = find_column(headers, sema["kelime"])
    boyut_col = find_column(headers, sema["boyut"])
    baglam_col = (
        find_column(headers, sema["baglam"]) if sema["baglam"] else None
    )

    if kelime_col is None or boyut_col is None:
        return []

    if kelime_col >= len(row):
        return []
    kelime_ham = row[kelime_col]
    if not kelime_ham or not str(kelime_ham).strip():
        return []

    boyut_ham = row[boyut_col] if boyut_col < len(row) else None
    if not boyut_ham or not str(boyut_ham).strip():
        # Boyut boş -> bu kelime hiçbir boyuta işaret etmiyor (örn. "şok
        # edici", "avantaj"). Boyut atama için tamamen atlanır.
        return []

    boyut_kanonik = kanonik_boyut(boyut_ham, bilinmeyen_boyutlar)
    if boyut_kanonik is None:
        return []

    if baglam_col is None:
        # Sayfada bağlam sütunu yok (davranisniyet) -> her zaman sabit.
        sabit_mi = True
    else:
        baglam_ham = row[baglam_col] if baglam_col < len(row) else None
        baglam_norm = key(baglam_ham) if baglam_ham else ""
        if not baglam_norm or baglam_norm == "sabit":
            sabit_mi = True
        else:
            # "değişir" / "değişken" (ve olası yazım farkları) -> sabit değil
            sabit_mi = False

    # V4 DÜZELTMESİ (V3'teki "sadece isimli ek_sutunlar" kısıtlaması
    # KALDIRILDI - yanlış bir varsayıma dayanıyordu): gerçek dosyada bu
    # başlıksız ek sütunların TAM SATIRLARI incelendiğinde, bunların
    # "örnek cümle listesi" değil, o satırın kelimesinin/öbeğinin
    # ALTERNATİF ÇEKİM/KİŞİ biçimleri olduğu görüldü - ör. davranisniyet'te
    # "buraya geri döneceğiz" satırının yanındaki "buraya geri döneceğim",
    # "buraya tekrar döneceğim" gibi değerler AYNI niyetin farklı kişi
    # çekimleri; yuklem'de "aç kaldık" satırının yanındaki "aç kaldım" da
    # aynı şekilde. V3'ün bunları tamamen yoksayması gerçek bir veri kaybına
    # yol açtı (ör. davranisniyet'teki "güleryüzlü" satırının yanındaki
    # "güler yüzlü"/"güler yüzlüydü" alternatif yazımları kayboldu - "güler
    # yüzlü hizmet" gibi cümleler artık Personel'i hiç yakalayamıyordu).
    # Bu yüzden kelime/boyut/bağlam/öncelik/yoksay (Kategori/Kutup) DIŞINDA
    # kalan HER sütun yeniden "ek sütun" (alternatif yazım/boyut) olarak
    # taranıyor - V1/V2'deki orijinal davranışa dönüş.
    kullanilan_indeksler = {kelime_col, boyut_col}
    if baglam_col is not None:
        kullanilan_indeksler.add(baglam_col)
    oncelik_col = find_column(headers, sema["oncelik"]) if sema.get("oncelik") else None
    if oncelik_col is not None:
        kullanilan_indeksler.add(oncelik_col)
    if sema.get("yoksay"):
        yoksay_col = find_column(headers, sema["yoksay"])
        if yoksay_col is not None:
            kullanilan_indeksler.add(yoksay_col)

    alternatif_boyutlar = []
    alternatif_yazimlar = []

    for i, deger in enumerate(row):
        if i in kullanilan_indeksler:
            continue
        if deger is None or not str(deger).strip():
            continue
        deger_str = str(deger).strip()

        aday_boyut = None
        if not sabit_mi:
            aday_boyut = kanonik_boyut(deger_str)

        if aday_boyut is not None:
            alternatif_boyutlar.append(aday_boyut)
        else:
            alternatif_yazimlar.append(deger_str)

    # V4: lemma adayları SADECE sema["lemma_kullan"] açıkça False
    # yapılmamışsa hesaplanır (bkz. kullanıcı onayı: "yüklem davranışları
    # lemmaya sokmadan bir deneyelim" - davranisniyet/yuklem sayfaları
    # artık lemma indeksine hiç girmiyor, bkz. modüldeki V4 notu).
    _lemma_bu_sayfada_aktif = sema.get("lemma_kullan", True)

    def _lemma_adaylari_hesapla(kelime_str):
        """SADECE tek kelimelik kayıtlar için (bkz. modül docstring),
        SADECE lemma_cache verilmişse (main() dışında testte None
        olabilir) VE SADECE bu sayfada lemma_kullan=True ise zeyrek lemma
        adaylarını hesaplar.

        V6 (kullanıcının GERÇEK zeyrek çıktısıyla doğrulanan bulgu):
        kelimenin KENDİSİ zaten kısaysa (bkz. lemma_guvenilir_mi), zeyrek'in
        bu kelime için ürettiği TÜM ek adaylar da (uzun olsalar bile)
        güvenilmez sayılır - hiç hesaplanmaz. GERÇEK KANIT (kullanıcının
        zeyrek_kontrol.py çıktısı): "et" (2 harf, sözlükte yiyecek) ->
        ['etmek', 'et'] - "etmek" TAM 5 harf olduğu için V5'teki genel
        kısalık filtresinden KAÇIYORDU ve "ziyaret etmek/tavsiye etmek/
        rezerve etmek" gibi HERHANGİ bir "etmek" çekimiyle yanlışlıkla
        eşleşmeye devam ediyordu; "yer" (3 harf, sözlükte otel genel) ->
        ['yer', 'yemek', 'yermek'] - "yemek" ve "yermek" (5-6 harf) aynı
        şekilde kaçıp "yer" kelimesini HER yemek/yiyecek cümlesiyle
        yanlışlıkla eşleştiriyordu (ör. "yiyebileceğiniz" gibi bir kelime
        geçtiğinde otel genel'e de sahte oy gidiyordu). Buna karşılık
        "sağlık" (6 harf, kısa DEĞİL) -> ['sağlık', 'Sağlık', 'sağ'] -
        burada sadece kısa "sağ" adayı zaten ayrı kısalık filtresiyle
        eleniyor, kelimenin kendisi kısa olmadığı için bu YENİ kural hiç
        devreye girmiyor - "sağlık" doğru şekilde çalışmaya devam ediyor.
        Kural: kelimenin kendisi kısaysa (2-4 harf), zeyrek'in bulduğu HER
        türlü ek aday (uzunluğuna bakılmaksızın) belirsiz/güvenilmez
        sayılır - bu kelime artık SADECE yüzey biçimiyle eşleşir. İstisna
        listesi (ör. "etmek" için özel bir kural) GEREKMEDİ - genel kural
        her iki gerçek örneği de tek başına çözüyor."""
        if lemma_cache is None or not _lemma_bu_sayfada_aktif:
            return []
        if len(kelime_str.split()) != 1:
            return []
        if not lemma_guvenilir_mi(kelime_str):
            return []
        # V13 (6c98757e-boyutayirma.xlsx üzerinde gözlenen, gerçek veriyle
        # doğrulanan bulgu - satır 570): has_privative_suffix guard'ı
        # (bkz. yukarıda has_privative_suffix tanımı) o zamana kadar
        # SADECE fragman (metindeki token) tarafında uygulanıyordu
        # (bkz. fragmani_esle içindeki "-siz/-sız/-suz/-süz" kontrolü).
        # Ama SÖZLÜK kelimesinin KENDİSİ "-siz" ile bitiyorsa (ör.
        # kullanıcının Personel sayfasına eklediği "ilgisiz"), bu kelimenin
        # KENDİ lemma adayları da güvenilmez: zeyrek'in bu tür olumsuzluk
        # ekli kelimelere ürettiği belirsiz/geniş çaplı ayrıştırma (bu
        # projede tekrar tekrar görülen genel "zeyrek belirsizliği" kalıbı,
        # bkz. et/etmek, yer/yemek, çalışan/çalışmak vb.) "ilgili" gibi
        # anlamca TERS bir kelimeyi aday olarak üretebiliyor; bu durumda
        # "ilgisiz" (Personel) lemma indeksine "ilgili" anahtarıyla da
        # giriyor, ve cümledeki sıradan "ilgili" kelimesi kendi trivial
        # öz-adayı üzerinden (lemma_cache.get() her zaman kelimenin
        # kendisini de aday listesine ekliyor - bkz. V10 notu) bu girişle
        # eşleşip yanlışlıkla Personel'e gidiyordu (satır 570: "ilgili
        # ->Personel(lemma)" yerine artık "ilgisiz->Personel(lemma)" olarak
        # görünen, aynı kökten AMA TERS YÖNDEN gelen kirlenme). Kural
        # simetrik hale getirildi: fragman tarafında olduğu gibi, SÖZLÜK
        # kelimesi de "-siz/-sız/-suz/-süz" ile bitiyorsa artık hiç lemma
        # adayı hesaplanmıyor - sadece yüzey biçimiyle eşleşiyor. Bu genel
        # bir kural (istisna listesi değil) - "ilgisiz" için doğrulandı,
        # ama gelecekte eklenecek HERHANGİ bir "-siz" sözlük kelimesini de
        # otomatik korur (ör. "ücretsiz", "ilgisiz", "düzensiz" vb.).
        if has_privative_suffix(kelime_str):
            return []
        # NOT: V10'da burada kelime bazlı bir istisna vardı
        # (LEMMA_YEDEGI_KAPALI_KELIMELER); V11'de bu istisna LEMMA (kök)
        # bazına taşındı (bkz. TEHLIKELI_LEMMA_KOKLERI ve
        # eslesme_indeksi_kur) - burada artık ek bir filtre YOK, adaylar
        # olduğu gibi hesaplanır, tehlikeli kökler İNDEKSLEME sırasında elenir.
        try:
            return list(lemma_cache.get(kelime_str))
        except Exception:
            return []

    def _obek_lemmalari_hesapla(kelime_str):
        """V34 EKLEMESİ: SADECE 2+ kelimelik kayıtlar için (bkz. modül
        docstring), SADECE lemma_cache verilmişse VE SADECE bu sayfada
        lemma_kullan=True ise (davranisniyet/yuklem hâlâ tamamen dışarıda
        - V4'teki kısıtlama burada da AYNEN korunuyor), kaydın HER
        kelimesi için AYRI birer ham zeyrek lemma-adayı kümesi hesaplar.

        `_lemma_adaylari_hesapla`'nın aksine `lemma_guvenilir_mi` (kısalık)
        filtresi BURADA UYGULANMAZ - bkz. modül başındaki V34 notu (kısa
        kök güvenliği, EŞLEŞTİRME anında "çapa şartı" ile sağlanıyor,
        burada değil). "-siz/-sız/-suz/-süz" olumsuzluk eki kontrolü
        (has_privative_suffix) yine de HER kelime için tek tek uygulanır -
        bu risk kısalıktan bağımsız, çapa şartıyla da azalmaz."""
        if lemma_cache is None or not _lemma_bu_sayfada_aktif:
            return None
        kelimeler = kelime_str.split()
        if len(kelimeler) < 2:
            return None
        sonuc = []
        for k in kelimeler:
            if has_privative_suffix(k):
                sonuc.append(set())
                continue
            try:
                adaylar = set(lemma_cache.get(k))
            except Exception:
                adaylar = set()
            sonuc.append(adaylar)
        return sonuc

    ana_kelime = key(kelime_ham)
    kayitlar = [
        SozlukKaydi(ana_kelime, boyut_kanonik, sabit_mi,
                    alternatif_boyutlar, sema["sayfa"][0],
                    lemma_adaylari=_lemma_adaylari_hesapla(ana_kelime),
                    obek_lemmalari=_obek_lemmalari_hesapla(ana_kelime))
    ]
    for yazim in alternatif_yazimlar:
        yazim_kelime = key(yazim)
        kayitlar.append(
            SozlukKaydi(yazim_kelime, boyut_kanonik, sabit_mi,
                        list(alternatif_boyutlar), sema["sayfa"][0],
                        lemma_adaylari=_lemma_adaylari_hesapla(yazim_kelime),
                        obek_lemmalari=_obek_lemmalari_hesapla(yazim_kelime))
        )
    return kayitlar


def sozluk_yukle(sozluk_dosyasi, lemma_cache=None):
    """Tüm boyut-taşıyan sözlük sayfalarını okuyup tek bir SozlukKaydi
    listesi olarak döner. Ayrıca bilinmeyen boyut kodlarını uyarı olarak
    basar (sözlükte olup BOYUT_KANONIK_ESLEME'de olmayan değerler).

    lemma_cache verilirse (main()'de zeyrek hazırsa), tek kelimelik her
    kayıt için zeyrek lemma adayları da hesaplanıp kayda eklenir (V2)."""
    wb = load_workbook(sozluk_dosyasi, read_only=True, data_only=True)
    tum_kayitlar = []
    bilinmeyen_boyutlar = set()

    for sema in SOZLUK_SAYFA_SEMASI:
        sayfa_adi = None
        for aday in sema["sayfa"]:
            if aday in wb.sheetnames:
                sayfa_adi = aday
                break
        if sayfa_adi is None:
            print(f"  [uyarı] '{sema['sayfa'][0]}' sayfası bulunamadı, atlanıyor.")
            continue

        ws = wb[sayfa_adi]
        rows = ws.iter_rows(values_only=True)
        try:
            headers = list(next(rows))
        except StopIteration:
            continue

        sayfa_kayit_sayisi = 0
        for row in rows:
            kayitlar = _satirdan_kayit_uret(row, headers, sema, bilinmeyen_boyutlar, lemma_cache)
            tum_kayitlar.extend(kayitlar)
            sayfa_kayit_sayisi += len(kayitlar)

        print(f"  '{sayfa_adi}' sayfasından {sayfa_kayit_sayisi:,} boyut kaydı okundu.")

    wb.close()

    if bilinmeyen_boyutlar:
        print()
        print("  [UYARI] Sözlükte BOYUT_KANONIK_ESLEME tablosunda karşılığı "
              "olmayan Boyut değerleri bulundu (bu kelimeler ATLANDI):")
        for deger in sorted(bilinmeyen_boyutlar):
            print(f"    - {deger!r}")
        print("  Bunlar gerçekten yeni bir boyut mu, yoksa bilinen bir "
              "boyutun farklı bir yazımı mı olduğunu birlikte kontrol edelim.")
        print()

    return tum_kayitlar


def kapsam_dagit_kelimeleri_yukle(sozluk_dosyasi):
    """kapsam sayfasındaki, davranış sütununda "dagit" yazan kelimeleri
    (örn. tüm, bütün, tamamı) bir küme olarak döner - "her şeyi harikaydı"
    tarzı cümlelerde 7 boyuta birden yazma (broadcast) tetikleyicisi."""
    wb = load_workbook(sozluk_dosyasi, read_only=True, data_only=True)

    sayfa = None
    for ad in ("kapsam", "Kapsam", "KAPSAM"):
        if ad in wb.sheetnames:
            sayfa = wb[ad]
            break
    if sayfa is None:
        wb.close()
        return set()

    rows = sayfa.iter_rows(values_only=True)
    try:
        headers = list(next(rows))
    except StopIteration:
        wb.close()
        return set()

    kelime_col = find_column(headers, ["kelime", "Kelime", "Kapsam", "kapsam"])
    davranis_col = find_column(headers, ["davranis", "davranış", "Davranis", "Davranış"])

    if kelime_col is None or davranis_col is None:
        wb.close()
        return set()

    dagit_kelimeleri = set()
    for row in rows:
        if kelime_col >= len(row):
            continue
        kelime = row[kelime_col]
        davranis = row[davranis_col] if davranis_col < len(row) else None
        if kelime and davranis and key(davranis) == "dagit":
            dagit_kelimeleri.add(key(kelime))

    wb.close()
    return dagit_kelimeleri


# =====================================================================
# EŞLEŞTİRME İNDEKSİ (uzunluğa göre gruplu, en uzun önce)
# =====================================================================

def eslesme_indeksi_kur(kayitlar):
    """SozlukKaydi listesini {kelime_sayisi: {kelime_string: kayit}}
    şeklinde gruplar, en uzun kelime_sayisi'ndan en kısasına doğru
    işlenecek şekilde sıralı bir liste de döner. Ayrıca (V2) tek
    kelimelik kayıtların zeyrek lemma adaylarından {lemma: [kayit,...]}
    şeklinde İKİNCİL bir indeks kurar - yüzey eşleşmesi başarısız
    olduğunda yedek olarak kullanılır (bkz. fragmani_esle).

    Aynı yüzey biçimi/lemma birden fazla sayfada/kayıtta geçiyorsa HEPSİ
    saklanır (liste) - eşleştirme sırasında hepsi ayrı birer "oy" sayılır
    (bkz. modül docstring'indeki açık varsayım notu)."""
    gruplu = {}
    lemma_indeksi = {}
    for kayit in kayitlar:
        gruplu.setdefault(kayit.kelime_sayisi, {}).setdefault(
            kayit.kelime, []
        ).append(kayit)
        # NOT: kayıt kendi lemma'sıyla (kelime==lemma) da BİLEREK indekslenir
        # - bu, sözlük kelimesi ZATEN taban/lemma biçimindeyken (ör. "kirli")
        # fragmandaki ÇEKİMLİ halinin ("kirliydi" -> lemma "kirli") yakalanması
        # için gereken ASIL bağlantıdır. Tekrar üretim zararsız: bu indeks
        # sadece yüzey eşleşmesi BAŞARISIZ OLAN token'lar için son çare
        # olarak kullanılıyor (bkz. fragmani_esle).
        # V5: çok KISA (2-3-4 harf) lemma adayları burada da elenir - bkz.
        # lemma_guvenilir_mi. Bu, ör. "et" (2 harf, "et"=yiyecek sözlük
        # kaydının kendi lemma'sı) gibi kayıtların indekse HİÇ girmemesini
        # sağlar; o kelime yine YÜZEY biçimiyle (birebir "et" yazılırsa)
        # normal şekilde eşleşmeye devam eder.
        # V11: UZUN ama kanıtlanmış şekilde İKİ ÇELİŞEN anlam taşıyan
        # kökler (bkz. TEHLIKELI_LEMMA_KOKLERI) de burada elenir - HANGİ
        # sözlük kelimesinden/boyuttan gelirse gelsin, bu kökler hiçbir
        # zaman indekse girmez (bkz. modül başındaki V11 notu).
        for lemma in kayit.lemma_adaylari:
            if not lemma_guvenilir_mi(lemma):
                continue
            if lemma in TEHLIKELI_LEMMA_KOKLERI:
                continue
            lemma_indeksi.setdefault(lemma, []).append(kayit)

    uzunluklar_azalan = sorted(gruplu.keys(), reverse=True)
    return gruplu, uzunluklar_azalan, lemma_indeksi


def _obek_indeksi_kur(gruplu_indeks):
    """V35 PERFORMANS DÜZELTMESİ (tam veri setine - milyonlarca satıra -
    geçmeden ÖNCE tespit edildi, kod incelemesi VE mikro-benchmark ile):
    V34'ün ilk hâli, bir pencerede tam yüzey eşleşmesi bulunamadığında,
    o uzunluktaki TÜM obek_lemmalari dolu kayıtları TEK TEK (lineer)
    tarayıp her biri için "çapa var mı" diye bakıyordu
    (bkz. _obek_penceresi_lemma_esle). İlk denediğim düzeltme (sadece bu
    listeyi her fragmanda yeniden kurmak yerine BİR KEZ kurup saklamak)
    gerçek ölçekte YETERSİZ çıktı - 20.000 fragman/300 çok-kelimeli kayıt
    ile yapılan mikro-benchmark'ta sadece ~1.04x hızlanma verdi, çünkü asıl
    maliyet listenin YENİDEN KURULMASI değil, HER PENCEREDE TÜM adayların
    TEK TEK karşılaştırılmasıydı (O(aday_sayısı) * pencere_sayısı * fragman
    sayısı - milyonlarca satırda, yüzlerce çok-kelimeli kayıtla, bu çarpım
    hızla büyüyor).

    Gerçek düzeltme: "ÇAPA ŞARTI" zaten HER eşleşmenin pencerede EN AZ BİR
    pozisyonun BİREBİR/yüzey eşleşmesini ZORUNLU kılıyor (bkz. V34 notu) -
    yani bir kayıt, pencereyle ortak hiçbir kelimesi yoksa ZATEN hiçbir
    zaman eşleşemez. Bunu lineer taramada her seferinde yeniden keşfetmek
    yerine, TERS bir indeks kuruyoruz: {(pozisyon, kelime): {kayıt, ...}} -
    "bu uzunluktaki hangi kayıtların TAM OLARAK bu pozisyonda TAM OLARAK bu
    kelimesi var" sorusuna O(1) cevap verir. Eşleştirme anında (bkz.
    _obek_penceresi_lemma_esle), pencerenin HER pozisyonu için bu indeksten
    bakılır, sadece GERÇEKTEN bir çapa olma potansiyeli olan (en az bir
    pozisyonda pencereyle TAM eşleşen) kayıtların BİRLEŞİMİ aday olarak
    değerlendirilir - geri kalan (büyük çoğunluk) kayıt hiç dokunulmadan
    elenir. Mikro-benchmark'ta bu, aynı senaryoda ~300x'e varan hızlanma
    sağladı (bkz. bench_obek_indeksi.py).

    Bu fonksiyon, eslesme_indeksi_kur'dan AYRI tutuldu (onun 3 elemanlı
    dönüş imzasını ve ona bağlı tüm test/çağrı yerlerini DEĞİŞTİRMEMEK
    için) - main() içinde eslesme_indeksi_kur'dan HEMEN SONRA, BİR KEZ
    çağrılır, sonucu fragmani_esle'ye (ve _ham_karar_hesapla üzerinden
    geçişine) yeni, OPSİYONEL bir parametre olarak iletilir. Parametre
    verilmezse (eski testlerde olduğu gibi, main() dışı çağrılarda, geriye
    dönük uyumluluk için) fragmani_esle eskisi gibi kendi içinde (artık bu
    AYNI çapa-indeksi yöntemiyle, ama fragman başına yeniden) hesaplamaya
    devam eder - sonuç HER İKİ yolda da BİREBİR AYNI, sadece gerçek main()
    çalıştırmasında çok daha hızlı.

    Döner: {kelime_sayisi: {(pozisyon, kelime): {kayıt, ...}}} - sadece
    kelime_sayisi>1 olan katmanlar için, sadece obek_lemmalari None
    OLMAYAN kayıtlardan kurulu."""
    sonuc = {}
    for uzunluk, sozluk_bu_uzunlukta in gruplu_indeks.items():
        if uzunluk <= 1:
            continue
        capa_indeksi = {}
        for kl in sozluk_bu_uzunlukta.values():
            for k in kl:
                if k.obek_lemmalari is None:
                    continue
                for pos, kelime in enumerate(k.kelime.split()):
                    capa_indeksi.setdefault((pos, kelime), set()).add(k)
        if capa_indeksi:
            sonuc[uzunluk] = capa_indeksi
    return sonuc


def _obek_capa_indeksi_hesapla(aday_kayitlar):
    """fragmani_esle'nin obek_indeksi=None (geriye dönük uyumluluk) yolu
    için: _obek_indeksi_kur ile AYNI {(pozisyon, kelime): {kayıt,...}}
    yapısını, VERİLEN aday_kayitlar listesinden (main() dışı çağrılarda bu
    liste zaten fragman başına yeniden hesaplanıyor) kurar - bkz.
    _obek_indeksi_kur'daki not."""
    capa_indeksi = {}
    for k in aday_kayitlar:
        for pos, kelime in enumerate(k.kelime.split()):
            capa_indeksi.setdefault((pos, kelime), set()).add(k)
    return capa_indeksi


def _obek_penceresi_lemma_esle(pencere, capa_indeksi, lemma_cache):
    """V34 EKLEMESİ (V35'te performans için TERS İNDEKS kullanacak şekilde
    güncellendi, bkz. _obek_indeksi_kur'daki not): fragmandaki [pencere]
    (token listesi, uzunluk>1) ile capa_indeksi'nden (bkz. _obek_indeksi_kur/
    _obek_capa_indeksi_hesapla) sadece ÇAPA OLMA POTANSİYELİ olan adayları
    lemma bazında karşılaştırır.

    GÜVENLİK ("ÇAPA ŞARTI", bkz. modül başındaki V34 notu): pencerede EN
    AZ BİR pozisyon sözlük kelimesiyle BİREBİR/yüzey eşleşmelidir - aksi
    halde (öbeğin TÜM kelimeleri aynı anda çekimliyse) eşleşme reddedilir.
    Bu şart artık capa_indeksi'nden aday TOPLARKEN zaten garanti ediliyor -
    indekste olmayan (hiçbir pozisyonda pencereyle tam eşleşmeyen) bir
    kayıt aday listesine HİÇ girmiyor, aşağıdaki döngüde ayrıca tekrar
    kontrol edilse de (defansif, zararsız) artık gereksiz değil çünkü
    birden fazla pozisyon üzerinden toplanan birleşimde yanlışlıkla
    farklı bir pozisyonun eşleşmesi yüzünden gelen bir aday olabilir -
    bu yüzden asıl "hangi pozisyon(lar) eşleşti" kontrolü AYNEN korunuyor.
    Çapa olan bir eşleşmede, DİĞER pozisyonlar için lemma_guvenilir_mi
    (kısalık) filtresi uygulanmaz - bkz. V34 notu, "park" (4 harf) gibi
    kısa ama "su" çapası ile bağlamsallaşmış köklerin kaçmaması için.
    "-siz/-sız/-suz/-süz" (has_privative_suffix) ve TEHLIKELI_LEMMA_KOKLERI
    kontrolleri HER pozisyonda, çapadan bağımsız olarak uygulanır.

    Döner: eşleşen İLK kaydın [kayit] listesi (eslesenler'e eklemek için
    tek elemanlı liste biçiminde, mevcut "yuzey"/"lemma" döngüleriyle
    tutarlı olsun diye), ya da eşleşme yoksa None."""
    if any(has_privative_suffix(t) for t in pencere):
        return None

    uzunluk = len(pencere)
    # Sadece pencereyle EN AZ BİR pozisyonda TAM eşleşen (çapa olma
    # potansiyeli olan) kayıtların birleşimi - büyük çoğunluk kayıt bu
    # adımda hiç dokunulmadan elenir (bkz. yukarıdaki V35 performans notu).
    adaylar = set()
    for j, t in enumerate(pencere):
        bulunanlar = capa_indeksi.get((j, t))
        if bulunanlar:
            adaylar.update(bulunanlar)
    if not adaylar:
        return None

    try:
        pencere_lemmalari = [set(lemma_cache.get(t)) for t in pencere]
    except Exception:
        return None

    for kayit in adaylar:
        obek = kayit.obek_lemmalari
        if obek is None or len(obek) != uzunluk:
            continue
        kayit_kelimeler = kayit.kelime.split()
        if len(kayit_kelimeler) != uzunluk:
            continue
        capa_var_mi = any(pencere[j] == kayit_kelimeler[j] for j in range(uzunluk))
        if not capa_var_mi:
            # Hiçbir pozisyon TAM eşleşmiyorsa (öbeğin TÜM kelimeleri aynı
            # anda çekimli) - güvenlik gereği reddedilir, bkz. V34 notu.
            continue
        hepsi_tutarli = True
        for j in range(uzunluk):
            if pencere[j] == kayit_kelimeler[j]:
                continue  # bu pozisyon zaten BİREBİR eşleşti - çapa
            ortak = (pencere_lemmalari[j] & obek[j]) - TEHLIKELI_LEMMA_KOKLERI
            if not ortak:
                hepsi_tutarli = False
                break
        if hepsi_tutarli:
            return [kayit]
    return None


def fragmani_esle(fragman_metni, gruplu_indeks, uzunluklar_azalan,
                   dagit_kelimeleri, lemma_indeksi=None, lemma_cache=None,
                   obek_indeksi=None):
    """Bir fragmanı sözlük indeksine karşı tarar.

    obek_indeksi (V35 PERFORMANS DÜZELTMESİ, opsiyonel): _obek_indeksi_kur
    ile ÖNCEDEN/BİR KEZ hesaplanmış {uzunluk: [obek_lemmalari dolu kayıt]}
    sözlüğü. Verilmezse (eski testlerle geriye dönük uyumluluk için),
    fonksiyon eskisi gibi bu listeyi kendi içinde, HER çağrıda yeniden
    hesaplar - sonuç ikisinde de AYNI, sadece main()'in gerçek
    çalıştırmasında önceden hesaplanmış olanı kullanmak milyonlarca
    satırda gereksiz tekrarı önler (bkz. _obek_indeksi_kur'daki not).

    Sıra: 1) yüzey biçimi (en uzun öbekten kısaya, açgözlü/örtüşmesiz)
          2) (V2, sadece lemma_cache verilmişse) KALAN/tüketilmemiş TEK
             kelimelik token'lar için zeyrek lemma yedek eşleştirmesi -
             hem sözlük kayıtları hem kapsam/dagit tetikleyicileri için.
          3) kapsam/dagit ("tüm", "hepsi", "bütün"...) kontrolü EN SONDA
             yapılır ve SADECE fragmanda BAŞKA HİÇBİR boyut eşleşmesi
             YOKSA broadcast'e çevrilir (bkz. aşağıdaki KÖK NEDEN notu).

    KÖK NEDEN (gerçek ~250 satırlık test verisiyle bulundu): "tüm"
    kelimesi debug_c_13.py'nin segmentasyon aşamasında FARKLI bir amaç
    için ("dağıtıcı" - v9_distributor, liste dağıtma) sözlüğe "dagit"
    olarak işaretlenmiş; bu, "her şey/tümü HARİKAYDI" gibi kapsayıcı,
    BAŞKA HİÇBİR İÇERİĞİ OLMAYAN cümlelerden TAMAMEN FARKLI bir kullanım.
    İlk sürüm "tüm" kelimesi GEÇEN HER cümleyi broadcast'e çeviriyordu -
    gerçek veride "Tüm ekibe teşekkürler!", "tüm yorumları okuduk" gibi
    cümleler YANLIŞLIKLA 7 sütuna birden yazıldı (kullanıcının test
    çalıştırmasında 7/7 broadcast satırı da bu şekilde YANLIŞ çıktı).
    DÜZELTME: artık "tüm/hepsi/bütün" gibi bir kelime SADECE, cümlede
    başka HİÇBİR sabit/değişken boyut kelimesi eşleşmemişse (yani
    cümlenin gerçekten "Her şeyi harikaydı." gibi içerik taşımayan, salt
    kapsayıcı bir yargı olduğu durumlarda) broadcast'e çevriliyor. Aksi
    halde kapsam kelimesi görmezden gelinir, normal karar algoritması
    (eşleşen diğer kelimelere göre) işler.

    Döner: (dagit_mi, eslesen_kayitlar)
        dagit_mi: True ise fragman "her şey" tarzı broadcast durumudur,
                  eslesen_kayitlar boş liste olarak döner (gereksiz).
        eslesen_kayitlar: [(kayit, baslangic_token_indeksi), ...]
    """
    tokenlar = tokenlara_ayir(fragman_metni)
    if not tokenlar:
        return False, []

    tokenlar_kucuk = [key(t) for t in tokenlar]
    n = len(tokenlar_kucuk)
    tuketildi = [False] * n
    eslesenler = []
    dagit_bulundu = False

    if dagit_kelimeleri:
        for ti, t in enumerate(tokenlar_kucuk):
            # V21 (kullanıcı bulgusu, satır 133): "Bütün gün bir şeyler
            # yaparak...geçirdik." gibi cümlelerde "bütün" kelimesi ZAMAN
            # ifadesi ("bütün gün/hafta/ay/yıl") olarak kullanılmış, 7
            # boyutu dağıtan bir kapsam/dagit anlamı TAŞIMIYOR - kullanıcı
            # onayı: "sadece otel genelde olmalıydı". Bu yüzden "tüm/
            # bütün/hepsi/tamamı" gibi bir kelimenin HEMEN ARDINDAN bir
            # zaman ismi geliyorsa (gün/hafta/ay/yıl/sene/saat/dakika),
            # bu TEK geçiş broadcast tetiklemez - fragmanda başka, zaman
            # ifadesi OLMAYAN bir dagit kelimesi varsa o yine normal
            # şekilde çalışır.
            if t in dagit_kelimeleri:
                sonraki = tokenlar_kucuk[ti + 1] if ti + 1 < n else None
                if sonraki in ZAMAN_ISIMLERI_DAGIT_ISTISNASI:
                    continue
                dagit_bulundu = True
                break
        # V21: tek kelimelik kontrolün yanı sıra, iki kelimelik kapsam
        # ifadelerini de (sözlükte ileride "her şey" gibi boşluklu bir
        # kayıt eklenirse) yakalayabilmek için ardışık ikili kombinasyon
        # da kontrol edilir - sözlükte böyle bir kayıt yoksa bu döngü
        # hiçbir şeyi değiştirmez (zararsız).
        if not dagit_bulundu:
            for ti in range(n - 1):
                ikili = tokenlar_kucuk[ti] + " " + tokenlar_kucuk[ti + 1]
                if ikili in dagit_kelimeleri:
                    dagit_bulundu = True
                    break

    for uzunluk in uzunluklar_azalan:
        sozluk_bu_uzunlukta = gruplu_indeks.get(uzunluk)
        if not sozluk_bu_uzunlukta:
            continue
        # V34 EKLEMESİ (V35'te PERFORMANS İÇİN TERS-İNDEKSE GÜNCELLENDİ,
        # bkz. _obek_indeksi_kur'daki not): bu uzunluktaki öbek-lemma
        # eşleştirmesi için {(pozisyon, kelime): {kayıt,...}} çapa-indeksi -
        # sadece uzunluk>1 VE zeyrek hazırsa kullanılır. obek_indeksi
        # ÖNCEDEN verilmişse (main()'in gerçek çalıştırması) ondan OKUNUR -
        # HER fragmanda yeniden kurulmaz. Verilmemişse (eski testler,
        # main() dışı çağrılar) eskisi gibi burada, bu çağrıya özel
        # kurulur - sonuç AYNI.
        if uzunluk > 1 and lemma_cache is not None:
            if obek_indeksi is not None:
                obek_capa_indeksi = obek_indeksi.get(uzunluk)
            else:
                obek_aday_kayitlari = [
                    k for kl in sozluk_bu_uzunlukta.values() for k in kl
                    if k.obek_lemmalari is not None
                ]
                obek_capa_indeksi = (
                    _obek_capa_indeksi_hesapla(obek_aday_kayitlari)
                    if obek_aday_kayitlari else None
                )
        else:
            obek_capa_indeksi = None
        i = 0
        while i <= n - uzunluk:
            if any(tuketildi[i:i + uzunluk]):
                i += 1
                continue
            aday = " ".join(tokenlar_kucuk[i:i + uzunluk])
            kayitlar = sozluk_bu_uzunlukta.get(aday)
            if kayitlar:
                for kayit in kayitlar:
                    eslesenler.append((kayit, i, "yuzey"))
                for j in range(i, i + uzunluk):
                    tuketildi[j] = True
                i += uzunluk
                continue
            # V34 EKLEMESİ: tam yüzey eşleşmesi yoksa, aynı pencereyi
            # öbek-lemma eşleştirmesiyle dene (bkz. _obek_penceresi_lemma_esle
            # ve modül başındaki V34 notu - "su parkındaki" gibi çekimli
            # çok kelimeli ifadelerin yakalanması İÇİN).
            if obek_capa_indeksi:
                obek_kayit = _obek_penceresi_lemma_esle(
                    tokenlar_kucuk[i:i + uzunluk], obek_capa_indeksi, lemma_cache
                )
                if obek_kayit is not None:
                    for kayit in obek_kayit:
                        eslesenler.append((kayit, i, "obek_lemma"))
                    for j in range(i, i + uzunluk):
                        tuketildi[j] = True
                    i += uzunluk
                    continue
            i += 1

    # V2: lemma yedek eşleştirmesi - SADECE kalan (tüketilmemiş) TEK
    # kelimelik pozisyonlar için, SADECE zeyrek hazırsa.
    if lemma_cache is not None:
        for i in range(n):
            if tuketildi[i]:
                continue
            token_yuzey = tokenlar_kucuk[i]
            if has_privative_suffix(token_yuzey):
                # "-siz/-sız/-suz/-süz" -> kök anlamı tersine çevirir,
                # lemma yedeğine GÜVENME (bkz. modül docstring).
                continue
            try:
                lemma_adaylari = lemma_cache.get(token_yuzey)
            except Exception:
                lemma_adaylari = []

            # V27 DÜZELTMESİ (6fdd699c-boyutayirma.xlsx üzerindeki 1000+
            # satırlık yeni test setinin incelenmesi sırasında bulundu,
            # 2026-10-01): V21'in "bütün/tüm/hepsi/tümü/tamamı + zaman
            # ismi (gün/hafta/ay/yıl/...)" istisnası (bkz.
            # ZAMAN_ISIMLERI_DAGIT_ISTISNASI ve yukarıdaki YÜZEY tarama
            # döngüsü) SADECE yüzey taramasında uygulanıyordu. Ama tam
            # olarak V21'in KENDİ örnek cümlesinde (satır 133: "Bütün gün
            # bir şeyler yaparak, bir yerlere giderek geçirdik.") gerçek
            # veride broadcast HÂLÂ tetikleniyordu - yani düzeltme GERÇEK
            # zeyrek üzerinde hiç işe yaramamış. Kök neden: yüzey taraması
            # "bütün"ü istisna sayıp dagit_bulundu'yu False bırakıyor, AMA
            # "bütün" tuketildi[] olarak işaretlenmiyor (kapsam/dagit
            # kelimeleri sözlük kaydı DEĞİL, ayrı bir mekanizma) - bu
            # yüzden bu AŞAĞIDAKİ lemma yedek döngüsü de "bütün" token'ını
            # tekrar işliyor, zeyrek'in "bütün" için ürettiği (kendi
            # özeliğiyle AYNI, kendi kendine öz-referans) lemma adayı yine
            # dagit_kelimeleri kümesinde bulunuyor ve istisna kontrolü
            # OLMADAN doğrudan dagit_bulundu = True yapıyordu - V21'in
            # yüzey seviyesindeki istisnasını SESSİZCE eziyordu. Çözüm:
            # bu lemma yolundaki kontrol de AYNI istisna mantığını (bir
            # sonraki token zaman ismiyse atla) uyguluyor - artık yüzey ve
            # lemma yolları TUTARLI.
            if not dagit_bulundu and dagit_kelimeleri:
                for lemma in lemma_adaylari:
                    if lemma in dagit_kelimeleri:
                        sonraki_token = tokenlar_kucuk[i + 1] if i + 1 < n else None
                        if sonraki_token in ZAMAN_ISIMLERI_DAGIT_ISTISNASI:
                            continue
                        dagit_bulundu = True
                        break

            if lemma_indeksi:
                for lemma in lemma_adaylari:
                    if lemma == token_yuzey:
                        continue
                    # V5: fragmandaki kelimenin İNDİRGENDİĞİ lemma da kısaysa
                    # (2-3-4 harf) güvenilmez sayılır, atlanır - bkz.
                    # lemma_guvenilir_mi ve modül başındaki V5 notu.
                    if not lemma_guvenilir_mi(lemma):
                        continue
                    kayitlar = lemma_indeksi.get(lemma)
                    if kayitlar:
                        for kayit in kayitlar:
                            eslesenler.append((kayit, i, "lemma"))
                        tuketildi[i] = True
                        break

    # Broadcast SADECE başka hiçbir boyut eşleşmesi yoksa uygulanır
    # (bkz. yukarıdaki KÖK NEDEN notu).
    if dagit_bulundu and not eslesenler:
        return True, []

    return False, eslesenler


# =====================================================================
# V21 EKLEMESİ (kullanıcının 558 satırlık ikinci tur elle etiketlemesi
# sonrası, 2026-10-01): EN SIK görülen tek hata kalıbı - bir çalışana
# İSMİYLE teşekkür edilen/onun davranışından bahsedilen cümleler
# ("Derya...her şeyi yapıyorlar", "Koray tarafından çok iyi hizmet
# aldık", "Süleyman tarafından...karşılandık", "Djamel'e özel
# teşekkürler", "Ercan Abi'ye şahsen çok teşekkür ederim" gibi onlarca
# örnek) sözlükte isim diye bir kavram OLMADIĞI için hiç eşleşme
# üretmiyor ve ya "otel genel"e düşüyor ya da MİRAS yoluyla yanlış bir
# boyutu devralıyor. Kullanıcı onayı: bunu "dene, test et" kararıyla,
# tam bir isim listesi tutmak yerine GENEL bir yüzey deseniyle
# yakalamayı deniyoruz - fragmanda (a) BÜYÜK HARFLE başlayan, bilinen
# bir bağlaç/zamir/jenerik otel kelimesi OLMAYAN bir kelime (muhtemelen
# özel isim) VE (b) kişisel bir davranış/hizmet fiili aynı anda
# geçiyorsa, bu fragman Personel'e yönlendirilir.
#
# BİLİNEN RİSK (kullanıcıya açıkça bildirildi, gerçek veride izlenmesi
# gerekiyor): yer adları ve marka isimleri de (Kemer, Asteria, Girit,
# Club Med, TUI, Héliade, Grand Ring gibi) büyük harfle başladığı için
# teorik olarak yanlış pozitif üretebilir. Bunu azaltmak için SADECE
# "tarafından" kalıbı ile cümle başındaki ismi, DİĞER durumlarda ise
# SADECE cümlenin İLK kelimesi OLMAYAN büyük harfli adayları kabul
# ediyoruz (her cümlenin ilk kelimesi zaten Türkçe yazım kuralı gereği
# büyük harfle başlar, bu yüzden tek başına hiçbir sinyal taşımaz).
# Ayrıca bu kural SADECE sözlükte HİÇBİR eşleşme bulunamadığında
# (eslesenler boşsa) devreye girer - var olan gerçek bir sözlük
# eşleşmesini ASLA ezmez, sadece "eşleşme yok -> miras/otel genel"
# durumunun YERİNE geçen daha güçlü bir ikinci şans mekanizmasıdır.
# İlk gerçek çalıştırmada yanlış pozitif görülürse (yer/marka ismi +
# tesadüfen bir fiil), BUYUK_HARF_ISTISNALARI kümesine o kelimeyi
# eklemek yeterli - istisna listesi küçük tutulabilir çünkü asıl filtre
# (davranış fiili şartı) zaten çoğu yer/marka adını elemeye yetiyor.
# =====================================================================

PERSONEL_DAVRANIS_FIIL_IPUCLARI = (
    "teşekkür", "tesekkur",
    "karşıla", "karsila",
    "ilgilen", "ilgili",
    "yardımcı oldu", "yardimci oldu", "yardım etti", "yardim etti",
    "hizmet verdi", "hizmet aldı", "hizmet aldik",
    "seçimleriydi", "secimleriydi", "seçimiydi", "secimiydi",
    "götürdü", "goturdu", "yönlendirdi", "yonlendirdi",
    "karşıladı", "karsiladi", "karşılandık", "karsilandik",
)

# Fragmanlarda büyük harfle başlayan ama ÖZEL İSİM OLMAYAN, en sık
# görülen bağlaç/zamir/jenerik kelimeler - bunlar aday olarak sayılmaz.
# Liste kasıtlı olarak KISA tutuldu (sadece gerçek veride karşılaşılan
# ya da karşılaşılması beklenen en sık kelimeler); yeni bir yanlış
# pozitif görülürse buraya eklenir.
BUYUK_HARF_ISTISNALARI = {
    "bu", "şu", "su", "o", "ben", "biz", "siz", "onlar",
    "ama", "ancak", "ayrıca", "ayrica", "hem", "hiç", "hic",
    "her", "bazı", "bazi", "çok", "cok", "daha", "en",
    "eğer", "eger", "çünkü", "cunku", "fakat", "veya", "ya",
    "ve", "ile", "gibi", "kadar", "sonra", "önce", "once",
    "şimdi", "simdi", "bugün", "bugun", "yarın", "yarin", "dün", "dun",
    "otel", "oda", "odalar", "resepsiyon", "restoran", "havuz", "plaj",
    "deniz", "personel", "temizlik", "tesis", "otelde", "odamız", "odamiz",
    "özellikle", "ozellikle", "genel", "sonuç", "sonuc", "burada", "orada",
}


def _ozel_isim_adayi_mi(token_yuzey):
    """Token büyük harfle başlıyor, alfabetik ve 3+ harfli, ve bilinen
    bir istisna değilse -> muhtemel özel isim adayıdır."""
    if not token_yuzey or len(token_yuzey) < 3:
        return False
    ilk = token_yuzey[0]
    if ilk not in "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ":
        return False
    if not re.match(r"^[A-Za-zçÇğĞıİöÖşŞüÜ'’]+$", token_yuzey):
        return False
    if key(token_yuzey) in BUYUK_HARF_ISTISNALARI:
        return False
    return True


def isim_davranis_personel_sinyali_var_mi(fragman_metni):
    """V21: eşleşme yoksa son çare olarak denenen 'isimle anılan personel'
    tespiti - bkz. yukarıdaki V21 notu. Fragmanda (a) cümle başı OLMAYAN
    bir özel-isim adayı, YA DA 'X tarafından' kalıbıyla cümle başındaki
    isim, VE (b) bir davranış/hizmet fiili ipucu birlikte geçiyorsa True
    döner."""
    if not fragman_metni:
        return False
    metin_kucuk = key(fragman_metni)
    fiil_var = any(ipucu in metin_kucuk for ipucu in PERSONEL_DAVRANIS_FIIL_IPUCLARI)
    if not fiil_var:
        return False

    tokenlar = tokenlara_ayir(fragman_metni)
    if not tokenlar:
        return False

    # "X tarafından" kalıbı - cümle başındaki isim de kabul edilir
    # (bkz. "Süleyman tarafından...", "Koray tarafından..." örnekleri).
    if len(tokenlar) >= 2 and key(tokenlar[1]) == "tarafından" and _ozel_isim_adayi_mi(tokenlar[0]):
        return True

    # Genel durum: cümlenin İLK kelimesi hariç, herhangi bir özel isim
    # adayı yeterli (bkz. yukarıdaki risk notu - ilk kelime Türkçe yazım
    # kuralı gereği zaten her zaman büyük harfle başlar, sinyal taşımaz).
    for token in tokenlar[1:]:
        if _ozel_isim_adayi_mi(token):
            return True

    return False


# V24 EKLEMESİ (kullanıcı onayı, satır 31/47 örnekleri - "Sizi
# seviyorum!" gibi doğrudan ikinci şahsa (muhtemelen personele) yönelik
# duygu ifadeleri - bkz. modül başındaki V24 notu, madde B): isim+davranış
# sinyaline ek, daha basit bir ikinci sinyal - cümlede İKİNCİ ŞAHIS
# zamiri ("sizi/seni/size/sana") VE bir sevgi/duygu fiili birlikte
# geçiyorsa, bu da muhtemelen personele yöneltilmiş bir ifadedir.
IKINCI_SAHIS_ZAMIRLERI = {"sizi", "seni", "size", "sana"}

SEVGI_DUYGU_FIIL_IPUCLARI = (
    "seviyorum", "sevdim", "seviyoruz", "sevdik",
    "özledim", "ozledim", "özleyeceğiz", "ozleyecegiz",
    "unutmayacağız", "unutmayacagiz", "unutmayacağım", "unutmayacagim",
    "unutmayız", "unutmayiz",
)


def ikinci_sahis_duygu_sinyali_var_mi(fragman_metni):
    """V24: fragmanda bir ikinci şahıs zamiri (token bazında TAM eşleşme
    - kısa bir alt-dize olduğu için substring değil, yanlışlıkla başka
    kelimelerin içine düşmesin diye) VE bir sevgi/duygu fiili ipucu
    (substring - bunlar zaten çekimli/tam formlar) birlikte geçiyorsa
    True döner. isim_davranis_personel_sinyali_var_mi'den FARKLI olarak
    özel isim ARAMAZ - "sizi/seni" zaten doğrudan muhatabı (muhtemelen
    personeli) işaret ettiği için ayrı bir isim şartı gerekmiyor."""
    if not fragman_metni:
        return False
    metin_kucuk = key(fragman_metni)
    fiil_var = any(ipucu in metin_kucuk for ipucu in SEVGI_DUYGU_FIIL_IPUCLARI)
    if not fiil_var:
        return False
    tokenlar_kucuk = {key(t) for t in tokenlara_ayir(fragman_metni)}
    return bool(tokenlar_kucuk & IKINCI_SAHIS_ZAMIRLERI)


def ek_personel_sinyali_var_mi(fragman_metni):
    """V24: isim+davranış (V21) VEYA ikinci-şahıs+duygu (V24) sinyallerinden
    EN AZ BİRİ varsa True - main() içindeki hem 'eşleşme yok' hem V22'nin
    'tek zayıf eşleşme' dallarında TEK bir çağrı noktası olarak kullanılır."""
    return (isim_davranis_personel_sinyali_var_mi(fragman_metni)
            or ikinci_sahis_duygu_sinyali_var_mi(fragman_metni))


# V29 (kullanıcı önerisi, 1K'lık rapor üzerine - satır 417 "Bu da
# gerekliydi." örneği, 2026-10-01: "bence belirsizlerde önceki özneye
# bakabiliriz"): bir fragman İŞARET ZAMİRİYLE ("bu/şu/bunlar/şunlar")
# BAŞLIYORSA, bu dilbilgisel olarak AÇIKÇA bir önceki fragmana/cümleye
# gönderme yapıyor demektir - rastgele bir "eşleşme yok" durumundan
# farklı, kasıtlı bir referans. Bu yüzden böyle bir fragman geriye dönük
# mirasa (_grubu_doldur) normal 'belirsiz' bir fragmandan DAHA YÜKSEK
# güvenle bakabilir: ileri çapa farklı/yok olsa bile DÜŞÜK GÜVEN notu
# DÜŞÜLMEZ (bkz. _grubu_doldur içindeki kullanımı).
#
# BİLİNÇLİ OLARAK "o"/"onlar" bu kümeye DAHİL EDİLMEDİ: "bu/şu" aksine
# "o/onlar" Türkçe'de çok daha sık BİR KİŞİYE/insana işaret eder (ör.
# "O çok nazikti." - resepsiyonistten bahsediyor olabilir, önceki
# FRAGMANIN KONUSUNA değil) - bu yüzden "bu/şu" kadar güvenilir bir
# "önceki fragmana atıf" sinyali sayılmıyor. Kullanıcı isterse genişletilebilir.
ONCEKI_CUMLEYE_ATIF_KELIMELERI = {"bu", "şu", "bunlar", "şunlar"}


def onceki_cumleye_atif_var_mi(fragman_metni):
    """V29: fragman bir İŞARET ZAMİRİYLE (bkz. ONCEKI_CUMLEYE_ATIF_KELIMELERI)
    BAŞLIYORSA True döner - bu, fragmanın dilbilgisel olarak önceki
    fragmana/cümleye açıkça gönderme yaptığı anlamına gelir (bkz.
    yukarıdaki V29 notu)."""
    if not fragman_metni:
        return False
    tokenlar = tokenlara_ayir(fragman_metni)
    if not tokenlar:
        return False
    return key(tokenlar[0]) in ONCEKI_CUMLEYE_ATIF_KELIMELERI


# =====================================================================
# KARAR ALGORİTMASI
# =====================================================================

def _baskin_boyut_kazanir_mi(boyut_adi, sabit_sayim):
    """V5 (kullanıcı kararı): temizlik/Personel/ücret artık MUTLAK öncelikli
    değil. Bu boyutlardan biri SADECE kendi sabit sayımı, diğer boyutların
    en yükseğinden KESİN OLARAK DÜŞÜK değilse (yani eşitse ya da üstünse)
    otomatik kazanır. Başka bir boyutun sabit sayımı bundan KESİN olarak
    fazlaysa, öncelik iptal olur ve fragman normal çoğunluk oylamasına
    (madde f, TÜM 7 boyut arasında) düşer.

    Kullanıcı örneği: "...sızdıran bir banyo tuvaleti/duşu (personel,
    suyun nereden geldiğini tespit edemedi)..." cümlesinde "personel"
    sadece parantez içinde 1 kez geçerken oda konforuyla ilgili çok daha
    fazla terim varsa, Personel artık tek başına otomatik kazanmaz - bkz.
    modül başındaki V5 notu, madde 2.

    V8 (kullanıcı onayı, gerçek veride bulundu): "otel genel" rakip
    sayımına DAHİL EDİLMİYOR. Gerçek çıktıda "liman", "deniz", "otel",
    "atmosfer", "tatil" gibi genel/yer-adı kelimeleri tek cümlede kolayca
    2-3'e çıkıp, kullanıcının "temizlik/ücret önceliğinden dolayı doğru"
    dediği TEK ve gerçek bir eşleşmeyi (örn. "temiz bir otel", "beş
    yıldızlı otel menüsü... pahalıya mal olurdu") haksız yere eziyordu -
    "otel genel" zaten hiçbir spesifik boyut yoksa düşülen geniş bir
    varsayılan/çöp-kutusu olduğundan, temizlik/Personel/ücret'i tek
    başına alt edecek kadar güçlü bir sinyal SAYILMIYOR."""
    kendi_sayim = sabit_sayim.get(boyut_adi, 0)
    if kendi_sayim <= 0:
        return False
    diger_maks = max(
        (v for b, v in sabit_sayim.items()
         if b != boyut_adi and b != OTEL_GENEL_KANONIK),
        default=0,
    )
    return kendi_sayim >= diger_maks


def _odakonforu_dogrudan_tetiklendi_mi(sayim_icin_eslesenler):
    """V30 (bkz. ODAKONFORU_DOGRUDAN_KELIMELERI ve modül başındaki V30
    notu): sabit olarak eşleşen kayıtlardan biri "minibar" ya da
    "buzdolabı" ise True döner - kaynak yüzey ya da lemma farketmez (kayit.
    kelime zaten key() ile normalize edilmiş sözlük kaydının kendisi)."""
    for kayit, _idx, _kaynak in sayim_icin_eslesenler:
        if kayit.sabit_mi and kayit.kelime in ODAKONFORU_DOGRUDAN_KELIMELERI:
            return True
    return False


def _temizlik_dogrudan_tetiklendi_mi(fragman, lemma_cache):
    """V36 (kullanıcı kararı, MUTLAK kural - bkz. modül başındaki V36 notu
    ve TEMIZLIK_DOGRUDAN_KELIMELERI). _odakonforu_dogrudan_tetiklendi_mi'den
    FARKLI olarak, zaten eşleşmiş SozlukKaydi listesine değil, DOĞRUDAN
    fragmanın kendi token'larına bakar - çünkü tam olarak çözülmek istenen
    sorun, bu kelimelerin (ör. "kirliydi") sözlük/lemma eşleştirmesine HİÇ
    girmeden tamamen gözden kaçabilmesiydi.

    Fragmandaki HER token için üç katman sırayla denenir:
      1) token'ın kendisi (yüzey, aynen, key() ile normalize) TEMIZLIK_
         DOGRUDAN_KELIMELERI'nde mi,
      2) (1) tutmazsa VE token "temizlik" ile BAŞLAMIYORSA (kişi/Personel
         istisnası - "temizlik personeli/ekibi/görevlisi/temizlikçi" gibi
         ifadeler bilerek bu kuralın dışında tutuluyor, bkz. V36 notu),
         zeyrek lemma adayları (varsa) TEMIZLIK_DOGRUDAN_KELIMELERI ya da
         TEMIZLIK_DOGRUDAN_FIIL_KOKLERI ("temizlemek") ile kesişiyor mu,
      3) hâlâ tutmazsa, YETERİNCE UZUN (>=5 harf) kökler için basit önek
         (prefix) eşleşmesi - zeyrek'in başarısız olduğu durumlar için
         (bkz. V36 notundaki "kirliydi" bulgusu).
    Ayrıca "pırıl pırıl" bitişik ikilisi ayrıca kontrol edilir.

    Herhangi biri tutarsa True döner - bu durumda _ham_karar_hesapla,
    boyut_karari_ver'e hiç girmeden, rakip sayım NE OLURSA OLSUN doğrudan
    temizlik döner."""
    tokenlar = tokenlara_ayir(fragman)
    get_fn = getattr(lemma_cache, "get", None) if lemma_cache is not None else None
    for token in tokenlar:
        tkey = key(token)
        if not tkey:
            continue
        if tkey in TEMIZLIK_DOGRUDAN_KELIMELERI:
            return True
        if tkey.startswith("temizlik"):
            # Personel istisnası (kullanıcı kararı, V36 notu) - ne yüzey
            # ne lemma ne önek katmanına bu token hiç girmesin.
            continue
        if get_fn is not None:
            adaylar = set(get_fn(token))
            if adaylar & TEMIZLIK_DOGRUDAN_KELIMELERI:
                return True
            if adaylar & TEMIZLIK_DOGRUDAN_FIIL_KOKLERI:
                return True
        for kok in TEMIZLIK_DOGRUDAN_ONEK_KOKLERI:
            if tkey.startswith(kok):
                return True
    # "pırıl pırıl" - gerçek kullanımda çoğu zaman "pırıl pırıldı" gibi
    # copula İKİNCİ kelimeye eklenir ("pırıl pırıl" + "idi" ->
    # "pırıldı" KISALTMASI DEĞİL, "pırıl" + "pırıldı" - iki ayrı token).
    # Bu yüzden ikinci kelime için ÖNEK (startswith) kontrolü yapılır.
    for i in range(len(tokenlar) - 1):
        if (key(tokenlar[i]) == TEMIZLIK_DOGRUDAN_OBEK[0]
                and key(tokenlar[i + 1]).startswith(TEMIZLIK_DOGRUDAN_OBEK[1])):
            return True
    return False


# V33 (kullanıcı kararı, 2026-10-01 - bkz. modül başındaki V33 notu):
# kullanıcının kendi sözleri: "gerçek eşitlikleri bence artık temizlik
# personel yiyecek içecek oda konforu ücret gibi sıralamayla koyalım ...
# artık defalarca incelemek istemiyorum." GERÇEK EŞİTLİK (incelenecek_mi=
# True) üretilmeden ÖNCE, tied (eşit sayım/oy alan) boyutlar bu sabit
# sırayla taranır - sırada İLK geçen boyut kazanır. Sırada OLMAYAN boyutlar
# (rekreasyon, otel genel) en düşük öncelikli sayılır; GERÇEK EŞİTLİK'in
# tied kümesinde bu sıradaki boyutlardan HİÇBİRİ yoksa (örn. sadece
# rekreasyon ile otel genel pratikte zaten tek kazanana düşer, bkz. V9/V18
# notu - ama güvenlik için yine de), eski davranış (incelenecek=True)
# AYNEN korunur.
GERCEK_ESITLIK_ONCELIK_SIRASI = [
    TEMIZLIK_KANONIK,
    PERSONEL_KANONIK,
    "yiyecek içecek",
    ODAKONFORU_KANONIK,
    UZRET_KANONIK,
]


def _esitligi_oncelikle_coz(tied_boyutlar):
    """V33: tied_boyutlar (eşit sayım/oy alan boyut adları listesi/kümesi)
    içinde GERCEK_ESITLIK_ONCELIK_SIRASI'na göre en yüksek öncelikli olanı
    döner.

    V35 EKLEMESİ (kullanıcı kararı, 2026-10-02 - gerçek 3028 satırlık veri
    setinde kalan SON 2 İncelenecek satırı, ikisi de rekreasyon-vs-otel
    genel eşitliği): öncelik sırasında hiçbiri yoksa (yani eşitlik sadece
    sıra-dışı rekreasyon/otel genel gibi boyutlar arasında), projede zaten
    var olan genel ilke burada da uygulanıyor - "otel genel hiçbir
    eşitlikte kazanamaz" (bkz. V8/V9'daki sabit çoğunluk/esnek baskınlık
    notu ve V18'deki değişken anlaşma notu, AYNI ilkenin GERÇEK EŞİTLİK
    öncelik çözücüsüne üçüncü bir uygulanışı). "otel genel" tied kümeden
    çıkarıldığında GERİYE TEK bir boyut kalıyorsa (ör. {rekreasyon, otel
    genel} -> {rekreasyon}) o boyut kazanır. 2+ boyut kalıyorsa (yani
    GERÇEKTEN birden fazla SPESİFİK boyut arasında eşitlik varsa, otel
    genelin varlığı/yokluğu fark etmeksizin) hâlâ None döner, eski
    incelenecek davranışı korunur - bu adım sadece "tek bir spesifik boyut
    + otel genel" ikilisini çözüyor, gerçek çok-boyutlu belirsizliği
    GİZLEMİYOR.

    NOT: sabit çoğunluk eşitliğinde (f maddesi) otel genel zaten DAHA ÖNCE,
    bu fonksiyona hiç gelmeden eleniyor (bkz. boyut_karari_ver içindeki V9
    notu) - bu yeni adım orada fiilen hiç devreye girmez (zararsız, no-op).
    Asıl etkisi serbest değişken oyu eşitliğinde (g maddesi) görülüyor -
    orada böyle bir ön-eleme YOKTU, GERÇEK EŞİTLİK'e kadar düşüyordu.
    Sırada olmayan sadece "rekreasyon" tek başına (otel genel hiç yoksa)
    hâlâ None döner - davranış DEĞİŞMEDİ, sadece otel genel içeren ikili
    eşitlikler artık çözülüyor.

    Döner: (secilen_boyut_veya_None, sebep) - sebep Teşhis metninde HANGİ
    kuralın devreye girdiğini ayırt etmek için "oncelik_sirasi" (V33) ya
    da "otel_genel_elendi" (V35) olur; çözülemediyse (None, None)."""
    tied_kumesi = set(tied_boyutlar)
    for boyut in GERCEK_ESITLIK_ONCELIK_SIRASI:
        if boyut in tied_kumesi:
            return boyut, "oncelik_sirasi"
    if OTEL_GENEL_KANONIK in tied_kumesi:
        otel_genel_haric = tied_kumesi - {OTEL_GENEL_KANONIK}
        if len(otel_genel_haric) == 1:
            return next(iter(otel_genel_haric)), "otel_genel_elendi"
    return None, None


def boyut_karari_ver(eslesenler, fragman=None):
    """Bir fragmanın eşleşen sözlük kayıtlarından NİHAİ boyut kararını
    üretir.

    Döner: (secilen_boyut_veya_None, incelenecek_mi, teshis_metni)
        secilen_boyut_veya_None: BOYUT_SUTUNLARI'ndan biri, ya da hiç
            karar verilemediyse (eşleşme yok / gerçek eşitlik) None.
        incelenecek_mi: True ise gerçek bir eşitlik/çakışma var, satır
            "İncelenecek" olarak işaretlenmeli.
        teshis_metni: kısa, okunabilir açıklama (debug/inceleme için).

    fragman (V33 düzeltmesi, bkz. modül başındaki V33 notu, "satır 153"
    bulgusu): SADECE isim+davranış/ikinci-şahıs+duygu sinyalinin (V21/V22/
    V28), GERÇEK EŞİTLİK'i ARTIK incelenecek_mi=True döndürmeden önce
    kullanıcının öncelik sırasıyla (V33) çözen koddan ÖNCE davranmasını
    garanti etmek için kullanılır - bkz. aşağıdaki iki V33 bloğu. _ham_
    karar_hesapla dışındaki çağrılar (hep eslesenler=[] ile, hiç eşitliğe
    düşmeyen) bu parametreyi hiç geçmez/None bırakır, davranışları
    etkilenmez."""
    if not eslesenler:
        if ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU:
            return "otel genel", False, "eşleşme yok -> varsayılan otel genel"
        return None, False, "eşleşme yok"

    # V7 (kullanıcı onayı - "aynı kökten birden fazla kelime olursa
    # bunları 1 tane saysın, birden fazla farklı kelimeler varsa onları
    # tek tek saysın ve toplasın"): AYNI kelime pozisyonundan (aynı
    # kelimenin zeyrek'teki lemma indirgemesi yüzünden) BİRDEN FAZLA
    # sözlük kaydı tetiklenip HEPSİ AYNI BOYUTA düşüyorsa, bu SADECE 1
    # oy sayılır. Gerçek örnek: "yiyebilirsiniz" tek kelimesi zeyrek'te
    # "yemek" lemmasına iniyor; sözlükte "yemek", "yiyecek", "yenilebilir"
    # gibi eşanlamlı üç ayrı kayıt AYNI lemma anahtarı altında olduğundan
    # tek bir kelime yapay olarak 3 (hatta yüzeydeki "yemek" ile birlikte
    # 4) oy üretiyordu - bu da esnek baskınlık/çoğunluk oylamasını
    # gerçek dışı şekilde şişiriyordu (bkz. modül başındaki V7 notu).
    # AYRI pozisyonlardaki (gerçekten farklı kelimeler, örn. "yemek" VE
    # ayrıca "yiyebilirsiniz" aynı cümlede) eşleşmeler yine AYRI AYRI
    # sayılıp toplanır - kayıp yok, sadece aynı kökün tekrar sayılması
    # engellenir.
    _gorulen_pozisyon_boyut = set()
    sayim_icin_eslesenler = []
    for kayit, idx, kaynak in eslesenler:
        anahtar = (idx, kayit.boyut)
        if anahtar in _gorulen_pozisyon_boyut:
            continue
        _gorulen_pozisyon_boyut.add(anahtar)
        sayim_icin_eslesenler.append((kayit, idx, kaynak))

    sabit_sayim = {}
    degisken_kayitlar = []  # (birincil_boyut, [adaylar], kaynak_sayfa)
    lemma_ile_bulunan = [
        (k.kelime, k.boyut) for k, _idx, kaynak in eslesenler if kaynak == "lemma"
    ]
    # V34: öbek (çok kelimeli) lemma eşleştirmesiyle bulunan kayıtlar da
    # Teşhis metninde ayrı bir not olarak ayrıca vurgulanır - bkz. _lemma_eki.
    obek_lemma_ile_bulunan = [
        (k.kelime, k.boyut) for k, _idx, kaynak in eslesenler if kaynak == "obek_lemma"
    ]
    # V3: TÜM eşleşen kayıtların (sabit+değişken, yüzey+lemma) tam listesi -
    # Teşhis metnine eklenir ki "bu boyut nereden çıktı" sorusu dosyayı
    # tekrar açmadan, doğrudan çıktıdan cevaplanabilsin. (Bilerek DEDUPE
    # EDİLMEMİŞ ham liste - hangi kelimelerin aynı köke indiği burada hâlâ
    # görülebilsin diye; sayım/karar ise yukarıdaki dedupe edilmiş
    # sayim_icin_eslesenler üzerinden yapılır.)
    tum_eslesme_ozeti = [
        (kayit.kelime, kayit.boyut, kaynak) for kayit, _idx, kaynak in eslesenler
    ]

    # V12 (kullanıcı kararı - "yıpranmış/yenilenmiş/yenilenmemiş" gibi
    # kelimeler örneği): bazı DEĞİŞKEN kelimeler doğası gereği SABİT
    # yapılamaz çünkü hangi boyuta ait oldukları ÖZNEYE bağlı - ör.
    # "yenilenmiş" hem "oda yenilenmiş" (odakonforu) hem "otel
    # yenilenmiş" (otel genel) anlamında kullanılabilir, ikisi de eşit
    # derecede meşru. Kullanıcı kararı/genel kural: böyle bir DEĞİŞKEN
    # kelimenin BİTİŞİĞİNDEKİ (hemen önceki YA DA hemen sonraki, ARAYA
    # başka kelime girmemiş) kelime zaten SABİT bir boyuta sahipse VE bu
    # boyut değişken kelimenin kendi adayları (boyut + alternatifler)
    # arasındaysa, değişken kelime artık genel değişken-destek/serbest-oy
    # mekanizmasına girmez - doğrudan O BİTİŞİK SABİT boyutun sayımına
    # dahil edilir (sanki o boyutta sabit bir eşleşmeymiş gibi). Örnek:
    # "Oda yenilenmiş." -> "oda"(sabit, odakonforu) bitişiğinde
    # "yenilenmiş"(değişken, adaylar=[odakonforu,otel genel]) var ->
    # "yenilenmiş" artık odakonforu sayımına +1 olarak katılır. Bitişikte
    # uygun bir sabit YOKSA (ör. "yenilenmiş yakın." gibi öznesiz/izole
    # bir fragman), değişken kelime eskisi gibi genel destek/serbest-oy
    # mekanizmasına düşmeye devam eder - davranış DEĞİŞMEZ. Kelimenin
    # sözlükteki birincil/alternatif sırası ÖNEMLİ DEĞİL (kullanıcı: "bunun
    # tersi de olabilirdi, önemli değil") - hangi taraf sabitse o kazanır.
    _pozisyon_sabit_basla = {}  # baslangic_idx -> {boyut, ...}
    _pozisyon_sabit_bitis = {}  # bitis_idx (baslangic+kelime_sayisi) -> {boyut, ...}
    for kayit, idx, _kaynak in sayim_icin_eslesenler:
        if kayit.sabit_mi:
            _pozisyon_sabit_basla.setdefault(idx, set()).add(kayit.boyut)
            _pozisyon_sabit_bitis.setdefault(idx + kayit.kelime_sayisi, set()).add(kayit.boyut)

    # V31 (kullanıcı kararı, 2026-10-01, gerçek örnek: "Votka ve Sprite
    # minik bardaklarda servis ediliyor." -> bardak(odakonforu) ile
    # servis(yiyecek içecek) GERÇEK EŞİTLİK üretiyordu): "bardak" kelimesi,
    # fragmanda BAŞKA bir kelimeden gelen sabit bir yiyecek-içecek
    # eşleşmesi varsa (konumdan/bitişiklikten TAMAMEN bağımsız - V12'nin
    # "hemen önceki/sonraki kelime" şartından daha GENİŞ), doğrudan
    # yiyecek içecek sayımına dahil edilir. Kullanıcı kararı: "bardak
    # kelimesi de genelde içilecek şeyle bir arada olursa doğrudan
    # yiyecek içeceğe aktarılsın." Ayrı bir "içecek kelimeleri" listesi
    # TUTULMUYOR - tetikleyici sinyal zaten sözlüğün yiyecek-içecek
    # sayfasından geliyor (bkz. BARDAK_KELIMESI).
    _bardak_disinda_sabit_yiyecek_icecek_var_mi = any(
        k.sabit_mi and k.boyut == "yiyecek içecek" and k.kelime != BARDAK_KELIMESI
        for k, _i, _kn in sayim_icin_eslesenler
    )

    bitisik_cozumlenen = []  # teşhis için: (kelime, cozumlenen_boyut, yon)

    for kayit, idx, _kaynak in sayim_icin_eslesenler:
        if (kayit.kelime == BARDAK_KELIMESI
                and kayit.boyut != "yiyecek içecek"
                and _bardak_disinda_sabit_yiyecek_icecek_var_mi):
            sabit_sayim["yiyecek içecek"] = sabit_sayim.get("yiyecek içecek", 0) + 1
            bitisik_cozumlenen.append(
                (kayit.kelime, "yiyecek içecek", "birlikte geçen içecek/yiyecek")
            )
            continue

        if kayit.sabit_mi:
            sabit_sayim[kayit.boyut] = sabit_sayim.get(kayit.boyut, 0) + 1
            continue

        adaylar = [kayit.boyut] + list(kayit.alternatifler)
        aday_kumesi = set(adaylar)
        bitis = idx + kayit.kelime_sayisi
        onceki_ortak = _pozisyon_sabit_bitis.get(idx, set()) & aday_kumesi
        sonraki_ortak = _pozisyon_sabit_basla.get(bitis, set()) & aday_kumesi

        cozum = None
        yon = None
        if onceki_ortak:
            cozum = sorted(onceki_ortak)[0]
            yon = "önceki"
        elif sonraki_ortak:
            cozum = sorted(sonraki_ortak)[0]
            yon = "sonraki"

        if cozum is not None:
            sabit_sayim[cozum] = sabit_sayim.get(cozum, 0) + 1
            bitisik_cozumlenen.append((kayit.kelime, cozum, yon))
        else:
            degisken_kayitlar.append((kayit.boyut, adaylar, kayit.kaynak_sayfa))

    def _lemma_eki(teshis_metni):
        """Teşhis metnine (a) TÜM eşleşen kelime/boyut/kaynak (yüzey|lemma)
        listesini, (b) varsa zeyrek lemma yedeğiyle bulunanları ayrıca
        vurgulayarak ekler - hangi kelimenin bu karara yol açtığı ve
        zeyrek'in gerçekten devreye girip girmediği dosyayı tekrar açmadan
        doğrudan görülebilsin diye (bkz. kullanıcı isteği)."""
        if tum_eslesme_ozeti:
            liste = ", ".join(
                f"{kelime}->{boyut}({kaynak})" for kelime, boyut, kaynak in tum_eslesme_ozeti
            )
            teshis_metni = f"{teshis_metni} [eşleşenler: {liste}]"
        if lemma_ile_bulunan:
            detay = ", ".join(f"{kelime}->{boyut}" for kelime, boyut in lemma_ile_bulunan)
            teshis_metni = f"{teshis_metni} [zeyrek lemma ile bulundu: {detay}]"
        if obek_lemma_ile_bulunan:
            detay_obek = ", ".join(
                f"{kelime}->{boyut}" for kelime, boyut in obek_lemma_ile_bulunan
            )
            teshis_metni = f"{teshis_metni} [öbek lemma ile bulundu (V34): {detay_obek}]"
        if bitisik_cozumlenen:
            detay2 = ", ".join(
                f"{kelime}->{boyut}({yon} kelimeye göre)"
                for kelime, boyut, yon in bitisik_cozumlenen
            )
            teshis_metni = f"{teshis_metni} [bitişik kelimeyle çözümlenen değişken: {detay2}]"
        return teshis_metni

    def degisken_destek_sayimi(aday_boyutlar):
        """Sadece verilen aday boyutlar kümesi için değişken destek
        sayısını hesaplar (cümlede sabit olarak var olan aday(lar)a oy)."""
        destek = {b: 0 for b in aday_boyutlar}
        for _birincil, adaylar, _kaynak in degisken_kayitlar:
            for aday in adaylar:
                if aday in destek and sabit_sayim.get(aday, 0) > 0:
                    destek[aday] += 1
        return destek

    def degisken_serbest_oy_sayimi():
        """Hiç sabit yokken kullanılan sayım.

        TEMEL KURAL (değişmedi): tek başına bir değişken kelimenin kendi
        alternatiflerini de oylaması yapay bir eşitlik yaratır (örn. tek
        kelimelik "Banyo çok genişti." cümlesinde "banyo" hem odakonforu
        hem temizlik'e oy verirse anlamsız bir eşitlik çıkar) - bu yüzden
        bağlamsız durumda kelimenin SÖZLÜKTEKİ birincil sınıflandırması
        esas alınır.

        V17 (kullanıcı onayı, 61ee3cfe-sozlukler.xlsx üzerinde GERÇEK
        sözlük verisiyle bulunan/doğrulanan boşluk): yukarıdaki kural, İKİ
        FARKLI değişken kelime birbirinin ALTERNATİF boyutuyla örtüştüğünde
        yanlış bir eşitlik üretiyordu. GERÇEK ÖRNEK: "Tüm mobilyalar
        çizikti." - "mobilya" (Değişir, Boyut=odakonforu, AK1=temizlik) ile
        "çizikti" (Değişken, Boyut=yiyecek içecek, alternatif=[odakonforu,
        otel genel]) sözlükte İKİSİ DE değişken (sabit değil - kullanıcı
        düzeltmesi: "tabak sabit değil ki, değişken"). Eski davranışta
        ikisi de SADECE kendi birincillerine oy veriyordu (odakonforu:1,
        yiyecek içecek:1) - yapay bir eşitlik/İncelenecek çıkıyordu. Oysa
        "çizikti"nin ALTERNATİFİ (odakonforu) "mobilya"nın BİRİNCİLİYLE
        (odakonforu) açıkça örtüşüyor - kullanıcı onayı: "o değişkenin
        [başka bir kelimenin] boyutuyla örtüşen bir alternatif boyutu
        varsa [bu boyut] kazansın, aksi halde [eskisi gibi] kendi
        birincil/alternatif boyutlarına bakılsın".

        Çözüm (genel kural, kelime bazlı istisna DEĞİL): önce TÜM değişken
        kayıtların TAM aday kümeleri (birincil + alternatifler) arasında
        en az 2 FARKLI kaydın PAYLAŞTIĞI bir boyut var mı diye bakılır
        (ortak_sayim). Böyle bir "anlaşma" varsa: bu anlaşmaya dahil olan
        (aday kümesinde o boyut geçen) her kayıt, KENDİ birincili yerine bu
        ANLAŞILAN boyuta oy verir; anlaşmaya dahil OLMAYAN kayıtlar
        (aday kümesi örtüşen boyutu içermeyenler) eskisi gibi sadece kendi
        birincillerine oy vermeye devam eder. Örtüşme HİÇ yoksa (en az 2
        kaydın paylaştığı bir boyut bulunamazsa), fonksiyon TAMAMEN ESKİ
        davranışa döner - bu, tek başına bir değişken kelime içeren veya
        aralarında hiç örtüşme olmayan TÜM önceki doğrulanmış satırları
        (V1-V16 regresyon testleri dahil) DEĞİŞTİRMEDEN korur.

        V18 (kullanıcı onayı, 68ecef6c-boyutayirma.xlsx üzerinde gerçek
        veride bulunan REGRESYON): V17'nin ilk hâli, bir boyutun SADECE
        ikişer kaydın ALTERNATİFİNDE geçmesini bile (hiçbirinin gerçek
        birincili olmasa da) "anlaşma" sayıyordu. GERÇEK ÖRNEK (satır 536):
        "Üç havuz vardı: *Sessiz havuz - çocuklara izin verilmez" - "havuz"
        (birincil=rekreasyon, alternatifi=otel genel) 2 kez geçiyor,
        "sessiz" (birincil=otel genel) 1 kez. ESKİ (V17 ÖNCESİ, DOĞRU):
        serbest oy sadece birincilleri sayınca rekreasyon net 2-1 kazanıyordu.
        V17 SONRASI (YANLIŞ REGRESYON): "otel genel" hem sessiz'in birincili
        hem havuz'un HER İKİ tekrarının da alternatifi olduğu için
        ortak_sayim'de 3'e çıkıp rekreasyon'un (sadece birincil sayılan) 2
        oyunu geçti - net ve doğru bir çoğunluk kararı bozuldu. Aynı desen
        satır 541'de "temizlik" ile de görüldü (ne "havuz"un ne "havlu"nun
        birincili temizlik değildi, ikisinin de SADECE alternatifiydi, yine
        de anlaşmayı kazandı - tamamen alakasız bir sonuç). Kullanıcı kararı:
        "rakipsiz kaldıklarında kazansınlar" - yani bir boyut hem (a) HİÇBİR
        katılımcının kendi birincili değilse anlaşmayı KAZANAMAZ (sadece
        alternatif-alternatif çakışması yeterli değil - en az bir kaydın
        GERÇEK birincili olmalı), hem de (b) "otel genel" özel olarak (bkz.
        OTEL_GENEL_KANONIK, V8/V9'daki AYNI genel ilke) uygun rakiplerden biri
        bile varsa anlaşmayı KAZANAMAZ, sadece TEK BAŞINA (rakipsiz) kalırsa
        kazanabilir. Bu iki kısıtlama BİRLİKTE hem satır 536'yı (rekreasyon
        tekrar 2-1 kazanıyor, eski doğru sonuca dönüyor) hem satır 541'i
        (temizlik hiçbir kaydın birincili olmadığı için hiç aday bile
        olamıyor, eski İncelenecek sonucuna dönüyor) hem de orijinal V17
        bulgusunu (mobilya+çizikti, odakonforu ikisinin de aday kümesinde
        VE mobilya'nın kendi birincili olduğu için hâlâ kazanıyor) doğru
        şekilde ele alıyor.

        V19 (kullanıcı kararı, gerçek örnekler): "havuzlar toplam alana göre
        nispeten küçük (...)" ve "Küçük bir dezavantajı, denize biraz
        yürüyerek ulaşmak (...)" satırlarında "küçük" (sifat sayfası,
        Tur=Değişken, Boyut=Oda Konforu) sırasıyla "havuz" (ozne sayfası,
        Boyut=Rekreasyon) ve "deniz" (ozne sayfası, Boyut=otel genel) ile
        aynı fragmanda geçtiğinde yapay bir eşitlik (İncelenecek)
        üretiyordu. Kullanıcının GENEL kuralı: "küçük" gibi GÖRECELİ bir
        sıfat (temiz/kirli gibi KESİN bir anlamı olmadığı için zaten SABİT
        değil, Değişken) tek başına bir boyut belirlemek için yeterli
        değildir - cümlede AÇIKÇA bir ÖZNE (ozne sayfası kökenli bir kayıt)
        varsa, sıfat kendi bağımsız oyunu bırakıp ÖZNENİN boyutuna oy
        vermelidir ("özneyi vurguluyor, bundan dolayı özneye kayması
        gerekiyor boyutun"). Bu, sıfatın SABİT olduğu durumları (temiz/
        kirli gibi) HİÇ etkilemiyor - onlar zaten `sabit_sayim`
        üzerinden, bu fonksiyona hiç girmeden, kendi başlarına kazanıyor;
        bu kural SADECE "sabit hiç yok, hem özne hem sıfat DEĞİŞKEN"
        durumunu kapsıyor. Uygulama: `kaynak_sayfa=="ozne"` olan kayıtlar
        arasında (varsa) net bir tek kazanan bulunursa (kendi aralarında
        eşitlik yoksa), TÜM `kaynak_sayfa=="sifat"` kayıtları kendi
        birincilleri yerine bu özne boyutuna oy verir. Özne kayıtları
        arasında da eşitlik varsa (güvenilir bir tek özne boyutu yoksa),
        ya da hiç özne veya hiç sıfat kaydı yoksa, bu kural devre dışı
        kalır ve V17/V18 anlaşma mantığına (aşağıda) devam edilir."""
        if not degisken_kayitlar:
            return {}

        ozne_kayitlar = [
            (birincil, adaylar) for birincil, adaylar, kaynak in degisken_kayitlar
            if kaynak == "ozne"
        ]
        sifat_kayitlar = [
            (birincil, adaylar) for birincil, adaylar, kaynak in degisken_kayitlar
            if kaynak == "sifat"
        ]

        if ozne_kayitlar and sifat_kayitlar:
            ozne_oylari = {}
            for birincil, _adaylar in ozne_kayitlar:
                ozne_oylari[birincil] = ozne_oylari.get(birincil, 0) + 1
            ozne_maks = max(ozne_oylari.values())
            ozne_kazananlar = [b for b, s in ozne_oylari.items() if s == ozne_maks]
            if len(ozne_kazananlar) == 1:
                hedef_boyut = ozne_kazananlar[0]
                oylar = dict(ozne_oylari)
                for _birincil, _adaylar in sifat_kayitlar:
                    oylar[hedef_boyut] = oylar.get(hedef_boyut, 0) + 1
                # ozne/sifat DIŞINDAKİ (duygu/yuklem gibi) değişken
                # kayıtlar bu kuralın kapsamı dışında - eskisi gibi kendi
                # birincillerine oy verir.
                for birincil, _adaylar, kaynak in degisken_kayitlar:
                    if kaynak not in ("ozne", "sifat"):
                        oylar[birincil] = oylar.get(birincil, 0) + 1
                return oylar
            # Özne kayıtları da kendi aralarında eşitse, güvenilir bir tek
            # özne boyutu seçilemiyor - aşağıdaki V17/V18 mantığına devam.

        # V18: bir boyut anlaşmayı SADECE alternatif-alternatif çakışmasıyla
        # kazanamaz - katılımcılardan EN AZ BİRİNİN kendi birincili olmalı.
        birincil_kumesi = {birincil for birincil, _adaylar, _kaynak in degisken_kayitlar}

        ortak_sayim = {}
        for _birincil, adaylar, _kaynak in degisken_kayitlar:
            for aday in set(adaylar):
                ortak_sayim[aday] = ortak_sayim.get(aday, 0) + 1

        uygun_ortak_sayim = {
            b: s for b, s in ortak_sayim.items() if b in birincil_kumesi
        }

        # V18 (kullanıcı onayı: "rakipsiz kaldıklarında kazansınlar"): otel
        # genel, uygun rakiplerinden biri bile varsa anlaşmayı kazanamaz -
        # tıpkı V8/V9'daki sabit çoğunluk/öncelik mantığındaki AYNI ilke gibi.
        if OTEL_GENEL_KANONIK in uygun_ortak_sayim and len(uygun_ortak_sayim) > 1:
            del uygun_ortak_sayim[OTEL_GENEL_KANONIK]

        en_yuksek_ortak = max(uygun_ortak_sayim.values()) if uygun_ortak_sayim else 0

        if en_yuksek_ortak >= 2:
            anlasma_boyutlari = {
                b for b, s in uygun_ortak_sayim.items() if s == en_yuksek_ortak
            }
            if len(anlasma_boyutlari) == 1:
                (hedef_boyut,) = anlasma_boyutlari
                oylar = {}
                for birincil, adaylar, _kaynak in degisken_kayitlar:
                    if hedef_boyut in adaylar:
                        oylar[hedef_boyut] = oylar.get(hedef_boyut, 0) + 1
                    else:
                        oylar[birincil] = oylar.get(birincil, 0) + 1
                return oylar
            # Anlaşma adayı olan boyutlar da kendi aralarında eşitse
            # (birden fazla), güvenilir bir tek kazanan seçilemiyor -
            # eski davranışa dönülür (aşağıda).

        # Örtüşme YOK ya da güvenilir bir anlaşma bulunamadı - eski
        # davranış: her kayıt SADECE kendi birincile 1 oy verir
        # (alternatif boyutlar burada SAYILMAZ).
        oylar = {}
        for birincil, _adaylar, _kaynak in degisken_kayitlar:
            oylar[birincil] = oylar.get(birincil, 0) + 1
        return oylar

    # d) Temizlik önceliği (V3: EN BASKIN boyut - kullanıcı onayı ile
    # Personel'den ÖNCEYE alındı). [V5: artık MUTLAK değil - bkz.
    # _baskin_boyut_kazanir_mi ve modül başındaki V5 notu, madde 2.]
    if _baskin_boyut_kazanir_mi(TEMIZLIK_KANONIK, sabit_sayim):
        return TEMIZLIK_KANONIK, False, _lemma_eki(
            f"Temizlik önceliği (sabit temizlik eşleşmesi var, rakiplerinden "
            f"düşük değil, sayım={sabit_sayim})"
        )

    # e) Personel önceliği (İKİNCİ EN BASKIN boyut). [V5: artık MUTLAK değil.]
    if _baskin_boyut_kazanir_mi(PERSONEL_KANONIK, sabit_sayim):
        return PERSONEL_KANONIK, False, _lemma_eki(
            f"Personel önceliği (sabit personel eşleşmesi var, rakiplerinden "
            f"düşük değil, sayım={sabit_sayim})"
        )

    # e2) Ücret önceliği (V4, kullanıcı onayı: ÜÇÜNCÜ baskın boyut - "ucuz,
    # para, pahalı, ücret, ek ücret, ek para, dolar/tl/euro gibi ifadeler
    # doğrudan baskın olarak ücrete gitsin"). [V5: artık MUTLAK değil.]
    if _baskin_boyut_kazanir_mi(UZRET_KANONIK, sabit_sayim):
        return UZRET_KANONIK, False, _lemma_eki(
            f"Ücret önceliği (sabit ücret eşleşmesi var, rakiplerinden düşük "
            f"değil, sayım={sabit_sayim})"
        )

    # e3) Oda konforu önceliği - SADECE minibar/buzdolabı kelimeleri sabit
    # eşleştiğinde (V30, kullanıcı kararı - bkz. ODAKONFORU_DOGRUDAN_
    # KELIMELERI ve modül başındaki V30 notu). temizlik/Personel/ücret'le
    # AYNI "kesin düşük değilse kazanır" mantığı, ama odakonforu'nun GENELİ
    # için değil, DAR KAPSAMLI olarak sadece bu durumda uygulanıyor.
    if (_odakonforu_dogrudan_tetiklendi_mi(sayim_icin_eslesenler)
            and _baskin_boyut_kazanir_mi(ODAKONFORU_KANONIK, sabit_sayim)):
        return ODAKONFORU_KANONIK, False, _lemma_eki(
            f"Oda konforu önceliği (minibar/buzdolabı sabit eşleşmesi var, "
            f"rakiplerinden düşük değil, sayım={sabit_sayim})"
        )

    # f) [V5: artık kalan 4 boyutla SINIRLI DEĞİL] Buraya gelindiyse ya
    # hiçbir baskın boyutun (temizlik/Personel/ücret) sabit eşleşmesi
    # yoktu, ya da varsa bile rakibinden kesin olarak düşük kalıp elendi
    # (bkz. _baskin_boyut_kazanir_mi). Artık TÜM boyutlar arasında normal
    # sabit çoğunluk oylaması yapılır - baskın boyutlar burada ayrıcalıksız
    # birer aday olarak yarışır.
    tum_sabit = {b: s for b, s in sabit_sayim.items() if s > 0}

    if tum_sabit:
        maks = max(tum_sabit.values())
        kazananlar = [b for b, s in tum_sabit.items() if s == maks]

        # V9 (kullanıcı kararı, 727 satırlık gerçek veri incelemesi sonrası):
        # otel genel artık SADECE öncelik-veto adımında (d/e/e2) değil, bu
        # genel çoğunluk oylamasında da "zayıf" sayılıyor. otel genel geniş
        # kapsamlı bir çöp-kutusu boyut olduğu için, SPESİFİK bir boyutla
        # (odakonforu/rekreasyon/yiyecek içecek/temizlik/Personel/ücret)
        # sayıca eşit çıktığında bu eşitliği KAZANMAMALI - eşitlikten
        # ELENİR ve diğer boyut(lar) yarışa (tek kazanan ya da aralarındaki
        # değişken destek/gerçek eşitlik akışıyla) devam eder. otel genel
        # SADECE tüm boyutlar arasında TEK BAŞINA (kimseyle eşit olmayan,
        # "bariz üstünlüğü" olan) en yüksek sabit sayıma sahipse kazanır -
        # o durumda zaten kazananlar tek elemanlı olur ve bu blok hiç
        # devreye girmez.
        if len(kazananlar) > 1 and OTEL_GENEL_KANONIK in kazananlar:
            kazananlar = [b for b in kazananlar if b != OTEL_GENEL_KANONIK]

        if len(kazananlar) == 1:
            return kazananlar[0], False, _lemma_eki(
                f"sabit çoğunluk: {kazananlar[0]} (sayım={tum_sabit})"
            )
        # Eşitlik -> değişken destek sayımıyla boz
        destek = degisken_destek_sayimi(kazananlar)
        maks_destek = max(destek.values()) if destek else 0
        nihai_kazananlar = [b for b in kazananlar if destek.get(b, 0) == maks_destek]
        if maks_destek > 0 and len(nihai_kazananlar) == 1:
            return nihai_kazananlar[0], False, _lemma_eki(
                f"sabit eşitliği ({kazananlar}, sayım={tum_sabit}) değişken "
                f"destekle bozuldu: {nihai_kazananlar[0]} (destek={destek})"
            )
        # V33 (kullanıcı kararı): hâlâ eşitse, incelenecek'e düşmeden ÖNCE
        # kullanıcının sabit öncelik sırasına bakılır (bkz.
        # GERCEK_ESITLIK_ONCELIK_SIRASI / _esitligi_oncelikle_coz). V33
        # DÜZELTMESİ (gerçek veri bulgusu, satır 153 - "...resepsiyondan
        # [isim] hanım bizi...yönlendirdi.", 2026-10-01): isim+davranış/
        # ikinci-şahıs+duygu sinyali varsa bu öncelik sırası UYGULANMAZ -
        # GERÇEK EŞİTLİK aynen döndürülür ki _ham_karar_hesapla'daki V28
        # kontrolü (aşağıda, bu fonksiyonun ÇAĞIRANI) devreye girip
        # Personel'e çevirebilsin. Aksi halde V33 bu sinyali "çalardı" -
        # GERÇEK EŞİTLİK'i incelenecek_mi=False ile burada kapatıp V28'in
        # hiç görmesine FIRSAT VERMEZDİ (bkz. modül başı V33 notu).
        if not (fragman is not None and ek_personel_sinyali_var_mi(fragman)):
            oncelikli, sebep = _esitligi_oncelikle_coz(nihai_kazananlar)
            if oncelikli is not None:
                sebep_metni = (
                    "kullanıcının öncelik sırasına göre" if sebep == "oncelik_sirasi"
                    else "otel genel bu eşitlikte kazanamadığı için (V35) elendi, geriye kalan"
                )
                return oncelikli, False, _lemma_eki(
                    f"V33/V35: GERÇEK EŞİTLİK idi (sabit sayım eşit {kazananlar}, "
                    f"sayım={tum_sabit}, değişken destek={destek}) - {sebep_metni} "
                    f"{oncelikli} seçildi"
                )
        return None, True, _lemma_eki(
            f"GERÇEK EŞİTLİK: sabit sayım eşit ({kazananlar}, sayım={tum_sabit}), "
            f"değişken destek de eşit/yok (destek={destek}) -> incelenecek"
        )

    # g) Hiç sabit yok ama değişken var -> serbest değişken oyu (V5: bu
    # filtre zaten her zaman TÜM 7 boyutu kapsıyordu - DIGER_4_BOYUT artık
    # kullanılmadığı için kaldırıldı, oylar doğrudan kullanılıyor)
    if degisken_kayitlar:
        oylar = degisken_serbest_oy_sayimi()
        if oylar:
            maks = max(oylar.values())
            kazananlar = [b for b, s in oylar.items() if s == maks]
            if len(kazananlar) == 1:
                return kazananlar[0], False, _lemma_eki(
                    f"sabit yok, serbest değişken oyu: {kazananlar[0]} (oylar={oylar})"
                )
            # V33 (kullanıcı kararı) + V33 DÜZELTMESİ: bkz. yukarıdaki aynı
            # notlu blok - isim+davranış sinyali varsa öncelik sırası
            # UYGULANMAZ, GERÇEK EŞİTLİK aynen döner (V28'e fırsat tanınır).
            if not (fragman is not None and ek_personel_sinyali_var_mi(fragman)):
                oncelikli, sebep = _esitligi_oncelikle_coz(kazananlar)
                if oncelikli is not None:
                    sebep_metni = (
                        "kullanıcının öncelik sırasına göre" if sebep == "oncelik_sirasi"
                        else "otel genel bu eşitlikte kazanamadığı için (V35) elendi, geriye kalan"
                    )
                    return oncelikli, False, _lemma_eki(
                        f"V33/V35: sabit yok, değişken oyları EŞİTTİ ({kazananlar}, "
                        f"oylar={oylar}) - {sebep_metni} {oncelikli} seçildi"
                    )
            return None, True, _lemma_eki(
                f"sabit yok, değişken oyları da EŞİT ({kazananlar}, oylar={oylar}) "
                f"-> incelenecek"
            )

    # h) Hiçbir şey karar veremedi (teorik olarak buraya düşmemeli ama
    # güvenlik için)
    if ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU:
        return "otel genel", False, _lemma_eki("karar verilemedi -> varsayılan otel genel")
    return None, False, _lemma_eki("karar verilemedi (eşleşme vardı ama boyut üretmedi)")


# =====================================================================
# V32: boşluksuz nokta parçalama - bkz. modül başındaki V32 notu. Regex ve
# parantez-güvenliği mantığı alt_cumle_bolme.py'nin V32 kuralıyla BİREBİR
# AYNI; bu dosya alt_cumle_bolme.py'yi import ETMEDİĞİ İÇİN (bkz. AMAÇ
# bölümü) kod burada BAĞIMSIZ, KISA bir kopya olarak tutuluyor - sadece bu
# üç küçük fonksiyon, tam bir modül bağımlılığı değil.
# =====================================================================

_BOSLUKSUZ_NOKTA_DESENI = re.compile(
    r"(?<=[A-Za-zçğıöşüÇĞİÖŞÜ])\.(?=[A-Za-zçğıöşüÇĞİÖŞÜ])"
)


def _derinlik_ilerlet(metin, derinlik):
    """bkz. alt_cumle_bolme.py'deki aynı adlı fonksiyonun açıklaması -
    taban sıfırlı (negatife inmeyen) açık-parantez derinliği sayacı."""
    for ch in metin:
        if ch == "(":
            derinlik += 1
        elif ch == ")":
            derinlik = max(0, derinlik - 1)
    return derinlik


def _parcalar_parantez_guvenli_mi(parcalar):
    """bkz. alt_cumle_bolme.py'deki aynı adlı fonksiyonun açıklaması -
    hiçbir parça sınırı açık bir parantezin ortasına denk gelmiyorsa True."""
    derinlik = 0
    for p in parcalar[:-1]:
        derinlik = _derinlik_ilerlet(p, derinlik)
        if derinlik != 0:
            return False
    return True


def _boslukusuz_nokta_parcala(metin):
    """V32: fragmanı, harfin HEMEN peşine boşluksuz gelen "." sınırlarından
    böler (ör. "teşekkürler.havuzlar..."). 2+ parça üretmiyorsa ya da
    bölme bir parantezin ortasına denk geliyorsa None döner (bölünmez)."""
    if "." not in metin:
        return None
    parcalar = [p.strip() for p in _BOSLUKSUZ_NOKTA_DESENI.split(metin)]
    parcalar = [p for p in parcalar if p]
    if len(parcalar) < 2:
        return None
    if not _parcalar_parantez_guvenli_mi(parcalar):
        return None  # PARANTEZ GÜVENLİĞİ - bkz. alt_cumle_bolme.py'deki açıklama
    return parcalar


def _coklu_hucreye_ekle(boyut_hucreleri, boyut, metin):
    """V32: 'coklu' türünde, birden fazla parça AYNI boyut sütununa
    düşerse metinlerini ' | ' ile birleştirir (üzerine yazmaz)."""
    mevcut = boyut_hucreleri.get(boyut)
    boyut_hucreleri[boyut] = metin if mevcut is None else f"{mevcut} | {metin}"


# =====================================================================
# V24: miras/sandviç yardımcı fonksiyonları - BİLİNÇLİ OLARAK MODÜL
# SEVİYESİNDE (main() içine GÖMÜLÜ DEĞİL), explicit parametrelerle
# (closure yakalaması YOK) tanımlandı. Sebep: projenin test metodolojisi
# ("önce anla sonra kodla" - her değişiklik importlib ile, main()'i hiç
# çalıştırmadan, sahte/izole veriyle doğrulanır) bu üç fonksiyonun
# main()'den bağımsız olarak çağrılabilmesini GEREKTİRİYOR. main()
# içindeki gerçek çağrı yerleri (_grubu_kapat ve ana for döngüsü) bu
# fonksiyonları kendi yerel değişkenlerini (gruplu_indeks,
# uzunluklar_azalan, dagit_kelimeleri, lemma_indeksi, lemma_cache)
# açıkça parametre olarak geçerek çağırır.
# =====================================================================

def _ham_karar_hesapla(fragman, gruplu_indeks, uzunluklar_azalan,
                        dagit_kelimeleri, lemma_indeksi, lemma_cache,
                        obek_indeksi=None):
    """V24: bir fragmanın, miras/sandviç doldurmadan ÖNCEKİ 'ham'
    (intrinsik/kendi başına) kararını hesaplar - bkz. modül başındaki
    V24 notu. V32: EN BAŞTA boşluksuz-nokta kontrolü yapılır; bulunursa
    fragman parçalara bölünüp HER PARÇA bağımsız olarak YENİDEN bu
    fonksiyona verilir (bkz. modül başındaki V32 notu). Döner: dict
    {'tur': 'bos'|'dagit'|'belirsiz'|'karar'|'coklu',
    ...}. 'belirsiz' tipi, aşağıdaki _grubu_doldur tarafından İKİNCİ
    bir geçişte (aynı kişinin ÖNCEKİ ve/veya SONRAKİ fragmanına
    bakılarak) doldurulur - burada KESİN bir karara varılmaz.

    obek_indeksi (V35 PERFORMANS DÜZELTMESİ, opsiyonel): bkz.
    _obek_indeksi_kur/fragmani_esle - sadece olduğu gibi fragmani_esle'ye
    ve (coklu parçalanma durumunda) kendi recursive çağrısına iletilir,
    bu fonksiyonun KENDİ mantığını etkilemez."""
    if not fragman or not str(fragman).strip():
        return {"tur": "bos", "fragman": fragman, "teshis": "fragman boş"}
    # V32: her şeyden ÖNCE boşluksuz-nokta kontrolü (bkz. modül başındaki
    # V32 notu). Not: _boslukusuz_nokta_parcala TÜM boşluksuz nokta
    # sınırlarını TEK geçişte böldüğü için (re.split), üretilen her parça
    # içinde başka bir boşluksuz nokta sınırı KALMAZ - bu yüzden aşağıdaki
    # recursive çağrı güvenle sonlanır (sonsuz özyineleme riski yok).
    bn_parcalari = _boslukusuz_nokta_parcala(str(fragman))
    if bn_parcalari is not None:
        alt_sonuclar = [
            (parca, _ham_karar_hesapla(
                parca, gruplu_indeks, uzunluklar_azalan,
                dagit_kelimeleri, lemma_indeksi, lemma_cache, obek_indeksi
            ))
            for parca in bn_parcalari
        ]
        return {"tur": "coklu", "fragman": fragman, "parcalar": alt_sonuclar}
    # V36 (kullanıcı kararı, MUTLAK kural - bkz. modül başındaki V36 notu
    # ve TEMIZLIK_DOGRUDAN_KELIMELERI): bu kontrol HER ŞEYDEN (dagit,
    # eşleşme/eşleşmeme, isim sinyali, miras, GERÇEK EŞİTLİK, hatta
    # mevcut temizlik/Personel/ücret önceliği) ÖNCE çalışır - rakip boyut
    # sayımı ne olursa olsun kazanır, hiçbir koşula bağlı DEĞİL.
    if _temizlik_dogrudan_tetiklendi_mi(fragman, lemma_cache):
        return {
            "tur": "karar", "fragman": fragman,
            "secilen": TEMIZLIK_KANONIK, "incelenecek_mi": False,
            "teshis": (
                "V36: MUTLAK temizlik kuralı tetiklendi (kirli/pis/paslı/"
                "küflü/lekeli/leş/tozlu/tozsuz/tertipli/hijyenik/pırıl "
                "pırıl/temiz/tertemiz/temizdi/pas/leke ya da 'temizlemek' "
                "fiilinin bir çekimi bulundu) - rakip boyut sayımı ne "
                "olursa olsun doğrudan temizlik atandı"
            ),
        }
    dagit_mi, eslesenler = fragmani_esle(
        fragman, gruplu_indeks, uzunluklar_azalan, dagit_kelimeleri,
        lemma_indeksi, lemma_cache, obek_indeksi
    )
    if dagit_mi:
        return {"tur": "dagit", "fragman": fragman}
    if not eslesenler:
        # V21/V24: hiç eşleşme yoksa, miras/sandviç doldurmaya
        # bırakmadan ÖNCE isim+davranış (V21) ya da ikinci-şahıs+
        # duygu (V24) sinyaline bak - somut bir yerel sinyal, başka
        # bir fragmandan gelen zayıf bir mirastan daha güvenilir
        # kabul edilir (bkz. modül başındaki V21/V24 notu).
        if ek_personel_sinyali_var_mi(fragman):
            return {
                "tur": "karar", "fragman": fragman,
                "secilen": PERSONEL_KANONIK, "incelenecek_mi": False,
                "teshis": (
                    "eşleşme yok -> V21/V24 isim+davranış ya da "
                    "ikinci-şahıs+duygu sinyali bulundu, Personel atandı"
                ),
                "isim_sinyali": True,
            }
        return {"tur": "belirsiz", "fragman": fragman}
    secilen, incelenecek_mi, teshis = boyut_karari_ver(eslesenler, fragman)
    # V22/V24: eşleşme TAMAMEN boş değil ama TEK (ve bu yüzden zayıf)
    # bir sözlük kaydından ibaretse, VE bu tek kayıt isim+davranış ya
    # da ikinci-şahıs+duygu sinyalini bastırıyorsa, VE mevcut karar
    # zaten Personel değilse - zayıf tekil sinyal bu sinyale ezdirilir.
    # 2+ kayıt varsa (gerçek bir çoğunluk) buraya hiç girilmez - bkz.
    # modül başındaki V22 notu.
    if (secilen != PERSONEL_KANONIK and len(eslesenler) == 1
            and ek_personel_sinyali_var_mi(fragman)):
        eski_secilen = secilen
        eski_teshis = teshis
        return {
            "tur": "karar", "fragman": fragman,
            "secilen": PERSONEL_KANONIK, "incelenecek_mi": False,
            "teshis": (
                f"V22/V24: tek ve zayıf sözlük eşleşmesi "
                f"(önceki karar: {eski_secilen!r} - {eski_teshis}) "
                f"isim+davranış/ikinci-şahıs+duygu sinyaliyle ezildi, "
                f"Personel atandı"
            ),
            "isim_sinyali": True,
        }
    # V28 (kullanıcının 1K'lık rapor üzerine düştüğü yorum, satır 153
    # örneği - "...resepsiyondan [isim] hanım bizi...yönlendirdi.",
    # 2026-10-01): V22'nin "2+ kayıt varsa dokunulmuyor" kuralı GERÇEK bir
    # ÇOĞUNLUK kararını korumak içindi (bkz. yukarıdaki V22 notu) - ama bu
    # kural, boyut_karari_ver'in GERÇEK EŞİTLİK (incelenecek_mi=True)
    # döndürdüğü durumları da yanlışlıkla kapsıyordu. Bir eşitlikte zaten
    # KAZANAN YOK - yani isim+davranış/ikinci-şahıs+duygu sinyalini
    # ezecek gerçek bir çoğunluk da yok. Kullanıcı onayı: isim+davranış
    # sinyali (somut bir yerel sinyal) iki boyut arasındaki GERÇEK bir
    # eşitliği de ezebilmeli - tıpkı "eşleşme yok" (V21/V24) ve "tek zayıf
    # eşleşme" (V22/V24) durumlarında yaptığı gibi. NOT: bu kural sadece
    # incelenecek_mi=True iken devreye girer - 2+ kayıtlı NET bir çoğunluk
    # kararına (incelenecek_mi=False) hâlâ dokunulmuyor, V22'nin asıl
    # amacı korunuyor.
    if (secilen != PERSONEL_KANONIK and incelenecek_mi
            and ek_personel_sinyali_var_mi(fragman)):
        eski_teshis = teshis
        return {
            "tur": "karar", "fragman": fragman,
            "secilen": PERSONEL_KANONIK, "incelenecek_mi": False,
            "teshis": (
                f"V28: gerçek eşitlik ({eski_teshis}) isim+davranış/"
                f"ikinci-şahıs+duygu sinyaliyle ezildi, Personel atandı"
            ),
            "isim_sinyali": True,
        }
    return {"tur": "karar", "fragman": fragman, "secilen": secilen,
            "incelenecek_mi": incelenecek_mi, "teshis": teshis,
            "isim_sinyali": False}


def _somut_mu(ham):
    """Bir ham kararın, miras/sandviç için GÜVENİLİR bir çapa (tekil,
    net bir boyuta sahip) sayılıp sayılamayacağı. Broadcast ('dagit'),
    boş ('bos') ve gerçek eşitlik (incelenecek_mi=True) sonuçları
    GÜVENİLMEZ/ŞEFFAF sayılır - V5'teki orijinal davranışla AYNI ilke
    (onlar onceki_boyut'u hiç güncellemiyordu, zincir üzerlerinden
    atlıyordu); burada da hem geriye hem ileriye taramada atlanırlar."""
    return (ham["tur"] == "karar" and not ham.get("incelenecek_mi")
            and ham.get("secilen") is not None)


def _grubu_doldur(grup_ham, sira_no_anahtari):
    """V24 EKLEMESİ (kullanıcı onayı, 2026-10-01 - bkz. modül başındaki
    V24 notu, madde A): aynı kişinin (Sıra No) TÜM fragmanlarının ham
    kararları elimizdeyken, 'belirsiz' olanları SOLDAN SAĞA, hem
    GERİYE (önceki SOMUT fragman - zaten işlenmiş/doldurulmuş NİHAİ
    hal) hem İLERİYE (sonraki SOMUT fragman - henüz işlenmemiş
    ORİJİNAL ham hal) tarayarak doldurur.

    Kurallar:
      - önceki VE sonraki SOMUT fragman AYNI boyuta sahipse -> aradaki
        belirsizlik (bir ya da birden fazla ardışık olsa da) o boyuta
        YÜKSEK GÜVENLE dolduruluyor (örnek: 2=Personel, 3=belirsiz,
        4=belirsiz, 5=Personel -> 3 VE 4 ikisi de Personel).
      - sadece önceki varsa (sonraki hiç yok YA DA FARKLI bir boyutsa)
        -> yine önceki boyuta doldurulur (V5 ile AYNI yön/davranış),
        ama sonraki fragman FARKLIYSA teşhis metnine 'DÜŞÜK GÜVEN'
        notu düşülür (kullanıcı kararı: İncelenecek İŞARETLENMEZ,
        sadece teşhise not - gözden geçirme listesine düşmesin).
      - önceki hiç yoksa (grubun başındaki bir belirsizlik) -> V23
        öncesi davranış AYNEN korunur: ileriye bakılmaz,
        boyut_karari_ver([])'in varsayılanına (otel genel) düşer.

    Soldan sağa işlendiği ve her 'belirsiz' kendi NİHAİ kararına
    dönüştürüldüğü için, bir doldurma sonraki belirsizlikler için de
    SOMUT bir miras kaynağı sayılır - V5'teki "miras alınan bir boyut
    da ileri taşınır" ilkesiyle AYNI, sadece artık iki yönlü."""
    n = len(grup_ham)
    orijinal = list(grup_ham)  # ileri tarama İÇİN sabit, mutasyona uğramaz
    toplam_miras = 0
    toplam_sandvic = 0
    toplam_dusuk_guven = 0
    toplam_atif_miras = 0
    for i in range(n):
        ham = grup_ham[i]
        if ham["tur"] != "belirsiz":
            continue
        prev_boyut = None
        for j in range(i - 1, -1, -1):
            if _somut_mu(grup_ham[j]):
                prev_boyut = grup_ham[j]["secilen"]
                break
        next_boyut = None
        for k in range(i + 1, n):
            if _somut_mu(orijinal[k]):
                next_boyut = orijinal[k]["secilen"]
                break
        if prev_boyut is not None and next_boyut is not None and prev_boyut == next_boyut:
            grup_ham[i] = {
                "tur": "karar", "fragman": ham["fragman"],
                "secilen": prev_boyut, "incelenecek_mi": False,
                "teshis": (
                    f"eşleşme yok -> aynı kişinin (Sıra No={sira_no_anahtari}) "
                    f"önceki VE sonraki fragmanı ikisi de {prev_boyut} - V24: "
                    f"aradaki belirsizlik dolduruldu"
                ),
            }
            toplam_sandvic += 1
            toplam_miras += 1
        elif prev_boyut is not None:
            # V29: fragman bir işaret zamiriyle ("bu/şu/bunlar/şunlar")
            # başlıyorsa, önceki fragmana AÇIKÇA gönderme yapıyor demektir
            # - bu durumda ileri çapa farklı/yok olsa bile DÜŞÜK GÜVEN
            # notu düşülmez (bkz. yukarıdaki V29 notu).
            if onceki_cumleye_atif_var_mi(ham["fragman"]):
                teshis = (
                    f"eşleşme yok -> aynı kişinin (Sıra No={sira_no_anahtari}) "
                    f"bir önceki fragmanından miras alındı: {prev_boyut} (V29: "
                    f"fragman işaret zamiriyle başlıyor, önceki fragmana "
                    f"AÇIKÇA gönderme yapıyor - yüksek güven)"
                )
                toplam_atif_miras += 1
            elif next_boyut is not None and next_boyut != prev_boyut:
                teshis = (
                    f"eşleşme yok -> aynı kişinin (Sıra No={sira_no_anahtari}) "
                    f"bir önceki fragmanından miras alındı: {prev_boyut} (V24: "
                    f"DÜŞÜK GÜVEN - sonraki fragman farklı: {next_boyut})"
                )
                toplam_dusuk_guven += 1
            else:
                teshis = (
                    f"eşleşme yok -> aynı kişinin (Sıra No={sira_no_anahtari}) "
                    f"bir önceki fragmanından miras alındı: {prev_boyut}"
                )
            grup_ham[i] = {
                "tur": "karar", "fragman": ham["fragman"],
                "secilen": prev_boyut, "incelenecek_mi": False,
                "teshis": teshis,
            }
            toplam_miras += 1
        else:
            secilen, incelenecek_mi, teshis = boyut_karari_ver([])
            grup_ham[i] = {
                "tur": "karar", "fragman": ham["fragman"],
                "secilen": secilen, "incelenecek_mi": incelenecek_mi,
                "teshis": teshis,
            }
    return toplam_miras, toplam_sandvic, toplam_dusuk_guven, toplam_atif_miras


# =====================================================================
# ÇOKLU SAYFA GİRİŞ / ÇIKIŞ (V14'teki güvenlik ağıyla AYNI FİKİR,
# debug_c_13.py'den bağımsız olarak burada YENİDEN yazıldı)
# =====================================================================

def _baslik_satirimi(row, beklenen_ilk_hucreler):
    if not row:
        return False
    ilk = row[0]
    return isinstance(ilk, str) and ilk.strip() in beklenen_ilk_hucreler


def get_input_headers(in_wb):
    """İlk sayfanın başlık satırını okur, sayfa adını ve başlıkları döner."""
    ilk_sayfa_adi = in_wb.sheetnames[0]
    ws = in_wb[ilk_sayfa_adi]
    rows = ws.iter_rows(values_only=True)
    try:
        headers = list(next(rows))
    except StopIteration:
        raise RuntimeError(f"'{ilk_sayfa_adi}' sayfası boş, başlık okunamadı.")
    return ilk_sayfa_adi, headers


def iter_input_data_rows(in_wb, headers):
    """TÜM sayfalardaki veri satırlarını, başlık tekrarı olsun olmasın,
    tek bir akış olarak verir (V14 çoklu sayfa girişiyle aynı fikir)."""
    beklenen_ilk_hucre = {headers[0]} if headers and headers[0] else set()
    for sayfa_adi in in_wb.sheetnames:
        ws = in_wb[sayfa_adi]
        rows = ws.iter_rows(values_only=True)
        ilk = True
        for row in rows:
            if ilk and _baslik_satirimi(row, beklenen_ilk_hucre):
                ilk = False
                continue
            ilk = False
            if row is None or all(v is None for v in row):
                continue
            yield list(row)


# =====================================================================
# ANA İŞLEM
# =====================================================================

def main():
    print("=" * 70)
    print("BOYUT ATAMA - V36 (kullanıcı kararı, MUTLAK kural: hijyenik/kirli/"
          "küflü/lekeli/leş/paslı/pırıl pırıl/pis/temiz/tertemiz/tertipli/"
          "tozlu/tozsuz/leke/pas kelimelerinden biri (çekimli/iyelikli hali "
          "dahil) ya da 'temizlemek' fiilinin HERHANGİ bir çekimi görülünce, "
          "rakip boyut sayımı ne olursa olsun doğrudan temizlik atanıyor - "
          "sağlıklı/sağlıksız hariç, temizlik personeli/ekibi/görevlisi/"
          "temizlikçi gibi KİŞİYİ işaret eden ifadeler hariç (hâlâ Personel'e "
          "gidiyor); bkz. _temizlik_dogrudan_tetiklendi_mi, modül başındaki "
          "V36 notu) + 'üzret' boyut adının DÜZELTMESİ (kullanıcı: 'uzret diye "
          "bir şey yok, yanlış yazılmış, doğrusu ücret' - kanonik boyut adı ve "
          "çıktı sütun başlığı artık 'ücret', sözlükte düz 'ücret' yazan "
          "satırlar da artık ATLANMIYOR, bkz. BOYUT_KANONIK_ESLEME) + "
          "V35 (kullanıcı kararı: rekreasyon-vs-otel genel GERÇEK "
          "EŞİTLİKleri artık otel genel ELENEREK otomatik çözülüyor - "
          "GERCEK_ESITLIK_ONCELIK_SIRASI'nda hiçbiri yoksa, tied kümeden otel "
          "genel çıkarıldığında tek boyut kalıyorsa o kazanır, bkz. "
          "_esitligi_oncelikle_coz'daki V35 notu) + "
          "V34 (kullanıcı kararı: 'su parkındaki' gibi çekimli ÇOK "
          "KELİMELİ sözlük öbekleri artık lemma_kullan=True olan sayfalarda - ozne/"
          "sifat/duygu - ÇAPA ŞARTIYLA - öbekteki en az bir kelime birebir eşleşmeli - "
          "yakalanabiliyor, davranisniyet/yuklem hâlâ dışarıda; bkz. SozlukKaydi."
          "obek_lemmalari, _obek_penceresi_lemma_esle, modül başındaki V34 notu) + "
          "V33 (kullanıcı kararı: GERÇEK EŞİTLİK artık incelenecek'e "
          "düşmeden önce sabit bir öncelik sırasıyla çözülüyor - temizlik > Personel "
          "> yiyecek içecek > odakonforu > ücret, bkz. GERCEK_ESITLIK_ONCELIK_SIRASI "
          "/ _esitligi_oncelikle_coz - sırada olmayan rekreasyon/otel genel en düşük "
          "öncelikli, sırada HİÇBİRİ yoksa eski incelenecek davranışı korunuyor) + "
          "V32 (alt_cumle_bolme.py'ye hiç dokunmadan, 2.7 milyon satırlık "
          "segmentasyonu TEKRAR ÇALIŞTIRMAYA gerek kalmadan: fragmanda boşluksuz nokta(lar) "
          "varsa - ör. 'teşekkürler.havuzlar temiz...' - artık ÖNCE N parçaya bölünüyor, HER "
          "PARÇA kendi bağımsız boyut kararını (dagit/belirsiz/karar hepsi dahil) KENDİ "
          "sütununa yazıyor, aynı sütuna düşen parçalar ' | ' ile birleşiyor, bir parçanın "
          "GERÇEK EŞİTLİK üretmesi diğer parçaların yazılmasını engellemiyor (sadece satırın "
          "İncelenecek bayrağını 1'e çekiyor) - bkz. _boslukusuz_nokta_parcala, "
          "_coklu_parca_isle, _ham_karar_hesapla'daki 'coklu' türü) + V31'de gerçek örnek: "
          "'Votka ve Sprite minik bardaklarda servis ediliyor.' cümlesinde bardak ile servis GERÇEK EŞİTLİK üretiyordu - artık 'bardak' kelimesi, fragmanda BAŞKA bir kelimeden gelen sabit bir yiyecek-içecek eşleşmesi varsa, bitişiklikten TAMAMEN bağımsız olarak doğrudan yiyecek içecek sayımına dahil ediliyor, bkz. BARDAK_KELIMESI) + V30'da 3K'lık test setindeki GERÇEK EŞİTLİK örnekleriyle doğrulandı: 'minibar' ve 'buzdolabı' kelimeleri sabit eşleştiğinde artık temizlik/Personel/ücret ile AYNI öncelik mantığıyla - kendi sayımı rakiplerinden kesin düşük değilse - DOĞRUDAN odakonforu'na gidiyor, bu DAR KAPSAMLI bir kural, odakonforu'nun geneli hâlâ normal çoğunluk oylamasına tabi, bkz. ODAKONFORU_DOGRUDAN_KELIMELERI) + V29'da fragman 'bu/şu/bunlar/şunlar' işaret zamiriyle başlıyorsa önceki fragmana açıkça gönderme sayılıp DÜŞÜK GÜVEN etiketi olmadan yüksek güvenle dolduruluyor) + V28'de isim+davranış/ikinci-şahıs+duygu sinyali artık GERÇEK EŞİTLİK/incelenecek durumlarını da ezebiliyor, net çoğunluk kararlarına dokunulmuyor - bkz. satır 153 örneği, küçük harfli isimler hâlâ kaçıyor) + V27'de V21'in 'bütün/tüm/hepsi + zaman ismi' broadcast istisnası gerçek veride hâlâ çalışmıyordu - zeyrek lemma yedek döngüsü istisnayı eziyordu, artık düzeltildi, bkz. satır 133 örneği) + para/tl/euro/avro/dolar artık MIN_LEMMA_UZUNLUGU kısalık filtresinden muaf - LEMMA_UZUNLUK_ISTISNASI, 'Paranın' gibi çekimli para birimi kelimeleri artık sözlükteki 'para' (ücret) kaydına lemma yoluyla bağlanabiliyor) + gerçek V24 çalıştırmasında anlayışlı/bilgili bloğunun eksik kaldığı görüldü, artık anlayış/bilgi kökleri de TEHLIKELI_LEMMA_KOKLERI'nde - hizmet/hizmetçi ile AYNI çifte-blok deseni) + miras mimarisi artık İKİ YÖNLÜ: önceki+sonraki fragman aynı boyuttaysa aradaki belirsizlik(ler) yüksek güvenle, farklıysa düşük güven notuyla doldurulur) + ikinci-şahıs zamiri (sizi/seni/size/sana) + sevgi/duygu fiili (seviyorum/özledim vb.) de artık Personel sinyali sayılıyor + hizmet/hizmetçi/anlayışlı/bilgili artık TEHLIKELI_LEMMA_KOKLERI - zeyrek'in bu kelimeleri ilgisiz çekimlere (hizmeti, anlayışı, bilgilere vb.) yanlışlıkla köprülemesi engellendi) + tek ve zayıf bir sözlük eşleşmesi (tek sabit kelime ya da sabit hiç yokken tek değişkenin serbest oyu) varken isim+davranış sinyali bulunursa artık bu zayıf eşleşme ezilip Personel atanıyor (2+ gerçek eşleşme varsa dokunulmuyor) + isimle anılan personele 'X tarafından/davranış fiili' sinyaliyle Personel atanıyor (deneysel, 'dene test et' kararı) + 'bütün gün/hafta/ay/yıl' gibi zaman ifadeleri artık yanlışlıkla broadcast tetiklemiyor + sabit hiç yokken özne kökenli (kaynak_sayfa=ozne) değişken kayıtlar arasında net bir tek kazanan varsa, sıfat kökenli (kaynak_sayfa=sifat) değişken kayıtlar kendi birincilleri yerine ÖZNENİN boyutuna oy veriyor (özne önceliği) + tehlikeli lemma kökleri artık çalışmak/anlamak/demek/temizleyici/resepsiyon/temizlikçi/temizlemek + değişken-değişken anlaşmasını artık sadece alternatif-alternatif çakışması KAZANDIRAMAZ, en az biri gerçek birincil olmalı + otel genel bu anlaşmada da rakipsiz kalmadıkça kazanamaz + sabit hiç yokken iki değişken kelime birbirinin alternatif boyutuyla örtüşürse anlaşma sayılıp o boyut kazanıyor + sözlük kelimesi -siz/-sız/-suz/-süz ile bitiyorsa KENDİ lemma adayları da hesaplanmıyor (simetrik guard) + özneye göre değişen değişken kelimeler artık bitişik sabit komşuya göre çözümleniyor + otel genel genel çoğunluk oylamasında da eşitlik kazanamaz + otel genel esnek baskınlık rakibinden çıkarıldı + aynı kökten tekrar sayımı engellendi + kısa kelimenin TÜM lemma adayları güvenilmez + esnek baskınlık + bağlam mirası)")
    print("=" * 70)
    print()
    print(f"Kaynak dosya : {KAYNAK_DOSYASI}")
    print(f"Sözlük dosya : {SOZLUK_DOSYASI}")
    print(f"Çıktı dosya  : {CIKTI_DOSYASI}")
    print()

    lemma_cache = None
    if ZEYREK_KULLAN:
        analyzer = create_analyzer()
        lemma_cache = LemmaCache(analyzer)
    else:
        print("[uyarı] ZEYREK_KULLAN = False -> sadece yüzey biçimi eşleştirmesi "
              "yapılacak (çekimli sıfat/yüklemler kaçırılabilir).")
        print()

    print("Sözlük yükleniyor...")
    kayitlar = sozluk_yukle(SOZLUK_DOSYASI, lemma_cache)
    print(f"Toplam boyut kaydı (eşanlamlılar dahil): {len(kayitlar):,}")
    dagit_kelimeleri = kapsam_dagit_kelimeleri_yukle(SOZLUK_DOSYASI)
    print(f"Broadcast (dagit) kelime sayısı: {len(dagit_kelimeleri)} -> {sorted(dagit_kelimeleri)}")
    print()

    gruplu_indeks, uzunluklar_azalan, lemma_indeksi = eslesme_indeksi_kur(kayitlar)
    # V35 PERFORMANS DÜZELTMESİ: öbek-lemma aday listesi burada, BİR KEZ
    # hesaplanıp main() boyunca (milyonlarca satır için) yeniden kullanılır
    # - bkz. _obek_indeksi_kur'daki not.
    obek_indeksi = _obek_indeksi_kur(gruplu_indeks)
    print(f"Eşleştirme uzunluk grupları (kelime sayısı): {uzunluklar_azalan}")
    print(f"Lemma yedek indeksindeki farklı lemma sayısı: {len(lemma_indeksi):,}")
    print(f"Öbek (çok kelimeli) lemma eşleştirmesine uygun kayıt sayısı (V34/V35): "
          f"{sum(len(v) for v in obek_indeksi.values()):,}")
    print()

    if not KAYNAK_DOSYASI.exists():
        print(f"[HATA] Kaynak dosya bulunamadı: {KAYNAK_DOSYASI}")
        sys.exit(1)

    print("Kaynak dosya açılıyor...")
    in_wb = load_workbook(KAYNAK_DOSYASI, read_only=True, data_only=True)
    print("Sayfalar:", in_wb.sheetnames)

    ilk_sayfa_adi, headers = get_input_headers(in_wb)
    print(f"Başlık sayfası: {ilk_sayfa_adi} | Başlıklar: {headers}")

    frag_col = find_column(headers, BAGLAC_ALT_CUMLE_SUTUN_ADLARI)
    if frag_col is None:
        print(f"[HATA] 'Bağlaç Alt Cümle' sütunu bulunamadı. Başlıklar: {headers}")
        sys.exit(1)

    # V5 EKLEMESİ: bağlam mirası için Sıra No sütunu (bkz. modül başındaki
    # V5 notu, madde 3). Bulunamazsa mirası devre dışı bırakıp uyarı
    # basıyoruz - script yine de çalışmaya devam eder (V4 davranışına
    # döner: eşleşme yoksa doğrudan ESLESME_YOKSA_OTEL_GENELE_DUSSUN_MU'ya
    # bakılır).
    sira_no_col = find_column(headers, SIRA_NO_SUTUN_ADLARI)
    if sira_no_col is None:
        print("[uyarı] 'Sıra No' sütunu bulunamadı -> bağlam mirası (V5) "
              "DEVRE DIŞI, davranış V4 ile aynı olacak.")
    print()

    # Girdi dosyası (kullanıcının hazırladığı test/örnek dosyaları gibi)
    # ZATEN boş şablon "Personel/ücret/.../İncelenecek/Teşhis" sütunları
    # içeriyor olabilir (gerçek testte tam olarak bu görüldü). Bunları
    # olduğu gibi kopyalarsak YENİ hesaplanan sütunlarla YAN YANA
    # tekrarlanır ve çıktı kafa karıştırıcı olur - bu yüzden isim olarak
    # çakışan girdi sütunları ATLANIR, sadece bu script'in TAZE
    # hesapladığı sütunlar kullanılır.
    KORUNMAYACAK_ISIMLER = {key(b) for b in BOYUT_SUTUNLARI} | {key("İncelenecek"), key("Teşhis")}
    korunan_indeksler = [i for i, h in enumerate(headers) if key(h) not in KORUNMAYACAK_ISIMLER]
    if len(korunan_indeksler) != len(headers):
        atlanan = [headers[i] for i in range(len(headers)) if i not in korunan_indeksler]
        print(f"[uyarı] Girdi dosyasında zaten var olan şu sütunlar ATLANDI "
              f"(yerine bu script'in TAZE hesapladığı sütunlar kullanılacak): {atlanan}")

    out_column_headers = (
        [headers[i] for i in korunan_indeksler] + list(BOYUT_SUTUNLARI) + ["İncelenecek", "Teşhis"]
    )

    out_wb = Workbook(write_only=True)
    out_sheet_sayaci = 1
    out_sheet_satir_sayaci = 0

    def yeni_cikti_sayfasi_ac(sayac):
        ad = SAYFA_ADI if sayac == 1 else f"{SAYFA_ADI}_{sayac}"
        ws = out_wb.create_sheet(ad)
        ws.append(out_column_headers)
        print(f"Yeni çıktı sayfası açıldı: '{ad}'")
        return ws

    out_ws = yeni_cikti_sayfasi_ac(out_sheet_sayaci)

    islenen = 0
    broadcast_sayisi = 0
    incelenecek_sayisi = 0
    bos_sayisi = 0
    miras_sayisi = 0
    sandvic_miras_sayisi = 0
    dusuk_guven_miras_sayisi = 0
    atif_miras_sayisi = 0
    isim_sinyali_sayisi = 0
    coklu_sayisi = 0
    boyut_dagilimi = {b: 0 for b in BOYUT_SUTUNLARI}

    def _coklu_parca_isle(parca_metni, parca_ham, boyut_hucreleri):
        """V32: 'coklu' türündeki TEK bir parçayı işler - ait olduğu tur
        ('bos'|'dagit'|'belirsiz'|'karar') ne olursa olsun, parçanın kendi
        metnini kendi boyut sütununa yazar (ya da İncelenecek/boş sayar) ve
        (teşhis_cümlesi, bu_parça_incelenecek_mi) döner. Sayaçları
        (main() içindeki, nonlocal ile erişilen) doğrudan günceller."""
        nonlocal broadcast_sayisi, incelenecek_sayisi, bos_sayisi, isim_sinyali_sayisi
        tur = parca_ham["tur"]
        if parca_ham.get("isim_sinyali"):
            isim_sinyali_sayisi += 1
        if tur == "bos":
            # Pratikte oluşmaz (_boslukusuz_nokta_parcala boş parçaları
            # zaten eler) - savunma amaçlı, sessizce atlanır.
            return f"[{parca_metni}] -> (boş parça)", False
        if tur == "dagit":
            for b in BOYUT_SUTUNLARI:
                _coklu_hucreye_ekle(boyut_hucreleri, b, parca_metni)
            broadcast_sayisi += 1
            return f"[{parca_metni}] -> broadcast (kapsam/dagit kelimesi bulundu)", False
        if tur == "belirsiz":
            # V32 kararı: parça içi "eşleşme yok" durumunda, komşu
            # SATIRLARDAN miras alınmaz (bkz. modül başı V32 notu) -
            # doğrudan boyut_karari_ver([])'in varsayılanına düşülür.
            secilen, incelenecek_mi, teshis_metni = boyut_karari_ver([])
        else:  # 'karar'
            secilen, incelenecek_mi, teshis_metni = (
                parca_ham["secilen"], parca_ham["incelenecek_mi"], parca_ham["teshis"]
            )
        if incelenecek_mi:
            incelenecek_sayisi += 1
            return f"[{parca_metni}] -> İNCELENECEK: {teshis_metni}", True
        if secilen is not None:
            _coklu_hucreye_ekle(boyut_hucreleri, secilen, parca_metni)
            boyut_dagilimi[secilen] += 1
            return f"[{parca_metni}] -> {secilen}: {teshis_metni}", False
        bos_sayisi += 1
        return f"[{parca_metni}] -> (boş): {teshis_metni}", False

    def _grubu_yaz(grup_rows, grup_ham):
        nonlocal out_ws, out_sheet_sayaci, out_sheet_satir_sayaci, islenen
        nonlocal broadcast_sayisi, incelenecek_sayisi, bos_sayisi, isim_sinyali_sayisi
        nonlocal coklu_sayisi
        for row, ham in zip(grup_rows, grup_ham):
            if out_sheet_satir_sayaci >= SAYFA_BASINA_MAKS_VERI_SATIRI:
                out_sheet_sayaci += 1
                out_ws = yeni_cikti_sayfasi_ac(out_sheet_sayaci)
                out_sheet_satir_sayaci = 0

            boyut_hucreleri = {b: None for b in BOYUT_SUTUNLARI}
            incelenecek_deger = None
            teshis = ham.get("teshis", "")

            if ham["tur"] == "bos":
                pass
            elif ham["tur"] == "dagit":
                for b in BOYUT_SUTUNLARI:
                    boyut_hucreleri[b] = ham["fragman"]
                teshis = "broadcast (kapsam/dagit kelimesi bulundu)"
                broadcast_sayisi += 1
            elif ham["tur"] == "coklu":
                # V32: fragman boşluksuz nokta(lar) ile N parçaya bölündü,
                # her parça KENDİ boyut kararını KENDİ sütununa yazdı (bkz.
                # modül başındaki V32 notu ve _coklu_parca_isle).
                coklu_sayisi += 1
                parca_teshisleri = []
                herhangi_bir_parca_incelenecek = False
                for parca_metni, parca_ham in ham["parcalar"]:
                    parca_teshis, parca_incelenecek = _coklu_parca_isle(
                        parca_metni, parca_ham, boyut_hucreleri
                    )
                    parca_teshisleri.append(parca_teshis)
                    herhangi_bir_parca_incelenecek = (
                        herhangi_bir_parca_incelenecek or parca_incelenecek
                    )
                if herhangi_bir_parca_incelenecek:
                    incelenecek_deger = 1
                teshis = (
                    f"V32: boşluksuz nokta ile {len(ham['parcalar'])} parçaya "
                    f"bölündü -> " + " | ".join(parca_teshisleri)
                )
            else:  # 'karar'
                if ham.get("isim_sinyali"):
                    isim_sinyali_sayisi += 1
                if ham["incelenecek_mi"]:
                    incelenecek_deger = 1
                    incelenecek_sayisi += 1
                elif ham["secilen"] is not None:
                    boyut_hucreleri[ham["secilen"]] = ham["fragman"]
                    boyut_dagilimi[ham["secilen"]] += 1
                else:
                    bos_sayisi += 1

            korunan_degerler = [row[i] if i < len(row) else None for i in korunan_indeksler]
            cikti_satiri = korunan_degerler + [boyut_hucreleri[b] for b in BOYUT_SUTUNLARI] + [incelenecek_deger, teshis]
            out_ws.append(cikti_satiri)
            out_sheet_satir_sayaci += 1
            islenen += 1
            if islenen % 100_000 == 0:
                print(f"  ... {islenen:,} satır işlendi")

    # V5/V24: aynı kişinin (Sıra No) TÜM fragmanları önce bir arada
    # tutulur (grup), grup tamamlanınca (Sıra No değişince ya da girdi
    # bitince) _grubu_doldur ile boşluklar doldurulup _grubu_yaz ile
    # yazılır - bkz. yukarıdaki _grubu_doldur notu. write_only Workbook
    # satırları SIRAYLA eklemeyi gerektirir ama daha ÖNCE eklenmiş bir
    # satırı GERİYE DÖNÜP değiştirmeyi desteklemez; bu yüzden bir grubun
    # hiçbir satırı, o grup TAMAMEN işlenip doldurulmadan out_ws'e
    # yazılmaz (yazma her zaman grubun SONUNDA, sırayla yapılır).
    mevcut_grup_anahtari = object()  # hiçbir gerçek Sıra No'ya eşit olamayan nöbetçi değer
    grup_rows = []
    grup_ham = []

    def _grubu_kapat():
        nonlocal grup_rows, grup_ham, miras_sayisi, sandvic_miras_sayisi, dusuk_guven_miras_sayisi, atif_miras_sayisi
        if grup_rows:
            toplam_miras, toplam_sandvic, toplam_dusuk_guven, toplam_atif = _grubu_doldur(
                grup_ham, mevcut_grup_anahtari
            )
            miras_sayisi += toplam_miras
            sandvic_miras_sayisi += toplam_sandvic
            dusuk_guven_miras_sayisi += toplam_dusuk_guven
            atif_miras_sayisi += toplam_atif
            _grubu_yaz(grup_rows, grup_ham)
        grup_rows = []
        grup_ham = []

    for row in iter_input_data_rows(in_wb, headers):
        fragman = row[frag_col] if frag_col < len(row) else None

        sira_no_anahtari = None
        if sira_no_col is not None and sira_no_col < len(row):
            ham_sira_no = row[sira_no_col]
            if ham_sira_no is not None and str(ham_sira_no).strip():
                sira_no_anahtari = str(ham_sira_no).strip()

        # Sıra No sütunu YOKSA her satır KENDİ BAŞINA bir grup sayılır -
        # miras/sandviç tamamen devre dışı kalır (V4 davranışına dönüş,
        # değişmedi).
        grup_degisti = (
            sira_no_col is None
            or sira_no_anahtari is None
            or sira_no_anahtari != mevcut_grup_anahtari
        )
        if grup_degisti:
            _grubu_kapat()
            mevcut_grup_anahtari = (
                sira_no_anahtari if sira_no_anahtari is not None else object()
            )

        grup_rows.append(row)
        grup_ham.append(_ham_karar_hesapla(
            fragman, gruplu_indeks, uzunluklar_azalan, dagit_kelimeleri,
            lemma_indeksi, lemma_cache, obek_indeksi
        ))

    _grubu_kapat()

    in_wb.close()

    print()
    print(f"Toplam işlenen fragman: {islenen:,}")
    print(f"Broadcast (her şey tarzı): {broadcast_sayisi:,}")
    print(f"İncelenecek (çakışma/eşitlik): {incelenecek_sayisi:,}")
    print(f"Bağlam mirası ile atanan (V5+V24 toplam): {miras_sayisi:,}")
    print(f"  - bunların sandviç (önceki=sonraki) ile dolan (V24): {sandvic_miras_sayisi:,}")
    print(f"  - bunların DÜŞÜK GÜVEN (önceki≠sonraki) notu düşülen (V24): {dusuk_guven_miras_sayisi:,}")
    print(f"  - bunların işaret zamiriyle (bu/şu/bunlar/şunlar) yüksek güvenle doldurulan (V29): {atif_miras_sayisi:,}")
    print(f"İsim+davranış/ikinci-şahıs+duygu sinyaliyle Personel atanan (V21+V24): {isim_sinyali_sayisi:,}")
    print(f"Boşluksuz nokta ile parçalara bölünen fragman (V32): {coklu_sayisi:,}")
    print(f"Hiç boyut atanamayan (boş bırakılan): {bos_sayisi:,}")
    print("Boyut dağılımı:")
    for b in BOYUT_SUTUNLARI:
        print(f"  {b}: {boyut_dagilimi[b]:,}")

    print()
    print(f"Çıktı kaydediliyor: {CIKTI_DOSYASI}")
    out_wb.save(CIKTI_DOSYASI)
    print("Bitti.")


if __name__ == "__main__":
    main()
