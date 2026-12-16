# simple-shot —— 单次任务工作流设计

## 定位

一次性任务的基础工作流（发行面 builtin-default 四件之一）。三相位：Idle → Executing → Reporting。入口收到任务后执行相位交给节点绑定的执行单元，结果进报告相位。

## 与开发环的边界

需要审批、批量分流或多阶段交付的任务由对应 workflow 声明（builtin-devops-core / core-system-developer-loop），simple-shot 不重复开发段。

## Scheme 声明

- 对象：Workflow/global/simple-shot；触发面：ProjectGuideEvent（首启引导）+ 手动点火
- 相位链：Idle → Executing → Reporting
- 引擎锚：ProjectGuideEvent 手动判定 internal/workflow/run.go guide 分支；首启引导 project_guide 走 Route=workflows/simple-shot

## 验收口径

- 首启引导任务收敛；运行详情可见输入/阶段结果/失败记录。
