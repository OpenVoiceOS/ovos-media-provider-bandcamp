# Results, scores and errors

<!-- agent-hint
covers: the search method, the fields of a result, the score, playback, failures
source: ovos_media_provider_bandcamp/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: requests.md
-->

This page says what `BandcampMediaProvider.search` takes and returns, and how it fails.

## Parameters

| Parameter | Default | Use |
| --- | --- | --- |
| `signals` | none, necessary | The plugin reads `title` and `artist`. |
| `lang` | `en-us` | Selects the words that name the service. |
| `supported_playback_types` | `None` | Not used. |
| `blocked_genres` | `None` | Not used. |
| `region` | `None` | Not used. |
| `session_id` | `None` | Not used. |

## The fields of a result

The method returns a list of `mediavocab.Release` objects, one for each album or track address.
It returns no artists and no labels.
The list is not in the order of the score.

| Field | Content |
| --- | --- |
| `uri` | The address of the album page or track page |
| `work.title` | The title |
| `work.credits` | The artist, when the search page names one |
| `work.media_type` | Music |
| `image` | The cover image, when the search page has one |
| `match_confidence` | The score, from 0.0 to 1.0 |

## The score

The score compares the searched text with the title, the artist, and both together.

- The comparison with the title or with the artist gives 0.9 at most.
- The comparison with both together can give 1.0.
- The score is the higher of these values. A request with only a long title can score more than 0.9 when the name of the artist is short.
- When the plugin searches for two texts, a match with the second text loses 0.01.

The plugin does not remove results with a low score.
The OCP pipeline changes the score to a scale from 0 to 100 and removes results below its `min_score`.
It keeps at most 50 results from one provider search.

## Playback

A result holds the address of a Bandcamp page, not of an audio file.
The player needs `ovos-ocp-bandcamp-plugin` to get the audio from the page.

That plugin accepts an address that contains `bandcamp.` or starts with `bandcamp`.
This provider returns the plain address of the page.
A page on a domain of the artist can have an address without `bandcamp.`, and that plugin does not accept it.
If no other stream extractor accepts the address, the player gets the address of the page, not of an audio file.
[Issue 11](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp/issues/11) follows this limit.

For an album page, `ovos-ocp-bandcamp-plugin` gives one audio stream, not the list of tracks.
[Issue 12](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp/issues/12) follows this limit.

## Failures

When the search raises an error, the method returns an empty list and writes `Bandcamp search failed` to the log.
The caller gets the same empty list as for a search with no match.
Bandcamp can refuse a search with a bot check, and you can then hear that nothing was found.
[Issue 8](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp/issues/8) follows this limit.

---
[← Prev](requests.md) · [Home](index.md)
