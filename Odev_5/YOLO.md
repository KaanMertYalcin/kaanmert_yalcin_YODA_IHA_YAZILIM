Modelleri genel olarak tanıdıktan sonra, ödevin asıl odak noktası olan YOLO mimarisini ve arka plandaki temel kavramları detaylıca araştırdım. Açıkçası YOLO'nun sadece bir algoritma değil, uçtan uca çok iyi düşünülmüş bir sistem olduğunu görmek işin mantığını bayağı netleştirdi.

YOLO nedir ve nasıl çalışır?
YOLO'nun açılımı You Only Look Once, yani "Sadece Bir Kere Bak". Adından da anlaşılacağı gibi, klasik iki aşamalı modellerin aksine görüntüyü parça parça taramak yerine tek bir seferde sinir ağından geçiriyor. Görüntüyü bir ızgara (grid) yapısına bölüyor ve her bir hücre kendi bölgesindeki nesnenin merkezini, sınır kutusunu (bounding box) ve hangi sınıfa ait olduğunu aynı anda tahmin ediyor. En sonda da aynı nesne için üst üste binen gereksiz kutuları NMS (Non-Maximum Suppression) dediğimiz bir filtreyle temizleyip en yüksek olasılıklı olanı bırakıyor. Bu tek geçişli yapı sayesinde hem çok hızlı hem de görüntünün genel bağlamını görebildiği için arka plan hatalarını daha az yapıyor.

Kayıp Fonksiyonları (Loss Functions) ve mAP Kavramı
Modeli eğitirken "ne kadar iyi öğreniyor?" sorusunun cevabını bu metrikler üzerinden takip ediyoruz:

box_loss: Modelin tahmin ettiği kutunun, gerçek kutuyla ne kadar örtüştüğünü ölçer. Bu değer ne kadar düşükse, model nesnenin yerini o kadar isabetli çiziyor demektir.

cls_loss (Classification Loss): Modelin kutu içindeki nesneyi doğru sınıflandırıp sınıflandırmadığını (örneğin kırmızı üçgene gerçekten kırmızı üçgen deyip demediğini) ölçer.

val_loss (Validation Loss): Modelin eğitim sırasında hiç görmediği doğrulama verileri üzerindeki toplam hatasıdır. Eğitim hatası düşerken val_loss yükselmeye başlarsa, modelin artık öğrenmeyi bırakıp veriyi ezberlemeye (overfitting) başladığını anlıyoruz.

mAP (mean Average Precision): Nesne tespitinde modelin genel başarısını gösteren en kritik karne notudur. Genellikle mAP@50 (tahmin kutusu ile gerçek kutunun en az %50 örtüşmesi durumu) ve daha katı olan mAP@50-95 değerlerine bakılır. Bu değer 1'e (veya %100'e) ne kadar yakınsa model o kadar başarılıdır.

Temel Hiperparametreler
Eğitime başlamadan önce bizim ayarladığımız, modelin öğrenme sürecini doğrudan etkileyen ayarlar var:

Epoch: Modelin tüm veri setini baştan sona kaç kez görüp öğreneceği.

Batch Size: Modelin her bir adımda aynı anda kaç tane fotoğrafı işleyip ağırlıklarını güncelleyeceği (GPU belleğine göre seçilir).

Learning Rate (Öğrenme Oranı): Modelin hatalarından ders çıkarırken ağırlıklarını ne kadar büyük adımlarla güncelleyeceği. Çok büyük olursa hedefi ıskalar, çok küçük olursa eğitim çok yavaşlar.

Image Size (imgsz): Fotoğrafların modele girmeden önce yeniden boyutlandırılacağı piksel ölçüsü (genellikle 640x640 kullanılır).

Confidence Threshold (Güven Eşiği): Modelin "burada nesne var" diyebilmesi için en az yüzde kaç emin olması gerektiği.

YOLO Modelleri (Detection vs. Segmentation) ve Sürümleri (n, s, m, l, x)
YOLO sadece dikdörtgen çizmekle kalmıyor, farklı görevler için özelleşmiş türleri var:

Detection (Tespit): Nesnenin etrafına dikdörtgen bir sınır kutusu (bounding box) çizer ve sınıfını söyler. Bizim ödevde yapacağımız şey bu.

