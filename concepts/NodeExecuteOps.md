# NodeExecuteOps — 节点执行对象

| 项 | 值 |
|---|---|
| K8s 对照 | Job/Exec 动作声明（按名寻址） |
| 声明面 | scheme.yaml `kind: NodeExecuteOps`（global/node-execute-ops/<name>.yaml）+ concepts/node-execute.md v2 |
| 作用域 | Global |
| 状态 | 定稿（三型实现：builtin|generated|script） |

## 1. 职责边界

workflow 节点 unit=nodeExecute 的执行声明：节点按名查本对象，得三型实现之一——builtin（随 core 编译的动作，如 page-audit）、generated（developer-system 自实现产物）、script（内联脚本直跑）。

**是**：动作名（name 必填）、scheme 联动档（schemeMode + schemeRef）、implementation 三型声明、动作集 ops。

**不是**：
- 不是 ConnectorOps（不面向外部 WorkService 工具；是节点级可执行动作）；
- 不是执行运行时（runtime 配置在 scheme adapter / runGovernance）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  name: "!string"
  schemeMode: "?required|optional|skip (=optional)"   # required 必带 schemeRef
  schemeRef: "?ref"
  implementation: "!{type: builtin|generated|script,
      script: ?{runtime: ?string, entry: ?string, sandbox: ?worktree|tmpdir|host, body: ?string},
      generated: ?{specRef: ?string, runtime: ?string, command: ?string, args: ?[]string, body: ?string}}"
  ops: "?[]string"    # 该对象声明的动作集（空=不限）
```

## 3. 与运行时关系

- 执行挂接受 scheme adapter 门控：nodeExecute.run="on" 才挂接（fail-closed，`internal/scheme/notifyfaces.go`）；单节点预算 runtime.runGovernance.nodeExecute.timeout（`internal/scheme/rungovernance.go`，#270 B1 迁移）；
- sandbox 三档 worktree|tmpdir|host 声明隔离面；
- generated 型与 developer-system 产物挂钩（specRef 指其 spec）。

## 4. 规则引用

- concepts/node-execute.md v2（三型词形权威）；
- R-TYPE：implementation 必填且 type 闭合集；schemeMode=required 时 schemeRef 必带；
- fail-closed 门控词形（run: "on" 才挂接——缺省关）。

## 5. 反例

```yaml
# ✗ implementation 缺失或 type 写 shell——必填 + 闭合集外，apply 拒绝
# ✗ schemeMode: required 而 schemeRef 缺省——checker 拒绝
# ✗ sandbox: host 直跑不可信外部脚本——TrustGate/隔离纪律违反
```
