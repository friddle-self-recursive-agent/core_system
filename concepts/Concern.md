# Concern — 业务域关注项

| 项 | 值 |
|---|---|
| K8s 对照 | AlertRule CR（声明式关注） |
| 声明面 | scheme.yaml `kind: Concern`（business/<system>/concerns/<name>.yaml | systems/<s>/concerns/<name>.yaml；domains=[business]，builtin: false） |
| 作用域 | Business / System |
| 状态 | 定稿（2026-11-29 用户裁决；权威=concepts/scope-system.md §4 + CBS docs/concerns.md） |

## 1. 职责边界

业务域的关注点声明：盯什么（target+watch）、什么算触发（condition）、触发了做什么（action）、谁来裁决（gate）。**只声明不执行**——执行落 workflow；声明与执行分离是本 kind 的核心纪律。

**是**：目标引用（引用 WorkService.data 面，不复制）、观测引用（既有指标/事件）、触发条件、动作清单、裁决档、owner、限速 brakes。

**不是**：
- 不是执行器（action.kind=workflow|task 只是落点声明，拉起在 workflow 层）；
- 不是指标定义（metrics 引用既有 Metrics/dataMetrics，不新建 BusinessMetrics）；
- 不是全局对象（domains=[business]，业务层定义）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  target: "!{system: string, entity: string, ref: ?ref}"   # 引用 WorkService.data，不复制
  watch: "?{metrics: []string, dataMetrics: []string, events: []string}"   # 引用既有
  condition: "!{op: string, limit: ?number, window: ?string, consecutive: ?int, drift: ?bool}"
  action: "![]{kind: notify|draft-report|workflow|task, target: string, mode: ?string}"
  gate: "human|agent|auto (=human)"        # 高危必审缺省
  owner: "?ref"
  brakes: "?{cooldown, maxFiresPerWindow}" # 复用 workflow brakes 强制默认
status: {phase: "declared|validating|approved|watching|fired|retired", lastFired: "?string", hitCount: "int", drift: "?ref"}
```

## 3. 与运行时关系

- 生命周期 FSM：declared→validating→approved→watching→fired→retired（侧轨态不入线性声明）；
- 触发后按 action.kind 分派：notify 走通知链（用户偏好裁剪）/draft-report 产报告对象/workflow|task 落执行；
- gate=human 高危必审；brakes 与 Workflow brakes 强制默认同族（可收紧不可关闭）。

## 4. 规则引用

- concepts/scope-system.md §4（业务域关注项权威）+ CBS docs/concerns.md；
- 「只声明不执行」裁决（2026-11-29）；
- 引用不复制纪律（target/watch 均指既有对象）。

## 5. 反例

```yaml
# ✗ action[].kind 写 webhook——闭合集外（notify|draft-report|workflow|task）
# ✗ watch.metrics 里新造指标名——只引用既有 Metrics，指标定义归 metrics 面
# ✗ target 里复制数据面字段——引用 WorkService.data，不复制
# ✗ gate: auto 用于高危动作——高危必审缺省 human，降档需显式裁决留痕
```
