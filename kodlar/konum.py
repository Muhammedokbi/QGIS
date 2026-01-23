from pymavlink import mavutil
import time

# MAVLink bağlantısını kur (örnek: seri port üzerinden)
# Seri port ve baudrate'i kendi cihazına göre ayarla
connection = mavutil.mavlink_connection('COM17', baud=57600)

# GPS ve yön açısı değerlerini loglamak için dosya aç
log_file = open('gps_log.txt', 'a')  # 'a' ekleme modu, sürekli ekler

try:
    while True:
        # Mesaj oku
        msg = connection.recv_match(type=['GLOBAL_POSITION_INT', 'VFR_HUD'], blocking=True)
        if not msg:
            continue

        # GLOBAL_POSITION_INT mesajı lat, lon içerir
        if msg.get_type() == 'GLOBAL_POSITION_INT':
            # Enlem, boylam ve altitude
            lat = msg.lat / 1e7    # mikro derece -> derece
            lon = msg.lon / 1e7
            alt = msg.alt / 1000.0 # mm -> metre

            # Timestamp al (Unix zamanı)
            timestamp = time.time()

            # Log satırı yaz
            log_line = f"{timestamp:.2f}, LAT: {lat:.7f}, LON: {lon:.7f}, ALT: {alt:.2f}m\n"
            print(log_line.strip())
            log_file.write(log_line)
            log_file.flush()

        # Yön açısı (heading) için genelde VFR_HUD mesajı kullanılır
        # VFR_HUD.heading 0-360 arası derece olarak gelir
        elif msg.get_type() == 'VFR_HUD':
            heading = msg.heading  # derece

            # Timestamp al
            timestamp = time.time()

            # Log satırı yaz
            log_line = f"{timestamp:.2f}, HEADING: {heading:.2f}°\n"
            print(log_line.strip())
            log_file.write(log_line)
            log_file.flush()

except KeyboardInterrupt:
    print("Program durduruldu.")
finally:
    log_file.close()
