from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("astropy")

import numpy as np
from astropy.io import fits
from PIL import Image

from app.fits.preview import aberration_inspector_data, preview_data, preview_png
from app.fits.service import FitsError, FitsService
from app.fits.stars_analize import detect_stars
from app.fits.tilt import analyze_tilt


REAL_FITS = Path(
    "/Users/alefantes/Desktop/M27_Oiii_Ha_Sii_2026-08-08_/2026-08-18-19_Ha/LIGHT/00-02-22_Ha_-20.00_200.00s_0010_.fits"
)


def _synthetic_fits(path: Path):
    data = np.arange(100, dtype=np.uint16).reshape(10, 10)
    hdu = fits.PrimaryHDU(data)
    hdu.header["OBJECT"] = ("M27", "Target name")
    hdu.header["FILTER"] = "Ha"
    hdu.header["EXPTIME"] = 200.0
    hdu.writeto(path)


def _synthetic_bayer_fits(path: Path):
    data = np.arange(64, dtype=np.uint16).reshape(8, 8)
    hdu = fits.PrimaryHDU(data)
    hdu.header["BAYERPAT"] = "RGGB"
    hdu.writeto(path)


def _synthetic_color_camera_fits(path: Path):
    data = np.arange(64, dtype=np.uint16).reshape(8, 8)
    hdu = fits.PrimaryHDU(data)
    hdu.header["INSTRUME"] = "ATR2600C"
    hdu.writeto(path)


def _synthetic_rgb_fits(path: Path, *, axis_type: str | None = None):
    data = np.stack(
        [np.full((6, 8), value, dtype=np.float32) for value in (10, 20, 30)]
    )
    hdu = fits.PrimaryHDU(data)
    hdu.header["BAYERPAT"] = "RGGB"
    hdu.header["CFAIMAGE"] = "no"
    if axis_type:
        hdu.header["CTYPE3"] = axis_type
    hdu.writeto(path)


def test_star_detection_uses_full_frame_without_tilt_zones(tmp_path):
    rng = np.random.default_rng(42)
    data = rng.normal(100, 2, (256, 256)).astype(np.float32)
    yy, xx = np.indices(data.shape)
    positions = [(20, 20), (128, 128), (232, 232)]
    for x, y in positions:
        data += 100 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 4)

    result = detect_stars(data)
    assert (result["width"], result["height"]) == (256, 256)
    assert result["stars_count"] == len(result["stars"])
    assert result["median_fwhm_px"] > 0
    for x, y in positions:
        assert any(abs(star["x"] - x) < 1 and abs(star["y"] - y) < 1 for star in result["stars"])

    path = tmp_path / "three_stars.fits"
    fits.PrimaryHDU(data).writeto(path)
    service = FitsService()
    file_id = service.import_file(str(path))["file_id"]
    assert service.star_detection(file_id, 0) == result
    with pytest.raises(ValueError, match="Too few usable stars"):
        analyze_tilt(data)


def test_star_detection_reports_its_own_size_error():
    with pytest.raises(ValueError, match="Image is too small for star detection"):
        detect_stars(np.zeros((8, 8), dtype=np.float32))


def test_star_detection_ignores_faint_peaks():
    rng = np.random.default_rng(8)
    data = rng.normal(100, 1, (256, 256)).astype(np.float32)
    yy, xx = np.indices(data.shape)
    data += 80 * np.exp(-((xx - 64) ** 2 + (yy - 64) ** 2) / 4)
    data += 8 * np.exp(-((xx - 192) ** 2 + (yy - 192) ** 2) / 4)

    stars = detect_stars(data)["stars"]
    assert any(abs(star["x"] - 64) < 1 and abs(star["y"] - 64) < 1 for star in stars)
    assert not any(abs(star["x"] - 192) < 2 and abs(star["y"] - 192) < 2 for star in stars)


