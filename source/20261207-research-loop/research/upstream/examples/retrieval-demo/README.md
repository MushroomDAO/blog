# Synthetic lookup demonstration

This exploratory example demonstrates an inspectable research record. It uses eight hand-written query labels and a three-item corpus, not a sampled dataset or model benchmark. It provides no evidence of general scientific effectiveness or performance on real-world retrieval.

## Question and comparison

For this fixture, how many queries return the expected corpus item or `null` under each method?

- **Baseline:** exact string equality.
- **Alternative:** apply `strip()` and `casefold()` to the query and corpus strings before matching, then return the original corpus item.

The corpus is `Alpha`, `beta`, and `Gamma`. Queries include exact matches, case variants, surrounding whitespace, an absent term, and an empty string. The hand-written labels intentionally accept the case and whitespace variants. This choice favors the behavior being demonstrated; there is no independent test set.

## Evaluation rule

The outcome is the count of returned values equal to their expected labels. A higher count means more correct answers **on these eight cases only**. Equal counts would be a tie. This demonstration does not estimate significance or generalization. The procedure and labels are visible in `fixture.json` and `evaluate.py`.

From the repository root, run:

```sh
python3 examples/retrieval-demo/evaluate.py
python3 scripts/research_run.py check examples/retrieval-demo
```

The first command prints the complete deterministic results and writes `results.json` next to the script. It uses only Python's standard library, with no network access. The second checks the record's structure and references; it does not verify the result's meaning.

## Recorded outcome

Exact lookup returns the expected result for **4 of 8** queries. Strip-plus-casefold lookup returns it for **8 of 8**, a difference of **4 correct queries**. Both correctly return `null` for `delta` and the empty string. Query-level outputs are retained in `results.json`.

This says nothing about ambiguity after normalization, Unicode edge cases, realistic corpora, latency, or future queries. Those require a separate question and suitable data. The labels and data are a demonstration fixture, not independent evidence for adopting either method in production.

`run.json` records sources, the observed claim, unresolved real-world generalization, and the current review status. Generating results does not itself constitute independent review. Metadata uses the client date **2026-11-07**. The generated result's `record_date` comes from the fixture for reproducibility and is not a measured execution timestamp.
