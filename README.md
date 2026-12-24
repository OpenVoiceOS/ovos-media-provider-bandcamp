# ovos-media-provider-bandcamp

<!-- agent-hint
covers: what the plugin does, install, configuration, use from Python
source: ovos_media_provider_bandcamp/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) media provider plugin searches [Bandcamp](https://bandcamp.com) for albums and tracks.
The OCP pipeline loads it and asks it for music when you ask OpenVoiceOS to play something.
It replaces the OCP skill `ovos-skill-bandcamp`.

The plugin searches Bandcamp through [`py_bandcamp`](https://github.com/LeMetadatarr/py_bandcamp), which reads the public search page.
It needs an internet connection and no API key.

## Install

```bash
uv pip install --prerelease=allow ovos-media-provider-bandcamp ovos-ocp-bandcamp-plugin "ovos-ocp-pipeline-plugin>=1.5.0a1"
```

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

- `--prerelease=allow` is necessary because every release of this plugin is a prerelease, and it needs prereleases of other packages.
- The newest stable release of `ovos-ocp-pipeline-plugin` does not load media providers. Releases from 1.5.0a1 also read the media type that this plugin declares.
- `ovos-ocp-bandcamp-plugin` gets the audio from a Bandcamp page when a result plays.

## Use

Say "play Queen on Bandcamp". A request does not have to name Bandcamp.
[What a request searches](docs/requests.md) gives the words for each language.

## Configuration

The plugin needs no configuration. To change a value, put it in `mycroft.conf`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "bandcamp": {
          "enabled": true,
          "max_pages": 1
        }
      }
    }
  }
}
```

| Key | Default | Effect |
| --- | --- | --- |
| `enabled` | `true` | `false` stops the pipeline from loading the plugin. |
| `max_pages` | `1` | The most pages of Bandcamp search results that the plugin reads for each text that it searches. |

The pipeline also reads a top-level `media_providers` block, but only when its own block has no `media_providers` key.
More pages need more requests to Bandcamp.
The pipeline drops a provider that does not answer within its `max_timeout`.

## Example

This code calls the provider without OpenVoiceOS. The output depends on what Bandcamp returns.

```python
from mediavocab import MediaType, Signals

from ovos_media_provider_bandcamp import BandcampMediaProvider

provider = BandcampMediaProvider(config={"max_pages": 1})
results = provider.search(Signals(title="thriller", artist="michael jackson",
                                  medium=MediaType.MUSIC), lang="en-US")
for release in sorted(results, key=lambda r: r.match_confidence, reverse=True):
    print(release.match_confidence, release.work.title, release.uri)
```

## Documentation

| Page | What you get there |
| --- | --- |
| [What a request searches](docs/requests.md) | Which requests reach Bandcamp, and the words for each language |
| [Results, scores and errors](docs/results.md) | The fields of a result, the score, playback and failures |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ovos-media/) | Media playback and the media provider plugins |

## Credits

[`py_bandcamp`](https://github.com/LeMetadatarr/py_bandcamp) is the Bandcamp client.

## License

Apache-2.0. See [LICENSE](LICENSE).
