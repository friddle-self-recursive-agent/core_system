# ChatScheme · 兼容对话策略

## 旧会话选择的 default 究竟是哪一份？

ChatScheme 是可保存和引用的对话策略类型。它保留已有会话的模式列表、阶段和导入关系。定位一份策略时要读全 Kind、作用域和名称，省略 Kind 会把两种 default 混为一谈。

## 落地示范

沿 `ChatScheme/global/default` 读取下方对象，记忆直接来自 full。换成 `ChatModeScheme/global/default`，四种模式看起来相同，解析却会经过共享会话，再获得规则、记忆和会话文档。排查两轮回答差异时，应比较实际装配出的材料。

```yaml
apiVersion: core/v1
kind: ChatScheme
metadata:
    name: default
    scope: global
spec:
    designApply: confirm
    imports:
        - MemoryScheme/global/full
    modes:
        - talk
        - direct
        - task
        - doc-edit
    stages:
        s1:
            action: assemble
            label: 背景装配
            outputs:
                - ContextPack
        s2:
            action: draft
            label: 预更新草稿
            outputs:
                - Answer
                - DocDraft
                - TaskReceipt
        s3:
            action: reconcile
            label: 属性回整
            outputs:
                - DocDiff
                - SessionWriteback
    type: chat
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/ChatScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/ChatScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/ChatScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

保留旧引用时不会隐式补上共享方案。迁移时若新增 sessionSchemeRef 并保留原来的记忆导入，可能出现两份记忆来源。先消除重复，再核对工具、S2 结果和提交确认方式。

## 对照与职责边界

类似同一应用保留了两种配置格式。名字相同的预设可以指向不同依赖，兼容读取也不会代替配置迁移。

新建对话策略用 [ChatModeScheme](chatmodescheme.md)。具体命令见 [ChatMode](chat-modes.md)，共享资料见 [SessionScheme](sessionscheme.md)。单独的调试策略需显式创建。

[返回会话](session.md) · [概念索引](README.md)
