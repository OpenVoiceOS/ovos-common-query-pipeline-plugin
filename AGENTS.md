# AGENTS.md

This repository holds the common query pipeline plugin for OpenVoiceOS. It sends a question to the common query skills and selects one answer.

## Map

| Path | What it holds |
|---|---|
| `ovos_commonqa/opm.py` | all the code. The entry point is `ovos_commonqa.opm:CommonQAService` |
| `ovos_commonqa/locale/<lang>/*.voc` | the word lists that make an utterance a question |
| `ovos_commonqa/version.py` | the version. The release workflows write it |
| `tests/` | the test suite |
| `tests/ovos_tskill_fakewiki/` | the test skill, a package that the tests import |
| `docs/` | user documentation. `docs/check_examples.py` compares its tables with the code |
| `pyproject.toml` | dependencies, extras and the `opm.pipeline` entry point |

## Test and lint

`.github/workflows/build-tests.yml` installs the test skill and the `test` extra, then runs `tests/`:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow ./tests/ovos_tskill_fakewiki -e '.[test]'
.venv/bin/pytest tests
```

`.github/workflows/lint.yml` runs `ruff check .` and `actionlint` through the shared workflow. A ruff finding does not fail the job. An `actionlint` finding in a workflow file fails it.

`.github/workflows/locale-check.yml` checks `ovos_commonqa/locale`. `.github/workflows/opm-check.yml` checks the plugin entry point.

For the documentation:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

- A query ends at `max_response_wait`, also when a skill continues to send `searching`.
- An early `searching` reply does not make the wait shorter.

The two query paths:

- `match()` and the `common_query.question` handler apply the same `min_conf` floor.
- `match()` sends no `question:action` message. The `common_query.question` handler sends one.

Messages and sessions:

- Do not call `Message.response()` on `question:query`. Use `reply()` with the topic name.
- A query takes its language from the message. It takes the session language only when the message names none.
- A session with `None` for `blacklisted_skills` must not raise an error.

## Release

Do not edit `ovos_commonqa/version.py` or `CHANGELOG.md`. A merge to `dev` publishes an alpha release. A merge that changes only documentation pages and figures publishes nothing. Use conventional commit titles.
