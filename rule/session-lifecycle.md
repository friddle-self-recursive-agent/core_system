# 会话生命周期与 chat 模式 — 概念定义（2026-12-09 定稿）

实例配置：core_system_instance runtime/chat-modes-instance.md；ChatMode scheme 化 PLAN=#443。

## 状态机（概念）
新建 → 活跃（话轮推进，steer/queue 两发送态，C-01）→ 挂起（等待用户输入/审批/登录 auth——OpenAILoginRequired 透出）→ 终态（归档 raw，session_raw_archive 落账）。
会话遇工具权限缺失：页面+会话明示「缺哪个工具、如何恢复」（R-UX-15 词形），禁止口头求助。

## 四模式（R-UX-16 扩展，权威定义源=core_design chat-modes 文档，#443 落地）
- M0 talk 裸对话 / M1 direct 直接对话+授权操作 / M2 task 提交任务 / M3 doc-edit 改文档（三段式为 M2/M3 内部形态）。
- 入口默认裸对话；**模式判定=agent 职责**（按话轮判，禁止入口预设硬路由）；adapter（#443）只按 scheme enable 集合裁剪路由域与差拨工具面。
- 凭据录入引导（#406）：M1 词形——对话内逐字录入→secretstore，零明文回显。

## 修改主通路（R-UX-4）
改文档=对话 → Draft → 审批 → fromDraft Apply；doc-edits 能力闸在 server 侧（capabilities.doc-edit，#443）。

## bug 会话处置（R-DOC-12 同源）
chat 各模式处理 bug 报告同样执行 R-DOC-12 文档先行顺序（[rule_doc.md](rule_doc.md) R-DOC-12——核对注记先于代码 commit）；规则原文随会话 prefix 注入（promptrule 单一真相源，R-SESSION-1 同款注入位）。
