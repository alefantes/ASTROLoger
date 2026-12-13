#ASTROLoger/backend/data/check_db.py
import sqlite3

conn = sqlite3.connect("light_pollution.db")
cursor = conn.cursor()

# Общее количество
cursor.execute("SELECT COUNT(*) FROM bortle_data")
print(f"Всего точек: {cursor.fetchone()[0]}")

# Первые 5 записей
cursor.execute("SELECT lat, lon, bortle, radiance FROM bortle_data LIMIT 5")
print("\nПример данных:")
for lat, lon, bortle, rad in cursor.fetchall():
    print(f"lat={lat:.2f}, lon={lon:.2f}, bortle={bortle}, radiance={rad:.4f}")

# Статистика по уровням Bortle
cursor.execute("SELECT bortle, COUNT(*) FROM bortle_data GROUP BY bortle ORDER BY bortle")
print("\nРаспределение по шкале Bortle:")
for bortle, cnt in cursor.fetchall():
    print(f"  Bortle {bortle}: {cnt} точек")

conn.close()