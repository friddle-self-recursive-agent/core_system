# cored-self-update —— cored 自动升级工作流设计

## 定位

发行面 builtin-optional（默认 enabled=false，安装者显式开启）。定期（timer）判断本机 cored 是否落后远端 release，落后则走既有「构建→换装→READY→版本实证→失败回滚」升级通路；不落后直达收尾。

## Scheme 声明

- 对象：Workflow/global/cored-self-update；触发：timer（interval 1h，enabled 随对象 enabled 闸）+ 手动点火
- 相位链：Idle(check) → Analyzing(judge) → AwaitingApproval(approval-gate，可选) → Executing(upgrade) → Verifying(verify) → Reporting
- 判定节点：nodeExecute（NodeExecuteOps/global/core-development-judge builtin——choices=[upgrade, current]）
- 升级通路：复用 deploy-system 换装链（#372 agent-release 同款：构建→md5 对比→换装→重启→健康闸→版本实证→失败回滚旧 bin）
- 凭据：全部走声明面（Provider/secretRef），零 env 直读

## 验收口径

- 升级成功=/v1/version 与远端基线一致 + 健康闸 READY；失败=回滚旧版本并留痕；不落后=Reporting 直接收敛，零动作。
