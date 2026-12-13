# Переписка о цветных стеках FITS

Дата: 14 октября 2026 года. Ветка: three_plane_image_test.

## Начало

**Пользователь:** ты тут?

**Ассистент:** Да, я тут. Готов разбираться с ASTROLoger.

## Сравнение двух файлов

**Пользователь:**

Первый файл — стек, второй — исходник:

- C:\Users\V\Downloads\m33 Triangulum Troubles tutorial\m33 Triangulum Troubles tutorial\m33_0.7x_edge11_6200.fits
- C:\Users\V\Downloads\L_NGC281_0023_Bin1x1_300s_16C.fit

> я заметил одну особенность. первый файл, это стек который получили например из пикинсайта, второй это исходник. так вот у нас стек показываеься серым, сводка у него пустая, а Размер стоит 3*Ш х В, а второй файл у нас покажется с тобой правильным цветным. ты можешь посмотреть оба эти файла и понять в чем с точки зрения фитсов у нас различия, что мы такие файлы читаем неправильно. и понять библиотека которую ты испольщуешь, как она читает эти файлы

К сообщению был приложен скриншот просмотрщика FITS: серый предпросмотр M33, почти пустая сводка и размер «3 x 3346 x 4953». Само изображение в этот Markdown-файл не встроено.

**Ассистент:**

Да, причина нашлась. Я прочитал оба файла через используемую проектом библиотеку astropy.io.fits (7.1.1) и проверил ответ нашего сервиса на реальных файлах.

| | Стек M33 | Исходник NGC281 |
|---|---|---|
| Данные FITS | NAXIS=3, массив (3, 3346, 4953), float32 | NAXIS=2, массив (2180, 3856), uint16 |
| Цвет | Три уже готовые, различающиеся плоскости | Одна плоскость с мозаикой BAYERPAT=RGGB |
| Наш предпросмотр | Возвращает **1 канал** | После дебайеризации возвращает **3 канала** |

Astropy читает стек правильно. Цвет теряется в нашей функции _display_plane(): она берет data[0] из трех плоскостей, а backend/app/fits/preview.py отправляет этот единственный слой в предпросмотр. Поэтому стек серый. Этот же первый слой используется для статистики и гистограммы. У исходника дебайеризация превращает мозаику RGGB в RGB, поэтому он цветной.

Запись «3 × 3346 × 4953» в «Размере» соответствует форме массива NumPy; понятнее показывать «4953 × 3346, 3 канала». Сводка почти пустая по другой причине: в заголовке стека есть EXPTIME=11400 и NUMFRAME=190, но нет OBJECT, DATE-OBS, FILTER, INSTRUME и других полей, которые ищет сервис. DATE там обозначает дату создания интеграции, поэтому подставлять ее как дату наблюдения было бы неверно. Конкретно этот стек создан Astro Pixel Processor, что указано в SOFTWARE.

Исправление для цвета: распознавать трехплоскостное изображение отдельно от сырой байеровской мозаики и передавать все три плоскости в RGB предпросмотр. Для произвольного FITS с NAXIS3=3 стоит учитывать, что третья ось сама по себе не гарантирует порядок RGB. Код пока не менял: запрос был на разбор файлов и причины поведения.

## Переданные заголовки

**Пользователь:**

> сюда загружу из пикса фитс хедеры для СТека, и дл яисходника, просто чтобы были.
>
> вопрос пока только на подумать, как нам сделать поддержку чтобы стеки, в которых уже много что криво тоже кореектно отображались

В сообщение был вставлен заголовок исходника:

