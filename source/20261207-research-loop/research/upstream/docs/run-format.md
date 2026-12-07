# Optional run record: version 1

`run.json` is a compact handoff between skills. Natural-language research artifacts remain useful on their own; this record adds machine-checkable references and completion conditions. It does not run an agent or establish scientific validity.

Requires Python 3.9 or newer; no third-party packages or network access.

```sh
python3 scripts/research_run.py init runs/my-study --question "What evidence would distinguish the proposed mechanisms?"
python3 scripts/research_run.py check runs/my-study
python3 -m unittest discover -s tests -v
```

`init` refuses every existing destination, including empty directories. Optional flags are `--mode evidence|computational` and `--max-iterations N` (default 3). The question is preserved exactly. `check` reads `PATH/run.json`, prints errors, and exits 1 on invalid records; valid records exit 0. It never retrieves remote sources. The iteration limit is a recorded bound checked after the fact, not a scheduler or live spending control.

## Fields

All fields below are required. Extra fields are permitted for project-specific metadata; they are not validated. Integer fields reject booleans. Duplicate JSON property names are rejected.

| Field | Contract |
| --- | --- |
| `version` | Integer `1` |
| `question` | Nonempty string |
| `mode` | `evidence` or `computational` |
| `status` | `planning`, `running`, `blocked`, or `complete` |
| `budget` | Object: positive integer `max_iterations`; nonnegative integer `iterations_used`, no greater than the maximum |
| `sources` | Array of source objects below; IDs unique within the array |
| `claims` | Array of claim objects below; IDs unique within the array |
| `decisions` | Array of `{iteration, action, rationale}`. Iteration is an integer between 0 and `iterations_used`; both text fields are nonempty. Iteration 0 can record setup decisions. |
| `review` | `{verdict, reviewer, critical_open, notes}`. Verdict: `pending`, `pass`, `revise`, or `blocked`; reviewer and notes are strings; critical_open is a nonnegative integer. `pass` requires a named reviewer and zero critical issues. |
| `closeout` | `{answer, limitations, next_step, reason}`, all strings |

### Sources

```json
{
  "id": "S1",
  "title": "Study or artifact title",
  "location": "artifacts/result.csv",
  "accessed_at": "2026-11-07",
  "access": "full",
  "limitations": "Synthetic data; not evidence about an external population."
}
```

`id`, `title`, and `location` must be nonempty. `accessed_at` must be a valid `YYYY-MM-DD` date. `location` is an HTTP(S) URL with a host, or a relative file path inside the run directory. Local files must exist; absolute paths, parent-directory escapes, and symlinks resolving outside the run directory are rejected. Use a copied, authorized artifact when an external local file is needed. Referencing a file does not grant permission to publish it.

`access` is `full`, `partial`, or `unavailable`. Partial access requires nonempty `limitations` identifying what was available. Unavailable sources may be inventoried, but cannot be cited as claim evidence. These are self-reported access labels; the checker cannot confirm them or the content of a URL.

### Claims

```json
{
  "id": "C1",
  "text": "The result supports a bounded conclusion.",
  "kind": "inference",
  "status": "supported",
  "evidence": [
    {
      "source_id": "S1",
      "locator": "Rows 2–10, effect column",
      "relation": "supports",
      "note": "Describe exactly how this evidence bears on the claim."
    }
  ],
  "confidence": "medium",
  "limits": "The inference has not been tested on another sample."
}
```

`id` and `text` are nonempty. `kind` is `observation`, `inference`, or `hypothesis`. `confidence` is `low`, `medium`, or `high`; it is a qualitative judgment, not a probability. `limits` is a string and must be nonempty for an inference or hypothesis.

Each evidence object needs a known `source_id`, nonempty `locator` and `note`, and a `relation` of `supports` or `contradicts`. Locators should identify a section, table, page, row, result, or other recoverable passage. The checker validates their presence, not their accuracy.

| Claim status | Minimum accessible evidence |
| --- | --- |
| `supported` | At least one `supports` entry |
| `refuted` | At least one `contradicts` entry |
| `contested` | At least one entry of each relation |
| `unresolved` | No evidence required; preserve the uncertainty |

Accessible means self-reported `full` or `partial`. Repeated citations do not establish source independence. Multiple claims may refer to the same source, and one source may contain both supporting and contradictory observations.

## Completion

`status: complete` requires at least one claim, a passing review with a named reviewer and no critical issues, and nonempty values in all four closeout fields. Write “No further step within this scope” when appropriate rather than leaving `next_step` empty.

A completed review may retain unresolved claims. Its answer must explain that uncertainty and the reason for stopping. Completion means the bounded task is concluded, not that every hypothesis is confirmed. The checker cannot establish whether the prose is faithful, the reviewer is independent, the analysis is reproducible, the review occurred, or the science is correct. Check the underlying artifacts before changing the review verdict.
