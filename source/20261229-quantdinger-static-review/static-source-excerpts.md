# Pinned static documentation excerpts

Core commit506ebbd6aa3cc755e51bd89a3d6c8a598d3406f4. Documentation reading only, no project/agent/model/audit/backtest/market/account execution. Root Apache notice retained.

## README.md

```text
293: ## Research & publications
294: 
295: **[Auditing Directional Forecasts in a Financial LLM Agent: Evidence from Three Markets and a Protocol for Testing Outcome Memory](https://doi.org/10.2139/ssrn.7829718)**
296: 
297: Henry Xu · Felix Xu · OPEN BYTE INC · Preprint · SSRN · 2026-12-28
298: 
299: Across three markets, 146 of 224 QuantDinger reports got the direction right (65.18%). That beat a single majority-direction baseline (59.38%) but fell short of separate baselines for each market (70.54%). Both baselines were calculated after observing the outcomes.
300: 
301: [DOI 10.2139/ssrn.7829718](https://doi.org/10.2139/ssrn.7829718) · [Download the script (Python)](https://zenodo.org/records/25245206/files/audit.py?download=1)
```

```text
745: <a id="license-and-responsible-use"></a>
746: 
747: ## License and commercial terms
748: 
749: - Backend source code is licensed under [Apache License 2.0](LICENSE).
750: - This repository passes automated REUSE checks. Open Byte Inc. has completed
751:   [OpenChain ISO/IEC 5230 and ISO/IEC 18974 online self-certification and maintains conformance evidence](docs/compliance/README.md).
752:   Conformance applies to the defined management-program scope; it is not an
753:   independent third-party certification of the QuantDinger software.
754: - The [desktop](https://github.com/OpenByteInc/QuantDinger-Vue) and [mobile](https://github.com/OpenByteInc/QuantDinger-Mobile) clients also use Apache 2.0. Commercial use is free under the license. [Deployment registration](https://quantdinger.com/#license) is voluntary.
755: - Open Byte Inc. retains its [trademarks](TRADEMARKS.md). Registration does not grant branding rights.
756: 
757: For [professional services](https://quantdinger.com/#services), hosted plans or branding questions:
758: 
```

## docs/architecture/PROCESS_ROLES_AND_TASKS.md

```text
3: The production deployment uses one backend image with independent process roles.
4: 
5: | Role | Command | Responsibility |
6: | --- | --- | --- |
7: | API | `gunicorn -c gunicorn_config.py run:app` | HTTP, authentication, validation, durable command submission |
8: | Migration | `python -m app.commands.migrate` | Fail-fast schema application before services start |
9: | Kafka Init | `python -m app.commands.kafka_topics` | Idempotent versioned topic creation before consumers start |
10: | Trading | `python -m app.commands.trading_worker` | Control/realtime runtimes, pending-order execution, private streams, reconciliation, durable grid actors |
11: | Strategy Dispatcher | `python -m app.commands.strategy_dispatcher_worker` | Closed-bar consumption and strategy-shard evaluation batch publication |
12: | Strategy Evaluator | `python -m app.commands.strategy_evaluator_worker` | Hot distributed bar runtimes, event inboxes, fenced evaluation, checkpoints, order intents |
13: | Kafka Audit | `python -m app.commands.kafka_audit_worker` | Independent event-contract and delivery audit |
14: | Scheduler | `python -m app.commands.scheduler` | Portfolio monitoring, deployment schedules, payment scans, signal alerts |
15: | Celery Worker | `celery -A app.celery_app:celery_app worker -Q ai,maintenance` | AI, reports, and maintenance jobs |
16: | Backtest Worker | `celery -A app.celery_app:celery_app worker -Q backtest` | Backtests, factor research, and finite experiment jobs; each child exits after one task |
17: | Celery Beat | `celery -A app.celery_app:celery_app beat` | Periodic maintenance dispatch |
18: 
19: ## Ownership rules
20: 
21: - HTTP processes never start trading or scheduler threads.
22: - With `QD_PROCESS_ROLE=api`, the strategy client always enqueues durable
```

