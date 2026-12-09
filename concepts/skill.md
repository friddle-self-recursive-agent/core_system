# Skill — Provider 的只读能力缓存（自动沉淀视图）

| 项 | 值 |
|---|---|
| K8s 对照 | 无对应（镜像 layer cache 的类比：用过就留，下次直接用） |
| 形态 | 只读缓存视图：Provider 名下自动沉淀（`internal/skill/provider_cache.go`；读面 `GET /v1/skills?provider=<name>`；控制台 `#/providers` 技能缓存片） |
| 作用域 | Provider（缓存挂 Provider 名下，随 Provider 契约失效） |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义

**Skill = Provider 的只读能力缓存**：某 Provider 名下的 ConnectorOps 调用**成功后自动沉淀**的"这个工具在这里怎么用"实战记录（注入提示+成功调用示例），供后续会话/验收节点按需注入——Agent 不必每次重学工具用法。控制台**可查看**（`#/providers` 页该 Provider 的技能缓存，只读——改声明仍走 Provider 人审）。

**职责单一（Provider=配置+提示词，Skill=缓存视图）**：提示词模板的**配置权威**在 Provider（`spec.promptTemplates`，provider.md §1 五要素）；Skill 不再承载提示词库语义——控制台上**原先把 Provider 配置与 Skill 提示词混在一起的页面必须拆分**：Provider 页=账号/模型分级/提示词模板（配置面，人审可改）；Skill=该 Provider 的缓存视图（只读，自动沉淀/自动失效/复活）。

来源（沉淀通路）：
1. **ConnectorOps 成功调用自动沉淀**（主通路：connectops op 成功回执处，connector→Provider 解析后落缓存，幂等名=`CacheNameFor(provider, connector/op)`）；
2. **Provider.promptTemplates**（出厂底稿——配置权威在 Provider，Skill 只是投影）；
3. **手写/对话沉淀**（origin=dialogue/human，不参与自动作废）。

## 2. 边界

**是**：工具使用的缓存（prompt+示例+适用条件）。

**不是**：
- 不是 TaskScheme（Skill 是"怎么用好工具"的经验；TaskScheme 是确定性步骤图）；
- 不是文档面的意图（Skill 是缓存，可随时重建/丢弃；丢弃损失的是效率不是正确性）；
- 不是 Plugin（不扩展 dsh；只是给会话注入的文本）。

## 3. 缓存记录形状（运行时 sqlite，非文档对象）

**不做 doctype、不注册 kind、不可编辑**（2026-12-09 用户裁决）：Skill 是引擎写区缓存（`internal/skill/provider_cache.go` sqlite），没有 YAML 对象/apply 面/存储落点——想改内容只有一条路：**重新触发**（重新成功调用来源 op 沉淀，或 Provider.promptTemplates 改配置后失效重沉淀）。记录字段（内存形状）：

```yaml
spec:
 sourceOps: ops/onedev-ci # 来源工具
 when: {task: build-and-verify} # 适用条件（任务/场景）
 prompt: | # 注入提示（派生自 Provider.promptTemplates + 实战修正——只读缓存投影）
 回写构建状态用 build-status 而非直接 REST；失败重试前先 gate-status 读现状…
 examples: # 成功调用示例（脱敏）
 - {op: checkout, args: {ref: main}, outcome: ok}
 origin: {sessionRef: session-2026…, cachedAt: <RFC3339>}
 cachePolicy: {ttl: 30d, invalidateOn: {providerVersionChange: true}}
```

## 4. 生命周期

自动沉淀（ConnectorOps 成功调用回执处）→ 会话/验收节点按需注入（provider.md 规则 8 实现落点：`skill_deposit.go` / `skill_cache.go`）→ 失效（Provider 契约变更/版本升级→订阅 `DocApplied` 自动标 stale，`PromptSection` 立即停注**不删文件**，重新成功调用一次即复活；示例失败率升高）→ 观测面只读可查。

## 5. 与其他概念的关系

- 上游：ConnectorOps（来源工具）、Provider.promptTemplates（提示词配置权威，provider.md §1）、Provider 契约（失效锚）。
- 消费：Agent 会话按需注入（与 L0 最低必载同级的是"任务相关 Skill 集"）。
- console：Skill 可视（哪些工具用得熟、缓存了多少经验）——资源树一类节点。

## 6. 设计规则

1. Skill 是缓存不是真相：任何 Skill 与 Provider 契约/`promptTemplates` 冲突时，以配置权威为准并使 Skill 失效。
2. 沉淀自动、只读（Skill 不是可编辑配置面——改提示词/改配置一律走 Provider 人审；缓存视图仅查看）。
3. 示例必须脱敏（凭证模式扫描同规则）。
4. invalidateOn.providerVersionChange 默认 true（工具变了经验作废）。
- 终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](../rule/rule.md)）。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 错误经验被缓存放大 | ⚠️ 中 | 一次侥幸成功沉淀成坏 Skill | 示例失败率监控；与契约冲突即失效；TTL 兜底 |
| 缓存膨胀 | ⚠️ 低 | Skill 越攒越多 | 按引用热度淘汰（LRU）+ TTL |

**结论：可行。本质是 prompt/示例缓存，纯增量机制，风险由"缓存非真相"原则框住。**

## 8. 待决问题

见 open-questions.md#skill
