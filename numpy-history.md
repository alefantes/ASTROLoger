# История добавления numpy

`numpy` впервые добавили 26 апреля 2026 в 20:16:17 +0300.

Коммит:

```text
2375c82 working light polution map
```

В этом коммите в тогдашний файл `backend/requirements.txt` добавили:

```text
numpy==2.1.3
rasterio==1.4.3
global-land-mask==1.0.0
```

Основная причина добавления была карта засветки. В том же коммите был значительно переписан файл:

```text
backend/app/services/light_pollution_service.py
```

Там `numpy` используется для обработки raster/tile данных: массивов, `np.nan`, `np.float32`, масок, процентилей, RGBA-тайлов и других операций над данными карты.

Дальше история такая:

- 14 августа 2026, коммит `6f8659f venv`: создали `backend/requirements.lock.txt`, и `numpy==2.1.3` попал туда как закрепленная зависимость.
- 18 августа 2026, коммит `905a230 licensing`: `backend/requirements.txt` переименовали в `backend/requirements_old.txt`.
- 3 сентября 2026, коммит `e163a3d fix prod bundle`: добавили PyInstaller hook для `astropy`, где отдельно подтягивается metadata для `numpy`.

Итого: `numpy` пришел не из релизной сборки, а из функционала карты засветки. Сейчас он также используется в FITS-превью/сервисе и в light pollution сервисе.
