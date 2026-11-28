# EXP-L01-001 — results

Status: both candidates ran sequentially, completed fresh-volume repeats and passed the scoped order-to-cash scenario. The subsequent architecture review approved Odoo Community 19 for initial synthetic L01 use. [Protocol](ERP_SPIKE_PROTOCOL.md) · [ADR-L01-002](L01_ERP_FEASIBILITY.md#adr-l01-002--initial-erp-transaction-engine)

## Host preflight — 28 November 2026, 20:49 AST

| Check | Observed |
|---|---|
| Host | Windows 11 Enterprise build 22621, Intel i5-12450H, 12 logical CPUs, about 15.7 GiB installed RAM |
| Available memory | About 1.34 GiB free at the time of sampling. Recheck at runtime startup and before both runs. |
| Free disk | C: about 385 GiB, T: about 73 GiB. Docker disk backing location and usable capacity remain unverified. |
| Tooling | Docker client 29.9.2, Compose 5.6.0, WSL 2.4.13.0 and VS Code available. |
| Runtime blocker | Docker context desktop-linux had no reachable Linux engine pipe. Ubuntu and docker-desktop were stopped. Engine resources, image pulls and all candidate runtime checks remain unverified. |
| Host ports | Port 5432 already listening on IPv4 and IPv6. Leave the host listener untouched. |

No candidate tests were attempted, no ERP measurements were collected and no protocol deviations occurred. Windows diagnostics ran outside the sandbox with approval after sandbox process setup failed. See the [execution plan](experiments/erp-spike/EXECUTION_PLAN.md).

### Docker readiness recheck — 28 November 2026, 20:52 AST

Docker's Linux engine responded in the desktop-linux context. Client and server both reported 29.9.2. The Linux backend reports 8 logical CPUs and 9.72 GiB RAM. A WSL snapshot showed 4.1 GiB available and 287 MiB of swap in use. Windows reported about 0.27–0.68 GiB free across the checks.

The Docker data VHDX is on C:. The Linux filesystem reported about 884 GiB available inside the virtual disk, with about 376 GiB free on the backing Windows volume. Docker's engine summary reported three running containers, while the active context's container list showed none. Treat the background workload baseline as unresolved.

The startup blocker is cleared. Recheck Windows/WSL memory and account for background load before taking a candidate baseline. No images were pulled and no candidate tests were run.

### Memory and workload reassessment — 28 November 2026, 20:59–21:00 AST

Four samples roughly three seconds apart showed 503–796 MiB available on Windows, 85–86% committed memory and 1,245–3,568 pages read into memory per second. WSL reported 3,695–3,995 MiB available and 377 MiB of used swap. Windows process working sets grouped by name were led by vmmemWSL (4,454 MiB), Chrome (3,641 MiB across 46 processes), VS Code (1,086 MiB) and ChatGPT (958 MiB). Grouped working sets can include shared pages and do not estimate recoverable memory.

The desktop-linux Docker CLI listed no running containers, although its engine summary still reported three. Docker Desktop Kubernetes independently reported 22 running pods across Airflow, Kafka, databases and system services. The separate kind context was unreachable and its control-plane container appeared exited. The Kubernetes Metrics API was unavailable, so pod memory was sampled from the kubelet summary working-set counters. Largest workload pods were Kafka Connect (869 MiB), Kafka broker (596 MiB), Airflow scheduler (501 MiB), Airflow DAG processor (377 MiB) and ClickHouse (371 MiB). Kafka pods totalled about 2.03 GiB and Airflow pods about 1.46 GiB at that snapshot. Those figures overlap with the WSL footprint.

Readiness remains blocked by low Windows headroom, active paging and a loaded Kubernetes baseline. Runtime tests remain pending. No workloads were stopped, no ERP images were pulled, and no candidate was started. Recheck memory and paging after headroom improves, capture the background baseline, then start Odoo Community first.

### Background workload shutdown — 28 November 2026, 21:22 AST

Scaled the two Airflow Deployments and three StatefulSets to zero after allowing the application pods to terminate before the database. Set the Altinity ClickHouseInstallation stop flag to 1 and Kafka Connect replicas to zero. Verified the affected workloads reached zero replicas or had no remaining pods. The original replica count was one for each scaled resource, and the ClickHouse stop flag was previously unset. Deployment definitions remain in the cluster and all four original persistent volume claims remain bound to their original volumes.

The Kafka broker uses an ephemeral data volume. The separate MongoDB and PostgreSQL deployments have no data volume mounts. Those three workloads remain running because removing their pods would discard pod-local data.

Five readings after initiating shutdown showed 551–769 MiB available on Windows, 80–81% committed memory and 2,345–30,593 pages read into memory per second. WSL had 5,443–6,036 MiB available and 254–293 MiB swap in use. The last reading was 769 MiB available on Windows and 6,011 MiB available in WSL. These are host observations during and after shutdown, not a clean candidate baseline.

Resolved the official Odoo Community 19.0-20261123 Linux amd64 manifest digest as sha256:c158d501261555aed32c0f30271555e7b23fb4256f406e5e3b14c4f05eadc574. Registry metadata was queried without pulling the image. Odoo T01 remains pending because Windows still shows memory pressure and background workloads remain. No candidate measurements or test deviations were recorded.

Three follow-up samples at 21:22:54–21:23:01 AST showed 1,336–1,558 MiB available on Windows, 79–80% committed memory and 1,131–8,763 pages read per second. WSL had 5,677–6,033 MiB available and 254 MiB swap in use. Host headroom improved, with paging and the pod-local workloads still present.

At 21:25 AST, scaled the standalone MongoDB and PostgreSQL Deployments from one replica each to zero with Tarig's approval. Both Deployment definitions and all four pre-existing PVC bindings were verified. The Kafka broker remains running. Three samples showed 661–726 MiB available and 83% committed on Windows, with 3,612–26,982 pages read per second. WSL had 5,780–6,119 MiB available and 202 MiB swap in use. Windows memory pressure persists. The clean baseline and both ERP runs remain pending.

| Test | Odoo status/evidence | ERPNext status/evidence |
|---|---|---|
| T01 deployment/reset | Authenticated Community 19.0-20261123 startup, 104.3 s on a fresh Compose project with cached images. First startup included an orchestration retry. | ERPNext and Frappe 16.61.0, 252.4 s to healthy site on cached images after a separate 403.4 s pull. |
| T02 identities/access | Separate writer and reader authenticated. The designated reader read the draft, was denied an ordinary update, and the record stayed unchanged. | Dedicated synthetic writer and token-authenticated reader. Reader GET succeeded, ordinary PUT returned 403 and draft stayed unchanged. |
| T03 metadata | Reader extracted fields, types and relationship targets from nine models over XML-RPC. | Reader extracted ten DocType schemas with field types and links via HTTP v2 metadata. |
| T04 native workflow | 100 opening units at SAR 40 each, FIFO, 90 closing. SAR 1,000 invoice paid with zero residual. Invoice and payment postings balanced. | 100 opening units at SAR 40 each, FIFO, 90 closing. SAR 1,000 invoice had zero residual. Opening stock, delivery, invoice and payment journals balanced and document links matched. |
| T05 extraction | Reader matched source counts with one record per page across nine models, including stock moves and journal lines. | Reader matched source counts with one record per page across seven DocTypes, including stock ledger and GL entries. |
| T06 incremental/reconciliation | Observed create, draft update, cancel and delete. Verified replay and disk-checkpoint recovery in a second process. Deletion detected by snapshot comparison. | Observed create, draft update, cancel and delete. Verified replay and disk-checkpoint recovery in a second process. Deletion detected by snapshot comparison. |
| T07 reproducibility | Fresh Compose project and volumes. Repeated stock, invoice, payment and order lifecycle outcomes matched. Original volumes retained. | Fresh Compose project and volumes. Repeated stock, invoice, payment and journal outcomes matched. First run's pagination error prevented a first-run incremental result. Original volumes retained. |
| T08 resources/effort | Startup, disk and resource samples recorded. Hands-on minutes were not separately measured. | Startup, disk and resource samples recorded. Hands-on minutes were not separately measured. |

### Docker isolation and pre-run baseline — 28 November 2026, 21:57 AST

Stopped the disposable Kafka broker and separate kind workload, disabled Kubernetes in Docker Desktop settings, and restarted Docker Desktop. The feature reported disabled, but the old control plane, registry mirror and cloud provider were still running. Stopped those containers explicitly and verified Docker reported zero running containers. Docker prune reported 4.101 GB reclaimed from stopped containers, unused networks, dangling images and build cache. Volumes were excluded from the prune. Unrelated project source and configuration files were not edited.

Three pre-start samples showed 697–819 MiB available on Windows, 83–84% committed memory and 3,838–11,326 pages read per second. WSL had 8,402–8,735 MiB available and 3 MiB swap used, with 8 logical CPUs and 9.72 GiB total RAM. The Docker workload baseline was clear. Windows paging remains a confounder for elapsed times. PostgreSQL's pinned image was cached, and Odoo's pinned image was pulled before timing bootstrapping.

### Odoo Community checkpoint — 28 November 2026, 22:06 AST

[Odoo run evidence](experiments/erp-spike/evidence/odoo/20261128-2157) covers both runs. Installed sale_stock 19.0.1.0, purchase_stock 19.0.1.2 and l10n_sa 19.0.2.3, all reported LGPL-3 in module metadata. Applied the Saudi chart and SAR, configured FIFO and used a native inventory adjustment for opening stock. Invoices and payments used Odoo's native posting methods. No derived ledger or stock movements were inserted manually. Accounting comparison still needs a role-by-role review of inventory and cost-of-sales postings.

The first startup completed module installation, but Windows PowerShell treated a Compose stderr progress message as a terminating error. Starting the service separately recovered it. Initial scenario attempts required activating the SAR chart, granting the writer the product-create group and checking committed state after XML-RPC errors for methods returning None. The repeat ran on fresh isolated volumes.

Container statistics were summed across Odoo and PostgreSQL per timestamp. Idle had 12 sampling points, median 261.1 MiB, peak 278.1 MiB and peak 26.58% of one CPU. The workflow repeat had four sampling points, peak 292.4 MiB and 96.22% of one CPU. Sampling was roughly six seconds apart because the Docker stats call added latency, so short peaks may be missed. Docker reported image sizes of 3.256 GB for Odoo and 0.636 GB for PostgreSQL. Each run used about 173.8 MB for its database volume and 1.0 MB for its filestore.

Both Odoo stacks were stopped before ERPNext. At handoff Docker reported zero running containers, Windows 1,590 MiB available with 1,453 pages read per second, and WSL 8,737 MiB available with 4 MiB swap in use.

### ERPNext first-run checkpoint — 28 November 2026, 22:20 AST

[ERPNext run evidence](experiments/erp-spike/evidence/erpnext/20261128-2212) records pinned ERPNext and Frappe 16.61.0, MariaDB 11.8.10, Redis 6.2.24 and the upstream Compose revision. The test used the Standard chart, SAR, FIFO and perpetual inventory. The writer used native Frappe documents and workflows from the bench, while the reader went through HTTP. No derived entries were inserted manually.

The first harness attempt had the wrong bench working directory. The next required the Item Manager role for the writer. Once corrected, the first business scenario passed. The pagination phase then stopped on a test-harness error that treated an HTTP response dictionary as an object. The first stack was stopped and a clean repeat started with the corrected harness.

### Comparative run checkpoint — 28 November 2026

The ERPNext repeat bootstrapped in 171.9 seconds with cached images and ran the test harness in 34.55 seconds. It reproduced the core business and journal outcomes. Its paginated extracts matched source counts for two orders, one item, one delivery, one invoice, one payment, two stock ledger entries and eight GL entries. The Odoo read-only follow-up used the retained repeat volumes and matched source counts across nine models. The experiments never ran concurrently.

Both readers resumed the interrupted scan in a separate Python process using a disk checkpoint. The recovered IDs matched a full replay without duplicates. Writes were paused during each scan, and both scenarios detected the deleted draft through a full in-scope snapshot comparison. Approximate timestamp ordering across products was not inferred. Odoo returned UTC source timestamps, while Frappe used its Asia/Kolkata default despite the intended Riyadh setup. Concurrent writes, production-scale drift and webhook or CDC delivery guarantees remain untested.

| Measured observation | Odoo Community | ERPNext |
|---|---:|---:|
| Cache-ready fresh-repeat bootstrap | 104.3 s | 171.9 s |
| Sampled idle RAM peak, 12 samples each | 278.1 MiB | 582.7 MiB |
| Sampled repeat workflow RAM peak | 292.4 MiB | 915.1 MiB |
| Sampled repeat workflow CPU peak, relative to one logical CPU | 96.22% | 281.61% |
| Engine-reported image sizes, summed across unique images | 3.892 GB | 8.190 GB |
| First-run persistent volume footprint | About 174.8 MB | About 276.6 MB |

Repeat workflow sampling produced four Odoo and seven ERPNext observations. The harnesses issued different numbers of API operations, Windows paging varied and the polling interval included Docker stats overhead. These are observed peaks and deployment times, with no replicate distribution or active-effort measurement. ERPNext used nine active services and Odoo two. ERPNext's first retry samples are retained separately from the repeat samples.

Odoo used the Saudi chart and ERPNext used the Standard chart with perpetual inventory. Both used SAR and FIFO and met the scenario's common commercial and stock invariants. Full chart equivalence and Odoo opening inventory and cost-of-sales journal mapping remain unverified. Odoo reported LGPL-3 on the tested modules. ERPNext's [pinned source release carries GPLv3](https://github.com/frappe/erpnext/blob/v16.61.0/license.txt). Licence acceptability for the intended distribution needs review. Both experiment stacks are stopped and their evidence volumes are retained. Docker Desktop Kubernetes remains disabled.

### Ecosystem observations — 28 November 2026, 22:13 AST

The GitHub repository API reported 56,176 stars and 34,435 forks for [Odoo](https://github.com/odoo/odoo), and 41,704 stars and 13,659 forks for [ERPNext](https://github.com/frappe/erpnext). Both repositories were unarchived. Counts describe GitHub engagement. Customer adoption and maintenance effort require separate evidence.

Record versions, host, dates, scenario deviations, evidence paths, elapsed time and blockers per run.

| Criterion | Weight | Odoo 0–5 / rationale | ERPNext 0–5 / rationale |
|---|---:|---|---|
| API | 20 | Unknown | Unknown |
| Metadata | 20 | Unknown | Unknown |
| Workflow | 15 | Unknown | Unknown |
| Incremental | 15 | Unknown | Unknown |
| Engineering effort | 15 | Unknown | Unknown |
| Adoption | 10 | Unknown | Unknown |
| Resources | 5 | Unknown | Unknown |
| Total | 100 | Pending | Pending |

The scoped experiment demonstrated native order-to-cash, read-only retrieval, metadata access and reproducible startup. The run closed without a selection or measured ratings. The later architecture review recorded subjective scores and chose Odoo for internal synthetic use. Broader isolation, commercial licensing, comparable hands-on effort and full accounting equivalence remain open. [Decision and sensitivity profiles](L01_ERP_FEASIBILITY.md#review-judgment-and-sensitivity)