~~~javascript
var P = new FITSHeader;
P.keywords = [ // name, value, comment
   ["SIMPLE", "T", "file does conform to FITS standard"],
   ["BITPIX", "16", "number of bits per data pixel"],
   ["NAXIS", "2", "number of data axes"],
   ["NAXIS1", "3856", "length of data axis 1"],
   ["NAXIS2", "2180", "length of data axis 2"],
   ["EXTEND", "T", "FITS dataset may contain extensions"],
   ["BZERO", "32768", "offset data range to that of unsigned short"],
   ["BSCALE", "1", "default scaling factor"],
   ["COMMENT", "", "FITS (Flexible Image Transport System) format is defined in \'Astronomy"],
   ["COMMENT", "", "and Astrophysics\', volume 376, page 359; bibcode: 2001A&A...376..359H"], // row 10
   ["OBJECT", "\'NGC281  \'", "The name of Object Imaged"],
   ["TELESCOP", "\'On-Step \'", "The Telescope used"],
   ["INSTRUME", "\'Uranus-C\'", "The model Camera used"],
   ["DATE-OBS", "\'2024-03-30T20:12:14\'", "The UTC date and time at the start of the expo"],
   ["CAMERA-DATE-OBS", "\'2024-03-30T20:12:14\'", "The UTC date and time at the"],
   ["EXPTIME", "300.", "The total exposure time in seconds"],
   ["EXPOSURE", "300.", "The total exposure time in seconds"],
   ["CCD-TEMP", "15.61", "Temperature of CCD when exposure taken"],
   ["XPIXSZ", "2.91", "Pixel width in microns (after binning)"],
   ["YPIXSZ", "2.91", "Pixel height in microns (after binning)"], // row 20
   ["XBINNING", "1", "Binning factor in width"],
   ["YBINNING", "1", "Binning factor in height"],
   ["XORGSUBF", "0", "Sub frame X position"],
   ["YORGSUBF", "0", "Sub frame Y position"],
   ["EGAIN", "1.14030003547668", "Electronic gain in e-/ADU"],
   ["FOCALLEN", "344", "Focal Length of the Telescope in mm"],
   ["JD", "2460400.3418287", "Julian Date"],
   ["APTDIA", "72", "Diameter of the telescope in millimeters"],
   ["SWCREATE", "\'Astro Photography Tool - APT v.4.42\'", "Imaging software"],
   ["SBSTDVER", "\'SBFITSEXT Version 1.0\'", "Standard version"], // row 30
   ["SNAPSHOT", "1", "Number of images combined"],
   ["IMAGETYP", "\'Light Frame\'", "The type of image"],
   ["OBJCTRA", "\'00 52 58\'", "The Right Ascension of the center of the image"],
   ["RA", "13.2405025", "The Right Ascension of the center of the image,"],
   ["OBJCTDEC", "\'+56 24 25\'", "The Declination of the center of the image"],
   ["DEC", "56.4070813888889", "The Declination of the center of the image"],
   ["OBJCTALT", "\'29.3567 \'", "Nominal altitude of center of image"],
   ["OBJCTAZ", "\'339.5906\'", "Nominal azimuth of center of image"],
   ["AIRMASS", "2.03979765102645", "Air Mass value"],
   ["SITELAT", "\'+60 00 12.350\'", "The site Latitude"], // row 40
   ["SITELONG", "\'+30 17 24.756\'", "The site Longitude"],
   ["GAIN", "200", "The gain set (if supported)"],
   ["OFFSET", "-1", "The offset/black level set (if supported)"],
   ["BAYERPAT", "\'RGGB    \'", "The Bayer color pattern"]
];
~~~

В приложенном текстовом файле был заголовок стека:

