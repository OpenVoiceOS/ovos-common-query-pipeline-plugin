# Bus messages

<!-- agent-hint
covers: the messages that the plugin sends and receives
source: ovos_commonqa/opm.py
generated: no
verify: python3 docs/check_examples.py
see: answers.md
-->

This page is for a developer of a skill, or of a component that asks the plugin a question.

| Topic | Sender | Data |
|---|---|---|
| `ovos.common_query.ping` | plugin, when it starts | none |
| `ovos.common_query.pong` | skill | `skill_id`, `is_classic_cq` |
| `question:query` | plugin | `phrase` |
| `question:query.response` | skill | `phrase`, `skill_id`, and then `searching` or `answer` with `conf` |
| `question:action.<skill_id>` | ovos-core or plugin | the data of the winning reply, with `phrase` and `conf` |
| `question:action` | ovos-core or plugin | the same, for a skill with the legacy class |
| `common_query.question` | another component | `utterance`, and optionally `lang` |
| `enclosure.mouth.think` | plugin, when a query starts | none |
| `enclosure.mouth.reset` | plugin, when the wait ends | none |

## A skill that answers

The `@common_query` decorator of [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) does this exchange for you. The [skill page of the manual](https://openvoiceos.github.io/beta-technical-manual/common-query/) shows how to write such a skill.

1. The skill sends `ovos.common_query.pong` when it loads, and as a reply to each ping. The plugin matches no utterance until it knows one skill.
2. The plugin sends `question:query`.
3. The skill replies on `question:query.response` with `answer` and `conf`. Both fields are necessary for an answer. A skill with no answer replies with no `answer` field.
4. When the skill wins, it receives the `question:action` message and speaks the answer. The plugin itself does not speak.

A `pong` with no `is_classic_cq` field, or with `true`, marks a legacy skill. The plugin then logs a warning and uses the topic `question:action`.

The plugin links a reply to a query by the session ID of the message.

## A component that asks

Send `common_query.question` with `utterance` to run one query. The optional `lang` field sets the language that the reranker receives. The plugin does not apply the [question rules](matching.md) to it. When an answer wins, the plugin sends the `question:action` message itself.

---
[← How the plugin selects an answer](answers.md) · [Home](index.md)