def test_star_detection_caps_bright_stars_across_the_frame():
    rng = np.random.default_rng(9)
    data = rng.normal(100, 1, (512, 768)).astype(np.float32)
    yy, xx = np.mgrid[-5:6, -5:6]
    profile = np.exp(-(xx**2 + yy**2) / 4)
    for row in range(8):
        for column in range(12):
            for offset, peak in ((16, 100), (44, 70)):
                x, y = column * 64 + offset, row * 64 + offset
                data[y - 5:y + 6, x - 5:x + 6] += peak * profile

    result = detect_stars(data)
    assert result["stars_count"] == len(result["stars"]) == 120
    assert result["median_fwhm_px"] > 0
    for row in range(8):
        for column in range(12):
            x, y = column * 64 + 16, row * 64 + 16
            assert any(abs(star["x"] - x) < 1 and abs(star["y"] - y) < 1 for star in result["stars"])


def test_import_reads_summary_header_histogram_and_pixel(tmp_path):
    path = tmp_path / "light.fits"
    _synthetic_fits(path)

    service = FitsService()
    summary = service.import_file(str(path), session_id=7)
    file_id = summary["file_id"]

    assert summary["selected_hdu"] == 0
    assert summary["session_id"] == 7
    assert summary["hdus"][0]["type"] == "image"
    assert summary["hdus"][0]["image_type"] == "mono"
    assert summary["metadata"]["object_name"] == "M27"
    assert summary["metadata"]["filter"] == "Ha"
    assert summary["statistics"]["finite_pixels"] == 100

    cards = service.header(file_id, 0)
    object_card = next(card for card in cards if card["keyword"] == "OBJECT")
    bitpix_card = next(card for card in cards if card["keyword"] == "BITPIX")
    assert object_card["editable"] is True
    assert bitpix_card["editable"] is False

    histogram = service.histogram(file_id, 0, bins=16)
    assert histogram["bins"] == 16
    assert sum(histogram["counts"]) == 100

    pixel = service.pixel(file_id, 0, x=2, y=3)
    assert pixel["value"] == 32
    assert pixel["channels"] == [32]


def test_debayer_preview_returns_rgb_png(tmp_path):
    path = tmp_path / "color_raw.fits"
    _synthetic_bayer_fits(path)

    service = FitsService()
    summary = service.import_file(str(path))
    file_id = summary["file_id"]

    assert summary["hdus"][0]["image_type"] == "bayer"
    mono = Image.open(BytesIO(preview_png(service, file_id, 0, max_size=8)))
    color = Image.open(BytesIO(preview_png(service, file_id, 0, max_size=8, debayer=True)))

    assert mono.mode == "L"
    assert color.mode == "RGB"


def test_three_plane_rgb_uses_all_channels_without_debayer(tmp_path):
    path = tmp_path / "rgb_stack.fits"
    _synthetic_rgb_fits(path)

    service = FitsService()
    summary = service.import_file(str(path))
    file_id = summary["file_id"]

    assert summary["hdus"][0]["image_type"] == "rgb"
    assert summary["statistics"]["finite_pixels"] == 3 * 6 * 8
    assert summary["statistics"]["mean"] == pytest.approx(20)
    assert sum(service.histogram(file_id, 0, bins=3)["counts"]) == 3 * 6 * 8
    content, width, height, channels = preview_data(
        service, file_id, 0, max_size=4, debayer=True
    )
    assert (width, height, channels) == (4, 3, 3)
    pixels = np.frombuffer(content, dtype="<f4").reshape(height, width, channels)
    np.testing.assert_allclose(pixels[0, 0], [10, 20, 30])
    np.testing.assert_allclose(pixels[-1, -1], [10, 20, 30])
    assert service.pixel(file_id, 0, 0, 0)["channels"] == pytest.approx([10, 20, 30])

    image = Image.open(
        BytesIO(
            preview_png(
                service, file_id, 0, max_size=4, black_value=0,
                white_value=30, mode="linear", debayer=True,
            )
        )
    )
    assert image.mode == "RGB"
    assert image.getpixel((0, 0)) == (85, 170, 255)


