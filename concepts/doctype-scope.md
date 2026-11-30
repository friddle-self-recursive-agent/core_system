# DocType@Scope — 底层概念如何承载 scope 的 docType（以 Concern 为例）

| 项 | 值 |
|---|---|
| 问题 | 一个 scope 想有自己的文档类型/对象类型，core 如何**零改动**托起它 |
| 2026-11-30 用户裁决 | scope=namespace 可注册；系统就是 system（system 默认带作用域，可带 HTML 注入与自定义对话流程）；自定义 workflow / 自定义 doctype 的 scope 的 system 只有一个；默认这些自定义都是对象、可注册；默认通过 **scheme + 原始概念 + core 代码** 进行翻译 |
| 权威分层 | 本文档=机制承载原理（通用方法）；Concern 业务语义=CBS 仓 `docs/concerns.md`；机读契约=`core/scheme.yaml` |
| 状态 | 定稿 |

## 1. 一句话

**scope 不发明新机制，它复用四个底层概念的组合**：`Scheme.kind`（类型注册）→ `ScopeBinding`（scope 绑定字段视图）→ `system 自定义对象`（安装即注册）→ `翻译`（scheme + 概念文档 + core 代码，把业务词形降到机制词形）。以 Concern 为例：业务层只写一份 Concern 声明，core 按 kind 编译成 Metrics 阈值、Event dispatch、Workflow 入口——没有一行 core 代码为 Concern 而改。

## 2. 四层承载（通用方法，任何 scope docType 同款）

| 层 | 底层概念 | 承担什么 | Concern 实例 |
|---|---|---|---|
| L1 类型 | `Scheme.kind`（scheme.md §kind；kind 全局唯一，BussinessMetrics 裁决同款） | 给业务 docType 一个机读 schema：必填段、域标注（`domains`）、准入档；**注册即合法，不改代码** | `core/scheme.yaml` `kind: Concern`，domains=[business] |
| L2 视图 | `ScopeBinding`（scheme.go ScopeBinding；scope-management-system） | scope 绑定字段视图：同一 kind 在不同 scope 呈现不同必填字段/默认值/列表投影；system 是解析宿主（一 scope 一 system） | company-info scope 把 Concern 的 `target` 视图绑到 `bi-system` 实体词形；devops scope 无此视图（不呈现该 kind） |
| L3 载体 | system 自定义对象（systems/<x>/ 携带 docTypes/workflows/pages；安装即注册） | 对象随 system 安装落库，scope 即 system 默认带的作用域；自定义对象可注册、是数据（不是代码） | CBS scope-service 安装时带 `concern-contract` 实现与 Concern 实例对象 |
| L4 翻译 | scheme + 原始概念 + core 代码 | 业务词形→机制词形的编译映射表，映射目标全部是**既有机制**（零新机制） | `concern-contract` Interface + CBS concerns.md §4 映射表：`watch+condition`→Metrics 阈值→`MetricThreshold` 事件；`action.workflow`→Event dispatch→Workflow |

## 3. Concern 全链路走查（示例）

```
业务写声明（CBS 词形，纯数据）
  apiVersion: biz/v1
  kind: Concern                      ← L1：scheme 里已注册的类型
  metadata: { scope: business/company-info-system }
  spec: { target, watch, condition, action, gate, brakes }
        │
        ▼
L2 ScopeBinding：scope=business/company-info-system 决定字段视图
   （target 在此 scope 必须指向 bi-system 实体；切到别的 scope，同 kind 换视图）
        │
        ▼
L3 system 安装：company-info-system（scope-management-system 宿主）安装时
   Concern 实例作为自定义 docType 对象落库；core 只见"一个带 schema 的对象"
        │
        ▼
L4 翻译（core 代码按契约编译，不知道业务语义）
   target   → WorkService.data 实体引用（引用不复制）
   watch    → Metrics/DataMetrics 阈值 → MetricThreshold 事件
   action   → Event dispatch / 三段式 draft / Workflow（developer-loop 入口）
   gate     → Apply 人审闸（缺省 human）
        │
        ▼
执行=既有 workflow 引擎跑起来；core 全程只认 kind/契约/映射，业务语义归 CBS
```

## 4. 规则（由此推出，任何 scope docType 适用）

- **R-DS-1 kind 全局唯一**：类型注册在 Scheme 一处，scope 只经 ScopeBinding 绑视图，禁止按 scope 复制 kind（同 BussinessMetrics 不建的裁决：scope 绑定的是字段视图，不是新类型）；
- **R-DS-2 system 是宿主**：带自定义 doctype/workflow 的 scope 恰好挂在一个 system 上（一 scope 一 system）；system 默认带作用域，安装即注册对象；
- **R-DS-3 零 core 改动**：新增业务 docType = scheme 注册 + system 安装 + 映射表，三件全是数据/文档；需要改 core 代码才算设计失败；
- **R-DS-4 翻译可追溯**：每个业务词形字段必须能指到映射目标（机制词形），指不到的字段不许出现在声明里（引用不复制）。

## 5. 与其他概念的关系

- **scope-system.md**：scope 顶层域、scope-service、软隔离——本文档回答"scope 里的自定义对象靠什么机制落地"这一层；
- **scheme.md / doctype.md**：L1 的注册机制本体；
- **interface.md**：L4 的契约面（scope-contract / concern-contract，业务用 `impl: ops` 实现）；
- **CBS `docs/concerns.md`**：Concern 概念权威（业务侧）；本文档只用它当承载方法的实例。
