---
license: cc-by-4.0
language:
  - en
tags:
  - office-agent
  - reinforcement-learning
  - ooxml
  - synthetic
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: train
        path: officerl_500.parquet
      - split: validation
        path: officerl_val_96.parquet
---

# OfficeRL-500

Fully synthetic, deterministically verified Office-editing RL datasets across Excel, Word, and PowerPoint, built via the **synth-doc** route of **OfficeRL** and verified against the 675-rule **OfficeRL-Rules** OOXML scorer.

- **Paper**: *OfficeRL: Training Office-Editing Agents via Verified Task Synthesis*
- **Code**: [baidu-frontier-research/OfficeRL](https://github.com/baidu-frontier-research/OfficeRL)
- **Model**: [baidu-frontier-research/OfficeRL-9B](https://huggingface.co/baidu-frontier-research/OfficeRL-9B)

## Splits & Composition

Disjoint training (`officerl_500.parquet`) and held-out validation (`officerl_val_96.parquet`) splits by application and goal count `k`. *Rules* shows distinct rules exercised (for validation, count shared with train in parentheses):

| Split | File | App | k=1 | k=2 | k=4 | k=6 | Tasks | Goals | Rules |
| --- | --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `train` | `officerl_500.parquet` | Excel | 75 | 50 | 25 | 25 | 175 | 425 | 138 |
| `train` | `officerl_500.parquet` | Word | 75 | 50 | 25 | 25 | 175 | 425 | 188 |
| `train` | `officerl_500.parquet` | PowerPoint | 75 | 50 | 25 | 25 | 175 | 425 | 167 |
| **`train`** | **`officerl_500.parquet`** | **Total** | **225** | **150** | **75** | **75** | **525** | **1,275** | **493** |
| `validation` | `officerl_val_96.parquet` | Excel | 8 | 8 | 8 | 8 | 32 | 104 | 61 (55) |
| `validation` | `officerl_val_96.parquet` | Word | 8 | 8 | 8 | 8 | 32 | 104 | 81 (66) |
| `validation` | `officerl_val_96.parquet` | PowerPoint | 8 | 8 | 8 | 8 | 32 | 104 | 75 (57) |
| **`validation`** | **`officerl_val_96.parquet`** | **Total** | **24** | **24** | **24** | **24** | **96** | **312** | **217 (178)** |

Each row contains `data_source` (`"office_rl"`), `prompt`, and `extra_info.tools_kwargs.task.{name, prompt, metadata}`, where `metadata` includes `instance_id`, `app`, `target_name`, base64-encoded initial document (`seed_files`), and deterministic scoring config (`officerl_rules_task_json`).

## Usage

Download into the `data/` directory of [baidu-frontier-research/OfficeRL](https://github.com/baidu-frontier-research/OfficeRL):

```bash
hf download baidu-frontier-research/OfficeRL-500 \
  --repo-type dataset \
  --include "*.parquet" \
  --local-dir data
```

## License

Released under **CC BY 4.0**. Both splits are fully synthetic with no third-party user documents, crawled templates, or Common Crawl files redistributed.
