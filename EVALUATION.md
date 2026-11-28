# Evaluation strategy

Status: proposed; no measured results.

## Dataset design
Generate valid, reproducible baseline; run invariant checks; produce versioned scenario variants. Maintain hidden truth manifest with scenario ID, affected records, intended contradiction, expected severity/owner, evidence, and expected lifecycle. Agent cannot read truth. Include clean controls and legitimate non-comparable differences.

| Scenario | Expected detector |
|---|---|
| Invoice differs from eligible fulfilled order amount | SQL |
| Inventory balance inconsistent with movements | SQL |
| Discount exceeds approved policy | Policy retrieval + typed rule |
| Finance versus Sales metric definition differs | Semantic comparison |
| Compensation violates applicable policy | Policy interpretation + deterministic check |
| Legitimate timing, partial fulfillment, approved exception | No false alert; correct disposition |

Split scenario templates and seeds into development and held-out sets. Evaluate without assuming every mismatch is a contradiction.

The approved L01 registry records actual truth, discoverable truth and authorised evidence separately. L15 receives findings and labels independently, checks abstention when evidence is unavailable, and measures classification and resolution alongside precision, recall, faithfulness and routing by category, subtype and department. Use deterministic assertions where possible and rubrics or human judgment for ambiguity. [Registry and evaluation acceptance criteria](L01_LOGICAL_DESIGN.md#implementation-acceptance-criteria)

## Metrics
Precision = confirmed true flags / all flags. Recall = found planted contradictions / all planted contradictions. Also evaluate evidence faithfulness, owner routing, abstention, exception handling, PII leakage, retrieval precision/recall, latency and cost per cycle. Record counts, dataset/model/prompt versions and failure examples. No performance claim until measured.

## Two-cycle test
Cycle 1 produces three verified findings; authorised human corrects one in test data, approves a scoped exception for another, leaves third open. Cycle 2 independently confirms resolution, retains exception without redundant notification, and leaves open item active. Verify stable identifiers, audit history, idempotent reruns and no leaked evaluation truth.

## Proposed first acceptance
Clean baseline passes invariants; all seeded deterministic scenarios found, no false positives on defined clean fixtures; evidence attached to every finding; no restricted data in notifications; lifecycle test passes. Report AI performance separately and set thresholds after baseline.