Segmentation (Bölütleme): Dikdörtgen çizmekle yetinmez, nesnenin tam sınırlarını piksel piksel boyayarak maskeler. Daha detaylıdır ama biraz daha fazla işlem gücü ister.

Bir de YOLOv8'in n (nano), s (small), m (medium), l (large), x (extra large) gibi boyutları var. Bunların arasındaki temel fark ağın derinliği (katman sayısı), genişliği (filtre/kanal sayısı) ve buna bağlı olarak parametre sayısıdır. n ve s modelleri çok hafiftir, çok yüksek FPS verir (İHA üzerindeki küçük bilgisayarlar için idealdir) ama doğrulukları biraz daha düşüktür. l ve x modellerine doğru gittikçe parametre sayısı ve doğruluk artar ancak model ağırlaşır ve daha güçlü GPU ister.

İdeal Veri Seti ve Augmentation (Veri Artırma)
Model ne kadar iyi olursa olsun, veri seti kötüyse sonuç da kötü oluyor. İdeal bir veri seti; farklı ışık koşullarında, farklı açılardan ve mesafelerden çekilmiş, arka plan çeşitliliği bol, etiketleri titizlikle yapılmış ve sınıflar arası fotoğraf sayısının dengeli olduğu bir veri setidir.

Elindeki fotoğraf sayısı azsa veya modeli zorlu şartlara hazırlamak istiyorsan Augmentation (Veri Artırma) devreye giriyor. Mevcut fotoğrafları döndürme, yakınlaştırma, parlaklığını değiştirme, hafif bulanıklaştırma veya mozaikleme gibi işlemlerle yapay olarak çoğaltıyoruz. Ama bunu yaparken mantıklı olmak gerekiyor; örneğin bizim drone görüntülerinde şekillerin renkleri önemli olduğu için (mavi kare, kırmızı kare gibi), renk tonlarını (hue) aşırı değiştiren bir augmentation yaparsak modelin kafasını karıştırabiliriz.

Roboflow, Veri Etiketleme ve Diğer Platformlar
Veri etiketleme, her fotoğrafın içindeki nesneleri elle kutu içine alıp sınıfını işaretleme sürecidir. Roboflow, bu işi tarayıcı üzerinden çok kolaylaştıran popüler bir platform. Fotoğrafları yüklüyorsun, etiketliyorsun, tek tıkla augmentation uygulayıp doğrudan YOLOv8 formatında dışa aktarabiliyorsun.

Roboflow dışında sektörde sık kullanılan başka araçlar da var:

LabelImg: Bilgisayara kurulan, internetsiz çalışan, çok basit ve ücretsiz bir araçtır. Küçük projeler için iyidir ama ekip çalışmasına ve büyük projelere pek uygun değildir.

CVAT (Computer Vision Annotation Tool): Özellikle video etiketleme ve büyük ekiplerle çalışma konusunda çok güçlüdür, açık kaynaklıdır. Ancak arayüzü Roboflow'a göre biraz daha karmaşıktır.

Label Studio: Sadece görüntü değil; ses, metin ve video gibi çok farklı veri tiplerini etiketleyebilen esnek bir araçtır. Kurulumu ve özelleştirmesi biraz daha teknik bilgi gerektirir.

Google Colab'da YOLO Eğitimi ve Tespiti Nasıl Yapılır?
Colab'da süreç aslında şaşırtıcı derecede pratik işliyor:

Önce çalışma zamanını GPU (T4) olarak ayarlıyoruz.

!pip install ultralytics komutuyla YOLOv8 kütüphanesini kuruyoruz.

Veri setimizi (Google Drive'dan veya Roboflow'dan) Colab ortamına çekiyoruz.

Tek satırlık bir komutla veya birkaç satırlık Python koduyla (model.train(data='data.yaml', epochs=50, imgsz=640)) eğitimi başlatıyoruz.

Eğitim bitince elde ettiğimiz en iyi ağırlık dosyasını (best.pt) yükleyip model.predict() komutuyla yeni görüntüler veya videolar üzerinde nesne tespiti yaptırıyoruz.