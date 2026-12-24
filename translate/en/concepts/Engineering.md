---
lang: en
translation_of: "https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/engineering.md"
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/engineering.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# Engineering — high-performance and engineering baseline recommendations

> **Non-authoritative translation** of
> [Engineering.md](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/engineering.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | — (engineering baseline recommendations, not an object mechanism) |
| Form | a baseline recommendation document: the lint-family baseline (incl. the R-ENG-7 red line) + four read-side high-performance recommendations + library-selection baseline + pluggable RuntimeStore persistence advice |
| Scope | global (common to all core_system code repos; the runtime-side landing mapping = core_system_instance runtime/perf-lint-baseline.md) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Lint baseline

| lint | Wording | checker |
|---|---|---|
| **R-ENG-7 single-file line count** | every code/markup file ≤800 lines (incl. comments and blanks; `dist/` build output and lockfiles exempt); over the limit must be split — Go by responsibility into files/subpackages, TS/JS by module/screen, CSS by component domain, with zero semantic change in the refactor | [core_system_instance:tools/docs-lint/max-file-lines.sh](core_system_instance:tools/docs-lint/max-file-lines.sh) (type=lint: `git ls-files` iterates tracked code files, awk counts lines, >800 is red with filename and line count) |
| gofmt / go vet mandatory | Go repos have no gofmt diff and zero go vet warnings | recommended as a go test pre-step (a regression = red) |
| esbuild zero warnings | front-end builds have zero warnings; introducing a deprecated API = red | recommended as an npm test pre-step |
| npm test red line | all tests green is a merge prerequisite; a skipped case = red | npm test |
| R-PUB-1 | public repos expose no IP/intranet domain/deploy path/credential name/personal choice | [core_system_instance:tools/docs-lint/personal-info.sh](core_system_instance:tools/docs-lint/personal-info.sh) |
| R-DOC-6 | every tracked md has a sidecar metadatainfo in the same directory | [core_system_instance:tools/docs-lint/metadatainfo.sh](core_system_instance:tools/docs-lint/metadatainfo.sh) |

**A regression = red**: lint is not a one-time cleanup — each constraint's anchor word form (over-limit filename, skipped case name, gofmt diff etc.) is permanently wired into `npm test` / `go test` pre-steps: if any round brings a violation back, the test is red, at zero human memory cost.

## 2. High-performance recommendations (read side)

1. **read-surface aggregation**: the console's first screen uses one class of **aggregate snapshot endpoints** — fetching kinds + object indexes + inbox/runs/tasks/session summaries in one shot, replacing N+1 per-object polling.
2. **incremental push**: WebSocket/SSE pushes snapshots + **JSON Patch (RFC 6902)** deltas, replacing 15s full polling.
3. **SQLite read side**: WAL mode separating reads and writes; list projections carry no body (SELECT does not fetch the `content` column); indexes on `(kind, scope)` and `(type, ts)`.
4. **front end**: object-level caching by `resourceVersion` (rv unchanged → no re-render); `document.hidden` pauses polling; keep virtual scrolling.

Criteria: the first screen takes shape in one aggregate request; no full polling during a live connection; list-query SQL does not fetch content; hidden tabs produce zero polling.

## 3. Use libraries uniformly

**Prefer mature libraries**:

| Domain | Selection |
|---|---|
| markdown rendering | marked + dompurify |
| YAML | js-yaml |
| diff | diff |
| JSON Patch | fast-json-patch |
| WebSocket (back end) | coder/websocket |

**Self-written parsers (regex-split YAML, hand-rolled markdown rendering etc.) must all migrate to libraries**. The migration red line = **zero behavior change + no relaxation of the XSS allowlist** (the rendered-output filtering word forms remain the same set).

## 4. Pluggable RuntimeStore persistence

- **runtime projections land in SQLite**: runtime projections such as trigger/run/delivery/wake/dispatch/intake sessions default to SQLite (the same ops DB or an independent runtime DB is fine; an independent **`rt_*` table-family prefix** is recommended).
- **interfaced storage**: a Store interface + a driver registry, allowing future Postgres/MySQL/Redis/in-memory test fakes — upper-layer semantics unchanged.
- **restart-recovery semantics**: full load at startup (`rt_*` tables → in-memory projections), with the post-recovery projection identical to the pre-restart one; a load failure = refuse startup (a projection would rather refuse than degrade).
- **compatible with the "observation surface is not a ledger" wording**: ledgers = event_log/apply_log untouched (audit authority); `rt_*` = live projections, rebuildable, with no ledger responsibility — restart recovery is projection rebuilding, not ledger replay.

The runtime-side landing form (an `rt_*` schema draft, assembly flags and tightened acceptance) is in core_system_instance runtime/perf-lint-baseline.md.

**The unified kernel for class/pagination/coldization/cleanup is in [docs.md](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/docs.md) (R-DOC-11)**: `rt_*` is that kernel's runtime-projection layer (R class), with the ledger-untouched wording unchanged; read-side pagination and cold-layer expansion are also defined uniformly by that kernel.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).
