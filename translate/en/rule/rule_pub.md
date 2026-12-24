---
lang: en
translation_of: "../../../rule/rule_pub.md"
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../rule/rule_pub.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
source_frontmatter:
  name: rule-pub
  docType: Rule
  scope: core_system
  ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# Rule — development conventions (R-PUB, public-exposure surface)

> **Non-authoritative translation** of
> [rule_pub.md](../../../rule/rule_pub.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> Part of: [rule.md](rule.md) rule directory. Rule IDs are globally stable; splitting a file never changes the numbers.

## R-PUB-1 No personal information in public repos

This repo and sister repos (core_system_instance / core_system_workservice / core_system_dsh_plugin and all public repos) **forbid**:

| Category | Forbidden content | Public-document wording |
|---|---|---|
| network location | IP addresses (incl. RFC1918 private ranges), intranet hostnames/intranet domains | "an intranet machine", `<intranet domain>` |
| deployment paths | real absolute paths starting with root/home (e.g. deploy directories under root) | `<deploy root>/` |
| credentials | key/token values, real provider baseURL, env-variable names bound to personal accounts | `<PROVIDER>_API_KEY` + source declaration (env/EnvironmentFile) |
| personal choices | specific vendor/model choices (who uses which model) | "tier X of any provider" (P8: the mechanism does not assume model capability) |

- **criterion**: a reader can understand the design without knowing "where it is deployed, whose what is used".
- exceptions: product names/package names/service names (dsh-core-agent, @deepseek-ai/dsh), GitHub org names — public identities, retained; document examples uniformly use the example.com range (203.0.113.x / api.example.com).
- four fixed placeholder conventions: `<intranet domain>`, `<deploy root>`, `<PROVIDER>_API_KEY`, the "tier X" expression; actual values exist only in R-PUB-2's decision ledger.

## R-PUB-2 Public designs

Keep deployment-specific details and operational records separate from reusable design constraints.

## R-PUB-3 Runtime artifacts not in public repos; design and acceptance baselines layered

The workflow loop's acceptance reports and version records (`acceptance/loop-<seq>.md` etc.) are **runtime temporary documents**: they land in core_system_instance's `acceptance/` root (.gitignored), **never committed**; public repos keep only mechanistic descriptions (core_system_instance runtime/acceptance.md).

- **layering exception **: under `acceptance/<topic>/` one may commit **design/acceptance baseline documents** (e.g. `acceptance/console/console-ui.md`) — physically layered apart from runtime reports (root directory ignored, topic subdirectories admitted); each likewise carries a `.metadatainfo` sidecar (R-DOC-6).
- key conclusions that affect design go through a document update commit (terminal-state convention), not through report admission.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).
