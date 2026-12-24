# How the plugin selects an answer

<!-- agent-hint
covers: the wait for answers, the filters, the reranker and the selection
source: ovos_commonqa/opm.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you how long the plugin waits for the skills, and which answer it selects.

```mermaid
sequenceDiagram
    participant C as ovos-core
    participant P as plugin
    participant S as skills
    C->>P: match(utterances, lang, message)
    P->>S: question:query
    S-->>P: question:query.response
    P->>P: select one answer
    P-->>C: IntentHandlerMatch
    C->>S: question:action.{skill_id}
```

*The plugin asks the skills, selects one answer and returns a match. ovos-core then sends the message to the winning skill.*

## How long it waits

The plugin waits for `max_response_wait` seconds. The default is 4 seconds, and the `mycroft.conf` of `ovos-config` sets 6.

It stops earlier only when each known skill sends an answer. A reply with no answer does not count. Thus one skill that cannot answer makes the plugin wait the full time. [Issue #120](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/issues/120) tracks this limit.

The plugin does not wait for a skill that the session blacklists. When the session blacklists all the known skills, the plugin waits the full time and returns no match.

A skill can send `searching: true`, but this does not make the wait longer. `extension_time` has no effect on the length of the wait.

The reranker runs after the wait, so it adds to the total time.

ovos-core 3.7 prereleases and later limit each `match` call with `intents.match_timeout`, which is 10 seconds by default. Keep `max_response_wait` below that limit.

## Which answers stay

The plugin drops these answers:

- an answer with a confidence below `min_self_confidence`
- an answer from a skill that the session blacklists

## Selection without a reranker

The answer with the highest confidence wins. When two or more answers have that confidence, the plugin takes the last different text that arrived.

## Selection with a reranker

The plugin loads the reranker that `reranker` names. The reranker must register in the `opm.solver.multiple_choice` entry point group. The plugin does not load a plugin from the `opm.agents.reranker` group. When the named reranker is not installed, the plugin works without one.

With `ignore_skill_scores` set to `true`, the reranker ranks all the answers that are left, and their confidence does not count. With `false`, it ranks only the answers with the highest confidence.

The plugin then drops each answer with a score below `min_reranker_score`. The first answer that is left wins. When no answer is left, the plugin returns no match, and ovos-core tries the next pipeline stage.

## The last check

The plugin compares `min_conf` with the highest confidence of the replies. An answer that `min_self_confidence` or the reranker dropped counts in this comparison. An answer from a blacklisted skill does not count.

The `conf` field of the match data holds that highest value. It can be different from the confidence of the winning answer.

---
[← What the plugin matches](matching.md) · [Home](index.md) · [Bus messages →](bus-messages.md)
