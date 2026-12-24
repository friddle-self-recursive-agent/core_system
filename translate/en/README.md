# Core System

Core System organizes work around systems that persist as people and agents change. The system owns its goals, rules, context, and evidence. Each executor receives the authorized material needed to continue the work.

[Chinese homepage](../../README.md) · [Full design philosophy in Chinese](../../philosophy.md) · [Engineering principles](principles.md) · [Concepts](concepts/README.md)

| # | Design philosophy | Practical consequence |
| --- | --- | --- |
| 0 | Ground concepts in observable distinctions. | A successful build, a verified artifact, and a live deployment are separate facts. |
| 1 | Preserve meaning from intent through documentation, Scheme, and code. | Every layer must reject a report that refers to a different artifact. |
| 2 | Use Workflow to reconcile reality with the design. | Check the actual deployed version and its health, then act on remaining differences. |
| 3 | Make the system the basic unit of organization. | Another person or agent can resume from the system’s documents and evidence. |
| 4 | Give declarations an enforceable meaning. | Compose supported behaviors through Scheme. Provide contracts, validation, and implementation for new capabilities. |

## Where to look

| Repository | Responsibility |
| --- | --- |
| [core_system](../../README.md) | Concepts, responsibilities, and shared constraints |
| [core_system_instance](https://github.com/friddle-self-recursive-agent/core_system_instance) | Contracts, defaults, phase tables, and acceptance criteria |
| [core_system_workservice](https://github.com/friddle-self-recursive-agent/core_system_workservice) | Type generation, validation, execution, and built-in documentation |

Core manages its own design through these same boundaries. A declaration describes the goal. The saved object and the Run record show which version was actually used.
