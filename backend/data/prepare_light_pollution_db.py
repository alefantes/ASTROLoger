#ASTROLoger/backend/data/prepare_light_pollution_db.py
#!/usr/bin/env python3
"""
Преобразование большого GeoTIFF светового загрязнения в SQLite.
Чтение построчно, без загрузки всего растра в память.
"""

import sqlite3
import sys
import os
import time
import numpy as np
from rasterio import open as rasterio_open
from rasterio.windows import Window

STEP_DEG = 0.025
OUTPUT_DB = "light_pollution.db"

def radiance_to_bortle(radiance):
    if radiance < 0.1: return 1
    elif radiance < 0.2: return 2
    elif radiance < 0.5: return 3
    elif radiance < 1.0: return 4
    elif radiance < 2.0: return 5
    elif radiance < 5.0: return 6
    elif radiance < 10.0: return 7
    elif radiance < 20.0: return 8
    else: return 9

def main():
    if len(sys.argv) < 2:
        print("Использование: python prepare_light_pollution_db.py <path_to_geotiff>")
        sys.exit(1)

    tiff_path = sys.argv[1]
    if not os.path.exists(tiff_path):
        print(f"Файл {tiff_path} не найден")
        sys.exit(1)

    with rasterio_open(tiff_path) as src:
        lon_min, lon_max = src.bounds.left, src.bounds.right
        lat_min, lat_max = src.bounds.bottom, src.bounds.top
        print(f"Границы: lon=[{lon_min:.2f}, {lon_max:.2f}], lat=[{lat_min:.2f}, {lat_max:.2f}]")
        print(f"Размер растра: {src.width} x {src.height}")

        # Сетка, по которой будем сохранять
        lats = np.arange(lat_min, lat_max, STEP_DEG)
        lons = np.arange(lon_min, lon_max, STEP_DEG)
        total_lats = len(lats)
        total_lons = len(lons)
        total_points = total_lats * total_lons
        print(f"Сетка: {total_lats} широт, {total_lons} долгот. Всего {total_points} точек")

        # Преобразуем долготы в индексы столбцов растра (один раз)
        # rowcol возвращает целые индексы для каждой долготы
        lon_indices = []
        for lon in lons:
            col, _ = src.index(lon, lat_min)  # широта временно любая, нужен только col
            lon_indices.append(col)
        lon_indices = np.array(lon_indices)

        conn = sqlite3.connect(OUTPUT_DB)
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS bortle_data")
        cursor.execute("""
            CREATE TABLE bortle_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lat REAL,
                lon REAL,
                bortle INTEGER,
                radiance REAL
            )
        """)
        cursor.execute("CREATE INDEX idx_lat_lon ON bortle_data (lat, lon)")

        total_saved = 0
        start_time = time.time()

        # Идём по всем широтам сетки
        for i, lat in enumerate(lats):
            # Находим строку растра, соответствующую этой широте
            row, _ = src.index(lon_min, lat)  # колонка любая, нужен row
            if row < 0 or row >= src.height:
                continue

            # Читаем одну строку растра (окно высотой 1)
            window = Window(col_off=0, row_off=row, width=src.width, height=1)
            data = src.read(1, window=window)  # массив формы (1, width)
            if data is None or data.size == 0:
                continue

            # Берём значения только для нужных столбцов (долгот)
            # Проверяем, что индексы не выходят за границы
            valid = (lon_indices >= 0) & (lon_indices < src.width)
            cols = lon_indices[valid]
            rad_vals = data[0, cols]  # data[0] потому что высота окна = 1

            # Сохраняем только те точки, где radiance валидный
            for j, rad in enumerate(rad_vals):
                if not np.isnan(rad) and rad >= 0:
                    lon = lons[valid][j]
                    bortle = radiance_to_bortle(rad)
                    cursor.execute(
                        "INSERT INTO bortle_data (lat, lon, bortle, radiance) VALUES (?, ?, ?, ?)",
                        (lat, lon, bortle, float(rad))
                    )
                    total_saved += 1

            if (i + 1) % max(1, total_lats // 20) == 0 or i == total_lats - 1:
                elapsed = time.time() - start_time
                percent = (i + 1) / total_lats * 100
                print(f"Прогресс: {percent:.1f}% ({i+1}/{total_lats}). Сохранено точек: {total_saved}. Прошло: {elapsed:.0f} сек.")
                conn.commit()

        conn.commit()
        cursor.execute("SELECT COUNT(*) FROM bortle_data")
        count = cursor.fetchone()[0]
        print(f"\nГотово! Сохранено {count} точек ({(count/total_points)*100:.1f}%)")
        print(f"Время: {time.time()-start_time:.0f} сек.")
        conn.close()

if __name__ == "__main__":
    main()