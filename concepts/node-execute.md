# NodeExecuteOps — 节点执行面（可生成/可编译）

| 项 | 值 |
|---|---|
| K8s 对照 | 由节点现场构建的可执行工具（对比 ConnectorOps=已装好的命令行入口） |
| 形态 | `global|systems/<s>/…/node-execute-ops/<name>.yaml` |
| 作用域 | Global / System / Instance |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义与分野（2026-11-29 用户裁决）

workflow 执行节点（flow.nodes[]）里现有 `unit: connectops` 承担两类性质不同的调用，拆分：

| | **ConnectorOps**（连接） | **NodeExecuteOps**（执行） |
|---|---|---|
| 强调 | **连接**：把已实现工具挂到某处供调用 | **执行**：节点现场要跑一段动作 |
| Scheme | **必填**（一定要求 scheme——契约面权威，开源共享前提） | **系统决定是否跳过**（`schemeMode: required\|optional\|skip`，缺省 optional） |
| 实现来源 | WorkService 既有代码（编译进连接器仓） | 三型：`builtin`（复用既有 ops）/ `generated`（缺 op 时 developer-system 自动实现+编译+拉回）/ `script`（脚本直接执行，不限 Go） |
| 默认实现与 Scheme 定义 | **可开源共享**（builtin 连接器仓） | 按节点现场生成（产物归档 storages/node-executes/） |
| 生命周期 | 极简：绑定→使用→删除 | 绑定→生成/编译→使用→版本回收（生成产物留痕可重放） |

两者**同构面**：都是 `文档 → Scheme → 代码`；都是工具调用域（调用即效果，无 spec/state 对账语义——与 OpsConnector 同族）；都挂 `trustLevel`（外部内容过 trustGate，BUG-014）。

## 2. 对象结构

```yaml
apiVersion: core/v1
kind: NodeExecuteOps
metadata:
  name: gh-pr-replay
  scope: systems/developer-system
spec:
  schemeMode: optional          # required=必须有 scheme 契约 | optional=有则校验无则放行 | skip=纯脚本零契约
  schemeRef: ref/gh-pr-replay-scheme   # schemeMode=required 时必填（Lint）
  implementation:
    type: script                # builtin | generated | script
    script:
      runtime: bash             # bash|python|node（脚本型不限 Go）
      entry: scripts/replay.sh
      sandbox: worktree         # 执行沙箱：worktree|tmpdir|host
    # type: generated 时：
    # autoDevelop:
    #   service: developer-system     # 缺 op → 拉代码开发任务（同 ConnectorOps 缺失词形的既有语义）
    #   language: go                  # 生成目标语言（go|ts|python——编译/装载随语言）
    #   artifact: storages/node-executes/<name>/  # 编译产物归档（拉回给 workflow 的 agent session 使用）
  ops: [replay, status]           # 暴露给节点的动作子集
  trustLevel: internal
```

## 3. 生成/编译链（generated 型）

1. workflow 推进到 `unit: nodeExecute` 节点、查 op 缺失 → 按节点声明（含节点 title/op 语义）拉 developer-system 开发任务（briefing=节点声明+schemeMode 决定的契约要求）；
2. developer-system 实现 → 编译 → 产物归档 storages/node-executes/<name>/<sha> → 注册进 NodeExecuteOps 实例（implementation.type=generated, artifactRef）；
3. 后续调用走已归档产物（幂等，不重复生成）；产物 sha 入 run 留痕（可重放/可审计）。

## 4. 与其他概念的关系

- 与 ConnectorOps：姊妹概念（执行单元四型扩为 `connectops|nodeExecute|agent|service`——gate 仍非执行单元）；可互相转换：NodeExecuteOps 产物成熟稳定后可"提升"为 WorkService 内置 ops（转 ConnectorOps，进入开源共享面）。
- 上游：Workflow（flow.nodes.unit=nodeExecute 声明）；developer-system（generated 实现）；Provider（auth，同 ConnectorOps）。
- 下游：agent session（产物/脚本注入使用）；run 留痕（sha/版本）。
- Skill：调用习惯仍缓存为 skill（同 ConnectorOps）。

## 5. 迁移（既有 connectops 节点梳理口径）

现有 `unit: connectops` 节点按性质二分：
- **连接型**（gh issue-list/issue-comment、deploy rollout、log collect 等复用外部系统的）→ 留 ConnectorOps；
- **执行型**（verify 的 audit 探针、code-audit 命令、节点现场自定义检查等"跑一段动作"的）→ 迁 NodeExecuteOps（`schemeMode: optional`，script/generated 渐进）。
迁移走 draft→apply 审批链（workflow 文档改动=系统改动）。
