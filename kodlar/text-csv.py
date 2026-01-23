import csv
from qgis.core import (
    QgsApplication, QgsVectorLayer, QgsFields, QgsField, QgsPointXY,
    QgsGeometry, QgsFeature, QgsCoordinateReferenceSystem,
    QgsVectorFileWriter, QgsWkbTypes
)
from PyQt5.QtCore import QVariant

def csv_to_gpkg(csv_path, gpkg_path, layer_name="konumlar"):
    # QGIS'i başlat
    qgs = QgsApplication([], False)
    qgs.initQgis()

    # Alanları tanımla
    fields = QgsFields()
    fields.append(QgsField("latitude", QVariant.Double))
    fields.append(QgsField("longitude", QVariant.Double))
    fields.append(QgsField("heading", QVariant.Double))

    # Koordinat sistemi
    crs = QgsCoordinateReferenceSystem("EPSG:4326")

    # GeoPackage yazıcıyı oluştur
    writer = QgsVectorFileWriter.create(
        f"{gpkg_path}|layername={layer_name}",
        fields,
        QgsWkbTypes.Point,
        crs,
        "UTF-8",
        "GPKG"
    )

    if writer.hasError() != QgsVectorFileWriter.NoError:
        print(f"[ERROR] GeoPackage yazılamadı: {writer.errorMessage()}")
        return

    # CSV'yi oku ve noktaları ekle
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            lat = float(row["latitude"])
            lon = float(row["longitude"])
            heading = float(row["heading"])

            point = QgsPointXY(lon, lat)
            feature = QgsFeature()
            feature.setGeometry(QgsGeometry.fromPointXY(point))
            feature.setAttributes([lat, lon, heading])
            writer.addFeature(feature)

    del writer
    qgs.exitQgis()

    print(f"[✅] GPKG dosyası oluşturuldu: {gpkg_path}")

# Örnek kullanım
if __name__ == "__main__":
    csv_to_gpkg("log_clean.csv", "log_clean.gpkg")
