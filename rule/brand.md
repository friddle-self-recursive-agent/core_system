# Fio — 品牌名与对象名

> **Fio** 是 friddle-self-recursive-agent 体系的品牌名，也是体系内系统 agent 对象的标准名。

## 1. 语义

- **品牌名**：整个体系（六仓 + 控制台 + 引擎 + agent 族）对外统一称 **Fio**。
- **对象名**：系统级 agent 对象可用 `Fio` 或 `Fio-<role>` 命名（如 `Fio-loop` 自循环、`Fio-dev` 开发会话）；历史技术名（core-headless 等）保留 alias 词形，投影面双读。

## 2. 书面规范

- 首次出现全称：**Fio（friddle-self-recursive-agent）**；后文一律 Fio。
- 品牌名不翻译：EN 词典/界面直接用 Fio（不译作其他词）。
- 大小写：品牌词恒 `Fio`（首字母大写，三字母）；不做全大写/全小写变体。

## 3. 覆盖面（改哪里）

| 面 | 要求 |
|---|---|
| UI 品牌面 | 侧栏 logo、侧脚、welcome 屏标题、页面 title/meta → Fio；i18n 词典词条同步 |
| Agent 对象名 | 系统 agent 对象命名走 Fio / Fio-<role>；更名走 apply 审批链，旧名 alias 双读 |
| Agent 自我认知 | 点火任务模板与 service-session briefing 首行品牌自我描述（「你是 Fio——friddle-self-recursive-agent 的系统 agent」）；agent 被问及自身身份按品牌名+全称回答（写进默认 skill/预插底座） |
| 文档面 | 各仓 README/description 首段品牌行；本条即权威源（引用不复制） |

## 4. 与其他概念的关系

- R-UX-3（用户语言）：品牌名是用户语言的一部分——工程名（core-headless/core-system 等）是实现词形，用户可见处优先品牌词。
- R-PUB（公开面）：品牌名可公开；运行时锚点/账号等仍按 R-PUB 占位符纪律。
- i18n（workservice）：Fio 词条不进翻译键值（品牌恒名），词典迁移时保留原样。

终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](rule.md)）。
