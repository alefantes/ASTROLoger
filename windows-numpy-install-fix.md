# Как исправить падение установки numpy на Windows

Самый простой и надежный вариант: не использовать Python 3.14.3 для текущего lock-файла, а поставить Python 3.13.12 x64.

В текущих Windows-скриптах проекта ожидается именно эта версия:

```bat
set "PYTHON_VERSION=3.13.12"
```

Причина проблемы: в `backend\requirements.lock.txt` закреплен `numpy==2.1.3`. Для этой версии `numpy` есть готовые Windows wheels для Python 3.10, 3.11, 3.12 и 3.13, но нет готового wheel для Python 3.14. Поэтому на Python 3.14 pip может попытаться собрать `numpy` из исходников, а на Windows это часто падает без компиляторов и Build Tools.

## Рекомендуемый фикс

На Windows нужно пересоздать проектное окружение на Python 3.13 x64:

```bat
py -3.13 -m venv venv
venv\Scripts\python.exe -m pip install --upgrade pip
scripts\win\install_release_windows_deps.bat
```

Зависимости лучше не ставить напрямую так:

```bat
pip install -r backend\requirements.lock.txt
```

Потому что в общем lock-файле есть `uvloop`, а он не поддерживается на Windows. Скрипт `scripts\win\install_release_windows_deps.bat` сам делает Windows-совместимый requirements без `uvloop`.

## Если хочется оставить Python 3.14.3

Тогда нужно обновлять зависимости проекта:

- поднять `numpy==2.1.3` до версии, где есть wheel для Python 3.14;
- проверить совместимость `rasterio`, `astropy`, `pillow`, `pyerfa` и других бинарных пакетов;
- обновить `backend\requirements.lock.txt`;
- поменять в Windows-скриптах `PYTHON_VERSION=3.13.12` на `3.14.3`;
- обновить оба notice-файла лицензий: `Licenses\THIRD_PARTY_NOTICES.md` и `Licenses\THIRD_PARTY_NOTICES_RU.md`.

Итого: короткий путь - Python 3.13.12 x64 и пересоздание `venv`. Путь с Python 3.14.3 требует обновления lock-файла и проверки всех бинарных зависимостей.
