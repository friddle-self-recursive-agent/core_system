---
lang: en
translation_of: "../../../../requirements/agent-pool.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../requirements/agent-pool.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# Raw requirements archive: agent_pool and the feedback closed loop (2026-11-20, third batch)

> **Non-authoritative translation** of
> [agent-pool.md](../../../../requirements/agent-pool.md).

> Numbered R14-x. This batch settled the agent_pool machine, the division of labor of the two dsh profiles, the feedback-fix closed-loop workflow, intranet-cluster integration and the repo-prefix rule. It is the direct basis for the v0.14 design (R13 was occupied by the terminal-state batch, so this batch is deferred). Archiving principle: anything involving real company information (domains, addresses, credentials, real system names) is stored only in the company git (see R14.6); this archive keeps only publicly shareable conceptual requirements.

## R14.1 The agent_pool machine and the two profiles

- add an agent_pool machine (an intranet dev container, Ubuntu 24.04, with dsh + node/go base environments installed).
- install **two dsh profiles** on this machine:
  1. **core-system profile**: dedicated to running core_system's own complete shortest built-in developer-system development flow for bootstrap development; **the sole goal = updating the plugin used by the second profile**.
  2. **deployment-env profile**: preparing to integrate the company's OneDev and all systems of the existing deployment-env intranet cluster (via a jump-host SSH channel + an npm reverse-proxy surface), with **module division of all page functions**.
- module division is done by subagents, referencing the company portal client repo (inner_service_client)'s service list and descriptions and the corresponding code locations; DB account passwords are stored on that side — **credentials never enter repos** (A40: `Provider.auth.secret` reference-style).

## R14.2 The feedback closed-loop workflow (stated first)

The feedback-monitored fix loop:

```
an error occurs → an event goes to the service's agent → the root agent → generate a proposal
→ approval (implemented in the dsh plugin UI)
→ onedev system pulls it down (developer_system)
→ deploy_system releases to the production environment → acceptance
```

Design requirement: write the **complete functional diagram of every concept and every component** strictly according to the document rules, designing by standardization, componentization and decoupling. **Do the design first, do not start implementing.**

## R14.3 Intranet-cluster integration

- deployment-env is the company's intranet K8s cluster (zh region), carrying the prod/preview/pubtest environments of all internal management systems; the management plane is entered via an SSH channel through an intranet host.
- the cluster-access account is a restricted deployment SA (deployments/pods/replicasets/events read-write, nodes/namespaces not listable) — the permission model aligns with this.
- the page-function module division takes the portal client's service registry (90 items, six categories) as the first-hand list, reconciled against the cluster deployment list.

## R14.4 OneDev project and reports

- create a project on the company's OneDev, **with the default prefix `agent_pool`**; put **real verifiable reports** there (verified facts + design documents).
- every fact in a report must be verifiable (API responses, manifest files, command output) — no fabrication accepted.

## R14.5 Design landing points (per the three-repo rule)

- concepts/rulings → the core_system repo (annotations pre-marked starting from A54).
- implementation forms + feasibility → the core_system_instance repo (impl/feedback-workflow, impl/deployment-env-integration, runtime/agent-pool-machine).
- code → the core_system_workservice repo (not done in this batch).

## R14.6 Information-isolation rule (a hard rule)

- **the public GitHub org may contain no existing company information**: real domains, intranet addresses, system names and credentials never enter GitHub repos.
- real company requirements and company code are stored in the company git (OneDev, repos with the `agent_pool` prefix).

## Third-batch additions (appended the same day)

## R14.7 dsh address forwarding (already configured)

- in the company's real environment, the agent_pool machine's dsh web uses a **company intranet agent domain** externally (the real domain is in the company git report repo's evidence); it points through an existing reverse-proxy surface (NPM, a wildcard certificate + websocket) to the agent_pool machine's core-system profile (:3081), with dsh resident via systemd.
- this clause archives a configuration fact; company-side details are in the report repo.

## R14.8 Four integrations (continuing to refine the feasibility report)

1. **user-system**: integrate LDAP (via the company's LDAP management plane/sync channel) and Feishu; the account mapping (LDAP user ↔ Feishu userid) is a prerequisite for notification routing.
2. **developer-system**: integrate the company's OneDev instance (the API has been actually tested: authentication/pagination/project creation/listing).
3. **deploy-system**: do deployments; integrate the intranet cluster (the kube channel) and the entry host's SSH (:2222) channel; **each business's deployment method differs**, declared per each business's DeployDesign — the mechanism is not hard-coded.
4. **built-in event extension**: hang Kafka on the intranet cluster as a reminder-distribution channel; integrate a Provider with Feishu so notifications land on specific accounts (depending on the account mapping in 1).

The above are all instantiations of existing concepts (zero new concepts, A59), with feasibility in the instance repo's corresponding documents and feasibility.md §18.
