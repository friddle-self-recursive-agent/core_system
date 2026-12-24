# Workflow · 节点、相位与交接

Workflow 描述一项工作从入口到完成、失败或重新处理的路径。Run 是一次执行。phase 表示工作当前的位置，unit 决定谁执行该位置的动作。暂停或等待描述运行状态，不能据此推断已经移到另一相位。

## 六类节点

| unit | 职责 | 定义 | 实现 |
| --- | --- | --- | --- |
| [gate](workflow-nodes/gate.md) | 等待信号、审批或记录终点 | [GateNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/gate.yaml) | [GateAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/gate.go) |
| [connectops](workflow-nodes/connectops.md) | 调用连接器上的操作 | [ConnectOpsNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/connectops.yaml) | [ConnectOpsAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/connectops.go) |
| [nodeExecute](workflow-nodes/node-execute.md) | 执行 NodeExecuteOps 声明的操作 | [NodeExecuteNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/node-execute.yaml) | [NodeExecuteAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/node_execute.go) |
| [agent](workflow-nodes/agent.md) | 由 Agent 执行工作方案 | [AgentNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/agent.yaml) | [AgentAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/agent.go) |
| [service](workflow-nodes/service.md) | 调用服务操作或接收作业回执 | [ServiceNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/service.yaml) | [ServiceAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/service.go) |
| [workflow](workflow-nodes/subworkflow.md) | 启动并汇聚子流程 | [SubWorkflowNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/subworkflow.yaml) | [SubWorkflowAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/subworkflow.go) |

每种类型有自己的职责文档、严格 Scheme 和适配器。严格契约用于离线检查。运行中的流程仍使用内联节点，见[执行边界](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md)。

## 先分清执行位置和执行方式

| 概念 | 在交付流程里的例子 | 变化意味着什么 |
| --- | --- | --- |
| Workflow | delivery | 定义一张允许的迁移图 |
| Run | 这一次交付 | 带有本次输入、图的来源和运行记录 |
| phase | Developing | 当前工作位于开发环节 |
| 节点名 | develop | 在本流程中定位具体步骤 |
| unit | agent | 选择如何执行，另一相位也可以用 agent |
| 等待状态 | 已派发，尚未收到有效结果 | 仍在当前相位，不能直接推断成功或失败 |

同一相位可以经历等待、回执失败和再次派发。回答“现在到了哪一步”要先看相位，再看它为什么停留。回答“接下来去哪”则要同时查结果词和迁移表。

## 从 A 到 B

1. 受理触发事件，选择流程和版本。按入口条件选择第一相位。
2. A 收到已授权的输入。执行者返回判断词和产物。只接受与本次派发匹配的回执。
3. 用当前相位和判断词匹配 `from + on`。命中边的 `to` 指向下一相位。没有匹配时不移动。审批、重试、失败和子流程汇聚各自使用声明的出口。
4. 按边的 `bind` 将 A 的输出交给 B 的输入。缺少必需产物时停止交接，不能用历史运行或其他节点的同名值补齐。
5. B 按自己的工作方案执行。Run 到达终点后保留结果和证据。若需继续处理，由明确的回边或下一次符合条件的事件启动。

## 落地示范一 · 内联流程怎样分流

[核心开发循环的初始定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/builtins/core-system-developer-loop.yaml) 由 5 个相位和 6 条边组成，出厂 `enabled: false`。下表按原文件列出出口。“—”表示这条边没有显式 bind，节点仍可能读取 trigger 等上下文字段。实例可以有自己保存的版本，判断一次运行时应先确认实际选中的图。

| 当前相位 A | 本次信号 | 目标相位 B | B 输入 ← A 输出 |
| --- | --- | --- | --- |
| Idle | `advance` | Analyzing | — |
| Analyzing | `development` | Executing | — |
| Analyzing | `operations` | Upgrading | — |
| Analyzing | `close` | Reporting | — |
| Executing | `fanout-complete` | Reporting | — |
| Upgrading | `fanout-complete` | Reporting | — |