~~~javascript
var P = new FITSHeader;
P.keywords = [ // name, value, comment
   ["SIMPLE", "T", "Java FITS: Sun Sep 29 00:23:44 BST 2024"],
   ["BITPIX", "-32", "bits per data value"],
   ["NAXIS", "3", "number of axes"],
   ["NAXIS1", "4953", "size of the n\'th axis"],
   ["NAXIS2", "3346", "size of the n\'th axis"],
   ["NAXIS3", "3", "size of the n\'th axis"],
   ["EXTEND", "T", "Extensions are permitted"],
   ["BSCALE", "1.0", "scale factor"],
   ["BZERO", "0.E0", "no offset"],
   ["DATE", "\'2024-09-28T23:41:58\'", "creation date of Integration"], // row 10
   ["SOFTWARE", "\'Astro Pixel Processor by Aries Productions\'", "software"],
   ["VERSION", "\'2.0.0-beta14\'", "Astro Pixel Processor version"],
   ["INTEGRAT", "\'Integration\'", "integration of light frames"],
   ["CFAIMAGE", "\'no      \'", "Color Filter Array pattern"],
   ["NOTE-1", "\'INTEGRATION METADATA\'", ""],
   ["EXPTIME", "1.14E4", "exposure time (s)"],
   ["NUMFRAME", "190", "number of frames used in this integration"],
   ["BG-1", "\' 1.1382E-02\'", "background estimate of channel 1"],
   ["BG-2", "\' 1.1367E-02\'", "background estimate of channel 2"],
   ["BG-3", "\' 1.1379E-02\'", "background estimate of channel 3"], // row 20
   ["SCALE-1", "\' 1.1456E-04\'", "dispersion of channel 1"],
   ["SCALE-2", "\' 9.6837E-05\'", "dispersion of channel 2"],
   ["SCALE-3", "\' 9.1204E-05\'", "dispersion of channel 3"],
   ["NOISE-1", "\' 3.8811E-05\'", "noise level of channel 1"],
   ["NOISE-2", "\' 3.5439E-05\'", "noise level of channel 2"],
   ["NOISE-3", "\' 3.8359E-05\'", "noise level of channel 3"],
   ["SNR-1", "\' 8.4888E+00\'", "Signal to Noise Ratio of channel 1"],
   ["SNR-2", "\' 6.6867E+00\'", "Signal to Noise Ratio of channel 2"],
   ["SNR-3", "\' 6.0475E+00\'", "Signal to Noise Ratio of channel 3"],
   ["NOTE-2", "\'NR = Noise Reduction\'", ""], // row 30
   ["NOTE-3", "\'medNR = noise in median frame / noise in integration\'", ""],
   ["NOTE-4", "\'refNR = noise in reference frame / noise in integration\'", ""],
   ["NOTE-5", "\'ideal noise reduction = square root of number of frames\'", ""],
   ["NOTE-6", "\'the realized/ideal noise reduction ratio should approach 1 ideally\'", ""],
   ["NOTE-7", "\'the effective noise reduction has a correction for\'", ""],
   ["NOTE-8", "\'dispersion change between the frame and the integration\'", ""],
   ["NOTE-9", "\'because dispersion and noise are correlated\'", ""],
   ["MEDNR-1", "\' 1.2386E+01\'", "median noise reduction, channel 1"],
   ["MEDNR-2", "\' 1.2054E+01\'", "median noise reduction, channel 2"],
   ["MEDNR-3", "\' 1.2552E+01\'", "median noise reduction, channel 3"], // row 40
   ["REFNR-1", "\' 1.2292E+01\'", "reference noise reduction, channel 1"],
   ["REFNR-2", "\' 1.1981E+01\'", "reference noise reduction, channel 2"],
   ["REFNR-3", "\' 1.2611E+01\'", "reference noise reduction, channel 3"],
   ["IDNR-1", "\' 1.3784E+01\'", "ideal noise reduction, channel 1"],
   ["IDNR-2", "\' 1.3784E+01\'", "ideal noise reduction, channel 2"],
   ["IDNR-3", "\' 1.3784E+01\'", "ideal noise reduction, channel 3"],
   ["RATNR-1", "\' 8.9860E-01\'", "realized/ideal noise reduction ratio, channel 1"],
   ["RATNR-2", "\' 8.7450E-01\'", "realized/ideal noise reduction ratio, channel 2"],
   ["RATNR-3", "\' 9.1063E-01\'", "realized/ideal noise reduction ratio, channel 3"],
   ["MEDENR-1", "\' 2.6510E+00\'", "effective median noise reduction, channel 1"], // row 50
   ["MEDENR-2", "\' 1.9482E+00\'", "effective median noise reduction, channel 2"],
   ["MEDENR-3", "\' 2.1639E+00\'", "effective median noise reduction, channel 3"],
   ["REFENR-1", "\' 2.6567E+00\'", "effective reference noise reduction, channel 1"],
   ["REFENR-2", "\' 1.9466E+00\'", "effective reference noise reduction, channel 2"],
   ["REFENR-3", "\' 2.2064E+00\'", "effective reference noise reduction, channel 3"],
   ["NORMMODE", "\'regular \'", "normalization mode"],
   ["NORMMETH", "\'multiply-scale\'", "normalization method"],
   ["NORMSCAL", "\'BWMV    \'", "normalization scale/dispersion calculation"],
   ["NORM-BGN", "\'neutralize bg\'", "normalization background neutralization"],
   ["NOTE-10", "\'REFERENC tag: used reference frame\'", ""], // row 60
   ["REFERENC", "\'2024-09-28_00-58-36__-5.00_60.00s_0054.fits\'", ""],
   ["COMPMODE", "\'full    \'", "composition mode"],
   ["REGMODE", "\'normal  \'", "registration mode"],
   ["REGMODEL", "\'projective\'", "registration model"],
   ["OPT-DC", "\'disabled\'", "optical distortion correction"],
   ["WEIGHTS", "\'quality \'", "integration weights"],
   ["INT-METH", "\'average \'", "integration method"],
   ["OUTL-REJ", "\'adaptive rejection\'", "outlier rejection filter"],
   ["OUTL-LN", "\'LN rejection\'", "outlier rejection with local normalization"],
   ["OUTL-DP", "\'none    \'", "outlier rejection diffraction protection"], // row 70
   ["OUTL-KL", "6.E0", "outlier rejection kappa low"],
   ["OUTL-KH", "3.E0", "outlier rejection kappa high"],
   ["INT-MODE", "\'interpolation\'", "integration mode"],
   ["INTERPOL", "\'lanczos-3-NUOS\'", "data interpolation & resampling filter"],
   ["INTSCALE", "1.E0", "integrate scale"],
   ["NOTE-11", "\'PROJECT tag: projection type\'", ""],
   ["PROJECT", "\'rectilinearProjection\'", ""],
   ["MBBLEND", "\'no MBB  \'", "multi-band blending"],
   ["LNC-DEG", "\'noLNC   \'", "Local Normalization Correction not applied"],
   ["AD-PED", "0.E0", "adaptive pedestal from data calibration"] // row 80
];
~~~

