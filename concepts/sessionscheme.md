# SessionScheme · 共享会话方案

## 两种执行怎样遵守同一份规则？

把共用材料的选择集中在一个引用里。对话与节点工作分别决定本轮要做什么，装配器沿共同的方案寻找规则、记忆与文档。更新共享引用会影响之后解析它的调用，追溯旧结果仍需查当次版本。

## 落地示范

同一个交付系统里，提问者想知道复核标准，执行者要按标准出报告。出厂的两条路径都指向下方对象。沿 `imports` 找到默认规则，沿 `memoryModeRef` 找到 full，再从 `refDocs` 取得会话说明。两方可以共用依据，同时给出不同形式的结果。

```yaml
apiVersion: core/v1
kind: SessionScheme
metadata:
    name: default
    scope: global
spec:
    imports:
        - RuleScheme/global/default
    memoryModeRef: MemoryScheme/global/full
    refDocs:
        - DesignDoc/cored-builtin/concepts/session-context.md
    type: session
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/SessionScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/SessionScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/SessionScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

如果只希望执行者多提交一个文件清单，把要求放在工作方案中。把 `prompt` 或 `stages` 塞进共享对象会被拒绝。再向上引用另一个 SessionScheme 也不合法。

## 对照与职责边界

可类比多个进程共同读取的配置文件。这里还要解析有类型的依赖，并在组合时检查是否引入了冲突的记忆来源。

[RuleScheme](rulescheme.md) 决定哪些规则适用，[MemoryScheme](memoryscheme.md) 规定能带多少历史。[对话策略](chatmodescheme.md) 和 [工作方案](agentworkscheme.md) 分别拥有各自的三段动作。

[返回会话](session.md) · [概念索引](README.md)
