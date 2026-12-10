"""Arca Phase 4a: concerts' artist and venue; sound-only podcast episodes (scan(audio=True) only)."""
import shutil
import tempfile
import unittest
from pathlib import Path

from folio_common import showlib, videolib


class TestConcertInfo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_artist_and_venue(self):
        d = self.tmp / "concerts" / "Evanescence" / "2023 - Synthesis Live (Madison Square Garden)"
        d.mkdir(parents=True)
        (d / "2023 - Synthesis Live (Madison Square Garden).mkv").write_bytes(b"x")
        (d / "2023 - Synthesis Live (Madison Square Garden).nfo").write_text(
            '<?xml version="1.0"?><movie><title>Synthesis Live</title><year>2023</year>'
            '<artist>Evanescence</artist><artist>AC/DC</artist><venue>Madison Square Garden</venue>'
            '<tag>Concert</tag></movie>')
        db = self.tmp / "c.db"
        videolib.scan(self.tmp / "concerts", db)
        [m] = videolib.load_movies(db)
        self.assertEqual(m.artists, ["Evanescence", "AC/DC"])
        self.assertEqual(m.venue, "Madison Square Garden")
        self.assertIn("Concert", m.tags)

    def test_plain_movie_has_none(self):
        d = self.tmp / "movies" / "Ghost in the Shell (1995)"
        d.mkdir(parents=True)
        (d / "Ghost in the Shell (1995).mkv").write_bytes(b"x")
        (d / "movie.nfo").write_text('<?xml version="1.0"?><movie><title>Ghost in the Shell</title></movie>')
        db = self.tmp / "m.db"
        videolib.scan(self.tmp / "movies", db)
        [m] = videolib.load_movies(db)
        self.assertEqual((m.artists, m.venue), ([], ""))


class TestAudioEpisodes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        show = self.tmp / "podcasts" / "We Were Fighting Before This" / "Season 01"
        show.mkdir(parents=True)
        (show / "We Were Fighting Before This - S01E74 - 2026-12-01 - Episode.mp3").write_bytes(b"x")
        (show / "We Were Fighting Before This - S01E75 - 2026-12-08 - Next.m4a").write_bytes(b"x")
        anime = self.tmp / "anime" / "Frieren (2023)" / "Season 01"
        anime.mkdir(parents=True)
        (anime / "Frieren - S01E01 - The Journey's End.mkv").write_bytes(b"x")
        (anime / "Frieren - S01E01 - The Journey's End.flac").write_bytes(b"x")   # a separate audio track

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_audio_only_when_asked(self):
        db = self.tmp / "p.db"
        showlib.scan(self.tmp / "podcasts", db, audio=True)
        [sh] = showlib.load_shows(db)
        self.assertEqual([e.episode for e in sh.episodes], [74, 75])

    def test_shows_keep_ignoring_sound_files(self):
        db = self.tmp / "a.db"
        showlib.scan(self.tmp / "anime", db)
        [sh] = showlib.load_shows(db)
        self.assertEqual(len(sh.episodes), 1)
        self.assertEqual(sh.episodes[0].video.suffix, ".mkv")


if __name__ == "__main__":
    unittest.main()
