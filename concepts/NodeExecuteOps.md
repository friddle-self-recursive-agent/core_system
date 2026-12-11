# NodeExecuteOps — 节点执行面（独立概念，不复用 ConnectorOps）

| 项 | 值 |
|---|---|
| K8s 对照 | 由节点现场构建/执行的动作（对比 connector.md：ConnectorOps=挂载使用面） |
| 形态 | `global/node-execute-ops/<name>.yaml`（与 scheme storage 一致） |
| 作用域 | Global |
| 状态 | 定稿（终态制，rule/rule.md） |

## 0. 分野裁定（概念上与执行层面均不与 ConnectorOps 复用，分开）

| | **ConnectorOps（=OpsConnector 族）** | **NodeExecuteOps** |
|---|---|---|
| 强调 | **连接**：把已实现工具挂到某处供调用（挂载使用面） | **执行**：节点现场跑一段动作（可执行面） |
| 绑定契约 | **ConnectorScheme 必填且写清**：需要哪些接口（方法/路径）、哪些返回（形状/错误词）——interface 或 http 协议二选一声明 | scheme 可选：`schemeMode: required\|optional\|skip`（系统决定，缺省 optional；纯脚本可 skip） |
| 实现形态 | ConnectorOps 接入形态见 [connector.md](connector.md) | 三型：`builtin` / `generated`（developer-system 自实现自编译自拉回）/ `script`（bash/python/node 脚本） |
| 产物 | 无独立产物（实现=WorkService/连接器代码） | 产物归档 `storages/node-executes/<name>/<sha>`（幂等复用，sha 入 run 留痕） |
| 接入通道 | 三通道与授权协议正本见 [connector.md](connector.md)（调用面） | 引擎内派发（不对外暴露接入通道，无授权协议） |

两者**唯一共性**：都遵循 `文档 → Scheme → 代码`；需求不支持时都可由 developer-system 自实现（这是 developer-system 的通用职责，不是两者互相复用的理由）。

## 1. 对象结构（执行面，简洁）

```yaml
apiVersion: core/v1
kind: NodeExecuteOps
metadata: {name: lint-quick, scope: systems/developer-system}
spec:
  schemeMode: optional        # required|optional|skip（系统决定是否跳过 scheme）
  schemeRef: ref/lint-quick-scheme   # required 时必填
  implementation:
    type: script              # builtin | generated | script
    script: {runtime: bash, entry: scripts/lint-quick.sh, sandbox: worktree}
    # generated: developer-system 自实现→编译→产物拉回归档 storages/node-executes/<name>/<sha>
  ops: [run]
```

- 三型语义：builtin=引擎内置动作；generated=缺动作时拉 developer-system 实现并归档复用；script=脚本直跑（不限语言）。
- 引擎内派发（NodeExecuteRunner），无对外接入通道/授权协议（不对外，就不需要）。

## 2. 与其他概念的关系

- ConnectorOps：上游 WorkService（builtin 面）/Provider（auth）/ConnectorScheme（契约，新增 kind）；下游 Agent.connectorOps、TaskScheme.steps.connector、workflow `unit: connectops`。
- NodeExecuteOps：上游 Workflow（`unit: nodeExecute` 声明）/developer-system（generated）；下游 run 留痕（sha）、agent session（产物注入）。
- 两面不互相引用；「提升」路径=NodeExecuteOps 产物稳定后，按 ConnectorScheme 写契约、走 CLI/HTTP 通道接入为 ConnectorOps（人工/审批决策，非自动）。

## 3. 迁移口径

现有 `unit: connectops` 节点按性质二分：连接外部系统的（gh/deploy/log）留 ConnectorOps；节点现场执行动作的（audit 探针、自定义检查）迁 nodeExecute。迁移走 draft→apply 审批链。

## 4. 运维域工具集词形（issue core_system_workservice#446）

系统运维域（selfupgrade/patrol/hostmetrics/timersched 等）节点现场**只读探活/读数**词形收拢
为一套 nodeExecute 工具集：cored 侧一张声明化 builtin 表（每工具一条声明 name/op/requires/
副作用等级），workflow 节点 `unit: nodeExecute` + `nodeExecute: <name>` 按名消费。

| name | op | 语义 | requires | 副作用 |
|---|---|---|---|---|
| selfupgrade | probe | #372 自升级探活（bin 版本落后/在途/冷却窗/最近结果） | cli(git,bin) | none |
| hostmetrics | sample | 主机指标现场一次采样（cpu/mem/net） | builtin | none |
| timersched | probe | timer 调度源在册声明数与装配状态 | accessor | none |
| patrol | probe | 巡检 Ticker enabled/interval | accessor | none |

- 收拢=只收只读探活/读数词形；既有派发/触发面（升级派发、巡检闭环、timer 到点拉起）不迁移
  ——运维动作有副作用面另行按本概念三型声明接入。
- accessor 缺席=执行时显式缺口（不编造读数）；声明表即运维域工具集正本，增删工具只改表。
