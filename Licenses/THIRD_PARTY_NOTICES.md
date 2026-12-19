# Third-Party Notices

Last audited: 2026-07-30

ASTROLoger's public license applies only to original project materials owned or controlled by the ASTROLoger project owner. Third-party software, data, catalogs, generated images, uploaded files, and vendor assets remain under their own licenses and notices.

Where this repository includes third-party data under a Creative Commons license, ASTROLoger's public source-available license does not replace that third-party license. Those data files remain available under the license stated for the data source.

Third-party software, plugins, data, APIs, tile providers, network resources,
and external services are governed by their respective licenses, terms,
notices, and policies. All applicable third-party rights, restrictions,
attribution requirements, and service terms must be respected. Any third-party
warranty, obligation, or liability exists only as stated in applicable
third-party terms or required by law. To the maximum extent permitted by
applicable law, Alefantes assumes none of them and does not control,
warrant, support, or accept responsibility or liability for third-party
content, operation, availability, accuracy, security, compatibility, legality,
defects, failures, changes, discontinuation, data loss, service interruption,
or other resulting loss or damage. Their use is at the user's own risk.

This notice file is an attribution and release checklist. It is not legal advice.

## Open Release Blockers

The third-party review is not complete while any item below remains
unresolved. Before a public source or binary release, confirm the applicable
rights and required notices or remove the affected material:

- source, copyright status, and license of the Messier catalog files and
  records;
- availability and current terms for the deployed OpenFreeMap public tile
  service;
- exact EOG/VIIRS product and terms if the light-pollution raster or derived
  material is distributed; and
- license texts and notices for the exact transitive Python and JavaScript
  dependency sets included in any binary distribution.

## Project License

- Project: ASTROLoger
- Owner / copyright holder: Alefantes
- Project author identity: Alefantes
- Public license for original project code and original project materials: ASTROLoger Personal Noncommercial Source-Available License 1.4
- Required notices: see `NOTICE`
- Source: https://github.com/alefantes/ASTROLoger

## AI-Assisted Development Tools

ASTROLoger development used ChatGPT by OpenAI as an external AI assistance
service. ChatGPT is not bundled with ASTROLoger, is not a runtime dependency,
and is governed by OpenAI's applicable service terms and policies:

- Service / tool: ChatGPT by OpenAI
- Use in project: development assistance, drafting, review, and implementation
  support with human review
- Service terms: https://openai.com/policies/terms-of-use/
- Service terms / product-specific terms: https://openai.com/policies/service-terms/

OpenAI's Terms of Use state that users are responsible for content and should
evaluate output for accuracy and appropriateness before using or sharing it.
ASTROLoger keeps its project license and third-party notices separate from
OpenAI service terms.

The public project license permits only free personal, private, household, or
hobby noncommercial use by a natural person. It grants no license to a
company, organization, institution, government body, or other legal entity,
and it permits no Commercial Use. These restrictions apply to original
ASTROLoger materials only. Third-party items remain governed by their own
licenses as documented below.

## Python Dependencies

Direct runtime Python dependencies are listed in `backend/requirements.lock.txt`.
Development-only Python dependencies are listed in `backend/dev-requirements.lock.txt`.

