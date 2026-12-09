---
lang: en
translation_of: "../../../rule/rule_eng.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../rule/rule_eng.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
source_frontmatter:
  name: rule-eng
  docType: Rule
  scope: core_system
  ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# Rule — engineering rules (R-ENG)

> **Non-authoritative translation** of
> [rule_eng.md](../../../rule/rule_eng.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> Part of: [rule.md](rule.md) rule directory. Rule IDs are globally stable; splitting a file never changes the numbers.

## R-ENG-1 Default code language

Write code by default in **Go / TS**:

| Layer | Language | Note |
|---|---|---|
| control-plane services (cored/igniter/drivers/background) | Go | default in the workservice repo |
| dsh plugins / front end / script glue | TS (or JS ESM) | the dsh ecosystem is ESM+JS; plugins are written directly in JS/TS |

Other languages are used only where an ecosystem strongly constrains them (e.g. no Go inside the dsh plugin ecosystem).

## R-ENG-2 Idempotent database initialization

Implementations touching databases (ops DB SQLite etc.) must carry **idempotent initialization scripts**: table creation/migrations follow code versions, repeated execution has no side effects, and cold starts fill in gaps automatically (aligned with P4's hard idempotency contract).

## R-ENG-3 Connector driver repo ownership

**Deployment capabilities carried by code belong to git repos managed by deploy-system, by small concept**:

| Item | Wording |
|---|---|
| Ownership | any deployment capability carried by code (ConnectorOps drivers, channel adapters, tool-type skill implementations, etc.) belongs to a git repo managed by **deploy-system** (default implementation = default-deploy-system) |
| Naming | one repo per small concept `connectops-<concept>`: e.g. `connectops-chrome`, `connectops-dsh`, `connectops-opencode`, `connectops-gh` (builtin systems use github by default → that repo) |
| Lifecycle | declaration (docs/scheme) → repo code → **build into effect** → runtime; **every change must be committed** (overrides too; remotes such as github also go through commits — there is no "runtime code change") |
| Build artifacts | digest recorded (idempotent, P4); an implementation not built into effect may not be referenced at runtime (gap visible = `execution=unbound`) |
| Exemptions | the core_system engine body itself (workservice/plugin) is exempt; minimal drivers packaged with the engine (gitfs/dsh etc.) stay in `core_system_workservice/connectors/` with a stated reason |

- Dependency direction is always: deploy-system repo → workservice contract layer (the connectors five-method interface); the reverse is forbidden.
- The old "usage-type/generic-type" classification is absorbed by this model: the repo-split criterion = whether it is **deployment-capability code**, not cross-deployment reusability.
- Existing repos (common_connector / deploy-side usage repos) migrate gradually to the new naming (dual-track during migration; all new code uses `connectops-*`).
- **Host tool-surface contributions do not count as connector drivers** (E5b ownership ruling): the agent-comm four-op tools are a contribution by core_system_dsh_plugin to the dsh host's `ctx.tools.register` — an in-process channel with no independent communication stack, and the tool host is the plugin repo itself, so no new repo is created; the declaration-set seed (ConnectorOps/WorkService objects) is document-store data, not code.

## R-ENG-4 Boundary between changing Scheme values and triggering code changes

1. **Changing only already-supported Scheme values and behavior descriptions → no code change, declaration takes effect immediately**:
   - when a user or Agent orchestrates a new flow or adjusts system behavior, if existing code drivers and the `aspect` contract already support the capability, **only Scheme/TaskScheme values, parameter combinations or behavior descriptions need changing**;
   - after being written to the SQLite `docs DB` via Apply, it takes effect immediately — **no new/modified code repos, no recompilation** (fully preserving the agility of TaskScheme declarative orchestration).
2. **A Scheme value not supported by existing code, or a change to the Scheme contract itself → code change mandatory**:
   - when a change introduces an enum value/driver `op`/new parameter unsupported by existing code, or modifies/adds a Scheme structural contract for an `aspect` (`scheme change`), the system judges it `execution=unbound / scheme-contract-changed`;
   - **it must automatically trigger the corresponding code-change task** (routed by `aspect` to `core_system_workservice` or a `connectops-<concept>` repo to modify code, build into effect and commit to git).

## R-ENG-5 Multi-task concurrency scheduling

1. **concurrent only when unrelated**: only when there is no dependency + `touches` write sets do not intersect + `exclusive` does not conflict may agents be started simultaneously; any failure = serial/blocked.
2. **conservative by default, adjustable**: `scheme.runtime.taskScheduler`'s `maxConcurrent/perService/perRepo/leaseTtl` may be adjusted via Apply; a single task's `limits` only tighten, never loosen.
3. **isolated workspaces**: code tasks use worktree/branch; landing goes through a merge queue; concurrent writes to main are forbidden.
4. **one session per task**: the host spawn bridge uses fixed commands/args, payloads do not go through shell; single-flight + lease + idempotency.
5. **failure isolation**: a failure blocks only dependents, unrelated tasks continue; after the retry limit, failed + Escalate, no silent retries.
6. **observable**: Task.status + `TaskStateChanged` + the task center; session/workflow/node can deep-link to each other.

Criteria: two dependency-free tasks with disjoint write sets run concurrently; same repo serial by default; adjusting the limit takes effect and leaves a trace; a failed task does not drag down unrelated tasks; the task center shows the blocking reason.

## R-ENG-6 Concurrent work branches and worktree conventions

1. **branch naming**: all concurrent/agent work branches use the `agent/<name>` prefix (`agent/scheduler`, `agent/console`…); loose names such as bare `docs/*`/`feat/*` are forbidden; `main` only receives merge results (the root directory = main keeps no unmerged work).
2. **worktree location**: worktrees always live under the project root at `worktrees/<repo>/<branch-slug>` (e.g. `self-recursive-agent/worktrees/core_system_workservice/agent-scheduler`) — **not in a system temp-dir root (/tmp etc.) and not inside a repo worktree** — temp dirs get cleaned and loose placement collides with other sessions.
3. **lifecycle**: immediately `git worktree remove` after merging into main; keep the branch until no rollback is needed, then delete; never force-delete an unmerged worktree.
4. **criteria (machine-readable)**: `git worktree list` leaves only the mainline per repo; `git branch` has no `docs/*|feat/*`-style loose names; every subdirectory under `worktrees/` corresponds to a registered agent branch.

## R-ENG-7 Hard line limit per file (dist non-admission)

Every code file (`.go`/`.ts`/`.js`/`.jsx`/`.tsx`/`.css`/`.html`/`.sh`/`.py`/`.mjs`/`.cjs` etc., all code and markup languages) **may not exceed 800 lines** (including comments and blank lines).

1. **over the limit must be split**: Go splits by responsibility into files/subpackages; TS/JS by module/screen; CSS by component domain. Splitting principle = **single responsibility, name-addressable, no behavior change** (zero semantic change in refactors).
2. **build artifacts not admitted to the repo**: build artifacts such as `dist/` are **no longer exempt but forbidden** — a tracked dist file = violation; artifacts are built locally (`npm run build`) or resolved by an env pointer (e.g. `CORE_CONSOLE_WEB_DIST`) for the runtime surface; `.gitignore` must contain the `dist/` word form.
3. **checker**: [core_system_instance:tools/docs-lint/max-file-lines.sh](core_system_instance:tools/docs-lint/max-file-lines.sh) (type=lint, mechanically decidable): `git ls-files` iterates tracked code files, awk counts lines, >800 is red with filename and line count; tracked `dist/` build artifacts = red violation line; the only remaining exemption is lockfile word forms (`*.lock`, `pnpm-lock.yaml`, `package-lock.json`, `go.sum`).
4. **criteria (machine-readable)**: ① lint script exits 0; ② both the over-limit file list and the tracked dist list are empty; ③ new files are checked by default (checked set = git ls-files, no registration needed); ④ exemptions limited to lockfiles (dist moved from exempt to forbidden).

## R-ENG-8 Temporary/verification file conventions

1. **location**: all temporary files and verification artifacts (screenshots, probe scripts, one-off fixtures, build side artifacts) default to the repo's **`tmp/` directory** — not the repo root, not system /tmp (cleaned and colliding across sessions, same reasoning as R-ENG-6 worktrees).
2. **never admitted to git**: `tmp/` and common temp-artifact word forms (root-level `*.jpeg`/`*.png` etc.) must be in `.gitignore`; if verification screenshots etc. need long-term retention as acceptance evidence, move them into `acceptance/<topic>/` as formal documents (the instance-repo layering exception), not disguised as temp files.
3. **checker**: mode=agent — the agent self-checks: a produced temp file lands in `tmp/`; if `git status` shows a root-level temp word form, move it in; before commit, `git status --short` shows zero unexpected untracked files.
4. **criteria (machine-readable)**: ① each repo's `.gitignore` contains `tmp/`; ② `git status --short` has no root-level screenshots/temp artifacts; ③ the only legal in-repo location for temp files = `tmp/`.

## R-ENG-9 No fabricated data

**The default is not to fabricate data** — on every display/projection/statistics/report/artifact surface, the default = present only really existing data; if there is no data, honestly show none.

1. **display surface**: no data = honest empty state (explicit absence word forms "none / 0 / —"), all fake data forbidden (fake template cards, fake history ledgers, ghost entries, placeholder fake numbers, hard-coded sample values); an empty state may not pretend to have content.
2. **projection/statistics surface**: count/list/timeline all come from real account sources (event ledger/run ledger/session ledger/object store), no inference, no filling in, no fabricated defaults; a missing projection = explicit null/"absent" marker (the "don't pretend to be an empty object" wording), so gaps are honestly visible.
3. **Agent/LLM artifacts**: verdicts, summaries and reports rely only on real input (the reviewed artifact's original text/accounts/object current state); unavailable input = an explicit "(reviewed artifact unreadable / absent)" placeholder, never fabricated content pretending to be a real judgment (the approval-verdict subject placeholder is the precedent).
4. **fix direction**: fixing missing data = fixing the data chain (projection registration/heartbeat write-back/snapshot field completion), **not fabricating data on the display side as a backstop** — problems like "core-headless tasks/sessions always empty" are fixed by repairing the broken projection link, not by making up cards on the front end.
5. **criteria (machine-readable)**: ① any displayed number is traceable to a real account source; ② zero hard-coded sample data or mock filling in the display layer (fixtures only in tests); ③ the empty state means real absence and is visible; ④ LLM artifacts contain explicit unavailable placeholders rather than fiction.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).

## R-ENG-10 Six criteria for implementation reconciliation

The **judgment rules** for cross-reconciliation between documents and implementation and for document-update approval, checked item by item (especially during document-update approval):

1. **complete** — covers all scenarios of that surface without gaps, with word forms for boundaries and exception paths;
2. **decoupled** — no new coupling or dual sources (one authoritative source per semantic, references not copies);
3. **automatable** — engine/inspection/tests can execute it automatically and accept it mechanically (grep to zero, regression anchors, machine-readable criteria);
4. **usable** — the current chain really runs (verifiable live, not faked by a declaration surface);
5. **extensible** — extension slots left (enum/adapter/config surface), increments do not break existing behavior (the zero-flip paradigm);
6. **human-centered UI design** — user language, reachable, recoverable; it must work and must be pleasant to use.

Usage: judge item by item during document updates and approvals (the DocumentDiff verdict document gives a verdict word form per item, with this clause as authority); the reconciliation ruling "implementation more complete → update the document / document more complete → file an issue to trigger implementation" uses the same ruler.

## R-ENG-11 No patch directories outside the repo (final consistency)

**All code/document changes land directly in each repo's own working tree** — patch/staging/pending-merge directories outside the repo (`_fixNNN/`, `patch-work/`, `stash-dir/` and similar word forms) are forbidden as working concepts, with back-flow into the repo.

1. **final consistency**: the repo working tree = the single source of truth; out-of-repo modified copies have no projection, no run ledger and no approval trail and fork by nature — "changed but not committed" does not exist for the system.
2. **history surface**: all change history lives in exactly two places — **git history** (commits/branches/tags) and the **sqlite ledger** (apply_log / run ledger / approval ledger); a temporary probe that must exist goes through R-ENG-8 `tmp/`, never committed, deleted after use.
3. **checker**: mode=agent — before touching any repo content the agent confirms its working directory is inside a repo (`git rev-parse --show-toplevel`); any out-of-repo patch-word-form directory found by `ls` is moved into the repo or deleted.
4. **machine-readable criteria**: ① zero patch-word-form directories outside repos (`_fix*`/`patch*` etc.); ② every landed change has a git commit anchor; ③ history is traceable from both git log and the sqlite ledger.

## R-ENG-12 Feature decomposition by module ownership (implementation lands in the owning module's implementation surface)

When decomposing a feature, first answer: **which module does this implementation belong to** (which ServiceDesc / plugin / builtin system) — then the implementation lands in that module's own implementation surface, **never in the caller's module**.

| Layer | Ownership location | Not allowed |
|---|---|---|
| Go logic | `internal/<module>/` keeps its own wording, in-process state (e.g. singleton collectors), error word forms; the module ships its own `Face`/handlers | business semantics scattered in generic routes / caller packages |
| Routing | the generic read route only **registers one line** (`mux.Handle("GET /v1/x", mod.NewFace())`) | generic routes holding a plugin's state and conversions |
| Frontend | `web/src/screens/<module>.js` keeps its own rendering, unit conversions and refresh timers; pages only **mount** (call block + hydrate) | another module's readings/units/timers written into this page's screen file |
| Declaration | `systems/**/<module>.yaml`: `pages.mount` / `pages.zone` point at the real mount location | declaring a standalone page with no route, inconsistent with the implementation |

**Boundary with R-ENG-3**: read-only sampling of the local machine (e.g. builtin-deploy-metric's hostmetrics reading `/proc`) belongs to the owning module's implementation surface; the generic read route stays a single registration line.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).