以一次需要改代码的事件为例。Idle 接收触发，Analyzing 的 `judge` 返回 development。父 Run 进入 Executing，启动子流程。子流程内部完成了几步，父流程仍留在 Executing。满足汇聚要求并收到 fanout-complete 后，父流程才进入 Reporting。若起初判断为 close，就直接归档，不经过两个执行分支。

入口先由 [start_run.go](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/start_run.go) 确定来源，部分内置序列会 [物化为迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/workflow.go)。实际查表见 [run.go](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/run.go)。排查停留时先核对触发类型、流程版本和等待原因，再比对本次派发与回执，最后查表。

### 内联节点的绑定方向

下面只摘出交接字段，省略动作引用和其余相位。显式绑定支持 connectops、nodeExecute 和使用 ConnectorOps 的 agent。未声明 bind 的流程保留原输入方式。

```yaml
phases:
  - {name: prepare, phase: Preparing, unit: nodeExecute, outputs: [workspace]}
  - name: build
    phase: Building
    unit: connectops
    contextPassing: {fields: [base]}
transitions:
  - {from: Preparing, 'on': advance, to: Building, bind: {base: workspace}}
```

假设第一次派发超时，第二次只回了 advance，没有 workspace。这时即使第一次的工作区迟到，也不能填入第二次的 base。方向写反会让 Building 缺少其声明的输入。

## 落地示范二 · 用独立节点检查整张图

