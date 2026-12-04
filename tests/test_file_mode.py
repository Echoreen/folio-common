"""Files Folio / Numa save get normal permissions (not the owner-only ones of a temporary file)."""
import os
import stat
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from folio_common.api import Http
from folio_nfo.core import FILE_MODE, write_elements


class TestFileMode(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        for p in sorted(self.tmp.rglob("*"), reverse=True):
            p.unlink() if p.is_file() else p.rmdir()
        self.tmp.rmdir()

    def mode(self, p: Path) -> int:
        return stat.S_IMODE(os.stat(p).st_mode)

    def test_mode_follows_umask(self):
        umask = os.umask(0)
        os.umask(umask)
        self.assertEqual(FILE_MODE, 0o666 & ~umask)

    def test_nfo_is_readable_by_others(self):
        p = self.tmp / "album.nfo"
        write_elements(p, [ET.Element("album")])
        self.assertEqual(self.mode(p), FILE_MODE)
        self.assertEqual(list(self.tmp.glob(".folio-*")), [])     # no temporary file left behind

    def test_download_is_readable_by_others(self):
        src = self.tmp / "src.jpg"
        src.write_bytes(b"jpeg")
        dest = self.tmp / "art" / "poster.jpg"
        Http(cache_dir=None, min_interval=0).download(src.as_uri(), dest)
        self.assertEqual(dest.read_bytes(), b"jpeg")
        self.assertEqual(self.mode(dest), FILE_MODE)


class TestPictureAddresses(unittest.TestCase):
    """MEDIA-BUG-18 (December 4, 2026): South Park's backdrop "…/fanart/S_75897 (0).jpg" stopped a Numa import with
    "URL can't contain control characters"."""

    def test_spaces_are_written_the_web_way(self):
        from folio_common.api import safe_url
        self.assertEqual(safe_url("https://site/fanart/S_75897 (0).jpg"), "https://site/fanart/S_75897%20(0).jpg")
        self.assertEqual(safe_url("https://site/a%20b.jpg?x=1&y=2"), "https://site/a%20b.jpg?x=1&y=2")   # unchanged

    def test_a_file_name_with_a_space_downloads(self):
        tmp = Path(tempfile.mkdtemp())
        src = tmp / "S_75897 (0).jpg"
        src.write_bytes(b"jpeg")
        dest = tmp / "fanart.jpg"
        Http(cache_dir=None, min_interval=0).download("file://" + str(src), dest)     # the space, not written as %20
        self.assertEqual(dest.read_bytes(), b"jpeg")

    def test_a_bad_address_is_an_api_error(self):
        from folio_common.api import ApiError
        with self.assertRaises(ApiError):
            Http(cache_dir=None, min_interval=0).download("http://exa mple.invalid/x\n.jpg", Path(tempfile.mkdtemp()) / "x.jpg")


if __name__ == "__main__":
    unittest.main()
