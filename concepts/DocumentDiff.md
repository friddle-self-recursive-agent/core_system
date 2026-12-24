# DocumentDiff · 审批前怎样读懂一次变更

待审内容可能很长。DocumentDiff 把目标、关联运行、改动规模、影响和审查意见放到一份可追溯的说明里。审批者可以先看摘要，再回到原文核对关键差异。原文版本、文本差异和解释意见各有用途。

## 落地示范 · 只改一行，风险却发生变化

下面的 spec 片段描述一次拟议的发布规则修改。changed 说明改动规模，verdict 用自然语言解释风险和建议。

```yaml
target: ServiceDesc/delivery/release
run: 42
changed: 删除一项发布前检查
verdict: 移除回滚证据要求可能放行未验证版本，建议补充等价检查后再审。
```

先确认 target 和 run 是否指向眼前这一批材料，再看原始差异。若后来又提交了替代检查，旧意见的依据已经变化。审批需要核对新内容，不能把旧建议当作对新输入的决定。

## 系统对照与职责边界

类似代码评审的变更摘要。摘要适合说明为什么值得关注，精确文本需要查看原始版本。verdict 的建议本身不会写入目标正文，也不能充当已认证的批准事件。

[Proposal](proposal.md) 说明为什么要改，[Revision](revision.md) 定位正文版本，[gate](workflow-nodes/gate.md) 接收正式决定，[Apply](apply.md) 提交获准的内容。

[DocumentDiff 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L442-L453) · [变更说明生成](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/approvaldiff/approvaldiff.go) · [审批处理](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/approval.go) · [原文版本](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/docrepo/versions.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/DocumentDiff.md) · [概念索引](README.md)
