# RefCache — 对外 ref 自动缓存与展示

**裁决**：Ref 的唯一缓存机制（resolver 结果缓存与对外词形缓存都走本机制；[ref.md](ref.md) 不另设缓存）——ref 对外自动有缓存，缓存到文档存储中；缓存时间可配置，默认永久；scheme 可配置。默认查看对外的 ref **简单展示描述**，详细直接看缓存。ref 必须支持 `lark_doc:url` 词形——connectorLark 支持给 Ref 使用的 scheme。

## 1. 词形（外部 ref）

| 词形 | 含义 | 连接器（缺省） | op |
|---|---|---|---|
| `lark_doc:<url\|token>` | 飞书文档 | `connectops-feishu`（connectorLark） | `lark-doc` |
| `url:<url>` | 通用网页 | `connectops-docs` | `fetch` |

- 词形表=scheme `runtime.refCache.connectors` 可覆盖连接器名（op 契约名随词形注册表）。
- 连接器回执契约：`{title, digest?, content}`——零正文=诚实拒绝（不落空缓存）。

## 2. 缓存存储（文档存储同库）

- 缓存对象=`Doc/refcache/<word>/<slug>`（slug=locator 可读前缀+sha256 尾 4B——稳定可读）。
- frontmatter：`title`/`digest`（简单描述）+ `metadata.refSource`（原词形）/`cachedAt`/`refCacheTTL`（逐 ref 覆盖）；正文=缓存全文。
- 落库走 apply 管线（fieldManager=`refcache:resolve`，reasonRef=原词形）——审计行/DocApplied/git/doc_history 全链留痕，零新写路径。
- 详细视图直达锚=`Doc/refcache/<word>/<slug>`（既有对象读面即可看全文）。

## 3. TTL（可配置，默认永久）

- 权威源=scheme `runtime.refCache.defaultTTL`（duration；`0s`/缺席=永久）——每读热取；
- 对象 frontmatter `metadata.refCacheTTL` 逐 ref 覆盖；
- 过期读=诚实标注 `expired:true`（不删不冒充新鲜）。

## 4. 两级展示

- **简单（默认）**：`GET /v1/refs/cache` —— 外部 ref 清单 × title/digest/缓存状态/cachedAt/expires；`?word=` 过滤；未缓存=`cached:false` 诚实缺席。
- **详细**：`GET /v1/refs/cache/detail?id=lark_doc:<url>[&refresh=1]` —— 缓存全文 + TTL/过期态；`refresh=1` 先走连接器刷新再落缓存。

## 5. 判据（机读）

1. 外部 ref 词形可解析（`lark_doc:`/`url:`），未知词形不入缓存面；
2. 缓存对象在文档存储可查（对象读面/doc_history/apply_log 三面同账）；
3. TTL 每读热取 scheme 现值，0=永不过期；
4. 未缓存/连接器缺席=显式缺席词形，零编造（R-ENG-9）。
