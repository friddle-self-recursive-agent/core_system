# DocType · 一份文档要回答哪些问题

同样叫“验收”，设计阶段需要写清通过条件，实施后需要记录测到的结果。DocType 为一类文档声明适用对象、必需章节、写入方和准入要求。系统据此判断资料是否完整，读者也能预期在哪里找到证据。

先区分三件事。Kind 给对象分类，DocType 说明文档怎样组织，某一篇验收说明才是具体正文。增加章节要求可以复用既有校验能力。新增一种取证动作仍需要对应的执行实现。

DocType 还声明 `role` 区分约束力：`rule`（规则必须，默认 active，作为需求与验收依据，改动触发系统同步）、`reference`（参考，默认 reference 状态，可查阅但不触发同步）和 `auxiliary`（辅助，默认 reference 状态，帮助理解与排障）。技巧性（SkillDoc）、环境（EnvironmentDoc）、注意事项（NotesDoc）、开发细节（DevDetailsDoc）是参考或辅助类型；名称以 `Report` 结尾的类型恒为运行期文档（`category: runtime`）。运行时报告对象（`kind: Report`）不是文档，何时和如何处理由 ChangePlan 决定，执行处理的步骤需要 agent。

## 落地示范 · 让验收说明可以复查

下面以系统实例为对象，示意一组 DocType 的 spec 字段。文档需要交代检查范围、复现步骤和证据。最终采用的类型名、作用域和写入者应与系统注册内容一致。

```yaml
appliesTo:
  kinds: [ServiceInstance]
  scopes: [delivery]
requiredSections: [scope, steps, evidence]
writers: [verify-workflow]
admission: strict
mandatory: required
```

“检查正常”这一句话无法说明检查了哪一版，也无法复现。补齐步骤和证据章节只能解决结构问题。若 evidence 引用了另一版本的报告，仍要在验证阶段判定证据不适用。

另一个实际例子是 [system_doc_scheme](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/RuleScheme-system_doc_scheme.yaml)。它把内部验收、外部联调和界面验收分开，每类都有自己的检查项。这是文档规则的一个使用方，字段结构与上面的 DocType 不同。

## 为什么有两种相似的写法

| 位置 | 含义 | 查哪些字段 |
| --- | --- | --- |
| [独立 DocType 对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/DocType.md) | 申明适用范围与章节要求 | spec.appliesTo.kinds、spec.appliesTo.scopes、requiredSections |
| [根 Scheme 的 docTypes 注册项](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scheme.go) | 运行时如何识别和展示文档类别 | name、sections、appliesTo、category、exportDefault |

把注册表的一整段 docTypes 列表复制到独立对象，会缺少该对象要求的 appliesTo。对于注册项，IsRuntimeDoc 将 category 为 runtime 或显式关闭 exportDefault 的条目识别为运行期文档。默认导出选择与实际能否读取文档也应分开检查。

## 系统对照与职责边界

[Kubernetes 自定义资源](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) 也可以声明对象结构。DocType 更关注文档应如何描述事实。机器能判断某个章节是否存在，章节里的推论仍需由规则和证据验证。

[文档类型与域](DoctypeScope.md) 解释同一类型怎样承受局部要求，[RuleScheme](rulescheme.md) 组合规则，[VerifyReport](VerifyReport.md) 记录检查所得。

[DocType 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L53-L61) · [声明解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/schemedecl/decl.go) · [类型校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scheme.go) · [文档规则](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/docscheme.go) · [概念索引](README.md)
