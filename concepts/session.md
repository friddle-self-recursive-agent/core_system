# Session · 一次对话或工作中的上下文

Session 记录一段连续交互或一次节点工作。每次调用都有自己的输入、读到的资料、策略版本和回执。对话可以跨轮修订草稿，工作节点按当次派发交回产物。原始交互由 [SessionLog](SessionLog.md) 描述。

## 共享资料和两条执行路径

| 职责 | 定义 | 约束 |
| --- | --- | --- |
| 共享资料 | [SessionScheme](sessionscheme.md) | 引用记忆、规则、文档和装配模板 |
| 记忆与规则 | [MemoryMode](memorymode.md)、[MemoryScheme](memoryscheme.md)、[RuleScheme](rulescheme.md) | 限定来源、预算、必需条件和禁用能力 |
| 对话 | [ChatModeScheme](chatmodescheme.md) 和 [ChatMode](chat-modes.md) | 策略限定可用模式，单轮模式提供具体说明与能力 |
| 节点工作 | [AgentWorkScheme](agentworkscheme.md) 和 [Agent](agent.md) | 工作定义目标和输出，执行者提供运行能力 |
| 兼容引用 | [ChatScheme](chatscheme.md)、[WorkScheme](workscheme.md) | 保留已有会话和流程的显式选择 |

## 一次调用如何交接

| 阶段 | 对话 | 节点工作 |
| --- | --- | --- |
| S1 装配 | 将可读文档、规则与近期上下文组成 ContextPack | 加入本次任务输入、上游产物和工作要求 |
| S2 产出 | Answer、DocDraft 或 TaskReceipt | 结构化工作结果、证据与判断 |
| S3 写回 | 提交成功后记录文档差异，按策略保存记忆 | 保留产物引用和经验，交还工作流处理 |

草稿冲突时先重读基线。任务被接受后可凭回执追踪 Run。S1 到 S3 描述调用内部的处理，[Workflow](workflow.md) 的相位由匹配的迁移边推进。一个会话中可以多轮起草，一次 Run 也可以派发多次工作。

## 出厂的两条引用链

```mermaid
flowchart LR
    C["ChatModeScheme / default"] --> S["SessionScheme / default"]
    A["AgentWorkScheme / default"] --> S
    S --> R["RuleScheme / default"]
    S --> M["MemoryScheme / full"]
    S --> D["会话说明"]
    C --> T["选择本轮 ChatMode"]
    A --> W["工作指令与产物要求"]
```

两支共享同一批资料，S2 交付的结果仍然不同。旧 ChatScheme 直接导入 full，旧 WorkScheme 直接导入 full 和默认规则。复现旧会话时应沿它保存的引用检查。完整出厂对象见[实例仓](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md)。

## 落地示范 · 三轮修改同一份设计

1. 第一轮要求“解释发布失败时如何恢复”。S1 读取有权限的发布说明，S2 返回 Answer。提到修改建议也不会产生已提交的文档版本。
2. 第二轮要求“把恢复条件写入规范”。doc-edit 在读到的版本上形成 DocDraft。第三轮再改检查顺序，确认前应看到合并后的差异。
3. 如果他人在此期间更新了正文，按新基线复核差异。提交成功后才可据此查版本与写回。若随后提交验证任务，凭 TaskReceipt 查对应运行的相位和报告。

## 对照与边界

像编辑器的一次工作会话，可以跨多次输入保留草稿。这里每次调用还要重新确定资料、工具和产物的范围。会话号只能帮助找到交互，无法证明提交成功或工作流完成。排查“已经回答但文档没变”时，依次查草稿、确认动作、写入结果和 [Revision](revision.md)。

[选择策略与校验](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md) · [会话类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/scheme_define/session.yaml) · [组成有效策略](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)
