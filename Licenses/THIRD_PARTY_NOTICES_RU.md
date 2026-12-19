# Уведомления о сторонних материалах

Последняя проверка: 2026-07-30

Публичная лицензия ASTROLoger применяется только к оригинальным материалам проекта, принадлежащим или контролируемым владельцем проекта ASTROLoger. Стороннее программное обеспечение, данные, каталоги, сгенерированные изображения, загруженные файлы и vendor-ресурсы остаются под своими собственными лицензиями и уведомлениями.

Если этот репозиторий включает сторонние данные по лицензии Creative Commons, публичная source-available лицензия ASTROLoger не заменяет такую стороннюю лицензию. Эти файлы данных остаются доступными по лицензии, указанной для источника данных.

Стороннее программное обеспечение, плагины, данные, API, поставщики тайлов, сетевые ресурсы,
и внешние сервисы регулируются соответствующими лицензиями, условиями,
уведомлениями и политиками. Все применимые права третьих сторон, ограничения,
требования атрибуции и условия сервисов должны соблюдаться. Любые сторонние
гарантии, обязательства или ответственность существуют только как указано в применимых
сторонних условиях или как требуется законом. В максимально разрешенной
применимым законом степени Alefantes не принимает их на себя и не контролирует,
не гарантирует, не поддерживает и не принимает ответственность за стороннее
содержимое, работу, доступность, точность, безопасность, совместимость, законность,
дефекты, сбои, изменения, прекращение работы, потерю данных, перерыв сервиса
или иной возникший убыток либо ущерб. Их использование осуществляется на собственный риск пользователя.

Этот файл уведомлений является чек-листом атрибуции и релиза. Он не является юридической консультацией.

## Открытые блокеры релиза

Проверка сторонних материалов не завершена, пока любой пункт ниже остается
нерешенным. Перед публичным source- или binary-релизом подтвердите применимые
права и обязательные уведомления либо удалите затронутый материал:

- источник, статус авторских прав и лицензия файлов и
  записей каталога Messier;
- доступность и текущие условия публичного tile-сервиса OpenFreeMap для
  развертывания;
- точный продукт EOG/VIIRS и условия, если raster засветки или производный
  материал распространяется; и
- тексты лицензий и уведомления для точных транзитивных наборов зависимостей Python и JavaScript,
  включенных в любой бинарный дистрибутив.

## Лицензия проекта

- Проект: ASTROLoger
- Владелец / правообладатель: Alefantes
- Идентичность автора проекта: Alefantes
- Публичная лицензия для оригинального кода проекта и оригинальных материалов проекта: ASTROLoger Personal Noncommercial Source-Available License 1.4
- Обязательные уведомления: см. `NOTICE_RU`
- Источник: https://github.com/alefantes/ASTROLoger

## AI-инструменты, использованные при разработке

При разработке ASTROLoger использовался ChatGPT от OpenAI как внешний
AI-помощник. ChatGPT не включается в поставку ASTROLoger, не является runtime
зависимостью и регулируется применимыми условиями и политиками OpenAI:

- Сервис / инструмент: ChatGPT от OpenAI
- Использование в проекте: помощь при разработке, черновиках, ревью и
  реализации с проверкой человеком
- Условия использования: https://openai.com/policies/terms-of-use/
- Условия сервиса / продуктовые условия: https://openai.com/policies/service-terms/

Условия использования OpenAI указывают, что пользователи отвечают за content и
должны оценивать output на точность и пригодность перед использованием или
публикацией. Лицензия проекта ASTROLoger и уведомления о сторонних материалах
остаются отдельными от условий сервисов OpenAI.

Публичная лицензия проекта разрешает только бесплатное личное, частное, домашнее или
любительское некоммерческое использование физическим лицом. Она не предоставляет лицензию
компании, организации, учреждению, государственному органу или иному юридическому лицу,
и не разрешает Коммерческое использование. Эти ограничения применяются только к оригинальным
материалам ASTROLoger. Сторонние элементы остаются регулируемыми своими собственными
лицензиями, как задокументировано ниже.

## Зависимости Python

Прямые runtime-зависимости Python перечислены в `backend/requirements.lock.txt`.
Dev-only зависимости Python перечислены в `backend/dev-requirements.lock.txt`.

