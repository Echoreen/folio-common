"""A website in front of a release name is skipped when reading its title (MEDIA-BUG-19, December 4, 2026)."""
import unittest

from folio_common import videolib


class TestSiteNames(unittest.TestCase):
    def test_websites_dropped(self):
        for name, want in [
            ("www.UIndex.org    -    American Dad S20E01 1080p", "American Dad S20E01 1080p"),
            ("www UIndex org - American Dad", "American Dad"),
            ("[ www.Torrenting.com ] - Ted Lasso S01E01", "Ted Lasso S01E01"),
            ("YTS.mx - Ghost.in.the.Shell.1995.1080p", "Ghost.in.the.Shell.1995.1080p"),
        ]:
            self.assertEqual(videolib.strip_site(name), want, name)
        self.assertEqual(videolib.parse_name("www.YTS.mx - Ghost in the Shell (1995)"), ("Ghost in the Shell", "1995"))

    def test_real_titles_kept(self):
        for name in ("This.Is.Us.S01E01.720p", "Only.Murders.in.the.Building.S01E01", "Dr.Stone.S01E01",
                     "Mob.Psycho.100.S01E01", "Pulp.Fiction.1994.1080p", "www.UIndex.org"):
            self.assertEqual(videolib.strip_site(name), name, name)


if __name__ == "__main__":
    unittest.main()
