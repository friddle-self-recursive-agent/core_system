# Context · 一次工作实际能看到哪些材料

上下文是为当前问题挑选的一组有出处的资料。每次装配都要说明任务、范围、可用预算以及哪些输入必不可少。同一系统里的两次会话可以引用相同的设计，却因为任务、权限或版本不同而拿到不同内容。

先区分三类材料。当前边绑定的输入说明“本次要处理什么”，设计和规则说明“怎样算完成”，历史经验提供“上次如何解决”。前两者缺失时，找回一条相似经验不能补成当前事实。

## 落地示范 · 复核一次发布回滚

复核员提出“确认这个版本能否回滚”。本轮输入包含部署标识，设计里有回滚条件，历史对话里有上一版的成功记录。适合用下面的顺序检查装配。

| 步骤 | 选取的内容 | 不能据此推断 |
| --- | --- | --- |
| 定位任务 | 当前派发绑定的部署与版本 | 同名的旧部署也能代用 |
| 解析共享资料 | 当前权限允许的发布规范、验收规则 | 文档可读就能修改 |
| 做相关性筛选 | 回滚段落、变更摘要、相关经验 | 排名靠前的就是本次证据 |
| 形成 ContextPack | 选中的资料、来源标识和选择理由 | 生成回答就已执行过验证 |

若本版恢复记录缺失，正确的结论是仍需取证。排查装配遗漏时，依次看是否有权读、能否找到对应版本、是否达到相关性要求、有没有被预算截断。

## 为什么两篇都提到回滚，只有一篇入选

[相关性函数](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/contextidx/relevance.go) 使用 0 到 100 的标度。没有双方可用的向量时，四项权重为标签重合 45%、同类标签亲和 20%、关键词重合 25%、范围接近程度 10%。例如四项分别为 80、60、80、100 时，加权值为 78。这个数字表达相关程度，不能表示结论有 78% 可信。

索引用标签和文本特征查候选，分片缓存可以复用候选。共享来源的内容或权限变化后，需要重新核对可访问的原文及摘要。某次会话的私有记忆和最终提示只属于该次装配。要复现一次结果，应记录当次引用、版本和被选材料，不能拿今天的索引重查结果倒推。

### 怎样处理更新、命中与失效

如果双方都有嵌入向量，相关性函数还会加上 `0.15 × 语义相似度分值`，最后限制在 0 到 100。沿用上例，语义项为 80 时总分是 90。这个分值参与选材，能否读取仍由权限决定。

| 变化 | 需要重新核对的内容 |
| --- | --- |
| 发布规范正文更新 | [分片缓存](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/contextidx/shard.go) 比较更新文档与分片的相关性，达到阈值时标记过期，默认阈值为 75 |
| 文档从一个标签改到另一个 | 标签成员发生变化，检查原有与新增标签对应的分片，防止旧标签继续召回 |
| 连续处理五个很相似的发布任务 | [经验评分](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/contextidx/evolution.go) 对重复任务的贡献打折，经验调整值限制在 −15 到 +15 |
| 访问范围缩小 | 重新检查当前授权与来源，不能因为上次命中过缓存就继续提供原文 |

相关性比较一对材料，重要程度描述一份材料的参考价值。两者都可用于排序。排序变化属于检索侧的派生结果，修改设计正文仍须走 [Apply](apply.md)。

## 系统对照与职责边界

类似搜索系统先召回候选、排序，再按篇幅摘选材料。这里还要保留授权边界和版本，并把工作流显式交付的输入与相似资料区分开。缓存只能加快读取。

[SessionScheme](sessionscheme.md) 定义共同来源，[MemoryScheme](memoryscheme.md) 限制历史与经验，[Session](session.md) 组织本轮输入输出，[SessionLog](SessionLog.md) 保存实际交互。

[相关性计算](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/contextidx/relevance.go) · [装配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/contextidx/assemble.go) · [缓存分片](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/contextidx/shard.go) · [工作资料](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workcontext/library.go) · [检索说明](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/context-rag.md) · [概念索引](README.md)
