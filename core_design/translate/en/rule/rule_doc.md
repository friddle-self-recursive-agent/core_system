---
lang: en
translation_of: "../../../../rule/rule_doc.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../rule/rule_doc.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
source_frontmatter:
  name: rule-doc
  docType: Rule
  scope: core_system
  ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# Rule — document rules (R-DOC)

> **Non-authoritative translation** of
> [rule_doc.md](../../../../rule/rule_doc.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> Part of: [rule.md](rule.md) rule directory. Rule IDs are globally stable; splitting a file never changes the numbers.

## R-DOC-1 Terminal-state presentation

Concept documents (`concepts/*.md`) **present only final results**: definition, boundary, structure, lifecycle, relationships, design rules, feasibility, open questions, review annotation area.

**Not presented**: version numbers (v0.x), correction rounds (R1–R12), A-number references, "original design annotations" or any change narrative. What the reader gets is the currently valid design; no need to assemble an evolution history.

## R-DOC-2 The only home of history

Change history lives only in **git commit history** (concept documents have no ledger file; ruling records are traced in commit messages). When a concept is deleted/merged, no tombstone file is left; it is removed directly from `concepts/`.

## R-DOC-3 Rules land per concept

The last line of the "design rules" section of every concept document always carries:

> Terminal-state convention: this document shows only final results; change history lives only in git (rule.md).

## R-DOC-4 Scope

- **applies**: all concept documents under `concepts/`, the `concepts/README` index.
- **not applies**: `requirements/` (draft archive), `open-questions.md` (live question list), git history (the only history).

## R-DOC-5 Dual-repo carrier and directory layering (2026-11-26 user ruling)

Every design is **carried in two repos, neither dispensable**:

| Repo | Carries |
|---|---|
| **core_design** (GitHub `core_system`) | concepts and rules: `concepts/`, `rule/`, `core/scheme.yaml` (declaration-surface authority) |
| **core_system_instance** | machine-readable landing wording: `runtime/*.md` (flows/interfaces/criteria), `acceptance/<topic>/` design/acceptance baselines (e.g. console-ui) |

- changing a design = **synchronized commits and pushes to both repos** (triggering the loop's next pull reconciliation); changing only one side = incomplete.
- concept documents and runtime/acceptance documents cross-link in their headers (concept → landing wording; landing → concept basis).
- **directories layered by purpose** (multiple folders allowed): `runtime/` = mechanisms and interfaces; `acceptance/<topic>/` = design/acceptance baselines (admitted); `acceptance/` root = runtime acceptance reports (loop-*.md, not admitted, see R-PUB-3).
- **implementation-surface documents always go in core_system_instance, not core_design** (2026-11-27 user ruling): implementation design/UI and acceptance baselines/implementation state ledgers (e.g. console-ui.md, chat/style/audit batches → `acceptance/console/`, runtime flow criteria → `runtime/`); core_design keeps only concepts, rules, the scheme declaration surface and R-DOC-10 temporary reconciliation documents (bug.md-like, deleted at terminal state). The deciding question: **does this document describe "what the system is/should be" (core_design) or "how it is concretely done / whether it is done" (core_system_instance)**.

## R-DOC-6 Metadata sidecars and the unified 0–100 global scale (2026-11-26 user ruling)

Every document `<name>.md` carries `<name>.md.metadatainfo` in the same directory (exact name + `.metadatainfo` suffix), as an **export snapshot and external index carrier** of internal index metadata (SQLite `docs DB` / `DocIndex`):

| Field | Form | Note |
|---|---|---|
| `tags` | `[{tag, tag_type, relevance?}]` | at least 1; each tag belongs to exactly one tagType (R-CTX-3); optional `relevance` (int 0–100, document relevance to that tag, default 80) |
| `importance` | int 0–100 | importance score, max 100 (composed of a baseline + the UI human-comment factor `human_score` + a cross-task diversity empirical score, see R-CTX-4) |
| `human_score` | `?int 0–100` | optional; a human-given comment/importance anchor score during UI review (when present, takes priority in anchoring `importance`) |
| `trace` | `?{requires?, implements?, verifies?, implemented_by?, verified_by?}` | optional; the **1:N `[metadata association]` bidirectional design trace** between `ServiceDesc` design documents and `ServiceInstance` implementation/verification documents (see R-DOC-9) |

- **internal authority + sidecar export**: the body text (`.md` or SQLite `doc.content`) is authoritative (single source of truth); tag/relevance/importance are maintained internally and updated dynamically with the part-3 summarization Session's Rerank (arbitrated by an independent review Agent and the human-comment factor); the sidecar is the metadata carrier when exporting to the Git worktree/GitHub mirror (refreshed with R-DOC-7's timed export, never triggering reverse write amplification).
- **export preserved**: GitHub export/mirroring must carry sidecars; a sidecar travels in the same directory and same commit as its document; moving a document = moving its sidecar.
- **generation and validation**: generated/corrected by the DocIndex/tagging/export flow; a missing sidecar, illegal fields or an orphan sidecar = red, checker=`lint/metadatainfo.sh`.
- **unified 0–100 scale system-wide**: document `importance`, `tagRelevance`, `affinity`, event-triage `importance` (event.md rule 16), and the global relevance function `Relevance(A, B)` are **all unified on the `0–100` scale** (eliminating the old mixed 1–5 and 0–1 usage).
- **initial tag_type vocabulary**: `domain` / `mech` / `surface` / `lifecycle` / `doc` (open; add-only, never renamed, per R-CTX-3).
- criteria: all tracked `.md` in the repo have legal sidecars; `tags` non-empty with each item having `tag`+`tag_type` (`relevance`, if present, must be a 0–100 integer); `importance` (and optional `human_score`) are 0–100 integers.

## R-DOC-7 Document store defaults to sqlite; git = export/public (2026-11-26 user ruling)

> User's original words: "The Git document store later is just the export and storage of builtin systems. Change the default to sqlite. Then later export on a schedule by rule and push remote"; "Root can't choose git. Just sqlite + local storage. Git is like output export and public."

1. **default authority = sqlite**: document-content authority = the docs DB (`--docs-backend sqlite` default; the `doc` table `(kind,scope,name)` + `resourceVersion` optimistic lock), with local storage carrying files/artifacts; new deployments no longer use git as authority.
2. **git = export/public format**: the git layout serves only **export/public** (output/public): export a worktree from sqlite (incl. `.md.metadatainfo` sidecars) → commit → push remote; git history = export snapshots, **not a per-write ledger**. **2026-11-28 user ruling "git commit isn't a feature. Delete the feature. Make it a workflow node, i.e. gh-release includes git push/release [scheme call]"**: export-push is no longer a resident timer feature nor an independent config surface** (the old `docs_export_config` table + `GET/PUT /v1/docs-export/config` + the Run timer tick were deleted) — export = a release-domain workflow node's execution surface (`connectops-docs` connector's `git-push` / `release-publish` op; the gh-release node = docs git push + release in one step), firing once per node execution tick (idempotent = no watermark change means zero commit/zero push); export filtering = the scheme.yaml `docTypes` declaration as the sole source of truth (`category: runtime` excluded by default, zero runtime write surface).
3. **root may not choose git**: core_system (root) deployments are fixed to sqlite + local storage; startup args may not contain `--docs-backend git`; non-root deployments may explicitly use `--docs-backend git` during a compatibility period, same after migration.
4. **per-write content history = pending on the sqlite side**: the current `apply_log` has an operation trail (who/when/which rv/result) but no per-write body snapshot; `GET /v1/rev-content` degrades honestly on the sqlite backend (503), never faking it. Adding a `doc_history` table or equivalent read surface is the next segment.
5. **export does not block the write path**: an export/push failure = an explicit op execution failure (a `connectops-error` row in run history leaves a trace; the gap is visible, not silent) and does not roll back the sqlite write; the export target (dir/remote) is declared in the ConnectorOps `connectops-docs` spec.config, with the rule in this repo and the actual values not in public repos.
6. **migration**: `--docs <old git layout root>` seeds an empty DB once, preserving each object's `resourceVersion`; a non-empty DB is not imported (idempotent).
7. criteria: cored stderr has a sqlite backend anchor ("document store mounted db=… (sqlite backend…)"); first-start seed-import line; a full apply cycle (create→noop→409) all green on sqlite; root startup args have no `--docs-backend git`; the export task produces a git commit and a successful push (failure visible).

