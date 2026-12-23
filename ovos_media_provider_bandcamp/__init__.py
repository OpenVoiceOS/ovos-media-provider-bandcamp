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
from typing import ClassVar, Dict, List, Optional, Set

from ovos_spec_tools.resources import LocaleResources
from ovos_utils.log import LOG

from mediavocab import Entity, MediaType, Release, Signals
from mediavocab.text import fuzzy_ratio, token_sort_ratio

from ovos_plugin_manager.templates.media_provider import MediaProvider

from py_bandcamp import BandCamp


def _confidence(query: str, title: str, artist: str) -> float:
    """How well ``query`` matches a title, an artist, or both together, 0.0-1.0.

    A title or an artist alone gets 0.9 at most: many songs have the name of something else.
    """
    alone = max(fuzzy_ratio(query, title), token_sort_ratio(query, title), fuzzy_ratio(query, artist))
    return max(0.9 * alone, token_sort_ratio(query, f"{title} {artist}") if artist else 0.0)


class BandcampMediaProvider(MediaProvider):
    """Search Bandcamp's public catalog and return playable music releases."""

    name: ClassVar[str] = "bandcamp"

    # the pipeline ranks a provider that declares no type last
    SERVED_MEDIA: ClassVar[Set[MediaType]] = {MediaType.MUSIC}

    def __init__(self, config: Optional[dict] = None):
        super().__init__(config)
        self._locale = LocaleResources(join(dirname(__file__), "locale"))
        self.max_pages = self.config.get("max_pages", 1)

    def _queries(self, title: str, lang: str) -> List[str]:
        """The texts to compare with a result: "queen on bandcamp" gives ["queen"].

        Without a preposition the name can be a part of the title, so "bandcamp sessions"
        gives itself and "sessions". Nothing for the name alone.
        """
        # a language without the file uses the English one: it is a brand name
        voc_lang = lang if self._locale.voc_list("bandcamp", lang) else "en-US"
        title = " ".join(title.split())
        short = " ".join(self._locale.remove_voc(title, "bandcamp", voc_lang).split())
        with_preposition = tuple(f" {s}" for s in self._locale.voc_list("bandcamp", voc_lang)
                                 if s != "bandcamp")
        if not short or title.lower().endswith(with_preposition):
            return [short] if short else []
        return list(dict.fromkeys((title, short)))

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
        artist = (signals.artist or "").strip()
        queries = self._queries(signals.title or "", lang)
        if artist:
            queries = [f"{artist} {q}".strip() for q in queries or [""]]

        found: Dict[str, Release] = {}
        try:
            for query in queries:
                for item in BandCamp.search(query, albums=True, tracks=True,
                                            artists=False, labels=False,
                                            max_pages=self.max_pages):
                    if isinstance(item, Release):
                        credits = item.work.credits
                        name = credits[0].entity.name if credits else ""
                        # one point less for the second text: on a tie the full title wins
                        item.match_confidence = max(
                            0.0, *(_confidence(q, item.work.title, name) - i / 100
                                   for i, q in enumerate(queries)))
                        found.setdefault(item.uri, item)
                    elif isinstance(item, Entity):
                        # artist/label identity hits are not playable
                        continue
        except Exception:
            LOG.exception("Bandcamp search failed")
            return []
        return list(found.values())
