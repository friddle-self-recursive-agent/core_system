# SessionLog · 怎样回到当时的交互现场

一次工作可能有启动回执、执行过程、产物和最终验收报告。SessionLog 保存能取得的原始会话内容与关联信息。它让后来者能查明执行者收到了什么、回答了什么、在哪里中断，尤其适合复查失败的会话。

## 落地示范 · 界面显示已建立会话，却没有完成报告

假设 Run 42 在 develop 节点建立了一次会话，归档时只拿到会话标识。下面是缺少原文时的 spec 示意。

```yaml
run: 42
workflow: delivery
node: develop
phase: Developing
sessionId: demo-session-42
format: metadata
```

先按 Run、节点和会话号核对关联。format 为 metadata 表示没有取得可归档的原文。若有真实内容，再以 raw 及其来源分析操作经过。不能把摘要补入 raw，或把“我已经验证”这段回答当成检查工具的输出。

## 系统对照与职责边界

类似 CI 中可展开的作业日志。这里还要保留会话与工作流的关系，且失败和缺失本身都值得记录。排障时只向有权查看的主体展示原文。

[Session](session.md) 组织交互，[上下文](context.md) 解释输入选择，[VerifyReport](VerifyReport.md) 记录验收结果。节点重试时还要核对具体派发，避免把不同尝试拼成一个结果。

[SessionLog 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L485-L505) · [原文归档](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/session_raw_archive.go) · [记录读取](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/session_log_page.go) · [会话写回](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/session_writeback_derive.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/SessionLog.md) · [概念索引](README.md)
