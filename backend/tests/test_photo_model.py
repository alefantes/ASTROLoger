import unittest

from app.config import UPLOAD_DIR
from app.models.photo import _upload_url


class PhotoModelTest(unittest.TestCase):
    def test_upload_url_encodes_paths_relative_to_upload_dir(self):
        url = _upload_url(f"{UPLOAD_DIR}/sessions/session_3/превью Фото 2.jpg")

        self.assertEqual(
            url,
            "/uploads/sessions/session_3/%D0%BF%D1%80%D0%B5%D0%B2%D1%8C%D1%8E%20%D0%A4%D0%BE%D1%82%D0%BE%202.jpg",
        )

    def test_upload_url_keeps_ascii_paths_readable(self):
        url = _upload_url(f"{UPLOAD_DIR}/sessions/session_3/preview_2026-08-21_1.jpg")

        self.assertEqual(url, "/uploads/sessions/session_3/preview_2026-08-21_1.jpg")


if __name__ == "__main__":
    unittest.main()