**Ассистент:**

Посмотрел и приложенный заголовок стека. Он совпадает с исследованным файлом: NAXIS3=3, BITPIX=-32, CFAIMAGE=no, NUMFRAME=190. Это не поврежденный FITS. У него корректные данные изображения, просто мало привычных нам полей сводки. Astropy возвращает массив в порядке (канал, высота, ширина); порядок осей подтвержден в [документации Astropy](https://docs.astropy.org/en/stable/io/fits/usage/image.html).

Я бы строил поддержку по **типу данных изображения**, отдельно от заполненности заголовка:

1. **Двумерный Bayer**: есть BAYERPAT и массив (H, W) — предлагаем дебайеризацию, как сейчас.
2. **Трехплоскостное изображение**: массив (3, H, W) — передаем все три плоскости в предпросмотр как RGB-кандидат. Для этого стека признаки особенно убедительны: CFAIMAGE=no и отдельные показатели BG-1…3, SNR-1…3. Применять дебайеризацию здесь нельзя.
3. **Неоднозначный трехмерный FITS**: три слоя не всегда означают RGB, например это могут быть отдельные научные каналы. Нужен простой переключатель «RGB / отдельные слои» и, при необходимости, выбор порядка каналов. Файл от этого не меняется.
4. **Сводка**: показываем то, что действительно записано. Для стека полезно добавить NUMFRAME=190 и отдельно «Дата создания» из DATE; подставлять ее вместо отсутствующей DATE-OBS нельзя. Объект, камеру и фильтр лучше оставить неизвестными.

Технически главное место исправления — backend/app/fits/preview.py: сейчас он вызывает _display_plane() и теряет два канала. Заодно статистику и гистограмму следует считать по всем трем каналам, иначе настройки растяжки будут опираться только на первый. Размер в интерфейсе можно показывать как «4953 × 3346 · RGB», оставив исходную форму массива в технических сведениях.

Цвет после этого появится, но насыщенность может оставаться умеренной: значения трех плоскостей у этого стека близки. Баланс цвета и растяжку стоит настраивать как параметры просмотра, не переписывая FITS. Код пока не менял.

## Сохранение

**Пользователь:** сохрани эту переписку как md файл в новой ветке которую я создал
