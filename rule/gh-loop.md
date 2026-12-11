# GH Issue 循环 — 接口定义（概念层，2026-12-09 定稿）

实现仓：connectops-gh（issue 族 op + gh-watch 桥）；运行手册：core_system_instance runtime/gh-loop-ops.md（互指）。

## Interface/builtin/connector/gh-issue
- ops：issue-list / issue-get / issue-create / issue-comment（+ release 族：repo-push 判据另见 #222）
- 事件：GhIssueEvent（dedupKey=`gh-issue:<repo>:<num>`，needs-triage 触发），经 POST /v1/events 进总线；引擎零 gh 硬编码。

## 循环闭环（概念）
issue open → trigger tick 领单 → agent 判定（fix/defer/bind）→ 修复链（写码→verify→repo-push→merge）→ issue 回评+关闭。零 commit 链留 [zero-commit-gap] 不发版（#222 判据）。

## bug 处置纪律（2026-12-09 用户令，与 skill:bug-gh-policy 同源）
- 一切 bug 默认提 issue 交本循环；唯一例外=影响 workflow 自主迭代收敛的 bug（直接授权修复）。
- **文档先行**：发现 bug 先查设计文档/规则是否有问题——或修正或补充，文档过关后再改代码。完整顺序与留痕口径=**[R-DOC-12](rule_doc.md#r-doc-12-bug-处置文档先行2026-12-09-用户令)**（本节只留指针，单一权威在 rule_doc）——batch-judge 判定与修复链按 R-DOC-12 执行：核对注记先于代码 commit，提单描述带「设计文档核对结果」。
