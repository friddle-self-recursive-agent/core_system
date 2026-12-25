# TaskTemplate · 与 Agent 的规范任务契约

把一次下发做成契约：平台指定模板（制定），Agent 可以询问模板拿到格式，按格式接收输入，按声明的输出键返回结果。模板让"下发什么"与"怎么沟通"从即兴文字变成双方共同核对的结构，远程执行机与本地会话走同一套面。

## 落地示范 · 开发任务的字段契约

```yaml
kind: TaskTemplate
metadata: {name: develop-feature, scope: global}
spec:
  appliesTo: {stage: development}
  fields:
    - {key: repo, required: true, type: string, description: 目标仓库引用}
    - {key: requirements, required: true, type: text, maxChars: 4000}
    - {key: acceptance, type: text, description: 验收口径}
  outputs:
    - {key: verdict, required: true, type: enum, values: [done, blocked]}
    - {key: filesTouched, required: true, type: stringList}
    - {key: lessons, type: stringList}
  promptTemplate: "仓库 {repo}。需求：{requirements}。验收：{acceptance}"
```

派单时节点携带 `{template: TaskTemplate/global/develop-feature, values: {...}}`。装配核对：必填键在、类型与长度合规、枚举取值在册；不合契约的派单在绑定时报错，不进执行机。渲染后的任务文本与输出 schema 随工作载荷下发。

## 协议三面

- 制定：派单引用模板与键值；值经字段 schema 校验，模板按版本钉进装配版本集。
- 询问：Agent 经 `GET /v1/task-templates/{name}` 远程拉取格式（字段、输出键、提示词模板），不需要事先内置。列表走 `GET /v1/task-templates`。
- 返回：会话回执的输出 JSON 按声明输出键校验——必填缺席或类型不符=回执按 blocked 处理并给出缺项。产物键沿既有 outputs 归档路径落 NodeArtifact。

## 边界

- 模板是沟通契约，不是流程：步骤编排归 [TaskScheme](task-scheme.md)，相位迁移归 [Workflow](workflow.md)。
- 提示词模板只做占位替换，不引入第二套语言；值是明文，凭据走 [Provider](provider.md)。
- 内置常见模板（develop-feature、fix-bug、verify-release、deploy-system、code-review）随程序分发，实例可覆盖同名。

## 系统对照与职责边界

类似 OpenAPI 之于 HTTP 服务：模板之于 Agent 会话。平台与 Agent 都按同一份 schema 说话；[AgentWorkScheme](agentworkscheme.md) 管一次工作的工作方案，模板管一次下发的输入输出形态。

[TaskTemplate 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/scheme_define/session.yaml) · [内置模板](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/defaults.yaml) · [契约校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/tasktemplate.go) · [概念索引](README.md)
