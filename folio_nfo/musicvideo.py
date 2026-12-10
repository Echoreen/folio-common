"""Music video info files (Kodi's <musicvideo> format, plus a few Folio tags).

One file per video, next to it with the same name: `Spiritbox/Jaded (Official MV).nfo`.

    <musicvideo>
      <title>Jaded</title>                 the song
      <artist>Spiritbox</artist>           the song's artist: the folder it lives in (always first)
      <artist>Courtney LaPlante</artist>   other artists it's also shown under (members, features)
      <album>The Fear of Fear</album>      may be empty: many videos have no album
      <videotype>Official MV</videotype>   Folio: the label (Official MV, One Take, Fancam...)
      <year>2023</year>  <premiered>2023-09-14</premiered>
      <plot>...</plot>  <runtime>4</runtime>  (minutes, like Kodi)
      <originaltitle>Spiritbox - Jaded (Official Music Video)</originaltitle>   the title on the site
      <channel>SpiritboxVEVO</channel>     Folio: who uploaded it
      <sourceurl>https://www.youtube.com/watch?v=...</sourceurl>   Folio
      <uniqueid type="youtube" default="true">dQw4w9WgXcQ</uniqueid>   the site's id (no duplicates)
      <dateadded>2026-12-09 21:00:00</dateadded>
    </musicvideo>

Kodi, Jellyfin and Emby read title, artist, album, year, premiered, plot and runtime; they ignore the rest.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .core import INT, LIST, TEXT
from .video import _VideoBase


@dataclass
class MusicVideoNfo(_VideoBase):
    ROOT = "musicvideo"
    FIELDS = {
        "title": ("title", TEXT), "artists": ("artist", LIST), "album": ("album", TEXT),
        "label": ("videotype", TEXT), "year": ("year", INT), "premiered": ("premiered", TEXT),
        "plot": ("plot", TEXT), "runtime": ("runtime", INT), "original_title": ("originaltitle", TEXT),
        "channel": ("channel", TEXT), "source_url": ("sourceurl", TEXT), "genres": ("genre", LIST),
        "directors": ("director", LIST), "studios": ("studio", LIST), "date_added": ("dateadded", TEXT),
    }
    title: str = ""
    artists: list[str] = field(default_factory=list)
    album: str = ""
    label: str = ""
    year: int | None = None
    premiered: str = ""
    plot: str = ""
    runtime: int | None = None
    original_title: str = ""
    channel: str = ""
    source_url: str = ""
    genres: list[str] = field(default_factory=list)
    directors: list[str] = field(default_factory=list)
    studios: list[str] = field(default_factory=list)
    date_added: str = ""

    @property
    def artist(self) -> str:
        """The song's artist (the folder the video is in)."""
        return self.artists[0] if self.artists else ""

    @property
    def other_artists(self) -> list[str]:
        """Members, featured artists: the video is shown on their pages too (stored once)."""
        return self.artists[1:]

    def source_id(self) -> tuple[str, str]:
        """(site, id), e.g. ("youtube", "dQw4w9WgXcQ"); ("", "") if none."""
        if self.default_id and self.ids.get(self.default_id):
            return self.default_id, self.ids[self.default_id]
        return next(iter(self.ids.items()), ("", ""))


def music_video_nfo_path(video: Path) -> Path:
    return Path(video).with_suffix(".nfo")


def music_video_thumb_path(video: Path) -> Path:
    """Where to save a new thumbnail (Kodi naming): `Jaded (Official MV)-thumb.jpg`."""
    v = Path(video)
    return v.parent / f"{v.stem}-thumb.jpg"
