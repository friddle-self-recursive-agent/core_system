# RefCache · 看到的是外部原文还是缓存副本

引用外部文档时，列表需要简短说明，详细查看需要一份能追查来源和时间的正文。对外引用缓存保存来源、标题、摘要、取回时间和内容。它让读者在外部服务暂时不可达时仍能判断手头材料的出处与时效。

## 落地示范 · 同一份发布规范昨天还能读，今天是否仍然有效

以 `lark_doc:demo-token` 这样的引用形态为例。下列为缓存策略片段，作用于根 Scheme 的 runtime。

```yaml
refCache:
  defaultTTL: 24h
```

先在 `GET /v1/refs/cache` 查看最近缓存时间与摘要，再按列表中的 id 读取 `/v1/refs/cache/detail?id=…`。若已过去 30 小时，且没有逐项覆盖，缓存会标为 expired。需要最新内容时可在详情请求中指定 `refresh=1`，再核对刷新结果与取回时间。

逐项的 refCacheTTL 优先于默认值。0 表示不自动过期，无法据此推断远端内容从未被修改。取不到新内容时应注明引用的是旧副本，缺失时保留未缓存状态。

## 系统对照与职责边界

类似带有效期的文档镜像。它保留可阅读的正文。另一个缓存位于逻辑解析器中，缓存的是解析结果及其 CacheTTL。两者的键、存储位置和生命周期不同，清理其中之一不能推断另一个也已刷新。

[Ref](ref.md) 说明需要什么，[ConnectorOps](connector.md) 负责取回外部材料，[Context](context.md) 决定本轮是否可读和是否选用。审批前应核对所依据的版本。

[缓存读写与有效期](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/w7ref_cache_routes.go) · [解析结果缓存](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/refresolve/ref.go) · [引用声明](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Ref.md) · [概念索引](README.md)
