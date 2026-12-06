# ConnectorOps — 工具调用面

| 项 | 值 |
|---|---|
| K8s 对照 | 操作符 CR（对 WorkService 工具面的可执行编排封装） |
| 声明面 | `internal/scheme/scheme.go` `kind: ConnectorOps` 注册项 + core/scheme.yaml；checker=scheme.ValidateDoc |
| 作用域 | Global / System / Instance 三级存储 |
| 状态 | 定稿（v0.13 收窄：工具描述全在 WorkService.tools，ConnectorOps 只做调用编排） |

## 1. 职责边界

ConnectorOps 是「怎么调工具」的编排对象：把 WorkService 声明的 op 集（六面体 tools 面）绑定到具体调用通道、鉴权、模型与节点流转骨架。它不是工具描述本体——描述全在 WorkService（v0.13 收窄裁决）。

**是**：
- 声明 `workservice` 锚（必填）与 `ops` 子集（⊆ WorkService.tools，Lint 对账）；
- 声明双通道 `mode: cli|http|both`（同一 op 语义两通道同实现，配置切换零耦合）；
- 声明 `trustLevel` 与 `auth.provider`（external 内容走 Workflow 级 trustGate）；
- 声明 `flow` 节点流转骨架（执行单元 connectops|nodeExecute|agent|service|workflow；gate=控制节点非执行单元）。

**不是**：
- 不是工具描述（WorkService.tools 是唯一描述来源）；
- 不是执行器（执行由通用解释器按 flow 声明驱动）；
- 不是 Workflow（flow 是节点骨架，相位机在 Workflow）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  workservice: "!ref"                        # 必填
  workflow: "?string (=core-system-developer-loop)"
  mode: "?cli|http|both (=both)"             # 双通道
  trustLevel: "?trusted|external (=trusted)" # 外部系统显式设 external
  provider: "?ref (=openai-default)"
  llm: "?{provider, model, tier: ?low|standard|high}"   # 算子级模型分级
  config: "?map"                             # 逻辑声明（endpointRef 等，A46）
  auth: "?{provider: ref}"
  implements: "?[]ref"                       # 实现哪个 Interface——ops ⊇ interface.ops（Lint R1）
  ops: "[]string"                            # ⊆ WorkService.tools（Lint）
  flow: "?{nodes: []{name: !string, unit: connectops|nodeExecute|agent|service|workflow|gate, op, connector, provider, model, modelTier, refDocs, refRules, tools, service, contextPassing, permissionRole, entryEvents}}"
```

机读语义：`!` 必填、`?` 可选、无标注出现即校验形状（R-TYPE，checker=workservice `scheme.ValidateDoc`）。

## 3. 与运行时关系

- apply 引擎准入第三步做 kind 注册→权限→spec 结构检查（cored-bridge.md §2.1）；
- flow 缺失/骨架态合法——可直接拉出代码开发任务由 developer-system 实现；
- agent 节点点进即配（provider/model/modelTier、refDocs/refRules、tools）；service 节点调用目标系统且对方内部用自己 agent 执行（contextPassing 必传上一轮上下文）；
- runtime.connectops.run="on" 才挂接交付类执行面（fail-closed，`internal/scheme/notifyfaces.go`）。

## 4. 规则引用

- R-TYPE（有规则即有 checker）：spec 结构写入口拦截 + 存量面净入 lint（cmd/cored-lint 五闸）；
- Lint R1：implements 的 ops ⊇ Interface.ops；ops ⊆ WorkService.tools；
- 双通道裁决（2026-11-27）：mode=cli 本机命令行 / http REST，core_agent 默认 cli；
- TrustGate（workflow.md 规则 21，BUG-014）：external 返回内容过 code/agent 检验（`internal/scheme/trustgate.go`，留痕 pass|sanitized|escaped|dropped|blocked）。

## 5. 反例

- ops 声明了 WorkService.tools 没有的 op——Lint 拒绝；
- implements 了 Interface 却少实现 op——Lint R1 对账拒绝（可多不可少）;
- flow 节点 name 缺失（`!string`）——apply 准入 400；
- 外部系统不设 trustLevel=external——缺省 trusted 不会触发 TrustGate，属配置错误（不报错但放闸）。
