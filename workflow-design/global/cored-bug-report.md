# cored-bug-report —— Fio 自身缺陷上报工作流设计

## 定位

发行面 builtin-optional（默认 enabled=false）。运行期 FioRuntimeFault 事件 → judge 判定（NodeExecuteOps/global/cored-bug-report builtin）→ 值得修=开 GitHub issue（同 nodeExecute op=issue）→ 报告归档。

## Scheme 声明

- 对象：Workflow/global/cored-bug-report；触发：triggers.events.types=[FioRuntimeFault]（scheme.eventTypes 已注册）
- 执行单元：nodeExecute（implementation: builtin，ops=[judge, issue]，schemeMode: skip）
- 门面：WorkflowInstalled(name, nested=false) 判安装位——未安装时静默跳过派发（self_bug_report.go 判据）
- 凭据：GitHub 写面凭据必须走声明面 secretRef（Provider/global/gh auth.secret.source=secret:cored-gh-token）；禁止 env 直读——未绑定时 judge 照常，issue 节点显式缺口报错不静默

## 验收口径

- FioRuntimeFault 到达→judge 输出 report|ignore；report 分支凭据在位才开 issue（未绑定=执行留缺口回执）；ignore 直达 Reporting。
