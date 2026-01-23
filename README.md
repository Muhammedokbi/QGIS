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
kulanilan kutubahaneler:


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

### neden qgis sectik:
QGIS haritaları raster veya vektör katmanlarının oluşmasına olanak verir. Vektör verileri ya nokta, çizgi ya da poligon-özellikli saklanır

### nasil verileri koyduk:
katman > falan

### verileri nasil tamizledik:

### sonuç harita:
gorsellerden harita 
![qgisarita.png](gorseller/QgisHarita.png)

### rota çizme:
nasil çililiyo onu ogretiyouz 
rota csv dosyasi çiktisi ve benzerligi