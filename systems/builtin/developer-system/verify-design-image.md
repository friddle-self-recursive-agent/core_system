---
name: verify-design-image
title: 设计图像认证（设计图 vs 实拍逐屏比对，R-DIM）
status: 定稿
supersedes: []
---
# Rule — 设计图像认证（R-DIM）

>
> 再定位（2026-12-17 用户裁决）：本规则原是 `builtin-devops-core` 开发流程 `Certifying` 相位
> （节点 `image-certify`）的判定口径；该相位已删除（见 `workflow-design/global/builtin-devops-core.md`
> 变更段），chrome-driverless 截图通道转入**验收取证用**。本文件不再是独立相位的判定口径，
> 而是 `verify` 验收（改动真实性核对 / reality-check 条件）需要截图+VLM 比对取证时的
> **取证与比对口径**（R-DIM 判据本体不变）。`core-system-developer-loop` / `gh-issue-trigger`
> 引用开发流程后按 verify 验收条件继承本口径。
> 与 `verify-vlm-frontend.md`（R-VLM：改动**是否真实生效**）互补：
> **R-VLM 判「有没有变」，R-DIM 判「变得像不像设计图」**。两者都过，前端改动才算验收通过。

## R-DIM-1 认证对象=「改动屏 × 设计图」配对，不是整站巡检

1. 认证对象 = 本次改动命中的**每一屏**（route / 组件 / 弹层），不是全站截图。
   改动屏判别沿用 R-VLM-1 的前端改动清单。
2. 每一屏必须配对一张**设计图**（design image）：设计文档内嵌图、`DesignImage` 附件、
   或设计稿目录（`docs/**/design/`、`systems/**/img/`）里同名屏的图。
3. 配对不上设计图时，按 `onMissingDesignImage: exempt-with-trace` 显式豁免：
   **必须**在认证报告里写下「哪一屏、为什么没有设计图、以什么代替判据（文字描述/既有截图）」。
   静默跳过 = 认证失败（规则 18「不得默认通过」）。
4. 纯后端改动（`internal/**`、`cmd/**`、`scheme.yaml` 等，改动面不涉及界面）= 整条认证显式豁免并留痕，
   不得以「没改前端」为口头理由跳过记录。

## R-DIM-2 实拍证据必须真实（起渲染面 → 截图）

1. 先起真实渲染面（console / dev server 起来并加载到目标屏），再逐屏截图；
   源码、终端输出、mock 图都不算实拍。
2. 截图通道 = 部署侧既有 chrome-driverless（`127.0.0.1:9223`，headed，保留登录态，
   fullPage / waitMs 按需）。截图失败 = 证据缺失，**不得**用「预计效果」或旧截图冒充。
3. 每条实拍证据至少含：目标 URL/路由、窗口或 fullPage 尺寸、截图引用、采集时间、对应改动条目 id。
4. 需要交互才可见的改动（审批、会话、弹层）先完成必要交互再截；截图里要能看到判定对象本身，
   不是空白/加载中态。

## R-DIM-3 比对口径：逐屏、逐项、可指认

1. VLM 逐屏比对「设计图 → 实拍」，输出 `ok | fail` + 理由 + **可指认证据**：
   设计图的哪一块、实拍的哪一块、差在哪（间距/字号/颜色/层级/文案/缺失元素）。
2. 判定项至少覆盖：布局骨架、组件顺序、间距与对齐、字号层级、颜色/主题、文案、空态与错误态、
   是否出现实现腔词（R-UX 系列）。
3. 「看起来差不多」「整体符合设计」这类总评**不算**判定：缺逐项结论 = 认证失败。
4. 设计图与实拍尺寸/比例不一致时，按**同比例归一化后**比对，并在报告里写明归一化方式。

## R-DIM-4 认证报告 = VerifyDoc（运行时临时文档，不进核心循环）

1. 每次认证产出一份 `VerifyDoc`：`global/design-image-cert-run<N>`（同名幂等），正文含：
   改动清单 / 每屏设计图引用 / 每屏实拍引用 / 逐项判定（`ok|fail` + 理由）/ 汇总 / 豁免留痕。
2. 报告是 `category: runtime, exportDefault: false, writers: [agent]`，
   **不进** doc-apply 核心循环、不占 mandatory、不参与发布导出。
3. run 卡必须能点进该报告：run 号 → `GET /v1/objects/VerifyDoc/global/design-image-cert-run<N>`，
   深链 `#/doc/VerifyDoc/global/design-image-cert-run<N>`。链接点不开 = 实现缺陷。

## R-DIM-5 失败处理：不得默认通过、不得静默降级

1. 任一项 `fail` → 按 `verification.onFail: retry-develop` 回开发节点重修（验收 hard-gate 同路）。
2. VLM 不可用 / 模型缺 image 输入档 / 截图通道不可达 → **显式失败**（记明缺哪一环），
   不得降级成「人工看一眼」或直接放过；重试与降级都必须如实写进报告。
3. 连续 3 轮 `fail` 同一屏 = Escalate（`<workflow>:<reason>` 语义 dedup），不无限重试。

## R-DIM-6 能力前置（缺档即报缺口，不即兴接线）

1. 认证依赖两件事：渲染面截图通道（chrome-driverless）+ 具备 `image` 输入的模型档。
   Provider 若只配文本模型，认证节点必须以「能力缺失」显式失败，并把它作为**流程缺口**上报，
   不允许悄悄改成纯文字验收。
2. 能力补齐方式 = 改 Provider 配置（`models`/`modelTiers` 增 image 档），不是改代码分支。
