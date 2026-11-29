---
lang: en
translation_of: "../../../../concepts/proposal.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/proposal.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Proposal — requirement proposals (multi-subject requests → dual approval paths → dispatch as a first-class object)

> **Non-authoritative translation** of
> [proposal.md](../../../../concepts/proposal.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | Issue/Enhancement proposals (an intent object raised by any subject, going through a review flow) — the answer to "a requirement becomes an object before it becomes work" |
| Form | object (`global/proposals/<name>.yaml \| systems/<s>/proposals/<name>.yaml`), one of the builtin Scheme kinds |
| Scope | Global or System |
| Status | Finalized (terminal-state convention, rule/rule.md; 2026-11-26 user ruling: proposer = any subject, dual approval paths by default, fully automatic agent chain, proposal×context comparison, dispatch includes document updates) |

## 1. Definition

A Proposal structures "a cross-system or high-risk change intent" into a **first-class document object**: the six elements title/goal/acceptance criteria/impact/priority/proposer enter the store, then it goes through approval (**dual paths by default**: UI human review or automatic approval, routed by priority configuration); after approval an `apply-workflow` agent is dispatched to land it as a document draft (docsRoot object) or a deploy-side task file, and after the artifact lands the status is written back as `landed`.

- **Boundary with the human entry (aligned with `goal.md` and console-ui §18.1)**: a human user's daily entry is always the unified rootAgent conversation box (find documents, update documents, start tasks via conversation); the console **no longer has a separate top-level "requirement proposal" menu** — Proposal retreats to the mechanism and audit layers, used by agent nodes (cross-system proposals P6), conversation landing, API/CLI and approval archiving; the user perceives pending proposals only in "approvals" and object details.
- **The single write-path entry = the apply pipeline** (concepts/apply.md) — a proposal is not a bypass channel, but an ordinary object passing the same three-step gate; diverse entries, one gate.
- **Approval event anchor alignment**: `ApprovalNeeded` (`involved=Proposal/<scope>/<name>`) entering the approval surface means human approve/reject actions **directly support the `Proposal/<scope>/<name>` anchor** (updating `status=approved|rejected` via draft/Apply and publishing `ApprovalGranted`/`ApprovalRejected` in the same tick; an approval button may not be greyed out into a dead end merely because `involved` is not `Workflow/...`).

```
<any subject> raises a requirement/update (console conversation / agent node / API / CLI → draft → fromDraft Apply)
  → Proposal object in store (status=submitted; origin records the entry)
  → proposal×context comparison (context assembly's four-family retrieval): conflicts/supplements shown clearly in conversation and approval surfaces
  → dual approval paths (priority × deploy-side routing config): human review (self-produced ApprovalNeeded → approval screen/notification) or automatic approval (auto-approve)
      —— an agent proposer with autoLevel=all may run the entire chain including approve automatically (same admission chain, full trace)
  → approved (fromDraft Apply fieldManager=console:approve / proposal:auto → status=approved)
      → apply-workflow agent dispatch-acceptance projection (GET /v1/agents/dispatches — acceptance ≠ startup; payload carries the docsUpdate obligation)
  → artifact: a document draft (docsRoot object) or a deploy-side task file (artifact pointer = spec.landing) + **affected existing documents updated alongside**
  → status written back landed (real landing = the apply-workflow agent's real startup segment, declared-deferred)
```

## 2. Boundary

**Is**: the first-class objectification of requirements (a structured carrier at the intent layer); a reuse party of the approval chain (the ApprovalNeeded/ApprovalGranted/ApprovalRejected event family + the approval_log verdict ledger + the `console:approve`/`console:reject` conventions); a second source for the dispatch surface (the flowbind dispatch projection's `kind=proposal` row — a new trigger source beyond the v0.50 workflow skeleton dispatch).

**Is not**:
- not a Workflow (a Workflow = reconciliation cadence/phase machine, looping on events; a Proposal = a static carrier of one requirement, submitted by a human and going through approval — after approval it **dispatches to an agent**, it does not turn itself into a Workflow object);
- not a TaskScheme (a TaskScheme = a deterministic step-execution graph; a Proposal has no step graph — planning the steps after approval is the apply-workflow agent's job; a Proposal carries only goals and acceptance criteria, not how);
- not a replacement for Goal (a Goal hangs under ServiceDesc describing a system goal; a Proposal is the entry action of a requirement entering the system — its acceptance-criteria vocabulary shares origin with Goal.acceptance but has a different landing point);
- does not automatically execute code (red line: the Proposal state machine itself enables no workflow and triggers no code execution — approval only produces a dispatch **acceptance projection**, with real startup = a dsh session mount, declared-deferred).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Proposal
metadata:
  name: add-dark-mode
  scope: global
spec:
  title: editor dark mode
  summary: provide a dark theme for the object editor, reducing visual fatigue during night inspections
  acceptance:                       # verifiable items (re-tested item by item in the Verify phase)
    - theme switching takes effect immediately and persists after refresh
    - contrast meets WCAG AA
  impact: core_system_dsh_plugin console editor screen (pure front-end change, no write-path change)
  priority: low                     # low|normal|high|critical — routing judgment input
  proposer: console-operator        # subject identity: human / agent / automation node (audit links back to apply_log.subject)
  origin: console                   # submission entry: console|agent|api|cli (backfilled by the submitting surface by default, audit-only, not used in judgment)
  status: submitted                 # draft|submitted|approved|rejected|landed (closed set)
  landing: {target: doc, docsUpdate: true}   # artifact pointer: doc=docsRoot object draft | task=deploy-side task file; docsUpdate=dispatch must also update affected existing documents (default true)
```

## 4. State machine and approval chain

- **Closed status set**: `draft|submitted|approved|rejected|landed`. `draft` = local draft not registered (not in store, only in the draft cache); `submitted` = submitted pending review; `approved`/`rejected` = verdict terminals (auditable); `landed` = artifact persisted and written back. Transition discipline = the writing subject's job (the checker validates only the closed enum set, not transition order — the console screen offers only legal action buttons; out-of-order direct writes are ordinary apply behavior, auditable); tightening the mechanical transition order = checker margin.
- **Dual approval paths by default (2026-11-26 user ruling)**: UI human review and automatic approval are **two coexisting default paths** ("on the UI or automatic approval — both by default"); the routing config only decides which priorities go automatic. Deploy-side config `--proposal-auto-approve=<priority csv>` (e.g. `low`). A priority on the list is auto-approved on submission (the engine self-writes `fieldManager=proposal:auto`, with an approval_log granted row judgedBy=engine subject); others (default = all) go to human review: the engine self-produces `ApprovalNeeded` (involved=Proposal/<scope>/<name>, dedupKey=`proposal:<obj>`, source=core — event.md rule 14), with the approval screen's pending-review area and the notification chain (route `notification/*`) alongside.
- **Fully automatic agent chain (autoLevel=all)**: when an agent node is the proposer, an `autoLevel=all` agent may **run the whole flow automatically including approve** — submit → context comparison → auto-approve → dispatch acceptance → (real startup likewise governed by autoLevel) → apply; the same admission chain throughout with zero bypass, with approval_log/apply_log fully traced under the `agent/<name>` subject. An `autoLevel=ask` agent's proposal still self-produces ApprovalNeeded and goes to human review.
- **Approve/reject actions reuse the approval chain**: approval = draft (`status=approved`) → `fromDraft` Apply with `fieldManager=console:approve` (approval_log granted row + an `ApprovalGranted` event, source=human — the verdict is made by a human); rejection = draft (`status=rejected`) → `fromDraft` Apply with `fieldManager=console:reject` (approval_log rejected row + `ApprovalRejected`). Verdict ledgers and events are in the same tick (apply_log carries the persistence trail, approval_log the verdict, the event family the notification — three ledgers from one source, mutually referable).

## 4.5 Entry method: conversation first (2026-11-24 user ruling; the general rule is rule/rule_ux.md R-UX-1)

A Proposal's entry is **by default a conversation** (a session dialogue), not a form (a form is only degradation/refinement). Fixed order:
1. **free description + automatic context**; 2. **automatic supplementation** (proposer=current subject, default priority low, default landing doc, scope per current system); 3. **ask only when missing** (only unclear/missing/conflicting spec fields, each with a default and example); 4. **LLM generates the format at the submission node** (fields complete → LLM generates the Proposal object per spec → R-PUB lint + spec-admission dry-run → on failure point at the specific field and return to conversation); 5. **automatic completion after confirmation** (the user reviews the diff and confirms → Apply, status=submitted; high-risk → ApprovalNeeded); 6. **degradation** (LLM unavailable or the user explicitly chooses → fall back to a form; both paths produce the same Proposal object, no dual source).
Rule: conversation does not change object semantics — the LLM is only an input aid and **must pass the same admission and permission chain before entering the store**; the conversation transcript is not persisted in public repos (R-PUB).

### 4.6 Proposal×context comparison (2026-11-26 user ruling; mechanism in concepts/context.md)

A proposal goes through **the same context assembly** at the submission node and the approval surface (tag-core four-family retrieval, same 0.9 reuse rule, no duplicate assembly):
1. **timing**: at the submission node (after §4.5 step 4) run `context.pack` on the proposal summary (query = title+goal+impact, tags = the proposal's tags);
2. **output**: `contextCheck = {conflicts: [{ref+hash, why}], supplements: [{ref+hash, why}, …]}` — conflicts = conclusions **conflicting** with existing documents (with expandable ref+hash); supplements = existing documents needing **supplementation/update**;
3. **explicit display in conversation**: the comparison is listed clearly as cards in Proposal Chat (each conflict point with its reference), not silent or folded into "other";
4. **same screen in approval**: both the human approval screen and the auto-approval judgment carry the comparison — the auto judgment records the cited comparison summary;
5. **positioning**: the comparison is **judgment-assistance information** and does not change admission judgment itself (admission remains scheme+permission+lint); the judge's handling of conflict points stays in approval_log.

**Dispatch includes document updates (same ruling)**: the approval dispatch payload carries a **`docsUpdate` obligation (default true)** — after completing implementation the executor **must update affected existing documents alongside** (terminal-state convention: documents are the sole authority; changes not written back to documents = acceptance failure); the supplements list is sent with the payload as the starting point for "which to update"; document updates must be complete before the `landed` writeback (or explicitly declared-deferred with a reason).

## 5. Design rules

1. **single write path**: proposal registration/state transitions go only through the apply pipeline (all three gates inherited: scheme admission = closed enum set, permission admission, optimistic-lock persistence) — no bypass write endpoint.
2. **dispatch = acceptance projection**: a `status=approved` persistence immediately produces an `apply-workflow` anchor dispatch-acceptance projection (reusing the flowbind dispatch surface, with the payload carrying proposal name/goal/acceptance criteria/priority/proposer, eventId sharing origin with the DocApplied receipt); **acceptance ≠ startup** (honest projection, same wording as the wake surface); rejected → no dispatch.
3. **approval routing configurable but not forcibly closed**: the default (unconfigured) = full human review — auto-approval is an explicitly enabled deploy decision (better slow than overreaching); the routing config is registered and queryable via a stderr assembly anchor.
4. **declarative artifact pointer**: `spec.landing.target` ∈ `doc|task` — an executor's landing-point declaration after approval; the real artifact landing = the apply-workflow agent's real startup segment (declared-deferred), with status written back `landed` after landing (that writeback also goes through the apply pipeline, writer = the executor). This round (v0.51) connects up to dispatch acceptance + artifact pointer, without pretending the artifact already exists.
5. **R-PUB discipline travels along**: the proposal body is public-repo content (docsRoot git authority) — no real IP/credentials/intranet info in title/goal/acceptance; secrets are reference-only (the prefix set in provider.md rule 2).
6. **multi-subject entries (2026-11-26 user ruling)**: a proposer is not limited to the console — humans via UI/conversation, agent nodes, API/CLI may all raise requirements/updates; the console is just one entry (`origin` records the entry for pure audit); diverse entries, **one gate** (all through the same apply pipeline and approval chain).
7. **bounded full agent automation**: an `autoLevel=all` agent may automatically run the whole chain including approve, but only **within its permission domain** (role union) — out-of-permission objects are still refused by admission; the full chain is traced with fieldManager/subject and rollback-able; autoLevel≠all always goes to human review.
8. **proposal×context comparison must run and be visible**: the submission node runs context assembly producing conflicts/supplements (with expandable ref+hash), displayed explicitly as conversation cards; assembly failure degrades with visible `degraded:true` (does not block submission, never silent).
9. **dispatch must write back documents**: docsUpdate defaults true — an executor not updating affected existing documents may not reach `landed` (deferred must be explicitly declared); the supplements list is sent with the dispatch payload.

## 6. Relationships with other concepts

- **Workflow**: after approval a Proposal dispatches the `apply-workflow` agent (a builtin dedicated agent, workflow.md §1.2) — that agent's implementation artifacts (ConnectorOps implementations/document changes) may create new Workflow objects, but the Proposal itself has no object-level reference to a Workflow (the dispatch projection row carries only an anchor name).
- **TaskScheme**: the third layer of four-layer execution; a Proposal declares no steps (see §2).
- **apply.md**: all write actions in a Proposal's lifecycle (submit/approve/reject/landed writeback) are ordinary apply — zero exceptions to the idempotency/optimistic-lock/audit semantics.
- **event.md**: rule 14 (engine-internal source segment 5 = Proposal-triage ApprovalNeeded self-production) + the approval-signal family's non-Workflow involved usage (does not hit the run domain = existing behavior unchanged).
- **Context (concepts/context.md)**: a Proposal is a first-class consumer of context assembly — the submission node runs `context.pack` producing the conflicts/supplements comparison (§4.6), displayed in conversation and approval surfaces; the Proposal body also carries `conventions.tags` into the same tag pool.

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| proposal storm (everyone can propose) | ⚠️ medium | no threshold submission creates approval backlogs | priority routing + dedup window; landed/rejected terminals archived and reconcilable; backlog count visible on the approval screen |
| born-approved bypass | ⚠️ low | writing status=approved directly skips human review | dispatch acceptance under autoLevel=ask (real startup still needs approval); full writer/fieldManager audit; mechanical transition-order tightening = margin |
| artifact-pointer faking | ⚠️ low | landing declared but misinterpreted as already landed | detail screen's artifact area = pointer + explicit absence marker (honest-projection red line) |
| auto-approval overreach | ⚠️ medium | low-risk judgment miscalibrated | routing list = explicit deploy config (default full human review); engine self-writes fieldManager=proposal:auto, auditable and rollback-able |
| runaway agent self-approval | ⚠️ medium | an autoLevel=all agent self-proposes and self-approves in a loop | hard permission-domain boundary (out-of-permission still refused) + full traces and rollback + proposal×context comparison + agent proposals marked by origin and filterable on the approval screen |
| context-comparison false alarms | ⚠️ low | conflict misjudgment misleads approval | comparison = assistance only, not admission; references expandable for review; hit statistics feed iteration |
| dispatch document-update arrears | ⚠️ medium | implementation done but documents not written back | docsUpdate default true + a pre-check before landed writeback + the supplements list with the payload + an explicit declared-deferred exit |

**Conclusion: feasible. A requirement becomes an object before it becomes work — multi-subject entries, dual approval paths, context comparison and document writeback are fully auditable, with zero runtime improvisation.**

## 8. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
