---
name: chrome-driverless-goal
docType: Goal
scope: chrome-driverless
ownerRefs: [{kind: ServiceDesc, name: chrome-driverless}]
---
# Goal — chrome-driverless

## intent

AI 浏览器控制台：一个持久化、有头、真实 Chrome 引擎的浏览器服务，人机共用同一长驻浏览器实例。通过 MCP 风格 HTTP API（导航/截图/点击/输入/按键/评估 JS/标签页/多 profile/代理开关/鼠标滚动原语）驱动浏览器，内置 Web 控制台（分层实时视口、触控板式指针、元素拾取、内建 DevTools）；支持 AI agent 任务模式（DOM 蒸馏为编号元素，LLM 以索引动作驱动并自纠错，兼容 OpenAI 协议端点）、拟人输入（轨迹/节奏可复现种子）、指纹 profile 与反检测审计、登录态持久化（auth.json 导出复用）、环境变量驱动的自动登录（凭据不进代码）。

## acceptance

- A1. API 驱动：HTTP API 可完成导航/截图/交互/取值全链路，会话与 profile 状态可持久化并在重启后保留。
- A2. 人机共用：控制台人工操作与 API/agent 操作作用于同一浏览器实例，互见状态。
- A3. AI 任务：给定自然语言任务，agent 模式可在真实页面执行并以执行反馈自纠错。
- A4. 反检测：指纹 profile 自洽（UA/platform/sec-ch-ua 一致），stealth 审计一键出报告；挑战页可用 human 模式（裸 Chromium、无自动化痕迹）通过。
- A5. 红线：登录凭据只经环境变量/secret 引用注入，零明文入仓与日志。
