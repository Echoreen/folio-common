"""Music video info files and the music video library (Tela Phase 4b, December 2026)."""
import tempfile
import unittest
from pathlib import Path

import folio_nfo as fn
from folio_common import musicvideolib


class TestMusicVideoNfo(unittest.TestCase):
    def test_write_and_read(self):
        with tempfile.TemporaryDirectory() as t:
            v = Path(t) / "SEVENTEEN" / "MAESTRO (Official MV).mkv"
            v.parent.mkdir()
            v.write_bytes(b"x")
            n = fn.MusicVideoNfo(title="MAESTRO", artists=["SEVENTEEN", "HOSHI"], album="SEVENTEEN BEST ALBUM '17 IS RIGHT HERE'",
                                 label="Official MV", year=2024, premiered="2024-04-29", runtime=4,
                                 original_title="SEVENTEEN (세븐틴) 'MAESTRO' Official MV", channel="HYBE LABELS",
                                 source_url="https://www.youtube.com/watch?v=abc", ids={"youtube": "abc"}, default_id="youtube")
            n.write(fn.music_video_nfo_path(v))
            r = fn.load(v.with_suffix(".nfo"))
            self.assertIsInstance(r, fn.MusicVideoNfo)
            self.assertEqual((r.title, r.artist, r.other_artists, r.label, r.year), ("MAESTRO", "SEVENTEEN", ["HOSHI"], "Official MV", 2024))
            self.assertEqual(r.source_id(), ("youtube", "abc"))
            self.assertIn("세븐틴", r.original_title)
            xml = v.with_suffix(".nfo").read_text()
            self.assertIn("<musicvideo>", xml)
            self.assertIn("<videotype>Official MV</videotype>", xml)
            self.assertIn('<uniqueid type="youtube" default="true">abc</uniqueid>', xml)

    def test_kodi_file_with_unknown_tags_kept(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "a.nfo"
            p.write_text("<musicvideo><title>Song</title><artist>A</artist><track>3</track></musicvideo>")
            n = fn.MusicVideoNfo.read(p)
            n.label = "Lyric Video"
            n.write()
            self.assertIn("<track>3</track>", p.read_text())

    def test_thumb_path(self):
        self.assertEqual(fn.music_video_thumb_path(Path("/m/A/Song (One Take).mkv")).name, "Song (One Take)-thumb.jpg")


class TestMusicVideoLib(unittest.TestCase):
    def test_scan(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            a = root / "SEVENTEEN"
            a.mkdir()
            (a / "MAESTRO (Official MV).mkv").write_bytes(b"x")
            (a / "MAESTRO (Official MV)-thumb.jpg").write_bytes(b"x")
            fn.MusicVideoNfo(title="MAESTRO", artists=["SEVENTEEN", "HOSHI"], label="Official MV",
                             ids={"youtube": "abc"}, default_id="youtube").write(a / "MAESTRO (Official MV).nfo")
            (a / "Super (Dance Practice).mp4").write_bytes(b"x")      # no info file: name only
            vids = musicvideolib.scan(root)
            self.assertEqual([(v.title, v.label) for v in vids], [("MAESTRO", "Official MV"), ("Super", "Dance Practice")])
            self.assertIsNotNone(vids[0].thumb)
            self.assertEqual(musicvideolib.source_ids(vids), {("youtube", "abc")})
            self.assertEqual(len(musicvideolib.for_artist(vids, "hoshi")), 1)
            self.assertEqual(len(musicvideolib.for_artist(vids, "SEVENTEEN")), 2)

    def test_split_name(self):
        self.assertEqual(musicvideolib.split_name("Jaded (Official MV)"), ("Jaded", "Official MV"))
        self.assertEqual(musicvideolib.split_name("Love Me (Not) (Lyric Video)"), ("Love Me (Not)", "Lyric Video"))
        self.assertEqual(musicvideolib.split_name("Plain"), ("Plain", ""))


if __name__ == "__main__":
    unittest.main()
