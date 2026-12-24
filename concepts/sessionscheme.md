# SessionScheme · 共享会话方案

提供对话与节点工作共用的记忆、规则、文档和装配模板。调用方可以追加资料或收紧预算。

## 与其他对象的边界

共享资料不传递执行权限。共享层只能有一份，不能递归引用。记忆选择见 [MemoryMode](memorymode.md)。

[会话中的位置](session.md) · [字段、校验与实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/SessionScheme.md) · [实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go)

## 装配与回写边界

同一份 SessionScheme 可以被对话模式和工作节点引用。每个阶段按模板选择全文、摘要、索引或概念入口。使用时按当前授权和来源版本核对，跨轮交接记录实际读取项和结果。引用变化只使相关缓存失效。派生缓存自动重建，源文档问题提交 Proposal。运行证据独立于设计正文。