def test_three_plane_spectral_cube_is_not_classified_as_rgb(tmp_path):
    path = tmp_path / "spectral_cube.fits"
    _synthetic_rgb_fits(path, axis_type="WAVE")

    service = FitsService()
    summary = service.import_file(str(path))
    assert summary["hdus"][0]["image_type"] == "other"
    _, _, _, channels = preview_data(service, summary["file_id"], 0, max_size=4)
    assert channels == 1


def test_color_camera_with_explicit_non_cfa_image_stays_mono(tmp_path):
    path = tmp_path / "integrated_mono.fits"
    hdu = fits.PrimaryHDU(np.arange(16, dtype=np.uint16).reshape(4, 4))
    hdu.header["INSTRUME"] = "ATR2600C"
    hdu.header["CFAIMAGE"] = "no"
    hdu.writeto(path)

    service = FitsService()
    summary = service.import_file(str(path))
    assert summary["hdus"][0]["image_type"] == "mono"
    _, _, _, channels = preview_data(
        service, summary["file_id"], 0, max_size=4, debayer=True
    )
    assert channels == 1


def test_rgb_preview_with_no_finite_pixels_is_still_rgb(tmp_path):
    path = tmp_path / "empty_rgb.fits"
    fits.PrimaryHDU(np.full((3, 4, 5), np.nan, dtype=np.float32)).writeto(path)

    service = FitsService()
    summary = service.import_file(str(path))
    image = Image.open(
        BytesIO(preview_png(service, summary["file_id"], 0, max_size=5))
    )
    assert summary["hdus"][0]["image_type"] == "rgb"
    assert summary["statistics"]["finite_pixels"] == 0
    assert image.mode == "RGB"
    assert image.getpixel((0, 0)) == (0, 0, 0)


def test_preview_data_returns_float_pixels_for_raw_and_debayered_sources(tmp_path):
    path = tmp_path / "color_raw.fits"
    _synthetic_bayer_fits(path)

    service = FitsService()
    file_id = service.import_file(str(path))["file_id"]

    raw_content, raw_width, raw_height, raw_channels = preview_data(service, file_id, 0, max_size=8)
    color_content, color_width, color_height, color_channels = preview_data(
        service,
        file_id,
        0,
        max_size=8,
        debayer=True,
    )

    raw = np.frombuffer(raw_content, dtype="<f4")
    color = np.frombuffer(color_content, dtype="<f4")
    assert (raw_width, raw_height, raw_channels) == (8, 8, 1)
    assert raw.size == 8 * 8
    assert (color_width, color_height, color_channels) == (8, 8, 3)
    assert color.size == 8 * 8 * 3


def test_aberration_inspector_uses_nine_full_resolution_regions(tmp_path):
    data = np.arange(12 * 15, dtype=np.float32).reshape(12, 15)
    path = tmp_path / "regions.fits"
    fits.PrimaryHDU(np.stack((data, data + 1000, data + 2000))).writeto(path)
    service = FitsService()
    file_id = service.import_file(str(path))["file_id"]

    content, width, height, channels = aberration_inspector_data(service, file_id, 0)
    mosaic = np.frombuffer(content, dtype="<f4").reshape(height, width, channels)
    assert (width, height, channels) == (16, 16, 3)
    assert np.isnan(mosaic[4:6]).all()
    assert np.isnan(mosaic[:, 4:6]).all()
    for row, source_y in enumerate((0, 4, 8)):
        for column, source_x in enumerate((0, 5, 11)):
            actual = mosaic[row * 6:row * 6 + 4, column * 6:column * 6 + 4]
            expected = data[source_y:source_y + 4, source_x:source_x + 4]
            np.testing.assert_array_equal(actual[..., 0], expected)
            np.testing.assert_array_equal(actual[..., 1], expected + 1000)
            np.testing.assert_array_equal(actual[..., 2], expected + 2000)


