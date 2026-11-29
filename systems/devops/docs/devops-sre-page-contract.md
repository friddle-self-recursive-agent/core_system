---
name: devops-sre-page-contract
docType: CodeDesign
scope: devops
labels: {domain: devops, surface: console, audit: 20261129}
ownerRefs: [{kind: ServiceDesc, name: devops}]
tags: [domain:devops, surface:sre-page, scope:devops]
---
# CodeDesign — devops-sre 页面契约（阶段 4/5 前端声明与读面）

> 权威：[devops-service-design.md](devops-service-design.md) §4（四区 / scope=devops metrics / k8s phase 直读）；指标词形与阈值见 [metrics.md](metrics.md) 与 [sre-metrics.md](sre-metrics.md)；页面声明见 [../system.yaml](../system.yaml) `spec.pages[0]`。本文只固化前端模块、读面与空态契约，不新建执行机制、不改全局 scheme。

## modules

| 文件（W/web） | 角色 | 主要导出 |
|---|---|---|
| `src/screens/devops-sre-status.js` | 阶段 5：声明 + 读面纯函数 | `DEV_SCOPE`、`SRE_ROUTE`、`PAGE_DECL`、`K8S_PHASES`、`SRE_METRICS`、`k8sPhaseOf`、`metricsListUrl`、`metricsQueryUrl`、`normalizeMetricsList`、`normalizeQueryResult`、`phaseOfQueryResult`、`buildSreViewModel` |
| `src/screens/devops-sre.js` | 阶段 4：四区页面壳 + 注水 | `renderSreHtml`、`sreShellHtml`、`overviewZoneHtml`、`runtimeZoneHtml`、`abnormalZoneHtml`、`resourceZoneHtml`、`render` |
| `test/devops-sre-status.test.mjs` | 纯函数测试（7 例） | 声明/相位/读地址/归一/视图模型 |
| `test/devops-sre.test.mjs` | 渲染 HTML 断言（7 例） | 四区顺序/相位/诚实空态/失败/转义/reason |

两文件均为独占新文件（`devops-sre*` 前缀）；零 DOM 依赖的纯函数供 Node 单测直测。`render` 沿用既有屏惯例：`location.hash` 作注水戳，单项请求独立兜底，失败不拖垮其他区。

## 页面声明（与 system.yaml 逐字对齐，本轮不改 system.yaml）

| 字段 | 值 | 来源 |
|---|---|---|
| `id` | `devops-sre` | `system.yaml:26`（已声明，本轮未改） |
| `kind` | `native` | 同上（控制台原生区渲染，非独立 URL 插件） |
| `section` | `devops` | 同上 |
| `title` | `SRE 服务监控` | 同上 |
| `selfControlled` | `true` | 同上（页面内容/版本/下线由 devops 系统自控） |
| `defaultOn` | `true` | 同上（安装 `builtin-deploy-service` 默认开启、可关） |
| 挂载闸 | `page-mount` / `BIZ-WF-3` | `common_bussiness_system/specs/plugin-pages.md` §1、`permissions.md` §1 |

前端 `PAGE_DECL` 复述上述词形供测试锚定；`SRE_ROUTE = 'devops-sre'` 仅作路由注册 notes 的常量，不自行改 `main.js`。

## 四区与指标绑定

| 区（`data-sre-zone`） | 指标（六个 query key，与 `system.yaml:17` 一字不差） | 默认聚合 |
|---|---|---|
| `overview` 运行状态总览 | `service-up`、`service-status` | `last` |
| `runtime` | `service-runtime` | `last` |
| `abnormal` 异常告警 | `service-abnormal` | `count` |
| `resource` 资源占用 | `service-cpu`、`service-memory` | `avg` |

- 聚合只需 `count/sum/avg/max/min/last` 声明面内词形（`W/internal/metricsinfo/metricsinfo.go`）；`window` 缺省空=跨窗口全量（后端查询语义），不编造窗口标签；生产者声明后再透传。
- 六项按 `service-abnormal.reason` 闭集展示 reason 徽标（见 [metrics.md](metrics.md) §thresholds 2），有样本且带 reason 才显示；本轮不在前端重做阈值判定。

## 读面契约

| 地址 | 参数 | 成功载荷 | 失败/空缺 |
|---|---|---|---|
| `GET /v1/metrics` | `scope=devops`（声明归属；当前端点不解析该参） | `{metrics:[{name, samples}], total}` | 非 2xx → `error` 态，不伪装成空清单 |
| `GET /v1/metrics/query` | `metric`（必填）、`agg`（必填）、`window?`、`scope=devops` | `{metric, window, agg, value}` | 404/无投影 → `empty`（无值，不补零）；其他非 2xx → `error`；400 缺参不生成（本模块总是带全参） |

