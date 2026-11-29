---
lang: en
translation_of: "../../../../rule/brand.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../rule/brand.md is authoritative; consult it before relying on any
  wording here.
glossary: ../GLOSSARY.md
---

# Fio — brand name and object name (2026-11-29 user ruling)

> **Non-authoritative translation** of
> [brand.md](../../../../rule/brand.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> **Fio** is the brand name of the friddle-self-recursive-agent system and the standard name of its system-level Agent object.

## 1. Semantics

- **Brand name**: the whole system (six repos + console + engine + agent family) is externally and uniformly called **Fio**.
- **Object name**: a system-level Agent object may be named `Fio` or `Fio-<role>` (e.g. `Fio-loop` self-cycle, `Fio-dev` dev session); historical technical names (core-headless etc.) retain alias word forms, read doubly on projection surfaces.

## 2. Written conventions

- First full mention: **Fio (friddle-self-recursive-agent)**; afterwards always Fio.
- **The brand name is not translated**: EN dictionaries/UI use Fio directly (never rendered as another word).
- Capitalization: the brand word is always `Fio` (initial capital, three letters); no all-caps/all-lowercase variants.

## 3. Coverage (what to change)

| Surface | Requirement |
|---|---|
| UI brand surface | sidebar logo, sidebar footer, welcome-screen title, page title/meta → Fio; sync the i18n dictionary entries |
| Agent object names | system Agent objects named `Fio` / `Fio-<role>`; renaming goes through the apply approval chain, with old-name alias double-read |
| Agent self-identity | ignition task templates and the service-session briefing's first line brand self-description ("you are Fio — the system agent of friddle-self-recursive-agent"); when asked about its identity, the agent answers with the brand name + full name (written into the default skill/pre-inserted base) |
| Document surface | first-paragraph brand line in each repo's README/description; this clause is the authoritative source (references do not copy) |

## 4. Relationships with other concepts

- R-UX-3 (user language): the brand name is part of user language — engineering names (core-headless/core-system etc.) are implementation word forms; user-visible surfaces prefer the brand term.
- R-PUB (public surface): the brand name may be public; runtime anchors/accounts etc. still follow R-PUB placeholder discipline.
- i18n (workservice #36): the Fio entry does not enter translation key-values (the brand is a constant name); preserved verbatim during dictionary migration.
