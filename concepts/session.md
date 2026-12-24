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
