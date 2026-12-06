# TaskScheme — 四层执行第三层（系统级 Scheme 分册）

| 项 | 值 |
|---|---|
| K8s 对照 | 系统级 CRD 分册（对 Scheme 的 system 层投影） |
| 声明面 | scheme.yaml `kind: TaskScheme`（systems/<s>/schemes/<name>.yaml） |
| 作用域 | System |
| 状态 | 定稿（按 aspect 细粒度拆分；单文件单 TaskScheme，R-DOC-8） |

## 1. 职责边界

TaskScheme 是系统（ServiceDesc）级的类型/行为分册：Scheme 的四层执行（builtin→system→instance→workflow）第三层。声明该系统的 build/verify/reconcile/notify/deploy 等方面的步骤、参数与失败策略。

**是**：方面切分（aspect）、触发器、步骤清单（connector op 调用 + 回滚声明）、参数表、失败策略。

**不是**：
- 不是 Workflow（相位机/审批/ brakes 在 Workflow；TaskScheme 是系统能力声明）；
- 不是全局 Scheme（全局唯一真源在 core/scheme.yaml；本对象只管系统自有词形）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  aspect: "?string"            # build|verify|reconcile|notify|deploy|...
  trigger: "{events: []string, match: map}"
  steps: "[]{id, connector: opsRef, op, args, rollback?: {policy: never|auto|ask|optional,
          type: irreversible|code|agent|human, description: string, docRef?: ref, inverseOp?: op}}"
  params: "[]string"
  onFailure: "{retry, backoff, rollbackPolicy?: never|auto|ask|by-step, then: escalate}"
rules: [禁止多Scheme在一个文件(导入除外,落库必拆单文件,R-DOC-8),
        改值与行为描述免改代码/值不支持或契约改动必触发代码改动(R-ENG-4),
        回滚区分要不要回滚与四类回滚方式(irreversible|code|agent|human)并强制回滚文档描述]
```

## 3. 与运行时关系

- steps.connector 指向 ConnectorOps/NodeExecuteOps op——执行走通用解释器；
- 回滚声明与 WorkService.tools.rollback 同词形（四类回滚方式 + 强制 description）；
- checker= scheme.ValidateDoc 同口径（R-TYPE），净入 lint 对账存量。

## 4. 规则引用

- R-DOC-8 单文件单 TaskScheme（导入除外）；
- R-ENG-4 值/行为描述改动免改代码、契约改动必触发代码改动；
- 失败链：retry→backoff→rollbackPolicy→escalate（then: escalate 收口，不静默）。

## 5. 反例

```yaml
# ✗ steps[].rollback.type 写 manual——四类闭合集外（irreversible|code|agent|human）
# ✗ rollback 缺 description——强制回滚文档描述，checker 拒绝
# ✗ onFailure.then 写 ignore——收口必须 escalate，不静默
```