```text
60: - fast AI analysis;
61: - human and agent backtests;
62: - factor research, factor benchmarks, and strategy evolution;
63: - reflection and AI calibration;
64: - market catalog synchronization;
65: - bounded order-level venue P&L backfills (`quantdinger.tasks.reconcile_reported_pnl`,
66:   `maintenance` queue; no order placement or strategy state mutations);
67: - runtime metadata cleanup.
68: 
69: Celery must not own long-lived strategy loops, exchange polling, broker sessions, or grid runtime state. Those remain in the trading process because they require renewable ownership, reconciliation, and controlled shutdown.
70: 
71: Memory-intensive jobs use the dedicated `backtest` queue. Its worker defaults
72: to one child, `max-tasks-per-child=1`, and a 1.5 GiB child memory threshold.
73: Process-local K-line and shared-frame caches are also bounded by byte budgets.
74: The general Celery worker does not consume this queue.
75: 
76: ## Redis separation
77: 
78: The cache Redis instance may use an eviction policy. Celery uses `redis-jobs`, which enables AOF persistence and `noeviction`. Queue state must never share an evictable Redis memory policy.
79: 
80: ## Deployment sequence
81: 
82: Docker Compose enforces this order:
```

## docs/product/BACKTEST_CENTER.md

```text
1: # Backtest Center guide
2: 
3: A backtest validates strategy behavior against specified historical data and execution assumptions. It is a research tool, not a promise of future returns or proof that live connectivity and venue rules are ready.
4: 
5: ## Choose a workspace
6: 
7: | Workspace | Inputs | Results |
8: | --- | --- | --- |
9: | Strategy backtest | Strategy source/version, parameters, dates, capital and costs | Returns, equity curve, execution ledger and a saved run |
10: | Factor research | One or more factors, a universe, dates, frequency and costs | Factor statistics, group returns, turnover and comparable research records |
11: | Strategy evolution | A saved strategy, selected parameters, search method, objective and candidate budget | Ranked parameter candidates, comparison curves and robustness statistics |
```

```text
46: 
47: ### External AI and MCP
48: 
49: MCP 0.8.0 supports `submit_backtest_batch` for 1–20 explicit parameter sets under
50: shared source, dates and costs. Each candidate saves its own run; the first is
51: the comparison baseline. `get_backtest_evidence` reads the executed source
52: snapshot, parameters, data coverage, costs and execution rules. Missing evidence
53: in older records remains unavailable. Filter saved history and compare 2–20 owned
54: runs with `compare_backtest_runs`; different or unknown settings/data are reported
55: instead of assuming the runs are directly comparable.
```

```text
65: 
66: Verify these inputs:
67: 
68: - Source and manifest are the intended strategy version.
69: - Market, instruments, and frequency use canonical identifiers.
70: - The start leaves enough warmup history for indicators and universe selection.
71: - Initial capital, fees, slippage, and position limits match the test.
72: - The benchmark is comparable to the strategy market and quote currency.
73: 
74: ## Read a result
75: 
76: Review in this order:
77: 
78: 1. **Data and status:** success does not prove complete data. Check first and last timestamps, bar counts, warmup, and missing fields.
79: 2. **Execution assumptions:** inspect fees, slippage, liquidity, and unmodeled items. Strategy API V2 currently does not model Crypto funding payments.
80: 3. **Risk:** review maximum drawdown, volatility, concentration, and the worst period.
81: 4. **Execution ledger:** sample entries, exits, quantities, prices, fees, and position changes against the source.
82: 5. **Benchmark:** compare both absolute return and relative performance.
83: 6. **Robustness:** vary ranges, parameters, and regimes instead of keeping only the best run.
84: 
85: ### Benchmark-relative metrics
```
