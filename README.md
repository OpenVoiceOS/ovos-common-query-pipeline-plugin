# OVOS Common Query pipeline plugin

<!-- agent-hint
covers: install, pipeline position and configuration of the common query pipeline plugin
source: ovos_commonqa/opm.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) pipeline plugin answers general knowledge questions. It sends a question to the common query skills, collects their answers and selects one. The plugin writes no answer of its own. Each answer comes from a skill.

## Install

```bash
uv pip install --prerelease=allow ovos-common-query-pipeline-plugin
```

Use the prerelease. These pages describe behaviour that the stable release 1.1.9 does not have, and release 1.1.9 requires `ovos-workshop` below version 8.

Run the command in the environment that runs [ovos-core](https://github.com/OpenVoiceOS/ovos-core). Then restart ovos-core. The `plugins` extra of ovos-core also installs this package.

You also need one or more common query skills. Without one, the plugin matches nothing.

A reranker is optional. This command also installs [ovos-flashrank-reranker-plugin](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin):

```bash
uv pip install --prerelease=allow "ovos-common-query-pipeline-plugin[reranker]"
```

## Add it to the pipeline

The default pipeline of `ovos-config` does not list this plugin. Add the ID `ovos-common-query-pipeline-plugin` to `intents.pipeline` in `mycroft.conf`.

A list in your `mycroft.conf` replaces the default list. Copy the full default list, then put the ID before `ovos-fallback-pipeline-plugin-medium`.

The plugin is one stage, with no `high`, `medium` or `low` tier. ovos-core also accepts the legacy ID `common_qa`.

## Configuration

```json
{
  "intents": {
    "ovos-common-query-pipeline-plugin": {
      "max_response_wait": 6,
      "min_self_confidence": 0.5,
      "min_reranker_score": 0.2,
      "reranker": "ovos-flashrank-reranker-plugin"
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `max_response_wait` | `4` | Longest time in seconds that the plugin waits for answers. `0` selects the default. |
| `min_self_confidence` | `0.5` | The plugin drops an answer with a lower confidence. |
| `reranker` | `ovos-flashrank-reranker-plugin` | Name of the reranker plugin to load. |
| `min_reranker_score` | `0.2` | With a reranker, the plugin drops an answer with a lower score. `null` keeps all answers. |
| `ignore_skill_scores` | `true` | With a reranker, it ranks all the answers that are left. `false` ranks only the answers with the highest confidence. |
| `min_conf` | `0.01` | No match when the highest confidence of all replies is lower. |
| `extension_time` | `1` | The plugin reads it. It does not change the length of the wait. |
| `min_response_wait` | `1` | The plugin reads it and does not use it. |

The `mycroft.conf` of `ovos-config` sets `max_response_wait` to `6`, `extension_time` to `3` and `reranker` to `ovos-flashrank-reranker-plugin`.

To configure the reranker, add a block with its name inside the plugin section. The plugin gives that block to the reranker.

The plugin reads the legacy `intents.common_query` section only when `intents.ovos-common-query-pipeline-plugin` is empty. `ovos-config` 3.0 prereleases and later fill the new section, so the plugin does not read the legacy section with them. The plugin never reads `min_conf` from the legacy section.

## Documentation

| Page | What you get there |
|---|---|
| [What the plugin matches](docs/matching.md) | The rules that make an utterance a question, and the languages |
| [How the plugin selects an answer](docs/answers.md) | The wait, the reranker and the selection |
| [Bus messages](docs/bus-messages.md) | The messages between the plugin and the skills |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/cq-pipeline/) | The common query pipeline in the full system |

## License

Apache-2.0
