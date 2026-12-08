---
name: chrome-driverless-desc
docType: Desc
scope: chrome-driverless
ownerRefs: [{kind: ServiceDesc, name: chrome-driverless}]
---
# Desc — chrome-driverless

## overview

Python 单服务（main.py + cd_*.py 模块，每模块 ≤600 行），默认监听 9223。能力面：pw/*（Playwright 通道）、human/*（裸 Chromium 通道）、ai/*（LLM agent 任务）、audio/*（音频流）、stealth 审计、profile 管理、剪贴板互通、CDP 直连（外部脚本 connectOverCDP 共用同一浏览器）、Node.js job 脚本执行（pw/run_script）。Docker 化部署，profile 与登录态落 /app/data 持久卷。内网另有 NAS 容器化同名服务与本仓库代码同源。

## boundaries

**是**：浏览器自动化服务本体、其 API/控制台/agent 引擎、浏览器指纹与反检测能力。
**不是**：不负责 LLM 推理本身（外部 OpenAI 兼容端点）、不负责目标网站业务逻辑、不作为通用代理网关（代理仅浏览器出口用途）、不做 CI 构建。