- URL 由 `metricsListUrl()` / `metricsQueryUrl(spec)` 生成，`scope` 恒带 `devops`，指标名经 `URLSearchParams` 编码。
- `normalizeQueryResult` 把「数值 0」判为真实样本（`ok`），把「404 / value 缺省 / 非数值」判为 `empty`——零值与无数据分立。
- `normalizeMetricsList` 把 `{"metrics":[],"total":0}` 判为 `ok` 零项（数据面当前为空是事实，不是故障）；清单失败另记 `error`，不污染六项查询。

## 相位直读（不另造状态机）

- `service-status` 的权威值是 [metrics.md](metrics.md) §thresholds 1 定义的 `phase` label；页面只读原始 `Running/Pending/Failed/Unknown` 四值（`k8sPhaseOf` 严格白名单，大小写/中文/数字一律不转换）。
- 查询返回的数值投影（0/1/2/3）**不是**相位：页面显示上报值并注明「上报值不是运行相位」，绝不反推成 `Running`。
- 颜色（`ok/warn/esc/mute`）只作展示区分，不改变原值、不新增第五态，也不与 `ServiceInstance.status.phase`（InSync/Drifting/…）混用。

## 挂载闸（只声明，不造审批）

- 页面首次挂载与每次版本变更走 `page-mount` 人审闸（BIZ-WF-3）：`system.yaml.pages` 声明进业务控制台发现区 → 人审 → 挂载 → 对账；`defaultOn: true` 只表示安装后默认开启页面导入，**不等于跳过挂载闸**。
- 本页只读，不提供批准/驳回控件，不发布 `ApprovalGranted/ApprovalRejected`，不自建审批节点；复用 `scheme.yaml` 既有 `approvalGate` adapter 与 `core-system-developer-loop.yaml` 的 `approval-gate`。
- 页面脚注显式声明「页面挂载需人工审核（首次挂载与版本变更）；本页只读，不提供审批操作。」——闸位对读者可见，但不把机制细节塞进屏头副标题。

## 空态与失败（诚实）

- 无样本：每项显示「暂无样本 · 没有数据不代表正常。」；总览显示「暂无运行相位 · 没有数据不代表运行中。」；异常区显示「没有异常样本不代表没有异常。」
- 读数失败：显示 `读取失败 HTTP <status>` 与错误文本，失败态不显示成正常/空；`Promise.all` 前每项请求各自 `catch`，单项失败不影响其他区。
- 首屏为骨架（`skeletonRows`），不先填假数据；`hash` 戳变化即丢弃在途结果，避免串屏。

## 路由注册 notes（交主 agent；W/web/src/main.js 被占用，本轮未改）

需主 agent 或被授权 agent 在 `W/web/src/main.js` 补四处（本文件不改）：

1. `import * as devopsSre from './screens/devops-sre.js';`
2. 路由 `router.route('devops-sre', screenOf(devopsSre.render))`（与 `PAGE_DECL.id` / `SRE_ROUTE` 同名）。
3. `NAV_TREE` 增加入口（建议「系统底层」子组：['devops-sre', 'SRE 监控', '◉']），`devops` profile 默认可见。
4. `crumbLabel` / `paintNav` 映射补 `devops-sre`（面包屑显示 `PAGE_DECL.title`，导航高亮同 route）。

另外两项交主 agent：`W/web/src/core/{i18n-en.js,locales/}`（被占用）补本文新增中文键的英译，缺失时按既有 i18n 语义回退中文（诚实降级）；`D/systems/devops/system.yaml` 的 `docs:` 段如需纳入 DocIndex 可追加 `docs/devops-sre-page-contract.md`（本轮未获授权修改）。

## 验收

- `cd W/web && npm test`：新增 14 例通过，原有测试不回归（含 `ux-jargon-lint` / `ux-language` 源码扫描；全量 260 例通过）。
- 上屏事实：四区齐备且顺序固定；相位只显示 k8s 四值；空数据/失败态均有诚实注记；页面无审批动作。
- 未做（依赖占用区）：真实样本生产（W/internal 占用）、`/v1/metrics` 的 scope 过滤确认、路由注册与 EN 词典——见上节 notes，已按约定只写 notes 不自行修改。
