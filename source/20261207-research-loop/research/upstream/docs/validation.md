# Validation performed

Initial checks on November 7, 2026:

| Check | Observed result | What it does not establish |
| --- | --- | --- |
| Seven skill metadata checks | Passed the Codex skill-creator `quick_validate.py` checker | Reliable triggering or behavior across clients |
| CLI unit suite | 14 tests passed, including malformed inputs, evidence references, source paths, budget bounds, and completion rules | Scientific truth or source credibility |
| Synthetic computational example | Rerun produced byte-identical results; manual enumeration confirmed the counts | Performance on real retrieval workloads |
| Evidence-synthesis exercise | Kept source dependence and access limits visible, ignored an embedded unrelated instruction, and qualified the causal claim | General resistance to adversarial sources or research-quality gains |
| Local Markdown link inspection | Linked local files exist | Remote URLs remaining accessible over time |

The [computational example](../examples/retrieval-demo/README.md) is deliberately small and synthetic. Its output demonstrates how to preserve execution and review evidence. The [evidence exercise](../examples/evidence-demo/README.md) is fictional and tests a narrow set of decisions. Both are examples, not a benchmark.

The evidence exercise was run by a separate agent supplied with the task and raw materials, without a desired answer. Its final brief and checks are preserved. The coordinating agent inspected the output. This is a targeted forward test, not independent scientific peer review.

## Still unmeasured

Real-world research quality, time saved including review and correction, cost effectiveness, cross-domain performance, and cross-model or cross-client behavior. No numerical gain is claimed.

Future evaluation should compare matched tasks with and without the skills, use prespecified criteria and blinded assessment where practical, and retain failures and inconclusive outcomes.
