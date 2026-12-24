# ChatModeScheme · 对话策略

## 为什么有模式却选不到？

对话策略给一组会话规定可选模式、处理阶段和文档确认方式。每轮路由先受这一上限约束，再检查模式是否启用、工具是否允许。对话可以回答、起草或委派，三种结果有不同的交接对象。

## 落地示范

“先解释验收规则，再把条款改成需附报告”。第一轮用 talk 查资料，第二轮用 doc-edit 形成 DocDraft。默认 `designApply: confirm` 让人在提交前看到差异。确认时仍要检查权限和文档版本。若改成委派执行，得到的 TaskReceipt 用于追踪工作。

```yaml
apiVersion: core/v1
kind: ChatModeScheme
metadata:
    name: default
    scope: global
spec:
    designApply: confirm
    modes:
        - talk
        - direct
        - task
        - doc-edit
    sessionSchemeRef: SessionScheme/global/default
    stages:
        s1:
            action: assemble
            label: 背景装配
            outputs:
                - ContextPack
        s2:
            action: draft
            label: 回答或委派
            outputs:
                - Answer
                - DocDraft
                - TaskReceipt
        s3:
            action: reconcile
            label: 对话交接
            outputs:
                - DocDiff
                - SessionWriteback
    type: chat
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/ChatModeScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/ChatModeScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/ChatModeScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

默认四项没有 debug。仅启用单个 debug 对象仍不会扩大这份名单。空名单非法，S1 只能产出 ContextPack，S3 需包含 SessionWriteback。`direct` 模式和 `designApply: direct` 是两个独立选择。

## 对照与职责边界

类似编辑器工作区允许使用的一组命令。工作区菜单限制可选项，具体命令另有实现。这里额外约束草稿怎样交接、何时确认。

[ChatMode](chat-modes.md) 负责当轮工具与路由，[SessionScheme](sessionscheme.md) 提供共享资料。已有 [ChatScheme](chatscheme.md) 可能直接导入记忆，排查时先查选中的 Kind。

[返回会话](session.md) · [概念索引](README.md)
