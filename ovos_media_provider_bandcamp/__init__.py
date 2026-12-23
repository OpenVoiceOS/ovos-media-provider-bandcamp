"""Bandcamp MediaProvider plugin for OVOS.

Wraps the :mod:`py_bandcamp` scraper client and exposes Bandcamp search to the
OCP pipeline as a :class:`~ovos_plugin_manager.templates.media_provider.MediaProvider`.
Replaces the deprecated OCP search skill ``ovos-skill-bandcamp``.

``py_bandcamp`` already emits :class:`mediavocab.Release` objects directly from
``BandCamp.search`` (and the per-type ``search_albums`` / ``search_tracks``
helpers), so this provider is a thin routing/filtering shim over the public
search API.
"""
from os.path import dirname, join
from typing import ClassVar, List, Optional, Set

from ovos_spec_tools.resources import LocaleResources
from ovos_utils.log import LOG
from ovos_utils.parse import MatchStrategy, fuzzy_match

from mediavocab import Entity, MediaType, Release, Signals

from ovos_plugin_manager.templates.media_provider import MediaProvider

from py_bandcamp import BandCamp


def _confidence(query: str, title: str, artist: str = "") -> float:
    """How well ``query`` matches a title, an artist, or both together, 0.0-1.0.

    A title or an artist alone gets 0.9 at most: many songs have the name of something else.
    """
    query, title, artist = query.lower(), (title or "").lower(), (artist or "").lower()
    score = 0.9 * fuzzy_match(query, title)
    if artist:
        score = max(score, 0.9 * fuzzy_match(query, artist),
                    fuzzy_match(query, f"{title} {artist}",
                                strategy=MatchStrategy.TOKEN_SORT_RATIO))
    return score


class BandcampMediaProvider(MediaProvider):
    """Search Bandcamp's public catalog and return playable music releases."""

    name: ClassVar[str] = "bandcamp"

    # the pipeline ranks a provider that declares no type last
    SERVED_MEDIA: ClassVar[Set[MediaType]] = {MediaType.MUSIC}

    def __init__(self, config: Optional[dict] = None):
        super().__init__(config)
        self._locale = LocaleResources(join(dirname(__file__), "locale"))
        self.max_pages = self.config.get("max_pages", 1)

    def _without_service(self, title: str, lang: str) -> str:
        """``title`` without the name of the service: "queen on bandcamp" -> "queen"."""
        # a language without the file uses the English one: it is a brand name
        voc_lang = lang if self._locale.voc_list("bandcamp", lang) else "en-US"
        return " ".join(self._locale.remove_voc(title, "bandcamp", voc_lang).split())

    def search(self, signals: Signals, lang: str = "en-us", *,
               supported_playback_types: Optional[Set[str]] = None,
               blocked_genres: Optional[Set[str]] = None,
               region: Optional[str] = None,
               session_id: Optional[str] = None) -> List[Release]:
        """Search Bandcamp for ``signals.title`` (optionally scoped by
        ``signals.artist``) and return candidate music :class:`Release` objects.

        Albums and tracks are returned as ``Release`` objects by py_bandcamp;
        artist/label hits (yielded as :class:`mediavocab.Entity`) are dropped —
        a MediaProvider returns playables, not identities.
        """
        title = self._without_service(signals.title or "", lang)
        artist = (signals.artist or "").strip()
        query = " ".join(p for p in (artist, title) if p).strip()
        if not query:
            return []

        results: List[Release] = []
        try:
            for item in BandCamp.search(query, albums=True, tracks=True,
                                        artists=False, labels=False,
                                        max_pages=self.max_pages):
                if isinstance(item, Release):
                    credits = item.work.credits
                    item.match_confidence = _confidence(
                        query, item.work.title, credits[0].entity.name if credits else "")
                    results.append(item)
                elif isinstance(item, Entity):
                    # artist/label identity hits are not playable
                    continue
        except Exception:
            LOG.exception("Bandcamp search failed")
            return []
        return results
