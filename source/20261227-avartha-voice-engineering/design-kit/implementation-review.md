# Decisions the implementation must make

- Session owner serializes accepted semantic intent changes. ASR partial revisions do not automatically become confirmed intent changes.
- Playback journal stores text-generation progress separately from client-acknowledged playback progress; missing acknowledgements remain uncertain. Do not assume a generated sentence was heard.
- Read-only worker tasks carry immutable snapshots and current intent revision. Limit branch count, lifetime, queue depth and retry budget per session.
- Copying text or a Python dict is not an inference-cache fork. Same-model prefix reuse requires an explicitly supported serving API and compatible tokenizer/config/adapter context; do not assume caches transfer across models.
- Mutations require the exact plan ID, intent revision, quote version/expiry and unused confirmation token. Validate at the serialized commit gate; use a stable operation ID for downstream idempotency and reconcile unknown outcomes before retry.
- Cancellation stops future work where possible. It cannot guarantee reversal of an accepted business mutation. Record downstream receipts and define compensation/manual handling separately.
- Record input-stop, transcript-final, dispatch, model-first-token, first-played-audio and playback-stop as distinct clock events. Frontend and server clocks require explicit correlation.
- Define admission and resource budgets before speculative work. Document TTLs and whether stalled sessions retain resources. No numerical SLO is claimed by this packet.

These are implementation review requirements, not assertions that Ava or any reference framework enforces them. No model execution, provider probe or performance experiment accompanies this packet.
