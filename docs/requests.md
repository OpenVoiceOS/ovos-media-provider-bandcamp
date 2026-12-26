# What a request searches

<!-- agent-hint
covers: which requests reach the provider, how it removes the service name, the words for each language
source: ovos_media_provider_bandcamp/__init__.py, ovos_media_provider_bandcamp/locale/, test/test_spoken_requests.py
generated: no
verify: python3 docs/check_examples.py
see: results.md
-->

This page says which requests reach Bandcamp and which text the plugin searches for.

## Requests that reach the plugin

The plugin declares one media type, music.
The OCP pipeline asks it about music requests, adult audio included, and about requests with no media type.
It does not ask it about other media types.

The plugin makes no search without a title or an artist.
The pipeline can give no title, for example for a request that names only a kind of media.
The pipeline also skips the plugin for a session that has `bandcamp` in its `blacklisted_skills`.

## The name of the service

A request can name Bandcamp. The plugin removes the name before it searches.

| Language | Text that the plugin gets | First text searched |
| --- | --- | --- |
| `pt-PT` | `queen no bandcamp` | `queen` |
| `en-US` | `queen on bandcamp` | `queen` |
| `en-US` | `queen on band camp` | `queen` |
| `en-US` | `queen` | `queen` |
| `en-US` | `band camp stories` | `band camp stories` |
| `en-US` | `bandcamp` | no search |

The name can also be part of a title.
For `bandcamp sessions`, the plugin searches for `bandcamp sessions` and for `sessions`.
When the text ends with one of the words below and the name, the plugin searches only for the text without them.

## Languages

The words come before `bandcamp` or `band camp`.
`bandcamp` alone also counts as the name, and `band camp` alone does not.

| Language | Words file | Words before the name |
| --- | --- | --- |
| `pt-PT` | `pt-PT` | `em`, `no` |
| `pt-BR` | `pt-PT` | `em`, `no` |
| `es-CO` | `es-ES` | `en` |
| `fr-FR` | `fr-FR` | `sur`, `avec`, `dans`, `au`, `à`, `depuis` |
| `it-IT` | `it-IT` | `su`, `in`, `a`, `con` |
| `de-DE` | `de-DE` | `mit`, `auf`, `per`, `in` |
| `nl-NL` | `nl-NL` | `in`, `op`, `bij` |
| `da-DK` | `da-DK` | `på`, `i` |
| `kab` | not supported, uses `en-US` | `on`, `in`, `at`, `from` |
| `hi-IN` | not supported, uses `en-US` | `on`, `in`, `at`, `from` |
| `bn-IN` | not supported, uses `en-US` | `on`, `in`, `at`, `from` |
| `mwr` | not supported, uses `en-US` | `on`, `in`, `at`, `from` |
| `ca-ES` | `ca-ES` | `en` |
| `en-US` | `en-US` | `on`, `in`, `at`, `from` |
| `es-ES` | `es-ES` | `en` |
| `gl-ES` | `gl-ES` | `en`, `de` |
| `pl-PL` | `pl-PL` | `na`, `w`, `przy` |
| `ru-RU` | `ru-RU` | `на`, `в` |

A language without a file uses the file of a close language, as the table shows for `pt-BR` and `es-CO`.
A language with no close language uses the `en-US` words.
The files are `ovos_media_provider_bandcamp/locale/<language>/bandcamp.voc`.

## The artist

A Python caller can set the artist of the request.
The plugin then puts the artist before each text that it searches.
With an artist and no title, it searches for the artist.
The OCP pipeline puts the words of the request in the title and sets no artist.

---
[Home](index.md) · [Next →](results.md)
