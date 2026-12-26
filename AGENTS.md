# ovos-media-provider-bandcamp

A MediaProvider plugin for OpenVoiceOS that searches Bandcamp for music.
The OCP pipeline loads it from the `opm.media.provider` entry point `bandcamp`.

## Map

| Path | Content |
| --- | --- |
| `ovos_media_provider_bandcamp/__init__.py` | `BandcampMediaProvider` and its score function |
| `ovos_media_provider_bandcamp/locale/<lang>/bandcamp.voc` | Words that name the service |
| `ovos_media_provider_bandcamp/version.py` | Version, written by the release workflow. Do not edit it |
| `test/test_provider.py` | Search results and the empty request |
| `test/test_spoken_requests.py` | Service name removal, scores and the served media type |
| `docs/` | User documentation. `docs/check_examples.py` compares it with the source |
| `.github/workflows/` | Calls to the reusable workflows of `OpenVoiceOS/gh-automations` |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test/
python3 docs/check_examples.py
```

- `build_tests.yml` builds the package, installs it with the `test` extra and runs `test/`.
- `coverage.yml` runs `test/` with coverage of `ovos_media_provider_bandcamp`.
- `lint.yml` runs `ruff check` (advisory) and `actionlint` (a finding fails the job).
- `license_tests.yml`, `pip_audit.yml` and `repo-health.yml` check licenses, known vulnerabilities and repository files.

## Rules

- The tests replace `BandCamp.search` with a stand-in, so they use no network.
- `SERVED_MEDIA` is music only. `test_it_serves_music` enforces it.
- The service name is not searched. `test_the_name_of_the_service_is_not_searched` holds a case for each language file.
- Package data holds `locale/*/*.voc` only. Another kind of locale file needs a change in `pyproject.toml`.

## Releases

- A merged pull request to `dev` publishes an alpha release (`release_workflow.yml`).
  A pull request that changes only documentation publishes none. `docs/check_examples.py` is not documentation.
  A pull request from `allcontributors[bot]` or `pre-commit-ci[bot]` also publishes none.
