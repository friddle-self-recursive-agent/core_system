# Scheme · 类型与约束

Scheme 规定系统识别哪些对象、怎样解释字段和引用、接受哪些事件以及采用哪些初始策略。对象使用 apiVersion、kind、metadata 和 spec 表达一份具体选择。引用用类型、作用域和名称定位对象。

| 层次 | 回答的问题 | 例子 |
| --- | --- | --- |
| 概念 | 谁负责什么，交接边界在哪里 | [会话](session.md)、[对话策略](chatmodescheme.md)、[工作流](workflow.md) |
| 类型定义 | 有哪些字段，什么组合合法 | [源定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/scheme_define/session.yaml) · [逐类型定义与校验](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md) |
| 方案对象 | 用哪份记忆、哪些模式、哪组规则 | [默认对话对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/ChatModeScheme-default.yaml) |
| 执行 | 如何装配和校验，回执由谁消费 | [策略解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)、[流程执行](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/run.go) |

[基础声明快照](../core/scheme.yaml)保留通用类型、事件与默认值。服务启动还会注册运行时类型，单读这份文件会漏掉会话策略。名称中带 Scheme 的策略对象由各自的类型约束。修改说明文档不会修改正在使用的策略。

共用知识归 [SessionScheme](sessionscheme.md)，对话策略决定模式集合，工作方案决定任务约束。流程控制权归 Workflow。要复核一次执行，查该次实际选中的引用、版本和输出。

## 落地示范 · 让文档修改先出草稿

假设设计要求“允许改文档，提交前显示差异”。先在 [对话策略](chatmodescheme.md) 规定交互，再查看 [ChatModeScheme 的类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/ChatModeScheme.yaml)。以下是[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/ChatModeScheme-default.yaml) 中与这个要求有关的字段，省略了阶段和其他模式。

```yaml
kind: ChatModeScheme
metadata: {scope: global, name: default}
spec:
  modes: [doc-edit]
  designApply: confirm
```

- **类型约束**。允许的提交策略为 confirm 或 direct。把值写成 ask 时，即便 YAML 能被解析，策略校验也不能通过。
- **实例选择**。对象选了 confirm。若当前会话实际引用旧 ChatScheme，应沿旧对象的导入关系排查。
- **行为验证**。编辑后检查是否先出现草稿，确认后检查基线与写权限，最后查看写入版本。只检查枚举无法证明该行为已经发生。

## 从一项字段要求找到代码

| 设计要求 | 定义在哪里 | 实现怎样消费 |
| --- | --- | --- |
| 只有声明过的模式才能参与选择 | [会话策略源定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/scheme_define/session.yaml) | [生成的会话类型](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/schemelib/session_gen.go) 和 [选择逻辑](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionchat/modeadapter.go) |
| 角色的每个权限条目应有范围和动作 | [根 Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml) 的 Role | [对象校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/validate.go) 后由 [授权逻辑](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/permission.go) 判断请求 |
| 审批通过才交付 source | [GateNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/gate.yaml) 和 [交付图](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) | [严格类型](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/schemelib/strict_gen.go) 与 [审批解码器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/gate.go) 联合检查 |

字段描述中的 `!` 表示必需，`?` 表示可选，`[]` 表示列表。通用校验器允许未知扩展字段，不能用“保存成功”来证明程序认识一个新字段。会话策略另有严格解码，拼写错误可能直接被拒绝。改变声明后，用 [生成与检查流程](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/docs/scheme-generation.md) 核对生成物，再用消费方的测试证明新规则真的生效。

例如要添加一种提醒渠道，先写清谁能收到和怎样判断送达，再检查渠道枚举、个人偏好、连接器和回执。只给已有渠道新增账号通常更新 Provider 即可。先识别变化属于实例选择、类型约束还是执行能力，就能知道哪一层需要改动。

## 与 Kubernetes 的对照

[Kubernetes 自定义资源](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) 可以扩展 API 能识别的资源类型，控制器落实相应行为。这里也要分开看类型、具体对象和消费对象的代码。以会话为例，源定义经 [schemegen](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/schemegen/main.go) 产生 [Go 类型](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/schemelib/session_gen.go)，[策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) 继续检查跨字段条件。文档类目的要求交给 [DocType](doctype.md)，写入检查见 [Apply](apply.md)。

[实例导读](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Scheme.md) · [概念索引](README.md)
