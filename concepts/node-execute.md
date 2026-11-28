# NodeExecuteOps — 节点执行面（独立概念，不复用 ConnectorOps）

| 项 | 值 |
|---|---|
| K8s 对照 | 由节点现场构建/执行的动作（对比 ConnectorOps=OpsConnector 已装好的工具调用面） |
| 形态 | `global|systems/<s>/…/node-execute-ops/<name>.yaml` |
| 作用域 | Global / System / Instance |
| 状态 | 定稿（终态制，rule/rule.md） |

## 0. 分野裁定（2026-11-29 用户裁决：概念上与执行层面均不与 ConnectorOps 复用，分开）

| | **ConnectorOps（=OpsConnector 族）** | **NodeExecuteOps** |
|---|---|---|
| 强调 | **连接**：把已实现工具挂到某处供调用（挂载使用面） | **执行**：节点现场跑一段动作（可执行面） |
| 绑定契约 | **ConnectorScheme 必填且写清**：需要哪些接口（方法/路径）、哪些返回（形状/错误词）——interface 或 http 协议二选一声明 | scheme 可选：`schemeMode: required\|optional\|skip`（系统决定，缺省 optional；纯脚本可 skip） |
| 实现接入 | 三通道（见 §3）：①builtin 走 interface 编译进 core；②第三方 cli；③第三方 http | 三型：`builtin` / `generated`（developer-system 自实现自编译自拉回）/ `script`（bash/python/node 脚本） |
| 产物 | 无独立产物（实现=WorkService/连接器代码） | 产物归档 `storages/node-executes/<name>/<sha>`（幂等复用，sha 入 run 留痕） |
| 默认接入方式 | core 与第三方默认 **CLI**；**Sybran 系默认 HTTP**（docker/k8s pod 形态） | 引擎内派发（不对外暴露接入通道） |

两者**唯一共性**：都遵循 `文档 → Scheme → 代码`；需求不支持时都可由 developer-system 自实现（这是 developer-system 的通用职责，不是两者互相复用的理由）。

## 1. ConnectorOps 的接入三通道与默认授权协议

### ① builtin（core 内置）
- 实现=Go struct 实现 **OpsConnector interface**（connectors 包五/六方法），随 core 代码编译——`connectops-gh`、`connectops-deploy`、`codeaudit`、`docsdocs` 等。
- scheme 面由 **ConnectorScheme** 声明（必填）。

### ② 第三方 CLI（core 与一般第三方默认）
- 实现=独立可执行（任意语言），以 **CLI 命令** 被调用：`<binary> <op> --payload-file -`（stdin/stdout JSON 信封，exit 0=成功）。
- 授权：**直接使用**（本机进程信任；binary 路径在 Ops spec 声明）。

### ③ 第三方 HTTP（Sybran 系默认，docker/k8s pod 形态）
- 实现=HTTP 服务暴露 ops 端点；协议：`POST /ops/<op>`，请求/响应 JSON 信封。
- **默认授权协议**：请求头 `Authorization: sig v1=<HMAC-SHA256(key, token+"."+unix_ts+"."+ops_scheme_name)>`——key=初始化时默认生成（init 命令生成并写入双方配置）；时间窗 ±5min 防重放；ops_scheme_name=该 ConnectorScheme 名绑定（防跨 scheme 重放）。**http 方式启动时初始化命令默认带上此 key**（`connector-init --http --key <生成>`）。

### ConnectorScheme（scheme 面新增，必填）
```yaml
apiVersion: core/v1
kind: ConnectorScheme
metadata: {name: gh-ops, scope: global}
spec:
  channel: interface        # interface | http（二选一声明）
  interface:                # channel=interface：需要实现的方法签名（OpsConnector 方法面）
    ops:
      - {op: issue-list, in: {repo: string, state: string}, out: {items: "[]Issue"}, errors: [rate-limit, not-found]}
      - {op: issue-comment, in: {repo: string, num: int, body: string}, out: {id: string}}
  http:                     # channel=http：端点与返回契约
    base: /ops
    ops:
      - {op: issue-list, method: POST, path: /issue-list, in: {…}, out: {…}, statusOK: 200, errorsAs: {429: rate-limit}}
  returns:                  # 返回形状权威（校验器按此对账响应）
    Issue: {number: int, title: string, labels: "[]string"}
```

## 2. NodeExecuteOps（执行面，简洁）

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

## 3. 与其他概念的关系

- ConnectorOps：上游 WorkService（builtin 面）/Provider（auth）/ConnectorScheme（契约，新增 kind）；下游 Agent.connectorOps、TaskScheme.steps.connector、workflow `unit: connectops`。
- NodeExecuteOps：上游 Workflow（`unit: nodeExecute` 声明）/developer-system（generated）；下游 run 留痕（sha）、agent session（产物注入）。
- 两面不互相引用；「提升」路径=NodeExecuteOps 产物稳定后，按 ConnectorScheme 写契约、走 CLI/HTTP 通道接入为 ConnectorOps（人工/审批决策，非自动）。

## 4. 迁移口径

现有 `unit: connectops` 节点按性质二分：连接外部系统的（gh/deploy/log）留 ConnectorOps；节点现场执行动作的（audit 探针、自定义检查）迁 nodeExecute。迁移走 draft→apply 审批链。