## R-DOC-8 One Scheme per file and fine-grained aspects (2026-11-26 user ruling)

> User's original words: "Scheme can be designed to be split into finer and more aspects. aspect: xxxx"; "Forbid multiple schemes in one file. Except imported schemes. Self-saved ones may not have multiple schemes in one file."

1. **no multiple Schemes in one file (self-saved authoritative files)**: any Scheme/TaskScheme file the system saves itself (incl. the git export layout and `.yaml` under docsRoot) strictly has **one Scheme object per file** (concatenating multiple Schemes with `---` in one file is forbidden, as is stuffing multiple independent Schemes into the same file).
2. **import exception (input source only)**: external import (`import`) may accept an aggregate file containing multiple Schemes as an input package, but **on import/persistence it must automatically split into one file per Scheme** (each object with independent `(kind, scope, name)` and storage path).
3. **fine-grained split by `aspect: <xxx>`**: Scheme and TaskScheme support declaring `aspect: <xxx>` (e.g. `kinds` / `docTypes` / `eventTypes` / `dispatch` / `runtime` / `context` / `build` / `verify` / `reconcile`), with fine-grained aspect-based split management and triggering (see concepts/scheme.md §5 rules 7–8).
4. **type: lint**: checker=`lint/single-scheme.sh` (scans the count of `kind: Scheme` / `kind: TaskScheme` documents in all repo `.yaml` files; >1 Scheme object in a single file = red).

