"""Requests as people say them, with a stand-in for the Bandcamp client."""
from unittest.mock import patch

import pytest
from mediavocab import MediaType, Release, Signals, Work

from ovos_media_provider_bandcamp import BandcampMediaProvider


def release(title, artist):
    return Release(work=Work(title=title, media_type=MediaType.MUSIC, credits=[
        {"entity": {"name": artist, "kind": "person"}, "role": "artist",
         "relation_role": "performer"}]), uri=f"https://bandcamp.test/{title}")


def search(title, lang="en-US", found=(), asked=None):
    with patch("ovos_media_provider_bandcamp.BandCamp.search", return_value=found) as client:
        results = BandcampMediaProvider().search(Signals(title=title, medium=MediaType.MUSIC), lang)
    if asked is not None:
        asked += [c.args[0] for c in client.call_args_list]
    return results


def sent(title, lang):
    asked = []
    search(title, lang, asked=asked)
    return asked[0] if asked else None



@pytest.mark.parametrize("lang,title,query", [
    ("en-US", "queen on bandcamp", "queen"),
    ("pt-PT", "queen no bandcamp", "queen"),
    ("es-ES", "queen en bandcamp", "queen"),
    ("fr-FR", "queen sur bandcamp", "queen"),
    ("de-DE", "queen auf bandcamp", "queen"),
    ("it-IT", "queen su bandcamp", "queen"),
    ("nl-NL", "queen op bandcamp", "queen"),
    ("ca-ES", "queen en bandcamp", "queen"),
    ("gl-ES", "queen en bandcamp", "queen"),
    ("da-DK", "queen på bandcamp", "queen"),
    ("pl-PL", "queen na bandcamp", "queen"),
    ("ru-RU", "queen на bandcamp", "queen"),
    ("en-US", "bandcamp", None),
    ("en-US", "queen", "queen"),
    ("en-US", "queen on band camp", "queen"),
    ("en-US", "band camp stories", "band camp stories"),
])
def test_the_name_of_the_service_is_not_searched(lang, title, query):
    assert sent(title, lang) == query


@pytest.mark.parametrize("title,best", [
    ("thriller by michael jackson", "Thriller"),
    ("michael jackson thriller", "Thriller"),
    ("thriller", "Thriller"),
    ("oasis on bandcamp", "Wonderwall"),
])
def test_the_title_and_the_artist_give_the_score(title, best):
    found = [release("Snowman", "Sia"), release("Wonderwall", "Oasis"),
             release("Thriller", "Michael Jackson")]
    scores = {r.work.title: r.match_confidence for r in search(title, found=found)}
    assert scores.pop(best) >= 0.7
    assert max(scores.values()) <= 0.5


def test_it_serves_music():
    assert BandcampMediaProvider.SERVED_MEDIA == {MediaType.MUSIC}


@pytest.mark.parametrize("title,best", [
    ("bandcamp sessions", "Bandcamp Sessions"),
    ("sessions on bandcamp", "Sessions"),
    ("sessions", "Sessions"),
    ("bandcamp thriller", "Thriller"),
])
def test_a_title_can_contain_the_name_of_the_service(title, best):
    found = [release("Sessions", "Sia"), release("Bandcamp Sessions", "Oasis"),
             release("Thriller", "Michael Jackson")]
    results = search(title, found=found)
    assert max(results, key=lambda r: r.match_confidence).work.title == best