| Package | Version in requirements | License identifier | Source |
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
| matplotlib | 3.10.8 | [Matplotlib license (PSF-based)](https://matplotlib.org/3.10.8/project/license.html) and bundled third-party notices | https://matplotlib.org |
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

Release note: create a dependency lock or SBOM before public binary releases and include transitive Python dependency licenses as distributed.

## JavaScript Dependencies

Direct JavaScript dependencies are listed in `frontend/package.json`; the full resolved dependency tree is in `frontend/package-lock.json`.

| Package | Version range | License identifier | Source |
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
### Exact Locked npm Inventory

Generated from `frontend/package-lock.json`. This inventory includes direct,
transitive, development, optional platform, and nested package entries. Do not
edit this table manually; run `npm run notices:update` in `frontend/`.

| Package | Resolved version | License identifier |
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

Release note: preserve npm package license files when distributing a built application, or generate a bundled npm notice file during release.

## Open-Meteo Weather Forecast Service

The weather plugin requests current conditions and forecasts from
`https://api.open-meteo.com/v1/forecast` at runtime. Forecast data are not
bundled with ASTROLoger.

- Provider: Open-Meteo
- Service and attribution: https://open-meteo.com/
- Data license and attribution requirements: https://open-meteo.com/en/license
- Free API terms: https://open-meteo.com/en/terms
- API data license: Creative Commons Attribution 4.0 International (CC BY 4.0)
- License text: https://creativecommons.org/licenses/by/4.0/

The free API is for noncommercial use. Open-Meteo requires a visible link to
its website next to displayed weather data. The weather plugin displays this
credit and uses the returned values to calculate an ASTROLoger-specific
astrophotography conditions score. Commercial use of the API requires separate
service terms. ASTROLoger does not bundle Open-Meteo server code.

## OpenFreeMap and OpenStreetMap Basemap

`frontend/src/views/LightPollutionMap.vue` loads OpenFreeMap vector styles from
`tiles.openfreemap.org`.

- Basemap and cartography provider: OpenFreeMap
- OpenFreeMap information and quick start: https://openfreemap.org/
- OpenFreeMap terms of service: https://openfreemap.org/tos/
- OpenFreeMap source and license information: https://github.com/hyperknot/openfreemap
- Style and tile data stack: OpenMapTiles, OpenStreetMap, and related style assets
- OpenMapTiles design license (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/
- Basemap data: OpenStreetMap contributors via OpenMapTiles/OpenFreeMap
- OpenStreetMap copyright and license: https://www.openstreetmap.org/copyright
- OpenMapTiles attribution: https://openmaptiles.org/
- Required visible attribution: `OpenFreeMap © OpenMapTiles Data from OpenStreetMap`

OpenFreeMap states that MapLibre automatically adds attribution for its styles.
When using a different map client, printed media, or video output, keep the
required OpenFreeMap/OpenMapTiles/OpenStreetMap attribution visible. The public
OpenFreeMap service is provided as-is and may change or be discontinued under
its current terms; ASTROLoger's license does not guarantee availability of that
service.

## Bundled D3-Celestial Files

Bundled files:

- `frontend/public/vendor/celestial/celestial.min.js`
- `frontend/public/vendor/celestial/celestial.css`
- `frontend/public/vendor/celestial/data/*.json`
- `frontend/public/vendor/celestial/lib/d3.min.js`
- `frontend/public/vendor/celestial/lib/d3.geo.projection.min.js`
- `frontend/public/vendor/celestial/LICENSE`
- `frontend/public/vendor/celestial/lib/LICENSE-D3.txt`
- `frontend/public/vendor/celestial/lib/LICENSE-D3-GEO-PROJECTION.txt`
- `assets/map.html`

Attribution:

- D3-Celestial by Olaf Frohn
- Source: https://github.com/ofrohn/d3-celestial
- Package/license metadata: https://www.npmjs.com/package/d3-celestial
- License: BSD-3-Clause
- Full license text: `frontend/public/vendor/celestial/LICENSE`
- Bundled file notices include copyright notices for Olaf Frohn.

Additional bundled libraries:

- D3.js by Mike Bostock and contributors.
  - Source: https://github.com/d3/d3
  - License for the bundled D3 v3-era file: BSD-style license as published with D3 v3 releases.
  - Full license text: `frontend/public/vendor/celestial/lib/LICENSE-D3.txt`
- d3-geo-projection by Mike Bostock and Jason Davies.
  - Source: https://github.com/d3/d3-geo-projection
  - License for v0.x/v1.x-era files: BSD-3-Clause.
  - Full license text: `frontend/public/vendor/celestial/lib/LICENSE-D3-GEO-PROJECTION.txt`

Data provenance for D3-Celestial data files is listed by the D3-Celestial project and includes XHIP, VizieR catalogs, Saguaro Astronomy Club data, IAU constellation data, Davenhall/Leggett constellation boundaries, Jose R. Vieira Milky Way outlines, SEDS Messier data, NASA/JPL approximate planetary elements, Stellarium sky-culture data, and other sources documented upstream. Keep these bundled data files together with D3-Celestial attribution.

## Catalog Data

### OpenNGC

Files:

- `object_catalogs/ngc_catalog_NGC.csv`
- `object_catalogs/ic_catalog_IC.csv`
- local copy notice: `object_catalogs/README.md`
- NGC/IC records imported into `backend/astrologer.db`

Attribution:

- OpenNGC by Mattia Verga
- Source: https://github.com/mattiaverga/OpenNGC
- VO service/citation page: https://dc.g-vo.org/openngc/q/web/howtocite
- License: Creative Commons Attribution-ShareAlike 4.0 International (CC-BY-SA-4.0)
- License URL: https://creativecommons.org/licenses/by-sa/4.0/

Modifications in ASTROLoger:

- OpenNGC source CSV was converted into simplified ASTROLoger catalog CSV files.
- Some records are imported into `backend/astrologer.db`.

License handling:

- These catalog data files and database records remain under CC-BY-SA-4.0.
- Any redistributed modified or adapted OpenNGC data must preserve attribution, link to the license, indicate changes, and comply with ShareAlike.
- ASTROLoger's public source-available license does not impose additional restrictions on reuse of the OpenNGC data itself under CC-BY-SA-4.0.


## Light Pollution / VIIRS Data

Local file:

- `backend/data/lightpollution.tif`

Repository status:

- The file is ignored by `.gitignore` (`*.tif`) and is not tracked by git.
- Local metadata identifies the document name as `./VNL_npp_2025_global_vcmslcfg_v2_c202604011200.median_masked.dat.tif`.

Attribution:

- Product family: VIIRS Nighttime Lights (VNL)
- Provider: Earth Observation Group (EOG), Payne Institute for Public Policy, Colorado School of Mines
- Product page: https://eogdata.mines.edu/products/vnl/
- License document: https://eogdata.mines.edu/files/EOG_products_CC_License.pdf
- License: Creative Commons Attribution 4.0 International (CC-BY-4.0) for many EOG VNL products, including VIIRS Nighttime Lights as described by EOG.

Required attribution for products generated using EOG data:

- Full notice: `This product was made utilizing VIIRS Nighttime Lights (VNL) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines.`
- Compact credit line for small images: `Source: EOG, Colorado School of Mines.`

Citation recommended by EOG for Annual VNL V2:

- C. D. Elvidge, M. Zhizhin, T. Ghosh, F.-C. Hsu, and J. Taneja, "Annual time series of global VIIRS nighttime lights derived from monthly averages: 2012 to 2019", Remote Sensing, 2021, 13(5), 922, doi:10.3390/rs13050922.

Changes made by ASTROLoger:

- The downloaded EOG GeoTIFF may be renamed locally to `backend/data/lightpollution.tif`.
- ASTROLoger samples, reprojects, masks, and converts raster values into Bortle estimates and transparent PNG map tiles for display.
- The original GeoTIFF is not tracked in git and is not included in source releases unless distributed separately.

Release handling:

- If `backend/data/lightpollution.tif` is distributed with binaries or releases, include the EOG attribution and CC-BY-4.0 license reference.
- If ASTROLoger generates Bortle tiles, screenshots, maps, or derived displays from this raster, include the EOG notice or compact credit in the UI or accompanying documentation.
- Confirm the exact EOG product/version before release because the local file is not tracked and may be replaced outside git.

## SkyView, TESS, and Mellinger Image Services

ASTROLoger proxies SkyView images through `backend/app/api/v1/catalog.py` and exposes UI credits for:

- `TESS`
- `Mellinger Red`

SkyView:

- Service: NASA SkyView
- Source: https://skyview.gsfc.nasa.gov
- FAQ/rights: https://skyview.gsfc.nasa.gov/current/help/faq.html
- SkyView states that images obtained through SkyView can generally be reprinted, with limited exceptions, and that copyright information for a survey appears beneath returned images.
- Suggested acknowledgement: `We acknowledge the use of NASA's SkyView facility (http://skyview.gsfc.nasa.gov) located at NASA Goddard Space Flight Center.`
- Suggested reference: McGlynn, T., Scollick, K., White, N., "SkyView: The Multi-Wavelength Sky on the Internet", in New Horizons from Multi-Wavelength Sky Surveys, IAU Symposium No. 179, p. 465, 1996.

TESS / MAST:

- TESS data archive: MAST (Mikulski Archive for Space Telescopes)
- TESS data products information: https://heasarc.gsfc.nasa.gov/docs/tess/data-products.html
- MAST data use policy: https://archive.stsci.edu/publishing/data-use
- MAST attribution guidance: https://archive.stsci.edu/publishing/data-attributions
- MAST states that most hosted data are public domain, with exceptions and attribution expectations for publications.
- The official archive for TESS mission data products is MAST, hosted at STScI.
- Publications based on TESS/MAST data should acknowledge the originating mission/facility and cite specific datasets or DOIs when applicable.

Mellinger Red:

- Creator/provenance: Axel Mellinger
- SkyView announcement: https://skyview.gsfc.nasa.gov/blog/index.php/2009/12/16/mellinger-optical-survey/index.html
- SkyView/B2FIND record: https://b2find.eudat.eu/dataset/5d7ca544-aa97-5736-8d19-5f1985d8492a
- The B2FIND/SkyView record states that the Mellinger all-sky mosaic was created by Axel Mellinger and is used in SkyView with his permission.
- SkyView discussion records the copyright notice for Mellinger data as permitting research and personal, non-commercial use, and requiring contact with Axel Mellinger for other use.

Release handling:

- Keep existing UI credits for generated SkyView cutouts: `NASA SkyView - TESS` and `NASA SkyView - Mellinger Red`.
- ASTROLoger requests SkyView-generated JPEG cutouts and caches responses transiently; it does not bundle TESS or Mellinger source survey files.
- Do not treat source FITS files or survey data downloaded outside SkyView as automatically covered by the same reuse terms.
- For generated SkyView images included in screenshots, docs, or releases, preserve survey-specific credits and the personal non-commercial limitation for Mellinger-derived images.


## User Uploads and Local Runtime Content

Ignored local paths include:

- `uploads/`
- `backend/uploads/`
- `backend/data/lightpollution.tif`

User-uploaded photos, generated previews, local rasters, local databases, and runtime files are not automatically licensed as ASTROLoger project code or project assets. Do not include them in public releases unless their ownership and licenses have been confirmed.

## Release Checklist

- Preserve `LICENSE`, `NOTICE`, and this `THIRD_PARTY_NOTICES.md` in source and binary distributions.
- Generate and include a Python dependency notice/SBOM from the exact release environment.
- Generate and include an npm dependency notice/SBOM from `frontend/package-lock.json`.
- Keep visible `OpenFreeMap © OpenMapTiles Data from OpenStreetMap` attribution
  on the OpenFreeMap basemap and confirm that each deployment is compatible with
  the current OpenFreeMap public service terms.
- Preserve BSD notices for D3-Celestial, D3.js, and d3-geo-projection.
- Preserve CC-BY-SA-4.0 attribution and ShareAlike treatment for OpenNGC-derived files and database records.
- Add in-app or documentation attribution for EOG when displaying derived VIIRS/Bortle tiles.