[delivery](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 是 strict-v1 离线样例。它把六种类型放在一条可检查的交付链上。下表的端口、信号和可达性可本地验证，不会执行真实发布。

| 当前相位 A | 本次信号 | 目标相位 B | B 输入 ← A 输出 |
| --- | --- | --- | --- |
| Idle | `advance` | Preparing | — |
| Preparing | `advance` | Developing | `base ← workspace` |
| Developing | `advance` | AwaitingApproval | `source ← source` |
| Developing | `blocked` | Failed | — |
| AwaitingApproval | `ApprovalGranted` | Publishing | `source ← source` |
| AwaitingApproval | `ApprovalRejected` | Failed | — |
| Publishing | `advance` | Inspecting | `target ← deployment` |
| Inspecting | `advance` | Verifying | `inspection ← report` |
| Verifying | `fanout-complete` | Reporting | `results ← results` |
| Verifying | `children-failed` | Failed | — |

```mermaid
flowchart LR
    A[Preparing] -->|workspace → base| B[Developing]
    B -->|source| C[AwaitingApproval]
    B -->|blocked| F[Failed]
    C -->|ApprovalGranted| D[Publishing]
    C -->|ApprovalRejected| F
    D -->|deployment → target| E[Inspecting]
    E -->|report → inspection| V[Verifying]
    V -->|fanout-complete| G[Reporting]
    V -->|children-failed| F
```

图中省略入口 Idle。箭头上标出的产物对应表里的 advance 边，其他分支直接标出结果词。

沿第一条带数据的边看，checkout 交付 `workspace: Workspace@1`，develop 要求 `base: Workspace@1`。名称允许不同，类型与版本要一致。审批通过时原样传递 source，拒绝出口没有 source，因而不能接入要求源码的发布节点。当前严格图拒绝环路。交接地址仍区分进入节点的次数和派发的次数，见[交接记录](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/handoff.md)。

在[代码仓](https://github.com/friddle-self-recursive-agent/core_system_workservice)根目录运行以下命令，正确样例应报告 `strict-v1 OK`。在副本中调换 base 和 workspace，检查器将报告 `incompatible input Developing.base`。

```sh
D=internal/workflowcontract
go run ./cmd/corectl workflow check "$D" "$D/examples/nodes.yaml" "$D/examples/delivery.yaml"
```

### 一次真实的离线交接记录

[feedback 示例](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/feedback.yaml) 换了一种实现。准备工作区也交给 Agent，开发节点仍然按相同的 `base ← workspace` 接收输入。下面的记录取自 [TestFeedback](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/contract_test.go) 的输出，保留了测试里的引用和摘要占位值。

```yaml
spec:
  producer:
    scope: demo
    run: demo-1
    node: prepare
    visit: 1
    attempt: 1
  decision: advance
  target: Developing
  bindings:
    base:
      port: workspace
      artifact:
        type: Workspace@1
        ref: fixture/Workspace
        digest: test-digest-Workspace
```

读这份 [Handoff](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/handoff.yaml) 时可从下游往回查。开发节点读取 base，绑定指向 prepare 交付的 workspace，类型与版本为 Workspace@1。再看 producer，能定位到哪次 Run、哪次进入节点、哪次派发。该离线实现将 visit 固定为 1，安全重试时只增加 attempt。相同地址的回执若逐字节相同，返回此前的交接副本。内容有变化则拒绝，不能改写第一次的决定。只靠输出名不能区分这些情况。

在[代码仓](https://github.com/friddle-self-recursive-agent/core_system_workservice)运行 `go test -v -run 'TestFeedback$|TestBadEvidenceAndRetry|TestAdapterSwap' ./internal/workflowcontract` 可以复查三种情况。第一项确认重复回执不会二次推进，第二项检查错误证据和重试，第三项在独立 Registry 中替换 `agent/v1` 的实现，让新适配器读取另一种回执封装，同一份流程定义仍可使用。

### 扩展一种节点要改哪些地方

1. 先写该类型的输入、出口、产物和失败语义，为它登记独立的 Kind、designRef、unit 和带版本的 adapter。可对照 [ServiceNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/service.yaml)。
2. 实现 [NodeAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/adapter.go) 的 `Compile(spec yaml.Node) (Action, error)`，把定义编译为操作描述及回执解码器。Registry 按键注册，空键、空实现和重复键会失败。
3. 类型适配器判断“这次操作交付了什么”，[交接实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/handoff.go) 检查来源与端口，流程表决定“下一步去哪”。新增一种外部发布操作通常只需扩充 [ConnectorOps](connector.md)，控制语义变化才需要新增节点类型。
4. 离线注册不会为运行引擎安装执行器。接入运行时还要落实派发、权限、恢复和回执校验。两套引用的作用也不同，严格图引用的是独立节点对象，内联复用引用的是某版本流程中的节点。

## 与 Kubernetes 控制器的对照

[Kubernetes 控制器](https://kubernetes.io/docs/concepts/architecture/controller/) 持续比较期望和现实。这里将“谁检查、失败往哪里走、交接什么”写成显式流程。一轮 Run 可以正常结束，同时系统仍有待修复的差距。后续巡检需要重新取证，避免凭旧报告宣称系统已对齐。

## 三种独立进度

会话的 S1 到 S3 描述一次调用。Workflow 边描述一次 Run 的相位移动。变更计划按交付阶段核对证据。写回会话、完成某个 Run、完成整个计划分别有自己的条件。

[流程设计模板](../template/standard-workflow.md) · [具体迁移表](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow.md)

## 复用已定义的节点

可以引用同一作用域或全局工作流中已有的具名节点。引用固定来源和版本，当前流程负责为各出口接线。通过准入后保存展开的快照，来源变化不会改写已经保存的版本。若需要运行整条子流程，使用 workflow 单元并明确汇聚条件。

例如 `nodeRef: Workflow/global/library#check` 配 `nodeRevision: 3`。消费方声明新名称、相位并接好全部出口。来源版本不符时会拒绝展开。保存后可从 originNodeRef、originNodeRevision 和 originDesignRef 追溯来源。参见[展开实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/node_ref.go)。

[实例导读](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Workflow.md) · [概念索引](README.md)
