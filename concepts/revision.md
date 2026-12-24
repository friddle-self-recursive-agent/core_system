# Revision · 怎样找回某次修改的依据

版本承担两个职责。提交前，用 resourceVersion 确认写入者看到的基线仍有效。提交后，按对象和版本还原当时的正文，并结合操作记录解释谁改了什么。比较版本前要先固定 Kind、scope 和 name。

## 落地示范 · 撤回一次错误修改

某条规则在第 7 版要求附报告，第 8 版误删了这一条。恢复时以第 8 版为当前基线，将第 7 版的内容作为新候选重新提交。没有并发更新时得到第 9 版。第 7 版和第 9 版正文可以相同，发生的操作和时间仍然不同。

| 要回答的问题 | 查哪里 |
| --- | --- |
| 能否继续提交旧草稿 | 当前对象的 resourceVersion 和草稿基线 |
| 第 8 版具体写了什么 | 对象历史 `GET /v1/doc-history/{kind}/{name}?scope=…` 的相应记录 |
| 谁提交过，操作是否成功 | 写入者、时刻和 apply_log 中的操作结果 |
| Git 设计文档某次修改对应哪份内容 | 指定仓库与路径的 commit 和 blob 标识 |

导入对象可能从某个中间版本起才有正文。noop 和冲突都不生成新正文，删除也不应把一条旧记录伪装成新版本。历史空缺不能靠推测补齐。

## 系统对照与职责边界

Git 提交标识一次变更，blob 标识内容。对象的 resourceVersion 主要服务并发控制。三种标识用途不同，不能用 Git 导出次数推断对象的写入次数。

[Apply](apply.md) 执行有条件的更新，[DocumentDiff](DocumentDiff.md) 解释待审变更，[实例](serviceinstance.md) 的 observedGeneration 说明观察的是哪一代目标。历史版本能说明当时的设计，无法证明它已部署。

[对象与版本](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/repository/repository.go) · [正文历史](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/repository/sqlite_read.go) · [Git版本](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/docrepo/versions.go) · [版本比对示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/docs.md) · [概念索引](README.md)