| Пакет | Версия в requirements | Идентификатор лицензии | Источник |
| --- | ---: | --- | --- |
| affine | 2.4.0 | BSD-3-Clause | https://github.com/rasterio/affine |
| alembic | 1.18.4 | MIT | https://alembic.sqlalchemy.org |
| annotated-types | 0.8.0 | MIT | https://github.com/annotated-types/annotated-types |
| anyio | 4.14.2 | MIT | https://github.com/agronholm/anyio |
| astropy | 7.1.1 | BSD-3-Clause | https://www.astropy.org |
| astropy-iers-data | 0.2026.8.31.0.57.9 | BSD-3-Clause | https://github.com/astropy/astropy-iers-data |
| attrs | 26.1.0 | MIT | https://github.com/python-attrs/attrs |
| certifi | 2026.7.22 | MPL-2.0 | https://github.com/certifi/python-certifi |
| click | 8.4.2 | BSD-3-Clause | https://github.com/pallets/click |
| click-plugins | 1.1.1.2 | BSD-3-Clause | https://github.com/click-contrib/click-plugins |
| cligj | 0.7.2 | BSD-3-Clause | https://github.com/mapbox/cligj |
| ephem | 4.2.1 | MIT | https://rhodesmill.org/pyephem/ |
| fastapi | 0.115.6 | MIT | https://github.com/fastapi/fastapi |
| global-land-mask | 1.0.0 | MIT | https://github.com/toddkarin/global-land-mask |
| h11 | 0.16.0 | MIT | https://github.com/python-hyper/h11 |
| httpcore | 1.0.9 | BSD-3-Clause | https://github.com/encode/httpcore |
| httptools | 0.8.0 | MIT | https://github.com/MagicStack/httptools |
| httpx | 0.28.1 | BSD-3-Clause | https://github.com/encode/httpx |
| idna | 3.18 | BSD-3-Clause | https://github.com/kjd/idna |
| Mako | 1.4.1 | MIT | https://www.makotemplates.org/ |
| MarkupSafe | 3.0.3 | BSD-3-Clause | https://github.com/pallets/markupsafe |
| matplotlib | 3.10.8 | [Лицензия Matplotlib (на основе PSF)](https://matplotlib.org/3.10.8/project/license.html) и уведомления включенных сторонних компонентов | https://matplotlib.org |
| numpy | 2.1.3 | BSD-3-Clause and bundled third-party notices | https://numpy.org |
| packaging | 26.3 | Apache-2.0 OR BSD-2-Clause | https://github.com/pypa/packaging |
| pillow | 10.4.0 | MIT-CMU | https://python-pillow.org |
| pydantic | 2.10.4 | MIT | https://github.com/pydantic/pydantic |
| pydantic_core | 2.27.2 | MIT | https://github.com/pydantic/pydantic-core |
| pyparsing | 3.3.2 | MIT | https://github.com/pyparsing/pyparsing |
| pyerfa | 2.0.1.5 | BSD-3-Clause | https://github.com/liberfa/pyerfa |
| pytest | 9.1.1 | MIT | https://github.com/pytest-dev/pytest |
| python-dotenv | 1.2.2 | BSD-3-Clause | https://github.com/theskumar/python-dotenv |
| python-multipart | 0.0.20 | Apache-2.0 | https://github.com/Kludex/python-multipart |
| PyYAML | 6.0.3 | MIT | https://pyyaml.org/ |
| rasterio | 1.4.3 | BSD-3-Clause | https://github.com/rasterio/rasterio |
| SQLAlchemy | 2.0.36 | MIT | https://www.sqlalchemy.org |
| starlette | 0.41.3 | BSD-3-Clause | https://github.com/encode/starlette |
| typing_extensions | 4.16.0 | PSF-2.0 | https://github.com/python/typing_extensions |
| uvicorn | 0.34.0 | BSD-3-Clause | https://github.com/encode/uvicorn |
| uvloop | 0.22.1 | MIT | https://github.com/MagicStack/uvloop |
| watchfiles | 1.2.0 | MIT | https://github.com/samuelcolvin/watchfiles |
| websockets | 17.0.1 | BSD-3-Clause | https://github.com/python-websockets/websockets |

Примечание к релизу: создайте lock зависимостей или SBOM перед публичными бинарными релизами и включите лицензии транзитивных Python-зависимостей по мере распространения.

## Зависимости JavaScript

Прямые зависимости JavaScript перечислены в `frontend/package.json`; полное разрешенное дерево зависимостей находится в `frontend/package-lock.json`.

| Пакет | Диапазон версий | Идентификатор лицензии | Источник |
| --- | --- | --- | --- |
| @fullcalendar/core | ^6.1.20 | MIT | https://github.com/fullcalendar/fullcalendar |
| @fullcalendar/daygrid | ^6.1.20 | MIT | https://github.com/fullcalendar/fullcalendar |
| @fullcalendar/interaction | ^6.1.20 | MIT | https://github.com/fullcalendar/fullcalendar |
| @fullcalendar/timegrid | ^6.1.20 | MIT | https://github.com/fullcalendar/fullcalendar |
| @fullcalendar/vue3 | ^6.1.20 | MIT | https://github.com/fullcalendar/fullcalendar |
| @maplibre/maplibre-gl-leaflet | ^0.1.4 | ISC | https://github.com/maplibre/maplibre-gl-leaflet |
| @mdi/font | 7.2.96 | Apache-2.0 | https://github.com/Templarian/MaterialDesign-Webfont |
| @vue-leaflet/vue-leaflet | ^0.10.1 | MIT | https://github.com/vue-leaflet/vue-leaflet |
| @vueup/vue-quill | ^1.2.0 | MIT | https://github.com/vueup/vue-quill |
| axios | ^1.6.2 | MIT | https://github.com/axios/axios |
| dompurify | ^3.4.0 | MPL-2.0 OR Apache-2.0 | https://github.com/cure53/DOMPurify |
| leaflet | ^1.9.4 | BSD-2-Clause | https://github.com/Leaflet/Leaflet |
| localforage | ^1.10.0 | Apache-2.0 | https://github.com/localForage/localForage |
| maplibre-gl | ^6.4.1 | BSD-3-Clause | https://github.com/maplibre/maplibre-gl-js |
| pinia | ^2.1.7 | MIT | https://github.com/vuejs/pinia |
| vue | ^3.3.8 | MIT | https://github.com/vuejs/core |
| vue-i18n | ^9.14.5 | MIT | https://github.com/intlify/vue-i18n |
| vue-router | ^4.2.5 | MIT | https://github.com/vuejs/router |
| vuetify | ^3.4.0 | MIT | https://github.com/vuetifyjs/vuetify |
| @vitejs/plugin-vue | ^6.0.8 | MIT | https://github.com/vitejs/vite-plugin-vue |
| vite | ^8.2.1 | MIT | https://github.com/vitejs/vite |

<!-- BEGIN GENERATED NPM INVENTORY -->
### Точный инвентарь npm из lock-файла

Сгенерировано из `frontend/package-lock.json`. Инвентарь включает прямые,
транзитивные, dev-, опциональные платформенные и вложенные записи пакетов.
Не редактируйте таблицу вручную; выполните `npm run notices:update` в `frontend/`.

| Пакет | Зафиксированная версия | Идентификатор лицензии |
| --- | ---: | --- |
| @babel/helper-string-parser | 7.27.1 | MIT |
| @babel/helper-validator-identifier | 7.28.5 | MIT |
| @babel/parser | 7.29.2 | MIT |
| @babel/types | 7.29.0 | MIT |
| @fullcalendar/core | 6.1.20 | MIT |
| @fullcalendar/daygrid | 6.1.20 | MIT |
| @fullcalendar/interaction | 6.1.20 | MIT |
| @fullcalendar/timegrid | 6.1.20 | MIT |
| @fullcalendar/vue3 | 6.1.20 | MIT |
| @intlify/core-base | 9.14.5 | MIT |
| @intlify/message-compiler | 9.14.5 | MIT |
| @intlify/shared | 9.14.5 | MIT |
| @jridgewell/sourcemap-codec | 1.5.5 | MIT |
| @mapbox/jsonlint-lines-primitives | 2.0.3 | MIT |
| @mapbox/point-geometry | 1.1.0 | ISC |
| @mapbox/tiny-sdf | 2.2.0 | BSD-2-Clause |
| @mapbox/unitbezier | 1.0.0 | BSD-2-Clause |
| @mapbox/vector-tile | 3.0.0 | BSD-3-Clause |
| @maplibre/geojson-vt | 6.1.1 | ISC |
| @maplibre/maplibre-gl-leaflet | 0.1.4 | ISC |
| @maplibre/maplibre-gl-style-spec | 26.2.1 | ISC |
| @maplibre/mlt | 1.2.0 | (MIT OR Apache-2.0) |
| @maplibre/vt-pbf | 4.3.2 | MIT |
| @mdi/font | 7.2.96 | Apache-2.0 |
| @oxc-project/types | 0.144.0 | MIT |
| @rolldown/binding-android-arm64 | 1.2.4 | MIT |
| @rolldown/binding-darwin-arm64 | 1.2.4 | MIT |
| @rolldown/binding-darwin-x64 | 1.2.4 | MIT |
| @rolldown/binding-freebsd-x64 | 1.2.4 | MIT |
| @rolldown/binding-linux-arm-gnueabihf | 1.2.4 | MIT |
| @rolldown/binding-linux-arm64-gnu | 1.2.4 | MIT |
| @rolldown/binding-linux-arm64-musl | 1.2.4 | MIT |
| @rolldown/binding-linux-ppc64-gnu | 1.2.4 | MIT |
| @rolldown/binding-linux-s390x-gnu | 1.2.4 | MIT |
| @rolldown/binding-linux-x64-gnu | 1.2.4 | MIT |
| @rolldown/binding-linux-x64-musl | 1.2.4 | MIT |
| @rolldown/binding-openharmony-arm64 | 1.2.4 | MIT |
| @rolldown/binding-win32-arm64-msvc | 1.2.4 | MIT |
| @rolldown/binding-win32-x64-msvc | 1.2.4 | MIT |
| @rolldown/pluginutils | 1.0.1 | MIT |
| @types/geojson | 7946.0.16 | MIT |
| @types/leaflet | 1.9.22 | MIT |
| @types/trusted-types | 2.0.7 | MIT |
| @vitejs/plugin-vue | 6.0.8 | MIT |
| @vue-leaflet/vue-leaflet | 0.10.1 | MIT |
| @vue/compiler-core | 3.5.32 | MIT |
| @vue/compiler-dom | 3.5.32 | MIT |
| @vue/compiler-sfc | 3.5.32 | MIT |
| @vue/compiler-ssr | 3.5.32 | MIT |
| @vue/devtools-api | 6.6.4 | MIT |
| @vue/reactivity | 3.5.32 | MIT |
| @vue/runtime-core | 3.5.32 | MIT |
| @vue/runtime-dom | 3.5.32 | MIT |
| @vue/server-renderer | 3.5.32 | MIT |
| @vue/shared | 3.5.32 | MIT |
| @vueup/vue-quill | 1.5.5 | MIT |
| agent-base | 6.0.2 | MIT |
| asynckit | 0.4.0 | MIT |
| axios | 1.19.0 | MIT |
| call-bind-apply-helpers | 1.0.2 | MIT |
| combined-stream | 1.0.8 | MIT |
| csstype | 3.2.3 | MIT |
| debug | 4.4.3 | MIT |
| delayed-stream | 1.0.0 | MIT |
| detect-libc | 2.1.2 | Apache-2.0 |
| dompurify | 3.4.13 | (MPL-2.0 OR Apache-2.0) |
| dunder-proto | 1.0.1 | MIT |
| earcut | 3.2.3 | ISC |
| entities | 7.0.1 | BSD-2-Clause |
| es-define-property | 1.0.1 | MIT |
| es-errors | 1.3.0 | MIT |
| es-object-atoms | 1.1.2 | MIT |
| es-set-tostringtag | 2.1.0 | MIT |
| estree-walker | 2.0.2 | MIT |
| eventemitter3 | 5.0.4 | MIT |
| fast-diff | 1.3.0 | Apache-2.0 |
| fdir | 6.5.0 | MIT |
| follow-redirects | 1.16.0 | MIT |
| form-data | 4.0.6 | MIT |
| fsevents | 2.3.3 | MIT |
| function-bind | 1.1.2 | MIT |
| get-intrinsic | 1.3.0 | MIT |
| get-proto | 1.0.1 | MIT |
| gl-matrix | 3.4.4 | MIT |
| gopd | 1.2.0 | MIT |
| has-symbols | 1.1.0 | MIT |
| has-tostringtag | 1.0.2 | MIT |
| hasown | 2.0.4 | MIT |
| https-proxy-agent | 5.0.1 | MIT |
| immediate | 3.0.6 | MIT |
| json-stringify-pretty-compact | 4.0.0 | MIT |
| kdbush | 4.1.0 | ISC |
| leaflet | 1.9.4 | BSD-2-Clause |
| lie | 3.1.1 | MIT |
| lightningcss | 1.33.0 | MPL-2.0 |
| lightningcss-android-arm64 | 1.33.0 | MPL-2.0 |
| lightningcss-darwin-arm64 | 1.33.0 | MPL-2.0 |
| lightningcss-darwin-x64 | 1.33.0 | MPL-2.0 |
| lightningcss-freebsd-x64 | 1.33.0 | MPL-2.0 |
| lightningcss-linux-arm-gnueabihf | 1.33.0 | MPL-2.0 |
| lightningcss-linux-arm64-gnu | 1.33.0 | MPL-2.0 |
| lightningcss-linux-arm64-musl | 1.33.0 | MPL-2.0 |
| lightningcss-linux-x64-gnu | 1.33.0 | MPL-2.0 |
| lightningcss-linux-x64-musl | 1.33.0 | MPL-2.0 |
| lightningcss-win32-arm64-msvc | 1.33.0 | MPL-2.0 |
| lightningcss-win32-x64-msvc | 1.33.0 | MPL-2.0 |
| localforage | 1.10.0 | Apache-2.0 |
| lodash-es | 4.18.1 | MIT |
| lodash.clonedeep | 4.5.0 | MIT |
| lodash.isequal | 4.5.0 | MIT |
| magic-string | 0.30.21 | MIT |
| maplibre-gl | 6.4.1 | BSD-3-Clause |
| math-intrinsics | 1.1.0 | MIT |
| mime-db | 1.52.0 | MIT |
| mime-types | 2.1.35 | MIT |
| minimist | 1.2.8 | MIT |
| ms | 2.1.3 | MIT |
| murmurhash-js | 1.0.0 | MIT |
| nanoid | 3.3.18 | MIT |
| parchment | 3.0.0 | BSD-3-Clause |
| pbf | 5.1.2 | BSD-3-Clause |
| picocolors | 1.1.1 | ISC |
| picomatch | 4.0.5 | MIT |
| pinia | 2.3.1 | MIT |
| postcss | 8.5.26 | MIT |
| potpack | 2.1.0 | ISC |
| preact | 10.12.1 | MIT |
| protocol-buffers-schema | 3.6.1 | MIT |
| proxy-from-env | 2.1.0 | MIT |
| quickselect | 3.0.0 | ISC |
| quill | 2.0.2 | BSD-3-Clause |
| quill-delta | 5.1.0 | MIT |
| resolve-protobuf-schema | 2.1.0 | MIT |
| rolldown | 1.2.4 | MIT |
| source-map-js | 1.2.1 | BSD-3-Clause |
| tinyglobby | 0.2.17 | MIT |
| tinyqueue | 3.0.0 | ISC |
| vite | 8.2.1 | MIT |
| vue | 3.5.32 | MIT |
| vue-demi | 0.14.10 | MIT |
| vue-i18n | 9.14.5 | MIT |
| vue-router | 4.6.4 | MIT |
| vuetify | 3.12.5 | MIT |
<!-- END GENERATED NPM INVENTORY -->

Примечание к релизу: сохраняйте файлы лицензий npm-пакетов при распространении собранного приложения либо создавайте объединенный файл npm-уведомлений во время релиза.

## Сервис прогнозов погоды Open-Meteo

Плагин погоды во время работы запрашивает текущие условия и прогнозы по адресу
`https://api.open-meteo.com/v1/forecast`. Данные прогнозов не включаются в
дистрибутив ASTROLoger.

- Поставщик: Open-Meteo
- Сервис и атрибуция: https://open-meteo.com/
- Лицензия данных и требования атрибуции: https://open-meteo.com/en/license
- Условия бесплатного API: https://open-meteo.com/en/terms
- Лицензия данных API: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Текст лицензии: https://creativecommons.org/licenses/by/4.0/

Бесплатный API предназначен для некоммерческого использования. Open-Meteo
требует видимую ссылку на свой сайт рядом с отображаемыми данными о погоде.
Плагин показывает эту атрибуцию и рассчитывает на основе полученных значений
собственную оценку условий для астрофотографии. Коммерческое использование API
требует отдельных условий сервиса. Серверный код Open-Meteo не включается в
дистрибутив ASTROLoger.

## Basemap OpenFreeMap и OpenStreetMap

`frontend/src/views/LightPollutionMap.vue` загружает vector styles OpenFreeMap
из `tiles.openfreemap.org`.

- Поставщик basemap и картографии: OpenFreeMap
- Информация и quick start OpenFreeMap: https://openfreemap.org/
- Условия сервиса OpenFreeMap: https://openfreemap.org/tos/
- Исходный код и сведения о лицензиях OpenFreeMap: https://github.com/hyperknot/openfreemap
- Стек styles и tile data: OpenMapTiles, OpenStreetMap и связанные style assets
- Лицензия design OpenMapTiles (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/
- Данные basemap: участники OpenStreetMap через OpenMapTiles/OpenFreeMap
- Авторские права и лицензия OpenStreetMap: https://www.openstreetmap.org/copyright
- Атрибуция OpenMapTiles: https://openmaptiles.org/
- Обязательная видимая атрибуция: `OpenFreeMap © OpenMapTiles Data from OpenStreetMap`

OpenFreeMap указывает, что MapLibre автоматически добавляет атрибуцию для его
styles. При использовании другого map-клиента, печатных материалов или видео
сохраняйте видимую атрибуцию OpenFreeMap/OpenMapTiles/OpenStreetMap. Публичный
сервис OpenFreeMap предоставляется as-is и может измениться или быть прекращен
по текущим условиям; лицензия ASTROLoger не гарантирует доступность этого
сервиса.

## Включенные файлы D3-Celestial

Включенные файлы:

- `frontend/public/vendor/celestial/celestial.min.js`
- `frontend/public/vendor/celestial/celestial.css`
- `frontend/public/vendor/celestial/data/*.json`
- `frontend/public/vendor/celestial/lib/d3.min.js`
- `frontend/public/vendor/celestial/lib/d3.geo.projection.min.js`
- `frontend/public/vendor/celestial/LICENSE`
- `frontend/public/vendor/celestial/lib/LICENSE-D3.txt`
- `frontend/public/vendor/celestial/lib/LICENSE-D3-GEO-PROJECTION.txt`
- `assets/map.html`

Атрибуция:

- D3-Celestial от Olaf Frohn
- Источник: https://github.com/ofrohn/d3-celestial
- Метаданные пакета/лицензии: https://www.npmjs.com/package/d3-celestial
- Лицензия: BSD-3-Clause
- Полный текст лицензии: `frontend/public/vendor/celestial/LICENSE`
- Уведомления включенных файлов содержат copyright notices для Olaf Frohn.

Дополнительные включенные библиотеки:

- D3.js от Mike Bostock и contributors.
  - Источник: https://github.com/d3/d3
  - Лицензия для включенного файла эпохи D3 v3: BSD-style license, опубликованная с релизами D3 v3.
  - Полный текст лицензии: `frontend/public/vendor/celestial/lib/LICENSE-D3.txt`
- d3-geo-projection от Mike Bostock и Jason Davies.
  - Источник: https://github.com/d3/d3-geo-projection
  - Лицензия для файлов эпохи v0.x/v1.x: BSD-3-Clause.
  - Полный текст лицензии: `frontend/public/vendor/celestial/lib/LICENSE-D3-GEO-PROJECTION.txt`

Происхождение данных для файлов данных D3-Celestial перечислено проектом D3-Celestial и включает XHIP, каталоги VizieR, данные Saguaro Astronomy Club, данные созвездий IAU, границы созвездий Davenhall/Leggett, контуры Млечного Пути Jose R. Vieira, данные Messier SEDS, приближенные элементы планет NASA/JPL, данные sky-culture Stellarium и другие источники, задокументированные upstream. Храните эти включенные файлы данных вместе с атрибуцией D3-Celestial.

## Данные каталогов

### OpenNGC

Файлы:

- `object_catalogs/ngc_catalog_NGC.csv`
- `object_catalogs/ic_catalog_IC.csv`
- локальное уведомление рядом с файлами: `object_catalogs/README.md`
- записи NGC/IC, импортированные в `backend/astrologer.db`

Атрибуция:

- OpenNGC от Mattia Verga
- Источник: https://github.com/mattiaverga/OpenNGC
- Страница VO service/citation: https://dc.g-vo.org/openngc/q/web/howtocite
- Лицензия: Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA-4.0)
- URL лицензии: https://creativecommons.org/licenses/by-sa/4.0/

Изменения в ASTROLoger:

- Исходный CSV OpenNGC был преобразован в упрощенные CSV-файлы каталога ASTROLoger.
- Некоторые записи импортированы в `backend/astrologer.db`.

Работа с лицензией:

- Эти файлы данных каталога и записи базы данных остаются под CC-BY-SA-4.0.
- Любые распространяемые измененные или адаптированные данные OpenNGC должны сохранять атрибуцию, ссылку на лицензию, указание изменений и соблюдать ShareAlike.
- Публичная source-available лицензия ASTROLoger не накладывает дополнительных ограничений на повторное использование самих данных OpenNGC по CC-BY-SA-4.0.


## Данные Light Pollution / VIIRS

Локальный файл:

- `backend/data/lightpollution.tif`

Статус репозитория:

- Файл игнорируется `.gitignore` (`*.tif`) и не отслеживается git.
- Локальные метаданные определяют document name как `./VNL_npp_2025_global_vcmslcfg_v2_c202604011200.median_masked.dat.tif`.

Атрибуция:

- Семейство продуктов: VIIRS Nighttime Lights (VNL)
- Поставщик: Earth Observation Group (EOG), Payne Institute for Public Policy, Colorado School of Mines
- Страница продукта: https://eogdata.mines.edu/products/vnl/
- Документ лицензии: https://eogdata.mines.edu/files/EOG_products_CC_License.pdf
- Лицензия: Creative Commons Attribution 4.0 International (CC-BY-4.0) для многих продуктов EOG VNL, включая VIIRS Nighttime Lights, как описано EOG.

Обязательная атрибуция для продуктов, созданных с использованием данных EOG:

- Полное уведомление: `This product was made utilizing VIIRS Nighttime Lights (VNL) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines.`
- Краткая credit line для малых изображений: `Source: EOG, Colorado School of Mines.`

Цитирование, рекомендованное EOG для Annual VNL V2:

- C. D. Elvidge, M. Zhizhin, T. Ghosh, F.-C. Hsu, and J. Taneja, "Annual time series of global VIIRS nighttime lights derived from monthly averages: 2012 to 2019", Remote Sensing, 2021, 13(5), 922, doi:10.3390/rs13050922.

Изменения, сделанные ASTROLoger:

- Загруженный GeoTIFF EOG может быть локально переименован в `backend/data/lightpollution.tif`.
- ASTROLoger сэмплирует, репроецирует, маскирует и преобразует значения raster в оценки Bortle и прозрачные PNG map tiles для отображения.
- Оригинальный GeoTIFF не отслеживается git и не включается в source-релизы, если не распространяется отдельно.

Работа при релизе:

- Если `backend/data/lightpollution.tif` распространяется с binaries или releases, включите атрибуцию EOG и ссылку на лицензию CC-BY-4.0.
- Если ASTROLoger генерирует Bortle tiles, screenshots, maps или derived displays из этого raster, включите уведомление EOG или краткий credit в UI или сопроводительной документации.
- Подтвердите точный продукт/версию EOG перед релизом, потому что локальный файл не отслеживается и может быть заменен вне git.

## Сервисы изображений SkyView, TESS и Mellinger

ASTROLoger проксирует изображения SkyView через `backend/app/api/v1/catalog.py` и показывает UI credits для:

- `TESS`
- `Mellinger Red`

SkyView:

- Сервис: NASA SkyView
- Источник: https://skyview.gsfc.nasa.gov
- FAQ/rights: https://skyview.gsfc.nasa.gov/current/help/faq.html
- SkyView указывает, что изображения, полученные через SkyView, обычно могут быть перепечатаны, с ограниченными исключениями, и что copyright information для survey отображается под возвращаемыми изображениями.
- Предлагаемое acknowledgement: `We acknowledge the use of NASA's SkyView facility (http://skyview.gsfc.nasa.gov) located at NASA Goddard Space Flight Center.`
- Предлагаемая ссылка: McGlynn, T., Scollick, K., White, N., "SkyView: The Multi-Wavelength Sky on the Internet", in New Horizons from Multi-Wavelength Sky Surveys, IAU Symposium No. 179, p. 465, 1996.

TESS / MAST:

- Архив данных TESS: MAST (Mikulski Archive for Space Telescopes)
- Информация о data products TESS: https://heasarc.gsfc.nasa.gov/docs/tess/data-products.html
- Политика использования данных MAST: https://archive.stsci.edu/publishing/data-use
- Руководство атрибуции MAST: https://archive.stsci.edu/publishing/data-attributions
- MAST указывает, что большинство размещенных данных являются public domain, с исключениями и expectations атрибуции для publications.
- Официальный архив data products миссии TESS — MAST, размещенный в STScI.
- Publications на основе данных TESS/MAST должны указывать исходную mission/facility и цитировать конкретные datasets или DOI, когда применимо.

Mellinger Red:

- Создатель/происхождение: Axel Mellinger
- Анонс SkyView: https://skyview.gsfc.nasa.gov/blog/index.php/2009/12/16/mellinger-optical-survey/index.html
- Запись SkyView/B2FIND: https://b2find.eudat.eu/dataset/5d7ca544-aa97-5736-8d19-5f1985d8492a
- Запись B2FIND/SkyView указывает, что all-sky mosaic Mellinger был создан Axel Mellinger и используется в SkyView с его разрешения.
- Обсуждение SkyView фиксирует copyright notice для данных Mellinger: разрешено использование для research и personal, non-commercial use; для другого использования нужно связаться с Axel Mellinger.

Работа при релизе:

- Сохраняйте существующие UI credits для generated SkyView cutouts: `NASA SkyView - TESS` и `NASA SkyView - Mellinger Red`.
- ASTROLoger запрашивает сформированные SkyView JPEG cutouts и временно кэширует responses; исходные survey files TESS или Mellinger не включаются в дистрибутив.
- Не считайте source FITS files или survey data, загруженные вне SkyView, автоматически покрытыми теми же reuse terms.
- Для generated SkyView images, включенных в screenshots, docs или releases, сохраняйте survey-specific credits и personal non-commercial ограничение для изображений, производных от Mellinger.

## Пользовательские загрузки и локальное runtime-содержимое

Игнорируемые локальные пути включают:

- `uploads/`
- `backend/uploads/`
- `backend/data/lightpollution.tif`

Загруженные пользователями photos, generated previews, local rasters, local databases и runtime files не лицензируются автоматически как код проекта ASTROLoger или проектные ресурсы. Не включайте их в публичные релизы, если их ownership and licenses не подтверждены.

## Чек-лист релиза

- Сохраняйте `LICENSE`, `NOTICE` и этот `THIRD_PARTY_NOTICES.md` в source- и binary-дистрибутивах.
- Создайте и включите Python dependency notice/SBOM из точной среды релиза.
- Создайте и включите npm dependency notice/SBOM из `frontend/package-lock.json`.
- Сохраняйте видимую атрибуцию `OpenFreeMap © OpenMapTiles Data from OpenStreetMap`
  на basemap OpenFreeMap и подтвердите, что каждое развертывание соответствует
  текущим условиям публичного сервиса OpenFreeMap.
- Сохраняйте BSD notices для D3-Celestial, D3.js и d3-geo-projection.
- Сохраняйте атрибуцию CC-BY-SA-4.0 и режим ShareAlike для файлов и записей базы данных, производных от OpenNGC.
- Добавьте in-app или documentation attribution для EOG при отображении derived VIIRS/Bortle tiles.
