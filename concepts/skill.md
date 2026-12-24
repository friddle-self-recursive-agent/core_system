# Skill · 哪些工具经验值得下次复用

Skill 保存可重用的操作经验，例如什么时候适用、应先核查哪些输入、如何解释结果。它能减少重复摸索，同时保留经验的来源和失效条件。选用经验前要核对当前工具契约、版本和访问范围。

## 落地示范 · 把一次构建排障整理成可复用步骤

以下为全局技能目录中 SKILL.md 的写法示意。指令只说明核对顺序，构建编号应来自本次任务。

```markdown
---
name: check-build
description: 核对构建结果与目标提交
when: 收到构建完成通知
source: global
enabled: true
---
1. 读取当前构建编号和期望提交。
2. 查询构建状态并比对实际提交。
3. 提交不一致时报告差异，保留两边的引用。
```

如果工具升级后不再返回提交标识，应停用或修订这份经验。上一次构建的结果不能用来代替缺失字段。

## 哪些来源当前有效

手写或对话整理的条目与 Provider 自动缓存分开处理。当前 Deposit 拒绝来源为空或标记为 provider-cache 的新条目，DisableProviderCache 会将此类既有条目标为 stale，保留记录并退出提示注入。一次成功的工具调用不会自动产生可用的 Provider 技能。

## 系统对照与职责边界

类似运维手册里可复用的一条操作程序，执行前需要确认适用条件。经验可以解释怎样做，工具自身的参数、调用权限和执行结果仍需单独核实。

[Provider](provider.md) 供给能力，[ConnectorOps](connector.md) 负责调用，[MemoryScheme](memoryscheme.md) 约束历史经验的装配。Skill 类型的 sourceOps、prompt 等字段与文件目录里的 frontmatter 要分别看待。

[Skill 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L535-L544) · [文件目录](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/skill/store.go) · [来源与失效处理](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/skill/provider_cache.go) · [结构化经验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/skill/skill.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Skill.md) · [概念索引](README.md)
