# What the plugin matches

<!-- agent-hint
covers: the rules that make an utterance a question, and the language coverage
source: ovos_commonqa/opm.py, ovos_commonqa/locale/, tests/test_common_query.py
generated: no
verify: python3 docs/check_examples.py
see: answers.md
-->

This page tells you which utterances the plugin treats as questions, and in which languages.

## Examples

These en-US results come from the test suite.

| Utterance | Question |
|---|---|
| `what is a computer` | yes |
| `tell me about computers` | yes |
| `what computer` | no |
| `play something` | no |
| `play some music` | no |

In the test suite, a test skill answers `what is the speed of light`. The match has these values:

```python
match.match_type            # "question:action"
match.skill_id              # "wiki.test"
match.match_data["answer"]  # "answer 1"
```

The test skill reports that it is a legacy skill. For a skill with the `@common_query` decorator, `match_type` is `question:action.<skill_id>`.

## Rules

An utterance is a question when it has three words or more, separated by spaces. It then passes the word lists below in this order. The lists are `.voc` files in `ovos_commonqa/locale/<lang>/`.

| Order | File | Result when an entry is in the utterance |
|---|---|---|
| 1 | `MiscBlacklist.voc` | not a question |
| 2 | `Weather.voc` | not a question |
| 3 | `Alerts.voc` | not a question |
| 4 | `Play.voc` | not a question |
| 5 | `QuestionWord.voc` | question |

An utterance with no entry from `QuestionWord.voc` is not a question. An entry matches whole words. The match ignores letter case and accents. It removes a mark inside a word, such as an apostrophe or a hyphen, and joins the two parts. Thus `what's` does not match the entry `what`. [Issue #119](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/issues/119) tracks this limit. Other punctuation separates words.

The plugin can receive more than one transcription of the same speech. It queries the skills with the first one that is a question, and ignores the others.

When the plugin knows no common query skill, it returns no match and does not check the utterance.

## Question words that never match

Some entries of `QuestionWord.voc` also contain an entry of a list that rejects the utterance. The rejection wins. [Issue #118](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/issues/118) tracks this limit.

| Tag | Entries that do not make a question |
|---|---|
| pt-BR | `pesquise`, `procure`, `você pode`, `você poderia`, `é` |
| fr-FR | `cherche des détails sur`, `cherche des informations sur` |
| de-DE | `ist es`, `kannst du`, `suche nach` |
| nl-NL | `is het`, `kun je` |
| da-DK | `er det`, `kan du`, `søg efter` |
| ca-ES | `cerca`, `cerca informació` |
| en-US | `can you`, `is it`, `search for` |
| es-ES | `buscar`, `puede`, `¿Puede?`, `¿lo es?` |
| gl-ES | `buscar`, `buscar información`, `podes`, `procurar`, `é` |

In pt-BR and gl-ES, `MiscBlacklist.voc` holds `é`. The match ignores accents, so the plugin rejects each utterance in these languages that has the word `é` or `e`. [Issue #118](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/issues/118) tracks this limit.

## Languages

A language needs a `QuestionWord.voc` file. A tag with no folder of its own uses the folder of a near language, when there is one. Thus es-CO reads `es-es`.

| Language | Folder | Questions | Reject lists that are missing |
|---|---|---|---|
| pt-PT | `pt-pt` | yes | `MiscBlacklist.voc` |
| pt-BR | `pt-br` | yes | none |
| es-CO | `es-es` | yes | none |
| fr-FR | `fr-fr` | yes | none |
| it-IT | `it-it` | yes | `MiscBlacklist.voc`, `Alerts.voc` |
| de-DE | `de-de` | yes | none |
| nl-NL | `nl-nl` | yes | none |
| da-DK | `da-dk` | yes | none |
| kab | `kab` | no | `MiscBlacklist.voc`, `Weather.voc`, `Alerts.voc` |
| hi-IN | not supported | no | all |
| bn-IN | not supported | no | all |
| mwr | not supported | no | all |
| ca-ES | `ca-es` | yes | none |
| en-US | `en-us` | yes | none |
| es-ES | `es-es` | yes | none |
| eu | `eu` | yes | `MiscBlacklist.voc` |
| gl-ES | `gl-es` | yes | none |

The question words are different in each language. For example, `QuestionWord.voc` holds `quem` for pt-PT, `qui` for fr-FR and `wer` for de-DE.

To add or correct words, translate the `.voc` files with OVOS Localize.

---
[Home](index.md) · [How the plugin selects an answer →](answers.md)
