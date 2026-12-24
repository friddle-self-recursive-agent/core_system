# AgentWorkScheme · 节点工作方案

## 同一个 Agent 怎样承担两种工作？

一份工作方案为一次派发规定任务指令、工具和预期产物。把工作要求从执行者身份中分离，复核与开发就能共用执行能力，又能分别检查交付结果。

## 落地示范

复核节点拿到变更清单。默认指令要求返回 verdict、summary、filesTouched、lessons。证据齐全时返回 done，并在末行写 `[decision:advance]`。缺少复核材料时返回 blocked 与 `[decision:blocked]`，在 summary 指明缺项。

```yaml
apiVersion: core/v1
kind: AgentWorkScheme
metadata:
    name: default
    scope: global
spec:
    prompt: 依据规则复核输入，列出发现与证据。用 JSON 返回 verdict（done 或 blocked）、summary、filesTouched、lessons，末行单独写一致的 [decision:advance] 或 [decision:blocked]。
    refDocs:
        - DesignDoc/cored-builtin/concepts/workflow.md
    sessionSchemeRef: SessionScheme/global/default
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
            label: 产物与交接
            outputs:
                - SessionWriteback
    tools: []
    type: agentwork
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/AgentWorkScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/AgentWorkScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/AgentWorkScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

先核对 S2 声明的输出键，再核对结果内容。默认键是 result，不能把 JSON 中的每个字段直接当作一条可绑定端口。空指令、重复产物键与缺少 SessionWriteback 的 S3 都需要修正。

## 对照与职责边界

类似 CI 中一项作业的说明，规定命令和要保留的产物。这里还要把模型给出的判断、证据和会话回执放回同一次派发检查。

[Agent](agent.md) 提供执行能力，[agent 节点](workflow-nodes/agent.md) 关联派发和回执，[Workflow](workflow.md) 决定 advance 能否离开当前相位。

[返回会话](session.md) · [概念索引](README.md)
