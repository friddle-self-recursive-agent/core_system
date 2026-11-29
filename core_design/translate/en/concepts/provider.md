---
lang: en
translation_of: "../../../../concepts/provider.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/provider.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Provider — an external-capability account bundle

> **Non-authoritative translation** of
> [provider.md](../../../../concepts/provider.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | no direct analogue (it combines the "account" concept of Secret+ConfigMap+Endpoint; akin to a cloud-provider credential profile) |
| Form | object: `global/providers/<name>.yaml` |
| Scope | Global (referenceable by System/Instance) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

A Provider answers: "whose API, with which key, configured how, through which connection". An Agent should in principle bind a Provider — supplying the corresponding API account/secret or interface (LLM API, IM notification, cloud vendor…). Four elements:

- **auth**: authentication scheme and ownership (scheme + secret);
- **config**: baseUrl, model list, rate limits and other environment parameters;
- **connector**: which ConnectorOps it goes through (**may be empty** — local tools / capabilities with no interface dependency);
- **secret**: where the key's value comes from and its rotation (**the standalone Credential concept was deleted: a secret is a Provider field**; plaintext is never stored — `source` only allows vault/env/keychain reference-style retrieval).

## 2. Boundary

**Is**: the account-capability bundle (an aggregate declaration of auth+config+connector+secret).

**Is not**:
- not ConnectorProvider (that is a driver **type**; this concept's `connector` field references a **ConnectorOps** — similar names, two different things);
- no independent credential object: the key is just the Provider's `auth.secret` field;
- not a WorkService (a WorkService = a managed external system; a Provider = the account perspective of accessing a capability — the same system may have several Providers: read-only account/admin account);
- all four elements may be empty (an empty Provider = a pure local-capability placeholder, legal).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Provider
metadata: {name: llm-main, scope: global}
spec:
  kind: llm # llm | im | email | cloud | network | generic (network = network egress: proxy/DNS/domain forwarding)
  auth:
    scheme: bearer
    secret: {source: "vault:secret/llm-api-key", rotation: 90d} # secret is a Provider field; no plaintext in the store
  config:
    baseUrl: https://api.example.com/v1
    models: [main-model, flash-tier]
    rateLimit: {rpm: 60}
  connector: "" # may be empty (direct HTTP, no ConnectorOps)
---
apiVersion: core/v1
kind: Provider
metadata: {name: im-feishu, scope: global}
spec:
  kind: im
  auth: {scheme: oauth2, secret: {source: "keychain:feishu-app"}}
  config: {app: cli_xxx, chatId: oc_xxx}
  connector: ops/http-api # via the generic http ConnectorOps
---
apiVersion: core/v1
kind: Provider
metadata: {name: email-notify, scope: global}
spec:
  kind: email # default notification channel (default Event notification → email, event.md rule 7)
  auth: {scheme: plain, secret: {source: "env:QQ_SMTP_AUTH_CODE", rotation: 90d}} # reference-style retrieval (rule 2); the real auth code exists only in deploy-side env (rule 6)
  # alternative same-value-face secret: auth: {scheme: plain, secret: {source: "secret:email-auth-code", rotation: 90d}}
  # —— secret:<name> references deploy-side secret storage (an independent 0600 SQLite file, assembled via --secrets-db; values go in but never out, query surfaces emit zero values)
  config:
    host: "<smtp-host>" # runtime instance values are stored only on the deploy side (rule 6)
    port: 465 # implicit TLS (SSL)
    from: "<sender account>"
    to: ["<recipient list>"] # the recipient list is configurable (Provider/WorkService config surface)
  connector: notify/send-email # via the notification ConnectorOps (ops=notify/send-email, connector.md; implementation = common_connector notify OpsConnector)
---
apiVersion: core/v1
kind: Provider
metadata: {name: net-egress, scope: global}
spec:
  kind: network # network egress: outbound proxy/DNS/domain forwarding
  auth: {scheme: none} # an authenticated proxy = basic+secret (likewise reference-style retrieval)
  config:
    proxy: "http://<proxy address>:<port>" # runtime instance values stored only on the deploy side, not in public repos (rule 6)
    bypass: ["intranet ranges", "localhost"]
  connector: "" # consumed directly by local tools (git/ssh/toolchains read deploy-side config)
---
# local tool-type capability (no external account)
apiVersion: core/v1
kind: Provider
metadata: {name: browser-headless, scope: global}
spec:
  kind: generic
  auth: {scheme: none}
  config:
    tool: chromium-headless # implementation = a headless browser (acceptance screenshots/page rendering)
    args: ["--headless=new", "--screenshot", "<out.png>", "--window-size=1440,900"]
    timeout: 60s
  connector: "" # direct local tool (use skill/browser when routing via ConnectorOps is needed)
  secret: {}
---
# GitHub itself is a Provider (account + API + permission surface)
apiVersion: core/v1
kind: Provider
metadata: {name: gh, scope: global}
spec:
  kind: generic # an external SaaS API account bundle
  trustLevel: external # internal systems are trusted by default; external systems explicitly declare external (a Workflow-level configurable code/agent check judges whether the content is OK)
  auth: {scheme: bearer, secret: {source: "secret:gh-token", rotation: 90d}}
  config:
    api: github # GitHub API (gh CLI/REST same source; the unified exit for repo/PR/issue/runner management)
    baseUrl: https://api.github.com
    org: <org>
  connector: connectops-gh # code-carrying surface = the deploy-system repo connectops-gh (R-ENG-3)
```

## 4. Lifecycle

registration (human review — a Provider is an index of key collections, high-risk) → referenced by Agent/Notification → key rotation = update the secret source (rotate on the vault side; the Provider object is unchanged, with priority downgraded on rotation expiry) → deregistration (delete after confirming no references).

## 5. Relationships with other concepts

- `Agent.spec.providers` references (the Agent's capability-account surface; part of the permission union, P7).
- Notification channels go through Providers (im/email/webhook each configured with their Provider).
- Network-egress types (`kind: network`) are consumed by git/ssh/toolchains for external access: the deploy side reads their config to assemble proxies/routes; the declaration surface is only an interface contract, with real addresses in the runtime instance (rule 6).

## 6. Design rules

1. Provider changes go through human review (they answer "who holds the keys").
2. A secret allows only reference-style retrieval (`secret:/env:/vault:/keychain:`); plaintext = permission-system rejection + a full-store scan alarm (the former Credential scanning rule merged in). `secret:<name>` references deploy-side secret storage (an independent 0600 SQLite file, assembled with `--secrets-db` — the authoritative runtime surface for real credential values; values go in but never out of any query/export surface, with no runtime-state export).
3. When `connector` is empty, a direct Agent connection must declare the target domain in config (an auditable egress).
4. One Provider, one purpose; multiple environments = multiple Providers (llm-main / llm-backup).
5. The former Credential rotation/revocation rules merge into this concept: rotation is mandatory (a warning if absent, priority downgraded on expiry); revocation = delete the Provider (a Finalizer cleans granted consumers).
6. **Declaration surface and runtime surface separated**: public repos store only the declaration surface (class/interface/secret reference/placeholders); a Provider's real runtime addresses/accounts/passwords are stored only on the deploy side (machine-local config/ops DB/gitignored ledger, credential values in deploy-side secret storage `secret:<name>` — rule 2), **never committed to public repos** (rule/rule_pub.md R-PUB-1/2). A runtime instance ≠ a declaration object: one deployment holds one instance configuration, with multiple instances for multiple environments and a single declaration surface.
7. **A notification Provider's secret-reference surface is the implementation contract**: an im/email-kind Provider's channel implementation hangs off a ConnectorOps (the `connector` field) → outbound goes through the connectors package's **OpsConnector five methods** (the tool-invocation domain: Type/Version/Ops/Invoke/Probe, the R-ENG-3 contract layer) — the declaration surface writes only reference-style secrets and placeholder config, with the real auth code never entering any repo (R-PUB-1 credential red line).
8. **Capability→Provider→Skill cache**: reusable tool capabilities (acceptance screenshots/browser rendering/retrieval etc.) are registered as Providers (local-tool `kind: generic`, connector may be empty); the first successful call is deposited as a **Skill** (runtime agent-session §4: an injected prompt + a successful-call example), and a workflow's acceptance node invokes that skill directly (no improvised commands); when a Provider contract changes/version upgrades, the corresponding Skill is invalidated by default (a Skill is a cache, not truth).
9. **Internal-trust default and external-system `trustLevel` field (2026-11-26 user ruling)**: internal systems are trusted by default (`spec.trustLevel: trusted`); external-system Providers and ConnectorOps add `spec.trustLevel: trusted | external` (external third-party APIs, external SCM/Webhooks, public-web scraping etc. are marked `external`). When consuming `trustLevel: external` content, a **Workflow-level configurable `trustGate`** has an **external inspection Agent or code** judge the content first (no injection/privilege escalation/pollution) before allowing it into Context and subsequent steps.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| key information centralized into a high-value target | ⚠️ medium | a Provider is an index of key collections | full-store plaintext scanning (the former credential rule merged in); Provider changes human-reviewed; source allows only reference-style retrieval |
| Provider proliferation | ⚠️ low | one per external account | naming convention `<kind>-<purpose>`; a warning for unreferenced Providers |
| runtime instances accidentally entering public repos | ⚠️ medium | real proxy addresses/accounts leak with the declaration surface | rule 6 declaration/runtime separation + R-PUB-1 lint (IP/real-path scanning) + reference-style secret retrieval |

**Conclusion: feasible. Pure bookkeeping aggregation, with risk contained by boundary rules.**

## 8. Open questions

See open-questions.md#provider

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
