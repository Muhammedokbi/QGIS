# Gebze Robotaksi: Harita Oluşturma ve Otonom Sürüş

Bu proje, **C-RTK 9P Pixhawk** GPS modülü kullanılarak bir parkurun haritasının çıkarılmasını, verilerin temizlenmesini ve **Pure Pursuit** algoritması ile aracın otonom olarak sürülmesini içerir.

![modelseti.png](gorseller/ModelSeti.png)
---

## Proje Klasör Yapısı

```text
ROBOTAKSI_PROJE/
├─ kodlar/
│   ├─ konum.py             # GPS veri toplama
│   ├─ text-csv.py          # Veri dönüştürme
│   └─ main.py              # Otonom sürüş (Ana Kod)
├─ gorseller/
│   ├─ ModelSeti.png
│   └─ QgisHarita.png
└─ README.md

```
### Kullanılan Kütüphaneler

Projenin çalışması için aşağıdaki Python kütüphanelerinin yüklü olması gerekir:

* `pymavlink` (Pixhawk haberleşmesi için)
* `pyserial` (Seri port iletişimi için)
* `opencv-python` (Görüntü işleme ve görselleştirme için)
* `pandas` (CSV veri manipülasyonu için - opsiyonel, script içinde kullanıldıysa)
* `math` & `time` (Standart kütüphaneler)

---

##  Donanım Kurulumu (GPS/RTK)

Sistemin konum verisi **C-RTK 9P Pixhawk Version** seti kullanılarak sağlanır.

* **Bağlantı:** GPS seti USB üzerinden bilgisayara bağlanır.
* **Port:** Genellikle `COM17` (Windows) veya `/dev/ttyUSB0` (Linux).
* **Baudrate:** 57600

---

##  Harita Verisinin Toplanması

Aracı manuel olarak parkurda sürerken `konum.py` kodu çalıştırılır. Bu kod, Pixhawk üzerinden `GLOBAL_POSITION_INT` ve `VFR_HUD` verilerini çeker.

### Terminal Komutu

```bash
python konum.py

```

### Kodun İşlevi

* `pymavlink` kütüphanesi ile bağlantı kurar.
* Gelen Lat/Lon ve Heading verilerini ham formatta `.txt` dosyasına yazar.

### Beklenen Çıktı (Ham Veri)

Veriler zaman damgasıyla karışık bir formatta kaydedilir:

```text
1755063456.73, LAT: 40.7897568, LON: 29.5094441, ALT: 122.22m
1755063456.73, HEADING: 227.00°

```

---

##  Verinin İşlenmesi ve Temizlenmesi

Ham verinin otonom sürüşte kullanılabilmesi için `.csv` formatına dönüştürülmesi gerekir.

### Dönüştürme İşlemi

```bash
python text-csv.py

```

Bu adımda:

1. Gereksiz metinler (`LAT:`, `LON:`, zaman damgaları) temizlenir.
2. Veriler `latitude, longitude, heading` sütunlarına ayrılır.
3. Çıktı olarak `log_clean.csv` oluşturulur.

### Temizlenmiş Veri (CSV)

Artık aracın takip edeceği "sanal raylar" hazırdır:

```csv
latitude,longitude,heading
40.789759,29.5094534,227.0
40.789769,29.5094439,227.0

```

---

##  Otonom Sürüş Başlatma (Main)

Harita hazırlandıktan sonra `main.py` çalıştırılarak otonom sürüş başlatılır.

```bash
python main.py

```

### Çalışma Mantığı

1. **Waypoint Yükleme:** `log_clean.csv` dosyasındaki noktalar okunur.
2. **Konum Takibi:** Anlık GPS verisi ile hedef nokta arasındaki açı farkı hesaplanır.
3. **Direksiyon Kontrolü:** Hesaplanan açıya göre `SN{değer}` komutu ile araca direksiyon verisi gönderilir (0-200 arası).

### Özel Filtreler ve Pist Kuralları

Yarışma esnasında GPS sinyalinin kaybolabileceği (tünel) veya özel manevra gerektiren (duraklar) alanlar için `main.py` içinde "Hardcoded" filtreler bulunur.

```python
# Örnek: Tünel/Viraj için manuel müdahale alanı
if 1201 <= idx <= 1401:
    if idx < 1301:
        steering = 60   # Sola kır
    elif idx == 1301:
        steering = 100  # Düzle
    else:
        steering = 140  # Sağa kır

```

### Görselleştirme

Kod çalıştığında `OpenCV` penceresinde aracın konumu ve hedef rotası canlı olarak gösterilir.

## Haritalama ve QGIS Entegrasyonu

Projede verilerin doğruluğunu test etmek, rotayı görselleştirmek ve parkur analizi yapmak için **QGIS** yazılımı kullanılmıştır.

### Neden QGIS Seçtik?

1. **Vektör Veri Desteği:** QGIS, CSV formatındaki nokta verilerini (Lat/Lon) doğrudan harita katmanı olarak içe aktarmamıza ve bunları vektör (nokta, çizgi, poligon) olarak işlememize olanak tanır.
2. **Görsel Doğrulama:** Python ile oluşturduğumuz `log_clean.csv` dosyasındaki noktaların gerçek dünyada nereye denk geldiğini (kaldırıma çıkıp çıkmadığını) uydu görüntüleri üzerinde kontrol etmemizi sağlar.
3. **Hata Ayıklama:** GPS verisinde "sapma" (drift) olan noktaları görsel olarak tespit edip temizlememizi kolaylaştırır.

### Verileri Nasıl Haritaya Ekledik? (Katman Ekleme)

1. **CSV İçe Aktarma:** QGIS menüsünden `Katman > Katman Ekle > Metin Sınırlamalı Katman Ekle (Add Delimited Text Layer)` seçeneği kullanılır.
2. **Ayarlar:**
* **Dosya:** `log_clean.csv` seçilir.
* **X Alanı:** `longitude`
* **Y Alanı:** `latitude`
* **Geometri CRS:** `EPSG:4326 (WGS 84)` seçilir.


3. **Ekle:** Butonuna basıldığında rota noktaları harita üzerine yerleşir.

### Veri Temizleme ve Rota Çizimi

`text-csv.py` ile matematiksel temizlik yapıldıktan sonra QGIS üzerinde son kontroller yapılır:

* **Görsel Kontrol:** Eğer bir nokta pistin çok dışındaysa, o satır CSV dosyasından manuel olarak veya kod içindeki filtrelerle silinir.
* **Rota Çizimi (Noktaları Birleştirme):** Otonom sürüş kodu (main.py), bu noktaları sırasıyla takip ederek sanal bir çizgi oluşturur. QGIS'te ise bu noktalar "Points to Path" aracı ile birleştirilerek aracın izleyeceği **Yörünge (Trajectory)** görselleştirilir. Bu sayede virajların keskinliği önceden analiz edilebilir.

### Sonuç Harita

Aşağıdaki görselde, toplanan GPS verilerinin QGIS üzerinde işlenmiş ve uydu görüntüsü üzerine oturtulmuş hali görülmektedir.
![qgisarita.png](gorseller/QgisHarita.png)

### rota çizme:
nasil çililiyo onu ogretiyouz 
rota csv dosyasi çiktisi ve benzerligi
