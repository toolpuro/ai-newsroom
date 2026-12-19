# Editorial contract (schema_version 1)

The editorial file is the hand-over point between an AI writer and deterministic code. Keeping it
small and strict is what makes the rest of the pipeline reliable.
`python -m newsroom validate FILE` checks it and lists every problem it finds.

## Top level

| Field | Type | Rule |
|---|---|---|
| `schema_version` | int | `1` |
| `edition` | string | Used in output file names |
| `title` | string | At most 80 characters |
| `language` | string | For example `en` |
| `stories` | list | At least one |
| `segments` | list | The narration, in order |
| `scenes` | list | In the order they are spoken |

## Stories

```json
{"id": "s2", "headline": "≤ 90 characters", "sources": [{"name": "Model card", "url": "https://…"}]}
```

Every source URL must be HTTPS. In production, sources must be primary (the company, regulator,
court, paper or filing), not an aggregator. That rule is editorial and cannot be checked by code.

## Segments

```json
{"story": "s2", "text": "Narration exactly as it will be spoken."}
```

No labels such as "Story one:" inside `text`. A speech engine reads whatever is there.

## Scenes

Every scene has `type`, `title` (≤ 60 characters) and `anchor`.

| Type | Extra fields |
|---|---|
| `title` | optional `subtitle` |
| `bullets` | `story`, `source`, 1–4 `items` (`anchor`, `label` ≤ 40, optional `detail` ≤ 70) |
| `timeline` | same as `bullets` |
| `metric` | `story`, `source`, `metric` (`value`, optional `unit`, `qualifier`, `anchor`, optional `caption`) |
| `end` | optional `subtitle` |

`source` is an index into that story's `sources`. Its name is shown on screen.
`qualifier` is `exact`, `approx` (≈), `over` (>) or `under` (<). Never round a figure up into a
stronger claim.

## Anchors

An anchor is a short phrase copied **verbatim** from the narration. Matching ignores case, accents
and punctuation, but not words. It must occur **exactly once** in the whole narration, so
"the model" is usually a bad anchor and "82 million parameters" a good one.

The validator checks anchors against the text. The storyboard checks them again against the timed
words, then:
- a scene starts when its anchor starts (the first scene starts at 0)
- a list item, timeline step or number appears when its anchor starts
- an item spoken outside its own scene is an error
