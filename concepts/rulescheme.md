# RuleScheme · 规则方案

## 怎样让两条执行路径引用同一份规范？

规则方案把规则正文引用、禁用工具和输入输出要求组合起来。装配时先找出适用规则，再检查当前对话或工作方案能否满足约束。只读规范与机器能直接检查的字段要分别表达。

## 落地示范

出厂 default 指向内置规则文档，三个空列表表示此对象没有额外列出禁用工具和必需输入输出。若把一项工作产物设为必需，先检查消费方的 S2 是否能提供，再决定是否应只让工作方案导入该规则。

可对照 [system_doc_scheme 的实际检查项](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/RuleScheme-system_doc_scheme.yaml)。

```yaml
apiVersion: core/v1
kind: RuleScheme
metadata:
    name: default
    scope: global
spec:
    deniedTools: []
    refRules:
        - DesignDoc/cored-builtin/concepts/rule.md
    requiredInputs: []
    requiredOutputs: []
    type: rule
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/RuleScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/RuleScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/RuleScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

对话不能承接工作节点的必需输入输出。若希望每次都提交证据，不宜直接修改两条路径共享的规则。另一份 system_doc_scheme 使用 docValidate 描述文档类型和检查项，继承能力限定在该名称。

## 对照与职责边界

类似一套 lint 规则集。正文供人和执行者理解，结构化选项可在组合时检查。实际结果是否合格仍要查看检查记录。

[规则验证](rule-verification.md) 说明怎样取证，[工作方案](agentworkscheme.md) 负责生产结果，[共享会话](sessionscheme.md) 决定哪些调用使用这套规则。

[返回会话](session.md) · [概念索引](README.md)
