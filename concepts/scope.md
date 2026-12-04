# Scope — 四层作用域与名字解析

| 项 | 值 |
|---|---|
| K8s 对照 | Namespace（+ 集群级/命名空间级资源二分，扩展为四分） |
| 形态 | metadata.scope 字段的枚举值 + 解析规则 |
| 作用域 | 自身即规则 |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义

Scope 解决"这个东西归谁、在哪儿找"。四层只有**归属与名字解析**语义（：准入严格度不是 scope 的内生属性，治理档位由权限系统 规则配置，可按 scope/origin 匹配）：

| 层 | 值 | 住哪 | 语义 | 例 |
|---|---|---|---|---|
| Builtin | `builtin` | core/、systems/builtin/ | **起源标记**：core_system 自带开发（仅限固定单例文档） | builtinRoot、Scheme 本体 |
| Global | `global` | global/ | 全局共享 | Agent、ConnectorOps、Workflow、Role、Ref、WorkService |
| System | `<system-name>` | systems/<name>/ | 系统私有域 | 该系统的文档 |
| Instance | `<system>/<instance>` | systems/<s>/instances/<i>/ | 实例私有域 | ImplDoc、DriftReport |

> **系统对象恒落系统 scope**：系统（含 builtin 系统）的 scope=系统名，物化在 `systems/<s>/`；`scope: builtin` 只是打包/起源标记，不作系统对象的寻址键（builtin.md §3，layout.md「路径=scope」）。

## 2. 名字解析规则（就近遮蔽）

引用一个名字（如 `connectors/gitlab-driver`）时，从引用者所在层逐层向外找，命中即停：

```
Instance → System → Global → Builtin
```

允许低层遮蔽高层（系统私有 Connector 覆盖全局同名），禁止跨枝引用他人 System 内部对象（要引用先提升为 Global 或走 Ref）。

## 3. 边界

**是**：归属规则 + 解析顺序 + 准入档位映射。

**不是**：
- 不是物理隔离（都在一个 git 库，逻辑隔离靠 权限系统）；
- 不是 label（label 只是自由注释性元数据，无选择语义；Scope 是纵向归属——"这个文档属于哪个系统"用 Scope）；
- 不是权限模型本体（权限是 P7 并集，Scope 只决定默认准入档位）。

## 4. 生命周期

对象创建时定 scope，之后不可改（改归属=删除重建+级联，目录即对象）。

## 5. 与其他概念的关系

- 权限系统 按 scope 档位取默认准入策略。
- Ref 的"属于哪个 System 还是 Global"= `metadata.scope` 取值问题，由创建者按"谁依赖它"就近声明。
- Builtin 是四层之一，仅起源标记（builtin.md ）。

## 6. 设计规则

1. scope 不可变；改名/迁移=重建。
2. 就近遮蔽只许收敛能力（子域覆盖必须是更受限版本），不许放大权限。
3. 跨系统依赖只允许三种形态：引用 Global 对象、被 Apply 提案、Ref 指路。
4. 每层目录结构由 instance 仓 layout.md 固化，目录即 scope（文件系统天然实现了解析路径）。
5. **未挂系统资源控制台两分类展示**：控制台系统树对未挂任何系统的资源按居住地分两类展示、不得混桶——**内置（builtin）**=core_system 随代码自带（可随代码重建；持久化落独立 sqlite、可丢失、与主线一致性隔离，见 event.md 规则 21③）；**运行时（global/空 scope）**=运行期产生的文档与对象（主线持久化）。Event 属运行时对象不入树（event.md 规则 21①）。
- 终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](../rule/rule.md)）。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 遮蔽导致调试困惑 | ⚠️ 低 | 名字命中哪层不直观 | 所有引用解析结果记录进审计；`core resolve <name>` 调试命令 |
| 逻辑隔离被 git 权限绕过 | ⚠️ 中 | 有仓库写权限的人可改任何 scope | v1 承认（单库）；权限系统 在 Apply 层拦；多库/子模块列入远期 |

**结论：可行。目录即 scope 让 v1 零成本实现。**

## 8. scope 注册面（单轨模型指针）

四层归属与名字解析不变；**scope 同时是可注册的 Scheme 对象（`kind: Scope`）**——注册表权威=Scheme，`core/scopes/<name>.yaml` 仅物化导出；域=scope 第一段，无独立 Domain 层；未注册且非系统自有 scope **默认归 `builtin`**（无两段式默认）；scope 注册项带 `isolation: soft|hard`（缺省 soft）两级隔离——**权威=[scope-system.md](scope-system.md) §2/§5.1**（本文只留指针）。

## 9. 待决问题

见 open-questions.md#scope

## 10. 审阅标注区

| 标记 | 位置 | 说明 |
|---|---|---|
| | | |

## 11. Scope 对象（#170 C1 引擎级）

scope namespace 由 `kind: Scope`（storage `core/scopes/<name>.yaml`，**注册权威=Scheme**，该目录仅物化导出）物化为可查询对象：`spec.{name, parent?, system?, bindings?, isolation?}`。builtin 域（global/develop/devops/user/business）声明缺席也自注册；**未注册且非系统自有 scope 的对象默认准入归 `builtin`**（一次性落位，无两段式默认）；`spec.system` 宿主绑定 N:1——一个 scope 至多一个宿主 system，一个 system 可承载多个 scope（develop+devops 同宿主显式允许）；`isolation: soft|hard`（缺省 soft）承载事件订阅与跨 scope 消费的分级隔离（scope-system.md §5.1）。`metadata.scope` 仍是四层归属/寻址键，与 scope 注册面同轨不混判。
