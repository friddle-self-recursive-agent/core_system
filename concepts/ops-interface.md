# OpsInterface — Ops 接口协议与类型完整性

**裁决**（2026-12-01 用户令）：一个 Ops 可以声明其支持（support）的接口定义；docType 增加**代码协议**概念——描述该接口支持 cli / web / 接口（api）哪种调用方式，以及对应的代码协议；**scheme 有就代表了实现**。任何涉及这类解耦的地方都按此重构。按类型系统做完整性校验：必须有接口（在册实现）的才能让某些 system 使用；system template 主动标注必须提供哪些服务；system 标注使用了哪个 interface；Ops 实现则标注实现了哪个接口。**gh-issue 是示范**：概念核心设计落 core_design（本文档），具体实现落到各服务仓（connectops-gh），example 以 gh-issue 举例落地。

## 1. 三元标注（类型系统角色）

| 角色 | scheme 标注 | 语义 |
|---|---|---|
| **system template** | ServiceDesc.spec.`requires: [{interface, version?, level: must\|optional\|disable}]` | 模板主动声明**必须提供哪些服务**——三态开关：**must**=必须有满足者（缺=准入拒绝）；**optional**=可选（缺=诚实缺席降级，不阻断）；**disable**=开关关闭（未勾选=不开启该能力，运行时不启用、Lint 不校验） |
| **system 实例** | ServiceDesc.spec.`provides: [{interface, version?, impl: builtin\|ops}]` | 本系统实现哪些接口（builtin 进程内直调 / ops 外部实现同一契约） |
| **Ops 实现** | ConnectorOps.spec.`implements: []ref` | 本 Ops 实现了哪个接口（ops 面 ⊇ interface.ops，Lint 对账——可多不可少） |

## 2. 调用方式与代码协议（docType OpsProtocol）

- Interface.spec.`invocation: cli|web|api`——该接口支持的调用方式（多通道同 op 语义同实现，配置切换零耦合）。
- 每个接口附一份**代码协议文档**（docType=`OpsProtocol`）：通道词形、入参/回执 JSON 词形、错误码、幂等性、鉴权——**协议文档是接口的字面契约**，接口对象的 `protocolDoc` ref 指向它。
- **scheme 有就代表了实现**：Interface 对象在册=该接口有实现者维护（声明即实现的终态制——无实现者维护的接口即缺席，不冒充能力）。

## 3. 类型完整性校验（Lint/准入，机械可判）

- **R1 实现完备**：ConnectorOps.implements 的每个 interface——`connector.ops ⊇ interface.ops`（可多不可少）；implements 指向不在册 interface=准入拒绝。
- **R2 依赖满足**：system.requires 的每个 `level=must` interface 必须有满足者（optional=缺席降级可观测、disable=跳过）（某 system.provides 该 interface ∧ impl 词形合法，或某 ops.implements 该 interface）——否则准入拒绝（「必须有接口的才能让 system 使用」）。
- **R3 调用合法**：workflow/service 节点引用 service+op 时，该 service 的 requires 声明必须已被满足（接口缺位=调度面拒绝，故障前移到声明期）。
- **R4 协议在册**：implements 的 interface 必须有 protocolDoc（OpsProtocol 在册）——无协议的接口不可实现（实现无契约=不可校验）。

## 4. gh-issue 示范（概念落地样例）

- **契约（core，本文档域）**：`systems/builtin/connector/interfaces/gh-issue.yaml` —— interface `gh-issue/v1`：invocation=cli|api；ops=`issue-list / issue-get / issue-comment / issue-display`；protocolDoc=OpsProtocol《gh-issue 代码协议》。
- **协议（OpsProtocol docType）**：cli 通道=`gh CLI`（`gh issue list/get/comment` 词形映射）；api 通道=GitHub REST v3（`GET /repos/{o}/{r}/issues` 等词形映射）；回执=规范化 `{number,title,state,body,url,labels[]}`。
- **实现（服务仓落地）**：connectops-gh 声明 `implements: [Interface/builtin/connector/gh-issue]`，ops 面已覆盖（issue-list/issue-get/issue-comment 在册）；console「gh issue 展示」走 `issue-display` op——展示面消费接口而非直连 gh（解耦：换 GitLab=实现同接口的新 ops，展示面零改）。
- **消费**：gh-issue-trigger system template `requires: [{interface: gh-issue}]`——模板声明即自动获得提供者校验。

## 5. 重构口径（凡涉及解耦处）

任何「调用方 ↔ 能力提供方」解耦，一律按本概念重构：先立 Interface（invocation+OpsProtocol），调用方标 requires，提供方标 provides/implements，Lint 做完整性校验——禁止调用方直连具体实现的私有词形（展示面直连 gh 内部字段即反例）。

## 6. 判据（机读）

1. 每个 Interface 对象有 invocation ∈ {cli,web,api} 且 protocolDoc 指向在册 OpsProtocol 文档；
2. ConnectorOps.implements ⊆ Interface 在册集 ∧ ops 覆盖 interface.ops；
3. system.requires 全部有满足者（provides∨implements 可达）；
4. doctypes 注册含 OpsProtocol（sections: [channels, protocol]）。

## 7. session-stats 示范（magpie devops 落地）

`session-stats/v1`（invocation=api；ops=`session-summary / session-usage`）——会话维度统计接口（会话量/token 用量/时长分布）。**实现者=connectops-magpie**（magpie 网关 devops 面——usage/统计已有数据源，#202 同源）；消费=console 会话统计视图与巡检简报。system 对它可 must（统计强依赖）/optional（仅展示）/disable（不要统计）——三态开关即「勾选与否」的语义落点。
