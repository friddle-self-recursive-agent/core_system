---
name: verify-vlm-frontend
docType: Rule
scope: builtin-developer-system
ownerRefs: [{kind: ServiceDesc, name: builtin-developer-system}]
---
# Rule — verify 前端验证（截图 + VLM 视觉判定，R-VLM）

> 归属：builtin-developer-system 的 verify 相位规则。规则 ID 全局稳定、只增不改号。
> 配套文档：`verify-vlm-report.md`（验收报告/数据链词形）；workflow 模具：`core_system_instance/examples/workflows/verify-vlm-frontend.yaml`（复用既有 `verify` 相位 + `report-archive` 通道）。
> 规则挂在 verify 相位（connectops-code-audit / developer-system Agent 验收 session，op=acceptance），**不是**新增旁路审核通路：判定失败即 verify gate 不通过，走既有 `onFail: retry-develop` 回 #39 修复回路。

## R-VLM-1 前端改动判别：命中即强制，纯后端豁免

1. verify 阶段先按本次改动面判别是否前端改动。命中下列任一路径/词形即判为**前端改动**，R-VLM-2/3/4/5 全部强制：
   - `web/src/**`（W/web 前端源码，含 screens / styles / core / test 对应实现面）；
   - `core_system/web/**`（console/web 交付面上的前端资源）；
   - UI 词形、文案、布局、样式、路由文件（如 `*.js`/`*.css`/`*.json` 中界面字符串与布局声明）——**只改文案/词形也算命中**。
2. 纯后端/引擎改动（仅 `internal/**`、`cmd/**`、`rule/**`、`scheme.yaml` 等且改动面不涉及界面）**不强制截图/VLM**，避免无谓开销；判别依据写进验收报告的「改动清单」，不得凭口头声明豁免。
3. 混合改动（前后端同时命中）按前端改动处理；判别有疑义时按「命中」处理（宁可多验，不可漏验）。
4. 不得以「单测绿/lint 绿」替代本组规则——代码层通过不代表界面上真实生效。

## R-VLM-2 起渲染面 → 截图（真实证据）

1. 先起真实渲染面（console/dev server 起来并加载到目标屏），再对**每个被改动的可视屏**截图；只截源码/终端文本不算。
2. 截图走部署侧既有 chrome-driverless 通道：`127.0.0.1:9223` MCP 截图接口（headed chrome，保留登录态；fullPage / waitMs 按需）。截图失败=证据缺失，**不得**用「预计效果」或旧截图冒充。
3. 每张截图证据至少含：目标 URL/路由、窗口或 fullPage 尺寸、截图引用（文件/附件定位）、采集时间、对应的改动条目 id。证据进验收报告，报告只引用真实截图。
4. 需要登录/交互后才可见的改动（审批、会话、弹层等），先完成必要交互再截；截图应能看到判定对象本身，而非空白或加载中态。

## R-VLM-3 VLM 判定生效性：逐条 ok|fail，fail 即 verify 不通过

1. 截图交视觉模型（VLM）判定「改动是否**真实生效**」：逐条对照改动意图给出 `ok|fail` 结论 + 理由 + 证据（哪张截图/哪个区域证明了什么）。示例：布局对齐=截图里 dock 与转录列同轴；文案修复=截图里不再出现实现腔词。
2. 判定必须与 R-VLM-1 的改动条目一一对应；缺项、只给总评不给逐条结论、只贴截图不给判定，均视为 verify 条件失败。
3. 任一 `required` 条件判 `fail` ⇒ verify gate `OK=false` ⇒ 走既有 `onFail: retry-develop`，不得直接 advance 到发版/回评相位。
4. VLM 不可用/调用失败同样是 verify 未通过（显式失败，规则 18「不得默认通过」）；重试或降级须如实记入报告，不得静默跳过。

## R-VLM-4 验收报告 = 运行时临时文档（不入核心循环）

1. 每次前端验证产出验收报告文档 `AcceptanceDoc`（词形与字段见 `verify-vlm-report.md`）：改动清单 / 每屏截图引用 / VLM 逐条判定（`ok|fail` + 理由）/ verify 汇总。
2. 性质=**运行时临时文档**：`{name: AcceptanceDoc, mandatory: optional, category: runtime, exportDefault: false, writers: [agent], appliesTo: ServiceInstance, admission: normal}`（对照 DocumentDiff/WorkflowPlan 同款 runtime 族）。
   - 不进 doc-apply 入口、不进 `PlanDoc`/`ImplDoc` 那套 apply 循环、不占 mandatory docTypes、不触发发布导出链（默认不导出）。
   - 只在 verify/report-archive 相位由 agent 写入，同名幂等（`acceptance-run<N>`）；run 终态归档后按保留策略清理（默认 14 天供回溯，GC 面后续定）。
<<<<<<< HEAD
3. 落地状态：`AcceptanceDoc` kind 已在 `D/core/scheme.yaml` 注册（kinds 注册表 + docTypes runtime 行——2026-12-07 issue #324 批随 scheme 修订统一落位）；未注册前后端 GET 面按 scheme 查不到该 kind——不得假装已生效（本条为历史注记留痕）。
=======
3. 落地状态：`AcceptanceDoc` kind 的 scheme 注册随 scheme.yaml 修订统一落库；注册前（未注册前后端 GET 面按 scheme 查不到该 kind——不得假装已生效）。
>>>>>>> origin/docs/memory-insertion-334-335

## R-VLM-5 run 卡可点：反馈/终态相位显示「验收报告」

1. verify agent 写 `AcceptanceDoc`（labels: `core/origin: workflow-engine`、`run: <N>`，name=`acceptance-run<N>`，scope=global）；run 卡在 Feedback/终态相位显示「验收报告」链接。
2. 数据链：run 号 → 既有对象查询面（`GET /v1/objects/AcceptanceDoc?scope=global` 列键 → `GET /v1/objects/AcceptanceDoc/acceptance-run<N>?scope=global` 取正文）→ 校验 labels 匹配 run → 深链 `#/doc/AcceptanceDoc/global/acceptance-run<N>` 打开 doc 渲染视图（markdown + 截图内嵌）。
3. 未生成/查询失败/标签不匹配=显式「验收报告未生成（不可读）」，**不伪造链接**、不用别的 run 的文档顶替；点击必须落到该 run 自己的报告。
4. 链接渲染接线属 web 屏实现面；数据面契约由 `web/test/w4vlm_*.mjs` 机械锚定，接线按本节词形落地。
## R-VLM-6 报告图片必须可见（不落地=verify 失败）

验收报告里的截图证据必须达到「打开报告即能看到图」：①截图以附件/引用形态写入报告对象（AcceptanceDoc/VerifyReport），前端详情页直接渲染图片本体（非纯路径文本、非 base64 裸串）；②每张图带 changeId 对照，逐条判定可点图回看；③报告对象引用的截图文件缺失或不可渲染=verify 条件失败，不得只写「已截图存于 <路径>」。

