# WorkScheme · 兼容工作方案

## 已有节点升级时，怎样保留原来的工作要求？

WorkScheme 保存兼容的工作指令、工具、导入与阶段。工作引用定位到这一类型时，按该对象自己的依赖执行。它让已经保存的工作定义仍能解释当时需要的输入与结果。

## 落地示范

旧复核节点直接导入 full 和 default 规则，S2 输出 result，S3 写回经验。迁到新的 AgentWorkScheme 前，对比新对象经共享方案取得的资料，再检查新指令要求的结构化判断和末行决定。旧指令只要求列出发现与证据。

```yaml
apiVersion: core/v1
kind: WorkScheme
metadata:
    name: default
    scope: global
spec:
    imports:
        - MemoryScheme/global/full
        - RuleScheme/global/default
    prompt: 依据规则复核输入，列出发现与证据。
    refDocs:
        - DesignDoc/cored-builtin/concepts/workflow.md
    stages:
        s1:
            action: assemble
            label: 背景装配
            outputs:
                - ContextPack
        s2:
            action: execute
            label: 工作执行
            outputs:
                - result
        s3:
            action: record
            label: 经验写回
            outputs:
                - SessionWriteback
    tools: []
    type: agentwork
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/WorkScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/WorkScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/WorkScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

迁移演练至少准备一份通过结果和一份缺材料的结果。检查下游是否能识别两条出口。不能只替换 Kind 就假定旧输出具备新格式。工作策略中放入 modes 或 designApply 会被拒绝。

## 对照与职责边界

类似流水线继续调用旧版本的作业定义。升级要检查调用参数和产物格式，任务名相同无法保证消费者兼容。

[AgentWorkScheme](agentworkscheme.md) 描述新工作，[SessionScheme](sessionscheme.md) 定义共享来源，[节点](workflow-nodes/agent.md) 决定派发给谁。

[返回会话](session.md) · [概念索引](README.md)
