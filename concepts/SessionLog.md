# SessionLog — raw session 原始对话落稿

| 项 | 值 |
|---|---|
| K8s 对照 | 审计日志事件持久化（全留痕） |
| 声明面 | scheme.yaml `kind: SessionLog`（global/session-logs/<name>.yaml）；docTypes 亦声明 SessionLog（exportDefault=false 族） |
| 作用域 | Global |
| 状态 | 定稿（#276：workflow run 全留痕） |

## 1. 职责边界

workflow run 的原始对话无损落库：service 桥把会话原文（jsonl/text）原样写成对象，run 视图展开。此前仅 docTypes 声明未注册 kind，写入全被 scheme 闸拒绝=SessionLog 全库 0 条（#276 修复动机——kind 必须注册，否则写面零放行）。

**是**：产出锚（run/workflow/node/phase）、宿主会话 id、原始 transcript 路径、抓取时间、原文词形、raw 原文。

**不是**：
- 不做摘要加工（raw 无损，摘要在 DocumentDiff/briefing 层）；
- 不是运行轨迹 FSM（run.history 才是轨迹；本对象是留痕原料）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  run: "?int"            # 幂等锚 session-raw-run<N>-<node>
  workflow: "?string"
  node: "?string"
  phase: "?string"
  sessionId: "?string"   # headless 会话 id
  sourcePath: "?string"  # 原始 transcript 文件路径
  capturedAt: "?string"
  format: "?string"      # jsonl|text
  raw: "?string"         # 原始对话原文（无损，不摘要不加工）
status: {}
```

## 3. 与运行时关系

- Workflow.regression.reports=[DriftReport, SessionLog]——总结最后一步产出/挂接；
- service 桥抓取→落对象→run 视图按 (run,node) 现读展开；
- 幂等锚 session-raw-run<N>-<node> 防重启重写。

## 4. 规则引用

- #276：kind 未注册即写面全拒——「先注册后写」是 scheme 闸第一纪律；
- 无损留痕纪律：不摘要不加工（加工产物归 VerifyReport/DocumentDiff）；
- 外部原文进 briefing 前须过 TrustGate（BUG-014；留痕只记 digest 不二次注入）。

## 5. 反例

```yaml
# ✗ raw 存摘要版——无损纪律违反（摘要有它自己的层）
# ✗ 未注册 kind 直接写对象——scheme 闸拒绝（#276 实证全库 0 条的原因）
```