## R-DOC-9 1:N `[metadata association]` tracing of design↔implementation documents between ServiceDesc and ServiceInstance (2026-11-26 user ruling)

> User's original words: "Some design documents and implementation documents of systemdesc and systeminstance are in a 1-to-N relationship. It must be possible to trace the design [metadata association]."

1. **1:N mapping**: one design document under `ServiceDesc` (`Goal` / `Desc` / `Rule` / `CodeDesign` / `DataDesign` / `WorkflowDesign` etc.) often corresponds in landing to **N** `ServiceInstance`-side implementation documents (`ImplDoc`) or verification documents (`VerifyDoc`) (across multiple instances or multiple modules/subrepos within one instance); conversely one `ImplDoc` may relate to specified sections of several design documents (`N:M`, with design→implementation `1:N` as the main axis).
2. **`[metadata association]` two-end structure** (frontmatter `metadata.trace` + the sidecar `<doc>.md.metadatainfo`'s `trace` section + SQLite `DocIndex`):
   - **implementation/verification document end (`ImplDoc` / `VerifyDoc`, the N end declares actively)**:
     - `trace.implements: [{doc: "<design doc URI/path>", sections?: ["<section/clause anchor>"], designRev?: "<design rv/sha at alignment time>"}]`
     - `trace.verifies: [{doc: "<design or implementation doc URI/path>", sections?: ["<clause anchor>"], targetRev?: "<rv/sha>"}]`
   - **design document end (`ServiceDesc` document, the 1 end aggregates automatically)**:
     - may declare `trace.requires: [ImplDoc, VerifyDoc]` (declaring that downstream implementation/verification coverage must exist);
     - `DocIndex` and the timed exporter automatically reverse-aggregate `trace.implemented_by: [{doc, instance, sections?, status: synced|stale}]` and `trace.verified_by: [...]` (presenting the full 1-to-N implementation matrix).
3. **Version drift (Suspect Link) and orphan design (Orphan) auto-detection**:
   - when the 1-end design document updates (`resourceVersion` / `blobSha` advances), the system marks all N downstream `ImplDoc` / `VerifyDoc` linked via `trace.implemented_by` as `status: stale` (and gives them a structural-coupling prior of full `100` in `Relevance(A,B)`), driving Workflow reconciliation to produce a `DriftReport`;
   - a design document/section declaring `trace.requires` but with an empty `implemented_by` is automatically alarmed as "orphaned design".
4. **Workbench visibility**: the generic object workbench (R-UX-7), when opening any design or implementation document, directly displays the `1:N` / `N:1` `trace` association tree and `synced | stale` status badges, with clicks jumping across `ServiceDesc ↔ ServiceInstance`.

## R-DOC-10 Bug documents are intermediate temporary artifacts (delete directly after task completion and verification OK, 2026-11-26 user ruling)

> User's original words: "These bugs are fixed. Just delete the documents. These are intermediate temporary artifacts. The inconsistencies in the formal design are these bugs. After the task is done and verification is OK, these bugs disappear [temporary documents]."

1. **The essential positioning of a Bug**: the formal design follows the terminal-state convention (R-DOC-1); any inconsistency, contradiction or implementation misalignment in the formal design is a Bug. `bug.md` (and `acceptance/bugs/bug.md`) belongs to **intermediate temporary artifacts (temporary/ephemeral documents)**, used only to drive the transitional closed loop "discover inconsistency → align design → fix code → verify acceptance".
2. **Delete immediately on verification OK (no permanent bug-history ledger)**:
   - when a task corresponding to a Bug entry is complete and verified OK by Verify, **that Bug entry is deleted directly from the temporary document**;
   - when all pending-fix entries in `bug.md` are verified OK, **delete the entire `bug.md` (and its `.md.metadatainfo` sidecar)** — not retained as a permanent history archive in the formal design repo (the historical fix process is available via git log; the formal design repo always keeps only the converged, consistent terminal-state design).
3. **The feasibility master table is likewise an intermediate temporary artifact (2026-11-27 user ruling "judging feasibility belongs to intermediate documents; it becomes meaningless as the loop completes")**:
   - a centralized feasibility master table (e.g. the instance repo's `feasibility.md`) has the same lifecycle as bug.md: feasibility judgment is a **driving intermediate artifact** — entries are consumed one by one as implementation converges, and after the loop completes the whole table is meaningless and is **deleted directly (incl. sidecar), with no permanent retention**;
   - **the only retained feasibility analyses are in two places**: the "feasibility analysis" subsection inside concept documents (part of the design, used for human review at ruling time, updated with the concept's terminal state) and the runtime/acceptance criteria (mechanically verifiable); no new resident centralized feasibility master table is created;
   - the instance `feasibility.md` was deleted on 2026-11-27 after a full terminal-state review (zero live items: the concept table contained tombstones of deleted concepts / H2 had been superseded by R-DOC-7's sqlite authority / all MVP empirical countermeasures had landed).

## R-DOC-11 Document-lifecycle kernel: category / pagination / coldization / cleanup (2026-11-29 user ruling)

> Concept authority: [concepts/docs.md](../concepts/docs.md). Four user rulings: fixed category/dynamic temperature; an independent cold-layer sqlite with unified refs; two cleanup paths for R class; A-class ledgers cold-stored, never deleted.

1. **fixed category, dynamic temperature**: DocType registers `category: declared | runtime | audit` and `exportDefault`, and R/A additionally register `retention {after, idle, policy, keepRef}`; a category may not change at runtime (a change = a new version through Builtin-level admission), and temperature is mechanically judged by the `retention` declaration. D class is never coldized and never auto-cleaned.
2. **treat two kinds of explosion separately**: item count is handled by pagination + coldization + cleanup; single-document size is handled by the storage-system file layer, with docs keeping only `ref + hash + summary`. Pagination does not solve large bodies; coldization does not solve large files.
3. **keyset cursor + watermark snapshot**: the List contract `(kind, scope, selector?, cursor?, limit, rv?, temperature?)`; the cursor is opaque, internally `(sortKey, lastRv, scopePath, temperature)`, and **OFFSET is forbidden**; one reconciliation/export fixes a `highWaterRv`, with no drift throughout pagination; the list projection carries no `content`, with the body via `Get(ref)` and the cold layer via `Expand(ref)`.
4. **independent cold-layer sqlite, unified refs**: the cold layer is isolated from the docs main-line consistency domain (aligned with event.md rule 21③); `(kind, scope, name)` / `ref + hash` are shared across all layers; coldization is idempotent (no watermark change = zero action); an object still pointed at by a live ownerRef / D-class `trace` may not become a dangling reference (otherwise R-DOC-9 would misjudge an orphan).
5. **cleanup is a workflow node**: it reads the DocType `retention` declaration to execute and **never hard-codes type judgments in Go code** (same ruling as R-DOC-7 turning export into a release node); the three semantics `invalidate` / `archive` / `delete` are separate; before deletion, pass the live-reference gate, permission gate (P7), and high-risk dry-run human confirmation; each action lands in `cleanup_log`, with failures traced in run history, never silent.
6. **two cleanup paths for R, cold-store A without deletion**: intermediate artifacts (BugDoc / feasibility tables) are deleted directly after verification OK (R-DOC-10); runtime artifacts with audit value (SessionLog / Proposal / DriftReport / approvals) are `archive` cold-stored; A-class ledgers (event_log / apply_log / cleanup_log / attribute-reconciliation ledgers) are cold-stored on expiry and never deleted.
7. **five invariants**: P2 runtime does not enter the authoritative write path; P3 full reconciliation still works after coldization/pagination; P4 maintenance operations are idempotent; P6 R/A do not change D's Spec; P7 cold-data reads pass through the same permission domain (the cold layer is not a bypass).
8. **landing order and concurrency prerequisites**: ① registration fields + lint → ② DB split + cursor → ③ coldization + Expand → ④ cleanup node + cleanup ledger → ⑤ index increment by watermark, cold data not entering the hot index; each step independently verifiable. Multiple cored processes sharing a DB require single-writer ownership + DB polling-generation notification (to prevent pagination snapshots and coldization watermarks from colliding).

Criteria: DocType registration entries contain category/export/retention fields; the List response contains `nextCursor` / `highWaterRv` with no `content` in the projection; the cold layer is an independent sqlite with expandable refs; cleanup is executed by a workflow node with actions in `cleanup_log`; A class has no deletion path.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).
