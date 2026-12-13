#ASTROLoger/backend/app/utils/moon_phase.py
import ephem
from datetime import datetime, timezone
from typing import Dict, Any, Union

def get_moon_phase(date: Union[datetime, str]) -> Dict[str, Any]:
    # Если date — строка, преобразуем в datetime
    if isinstance(date, str):
        # Заменяем 'T' на пробел и отбрасываем микросекунды, если есть
        date_str = date.replace('T', ' ').split('.')[0]
        # Парсим в datetime (ожидаемый формат: "YYYY-MM-DD HH:MM:SS")
        date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    
    # Приводим к UTC (ephem работает с UTC)
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    else:
        date = date.astimezone(timezone.utc)
    
    observer = ephem.Observer()
    observer.lat = '0.0'
    observer.lon = '0.0'
    observer.date = date.strftime('%Y/%m/%d %H:%M:%S')
    
    moon = ephem.Moon(observer)
    sun = ephem.Sun(observer)
    sun.compute(observer)
    moon.compute(observer)
    
    illumination = moon.moon_phase
    elong = moon.elong / ephem.degree
    
    if illumination < 0.03:
        phase_key = "new_moon"
    elif illumination < 0.25:
        phase_key = "waxing_crescent" if elong < 90 else "waning_crescent"
    elif illumination < 0.47:
        phase_key = "first_quarter" if elong < 180 else "last_quarter"
    elif illumination < 0.53:
        phase_key = "full_moon"
    else:
        phase_key = "waxing_gibbous" if elong < 180 else "waning_gibbous"
    
    return {
        "phase_key": phase_key,
        "illumination": round(illumination, 3),
        "phase_angle": round(elong, 1)
    }