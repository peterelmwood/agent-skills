# The optional dictionary file

`scripts/ste_dictionary.py` looks words up in a dictionary file that the user supplies. The skill works without it. No ASD-STE100 dictionary ships with this skill, and the script can't create one. If there is no dictionary file, the script uses the [built-in word list](#built-in-word-list).

## Rights

ASD owns the copyright in ASD-STE100. The Copyright notices page of Issue 9 forbids reproduction, in whole or in part, without ASD's written authority, and gives standing permission to some kinds of organization. A dictionary file made from the standard can be a reproduction, so the user decides if they have the right to make or use one.

- Do not write a dictionary file from the standard, from its PDF, or from memory.
- Do not extract text from a PDF whose settings disallow copying. The official Issue 9 PDF has that setting.
- Do not put a dictionary file in this skill's folder or in a public repository. The `.skill` archive packages everything in the folder.

A file made from the user's own approved terminology, or from a word list with an open licence, does not have these limits. Name its real source in `standard`, so that results are not presented as STE.

## Location

The default is `~/.asd-ste100/dictionary.jsonl`. Use `--dictionary PATH` for a different file, for example one for each issue of the standard.

## Format

UTF-8 text with one JSON object on each line. The first line is a header. Each other line is one entry. These words are invented:

```json
{"standard": "Example list", "issue": "1"}
{"word": "BLORP", "pos": "v", "status": "approved", "meaning": "To make a thing round", "forms": ["BLORPS", "BLORPED"], "page": "12"}
{"word": "blorp", "pos": "n", "status": "not_approved", "alternatives": ["ROUNDNESS (n)"]}
```

| Field | Needed | Contents |
|---|---|---|
| `standard`, `issue` | header | Source of the list and its issue, both as text |
| `kind` | no | Header only. `dictionary` (the default), or `suggestions` for a [suggestion list](#built-in-word-list) |
| `word` | always | One word, or a phrase |
| `pos` | always | Part of speech, for example `v`, `n`, `adj` |
| `status` | always | `approved` or `not_approved` |
| `meaning` | if approved | The approved meaning |
| `alternatives` | no | List of suggested replacements |
| `forms` | no | List of other listed forms. Only these match; the script does not guess forms. |
| `page` | no | Page in the source, shown in results so that they can be checked |

Use one entry for each part of speech or meaning, so a word can have several. If any line is wrong, the script lists the wrong lines and does not use the file.

## Built-in word list

`microsoft-word-list.jsonl` is adapted from the [Microsoft Writing Style Guide](https://github.com/MicrosoftDocs/microsoft-style-guide) by Microsoft and contributors. The source and this adaptation are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It is a selection: entries are shortened and reworded, word forms are added, and entries that disagreed with the live guide in December 2026 were corrected or left out. Microsoft does not endorse it. Keep the `notice` in the header if you copy the file.

The list gives plain-language advice, not ASD-STE100 status. To use it when you also have a dictionary file, give its path with `--dictionary`.

A list with `"kind": "suggestions"` in its header needs only `word` and `guidance` in each entry. `alternatives`, `forms` and `page` are optional. An invented example:

```json
{"standard": "Example tips", "issue": "1", "kind": "suggestions"}
{"word": "frindle", "guidance": "Don't use as a verb.", "alternatives": ["zant"], "forms": ["frindled"]}
```