def test_aberration_inspector_debayers_each_region_with_original_cfa_phase(tmp_path):
    yy, xx = np.indices((12, 15))
    data = np.where(yy % 2 == 0, np.where(xx % 2 == 0, 100, 50),
                    np.where(xx % 2 == 0, 50, 10)).astype(np.uint16)
    path = tmp_path / "bayer_regions.fits"
    hdu = fits.PrimaryHDU(data)
    hdu.header["BAYERPAT"] = "RGGB"
    hdu.writeto(path)
    service = FitsService()
    file_id = service.import_file(str(path))["file_id"]

    content, width, height, channels = aberration_inspector_data(
        service, file_id, 0, debayer=True,
    )
    mosaic = np.frombuffer(content, dtype="<f4").reshape(height, width, channels)
    assert (width, height, channels) == (16, 16, 3)
    np.testing.assert_allclose(mosaic[8, 8], [100, 50, 10])


def test_preview_accepts_explicit_stretch_values(tmp_path):
    path = tmp_path / "light.fits"
    _synthetic_fits(path)

    service = FitsService()
    file_id = service.import_file(str(path))["file_id"]
    image = Image.open(
        BytesIO(preview_png(service, file_id, 0, max_size=10, black_value=25, white_value=75, mode="linear"))
    )

    assert image.getpixel((0, 0)) == 0
    assert image.getpixel((9, 9)) == 255


def test_debayer_preview_uses_color_camera_fallback(tmp_path):
    path = tmp_path / "color_camera_without_bayerpat.fits"
    _synthetic_color_camera_fits(path)

    service = FitsService()
    summary = service.import_file(str(path))
    file_id = summary["file_id"]
    assert summary["hdus"][0]["image_type"] == "bayer"
    color = Image.open(BytesIO(preview_png(service, file_id, 0, max_size=8, debayer=True)))

    assert color.mode == "RGB"


def test_header_patch_copy_preserves_original_and_blocks_structural_keywords(tmp_path):
    path = tmp_path / "light.fits"
    output = tmp_path / "light_edited.fits"
    _synthetic_fits(path)

    service = FitsService()
    file_id = service.import_file(str(path))["file_id"]

    with pytest.raises(FitsError):
        service.update_header(
            file_id,
            0,
            SimpleNamespace(
                mode="copy",
                output_path=str(output),
                confirm_overwrite=False,
                updates=[{"keyword": "NAXIS1", "value": 20}],
                deletes=[],
                history=[],
                comments=[],
            ),
        )

    result = service.update_header(
        file_id,
        0,
        SimpleNamespace(
            mode="copy",
            output_path=str(output),
            confirm_overwrite=False,
            updates=[{"keyword": "OBJECT", "value": "M27 edited", "comment": "Edited target"}],
            deletes=[],
            history=["Header edited in ASTROLoger"],
            comments=[],
        ),
    )

    assert result["ok"] is True
    assert result["edited_path"] == str(output)

    with fits.open(path) as original:
        assert original[0].header["OBJECT"] == "M27"
    with fits.open(output) as edited:
        assert edited[0].header["OBJECT"] == "M27 edited"
        assert "Header edited in ASTROLoger" in edited[0].header["HISTORY"]


@pytest.mark.skipif(not REAL_FITS.exists(), reason="Real FITS sample is not available on this machine.")
def test_real_fits_sample_imports():
    service = FitsService()
    summary = service.import_file(str(REAL_FITS))

    assert summary["selected_hdu"] is not None
    assert summary["hdus"][summary["selected_hdu"]]["has_data"] is True
    assert summary["statistics"]["finite_pixels"] > 0
    assert isinstance(summary["metadata"], dict)
