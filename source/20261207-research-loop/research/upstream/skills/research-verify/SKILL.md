---
name: research-verify
description: Independently check a research claim against original evidence, reproducible analysis, and plausible alternatives. Use before accepting an important finding or when a result is disputed.
---

# Research Verify

Determine what the evidence warrants. Verification must add an observable check; agreement from another model alone is not independent evidence.

## Inputs

Use the research question, claimed result, relevant sources or raw artifacts, and planned evaluation criteria. Request missing raw material only when necessary to assess the claim. Review proportionally to the consequence of error.

## Procedure

1. Restate the claim precisely, including its population, comparison, uncertainty, and scope. Separate descriptive, causal, predictive, and normative claims. Check whether the evidence could support that type of statement.
2. Inspect original material for each central claim. Verify that source identifiers resolve to the intended material and that the cited section supports the wording. A reference's existence and its relevance are separate checks.
3. Where possible, assess raw evidence before reading the author's favored interpretation. If another reviewer is available, provide the question, method, and necessary inputs without supplying the desired verdict. Ask for checks and counterexamples, not a confidence vote.
4. Perform the checks appropriate to the work:
   - **Computational:** reproduce the main calculation or an independently derived check; inspect sample counts, units, baseline, evaluation split, uncertainty, leakage, and sensitivity to consequential assumptions.
   - **Evidence synthesis:** inspect source dependence, omitted counterevidence, date and population applicability, inaccessible material, and whether the search supports any claim of completeness.
   - **Formal reasoning:** check premises and critical steps; use a proof checker when available and appropriate. A proof sketch is not a machine-checked proof.
5. Test the strongest plausible alternative explanation. Look for a concrete failure case rather than generating generic objections. Preserve disagreements that the available evidence cannot resolve.
6. Record each check performed and its outcome. Distinguish checks not attempted from checks that failed. If independent review is unavailable, say so and describe the narrower self-check actually completed.
7. Return a verdict tied to evidence: supported within stated limits, needs revision, contradicted, or unresolved. Recommend the smallest action that would change a consequential unresolved judgment.

## Output

Provide a verification note containing:

- Claim assessed and evidence inspected.
- Checks actually performed, with artifact or source pointers.
- Findings that support or weaken the claim.
- Remaining uncertainty and review limitations.
- Verdict and any required corrections or next test.

If the project uses a separate completion status, keep it distinct from the scientific verdict. An investigation may be complete while its hypothesis remains unresolved. A successful formatting or schema check does not validate truth.

## Completion check

The verdict follows from documented checks, scope is no broader than the evidence, and material objections are resolved or visible. Do not mark a finding verified merely because its author and reviewer agree, or because a script exits successfully.
