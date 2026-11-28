# EXP-L01-001 execution plan

The steps below operationalise [ERP_SPIKE_PROTOCOL.md](../../ERP_SPIKE_PROTOCOL.md) v1.0. See [ERP_SPIKE_RESULTS.md](../../ERP_SPIKE_RESULTS.md) for run status, measured results and deviations.

## Fair comparison and start criteria

- Use VS Code + Codex in this workspace. Keep experiment assets under experiments/erp-spike and review the evidence in the architecture workspace.
- Allocate five working hours within the protocol's 4–6 hour window: 30 minutes shared readiness, 120 minutes per candidate and 30 minutes comparison. Track active minutes and wall time separately, including downloads and waits. Log any overrun or incomplete test. Preflight findings are common to both candidates.
- Run Odoo Community first, then ERPNext, sequentially. Record tooling or fixture improvements made after the first run. Recheck affected results if a change alters comparability.
- Start Docker Desktop and verify the Linux engine, CPU/RAM allocation, free Windows memory and Docker disk backing location. Review existing workloads and record a fresh baseline before each candidate. Use the same resource limits and sampling method for both. If the host cannot sustain comparable runs, record the blocker for both.
- Choose supported releases with equivalent core sales, stock and accounting coverage. Use the official Odoo image and Frappe Docker stack as starting points. Resolve and record immutable image digests for all services, runtime app/framework versions, enabled modules, licence evidence and the Frappe Compose revision before T01. [Odoo official image](https://hub.docker.com/_/odoo), [Frappe Docker](https://github.com/frappe/frappe_docker).
- Give each stack dedicated Compose projects, networks, and volumes. Bind UI/API to localhost and keep databases and caches internal. Leave the existing host port 5432 listener alone. Reset only experiment-owned data after capturing evidence. Use synthetic datasets and credentials kept outside Git. Store only sanitised evidence in the repository.

## Candidate runbook

| Test | Procedure and evidence |
|---|---|
| T01 | Start the pinned stack and initialise a fresh test company. Record version, modules, licence sources, configuration differences, startup and setup times, and health evidence. Record reset outcome during T07. |
| T02 | Create a synthetic writer and a separate reader. Using the reader, prove allowed reads and capture denial of an ordinary write that the writer can perform on a disposable draft. Verify the denied request leaves state unchanged. |
| T03 | Extract relevant metadata as the authorised reader and map entities, fields, types, IDs and links for order, item, delivery, invoice, payment and stock. Log inaccessible fields and any manual mappings. |
| T04 | Use supported native workflows to receive 100 units, order and ship 10 at SAR 100 with zero tax, post a SAR 1,000 invoice and record full payment. Use equivalent account roles and the same opening unit cost and valuation method where supported. Record configuration or policy differences. Verify 90 units remain, invoice balance is zero, journals balance and source documents link. |
| T05 | Use small pages to force pagination. Compare extracted counts and IDs with source totals for the same scope. Capture links, timestamps and provenance. |
| T06 | Create another order, edit a permitted draft field, cancel an eligible document and delete a disposable draft where supported. Test replay and interruption/resume around a checkpoint. Compare deduplicated incremental results against a complete in-scope snapshot. Distinguish cancellation, deletion and failed or partial reads. Record limits of polling and any available webhooks or CDC. |
| T07 | Reset the experiment stack and rerun the same seed. Compare semantic outcomes and stable scenario keys, allowing native IDs to differ. |
| T08 | Sample stack CPU and RAM every five seconds during a one-minute idle window and the workflow run. Sum concurrent service samples, record observed peaks and note sampling gaps. Record image/cache footprint separately from candidate-owned volume usage, with a consistent method. Track hands-on time and blockers. |

Save run manifests and redacted evidence under evidence/<candidate>/<run-id>/ within this experiment directory. Include timestamps, test IDs, expected and observed outcomes, measurement method, evidence paths, blockers, deviations, and whether each test passed, failed, or remains untested.

## Comparison

Check the protocol's mandatory gates first. Collect comparable, dated adoption indicators separately from runtime evidence. Apply the protocol weights and sensitivity profiles after evidence is complete, including the ±1 checks for uncertain ratings. Report unknowns without assigning zero. Bring the evidence to architecture review for ADR-L01-002.
