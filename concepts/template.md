# Template · 怎样从共同要求生成不同对象

模板保存一类对象可复用的初始结构、所需资源与可选项。使用者给出本次参数，生成的声明还要按所属类型校验。模板也可被系统持续引用，例如用来约束某个域的对话模式。判断模板更新有什么影响，先分清它是生成时的输入，还是运行时仍会解析的引用。

## 落地示范 · 让系统保留问答，关闭委派

以下为 servicedesc 模板的 spec 片段。系统通过 chatModeTemplateRef 选择这份模板。

```yaml
appliesTo: servicedesc
chatModes:
  - {mode: talk, level: must}
  - {mode: doc-edit, level: optional}
  - {mode: task, level: disable}
```

talk 必须已安装并启用，否则装配报错。doc-edit 只有在已安装且原本可用时才保留。task 被禁用，原先指向它的固定选择会被清除。重复声明同一模式也会报错。最后仍需按本轮策略和规则限制可用能力。

## 五种适用对象

workservice 关注接入哪些能力，servicedesc 关注系统初始要求，serviceinstance 关注某个实例需要的资源，workspace 描述工作区结构，workflow 描述可复用的流程。跨类型复用时先核对 appliesTo。镜像、端口、存储等前置条件放在 requires，初始声明结构放在 mold。

## 系统对照与职责边界

类似项目生成器先把共同约定填进新项目。由模板生成后独立保存的对象有自己的版本。上例则保留对模板的引用，装配器会继续读取它，所以需要单独评估更新影响。

[Scheme](scheme.md) 决定合法结构，[ServiceDesc](servicedesc.md) 选择模板，[ChatMode](chat-modes.md) 提供能力，[Builtin](builtin.md) 解释初始定义从哪里来。

[Template 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L427-L440) · [模式要求](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionchat/mode_template.go) · [登记与校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scheme.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Template.md) · [概念索引](README.md)
