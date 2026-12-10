"""Seasons with 4 digits: podcasts and online videos filed by year (Tela, December 9, 2026)."""
import unittest

from folio_common import showlib


class TestYearSeasons(unittest.TestCase):
    def test_file_names(self):
        self.assertEqual(showlib.parse_episode("Daebak Show - S2026E1121 - 2026-11-21 - XIAOJUN of WayV.mkv")[:2],
                         (2026, [1121]))
        self.assertEqual(showlib.parse_episode("GET REAL - S06E04 - 2026-12-07 - JOSHUA of SEVENTEEN.mkv")[:2], (6, [4]))
        self.assertEqual(showlib.parse_episode("We Were Fighting Before This - S01E74 - 2026-12-05 - Title.m4a")[:2],
                         (1, [74]))

    def test_season_folders(self):
        self.assertEqual(showlib.season_from_dir("Season 2026"), 2026)
        self.assertEqual(showlib.season_from_dir("Season 06"), 6)
        self.assertEqual(showlib.season_from_dir("Specials"), 0)

    def test_old_names_unchanged(self):
        self.assertEqual(showlib.parse_episode("Show - S01E01E02 - Title.mkv")[:2], (1, [1, 2]))
        self.assertEqual(showlib.parse_episode("[Group] Show - 12 [1080p].mkv")[:2], (None, [12]))
        self.assertEqual(showlib.parse_episode("Show 2x05.mkv")[:2], (2, [5]))
        self.assertEqual(showlib.absolute_number("Show - S03E01 (084) - Title.mkv"), 84)


if __name__ == "__main__":
    unittest.main()
