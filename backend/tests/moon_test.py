#ASTROLoger/backend/tests/moon_test.py
from app.utils.moon_phase import get_moon_phase
from datetime import datetime

print(get_moon_phase(datetime(2026, 5, 21, 14, 3, 0)))