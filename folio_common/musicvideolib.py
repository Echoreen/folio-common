"""Music video library: `media/music-videos/<Artist>/<Song> (<Label>).<ext>` with a `.nfo` next to each.

Flat per artist (no album folders). The info file (folio_nfo.MusicVideoNfo) says the song, its
artist and other artists it's shown under, the album (may be empty), the label and the source id.
No Qt. Numa uses this to avoid duplicates; Luma and Arca will use it to show videos (Tela Phase 7).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from folio_nfo import MusicVideoNfo, NfoError, music_video_nfo_path

VIDEO_EXTS = (".mkv", ".mp4", ".webm", ".mov", ".m4v", ".avi")
_NAME = re.compile(r"^(?P<song>.+?)\s*\((?P<label>[^()]+)\)$")


@dataclass
class MusicVideo:
    path: Path
    title: str
    artist: str
    other_artists: list[str] = field(default_factory=list)
    album: str = ""
    label: str = ""
    year: int | None = None
    site: str = ""
    source_id: str = ""
    thumb: Path | None = None

    @property
    def all_artists(self) -> list[str]:
        return [self.artist, *self.other_artists]


def split_name(stem: str) -> tuple[str, str]:
    """`Jaded (Official MV)` -> ("Jaded", "Official MV"); no brackets -> (stem, "")."""
    m = _NAME.match(stem.strip())
    return (m["song"].strip(), m["label"].strip()) if m else (stem.strip(), "")


def read_one(video: Path) -> MusicVideo:
    video = Path(video)
    song, label = split_name(video.stem)
    mv = MusicVideo(video, song, video.parent.name, label=label)
    nfo = music_video_nfo_path(video)
    if nfo.is_file():
        try:
            n = MusicVideoNfo.read(nfo)
        except (NfoError, OSError):
            n = None
        if n is not None:
            mv.title = n.title or mv.title
            mv.artist = n.artist or mv.artist
            mv.other_artists = n.other_artists
            mv.album, mv.label = n.album, n.label or mv.label
            mv.year = n.year
            mv.site, mv.source_id = n.source_id()
    for ext in (".jpg", ".png", ".webp"):
        t = video.with_name(f"{video.stem}-thumb{ext}")
        if t.is_file():
            mv.thumb = t
            break
    return mv


def scan(root) -> list[MusicVideo]:
    """Every music video under root (one folder per artist)."""
    root = Path(root)
    out = []
    if not root.is_dir():
        return out
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        for f in sorted(d.iterdir()):
            if f.is_file() and f.suffix.lower() in VIDEO_EXTS and not f.name.startswith("."):
                out.append(read_one(f))
    return out


def source_ids(videos) -> set[tuple[str, str]]:
    """{("youtube", "abc123"), ...}: what's already in the library."""
    return {(v.site, v.source_id) for v in videos if v.source_id}


def for_artist(videos, name: str) -> list[MusicVideo]:
    """Videos to show on an artist's page: theirs, plus ones they're also listed on."""
    k = name.casefold()
    return [v for v in videos if any(a.casefold() == k for a in v.all_artists)]
