---
name: dev-page-contract
docType: CodeDesign
scope: builtin-developer-system
labels: {domain: dev, surface: console, audit: 20261130}
ownerRefs: [{kind: ServiceDesc, name: builtin-developer-system}]
tags: [domain:dev, surface:dev-page, scope:developer]
---
# CodeDesign — dev 工作台页面契约（#139：developer 域首屏 + scope 声明）

> 权威：[../system.yaml](../system.yaml) `spec.domains=[dev]` / `spec.pages[0]` / `spec.concepts.metrics`；
> 域模型=concepts/business-scope.md §2（devops 第四域之后的 dev 域）；形态对齐
> systems/devops/docs/devops-sre-page-contract.md（#116 样板）。本文只固化前端模块、
> 读面与空态契约，不新建执行机制、不改全局 scheme。

## modules

| 文件（W/web） | 角色 | 主要导出 |
|---|---|---|
| `src/screens/dev-status.js` | 声明 + 读面纯函数 | `DEV_SCOPE`、`DEV_ROUTE`、`PAGE_DECL`、`DEV_METRICS`、`metricsQueryUrl`、`metricsListUrl`、`normalizeMetricsList`、`normalizeQueryResult`、`gateReadOf`、`activeRunsOf`、`devSessionsOf`、`pendingDeliveriesOf`、`versionOf`、`buildDevViewModel` |
| `src/screens/dev-overview.js` | 四区页面壳 + 注水 | `renderDevHtml`、`devShellHtml`、`pipelineZoneHtml`、`buildZoneHtml`、`versionZoneHtml`、`deliverZoneHtml`、`render` |
| `test/issue139-dev.test.mjs` | 机械回归（9 例） | 接线/归一/判读/四区/空态/声明对账/EN 译 |

`main.js` 接线三处：`import * as devOverview`、`router.route(DEV_ROUTE, screenOf(devOverview.render))`、
`NAV_TREE` 增 `level: 'dev'`（与 devops 同级；`home: 'dev-overview'`）；品牌行工作台切换扩成
sys→devops→dev 三态轮转（`cc.level` 记忆同源）。

## 页面声明（与 system.yaml 逐字对齐）

| 字段 | 值 |
|---|---|
| `id` | `dev-overview` |
| `kind` | `native` |
| `section` | `dev` |
| `title` | `dev 工作台` |
| `selfControlled` | `true` |
| `defaultOn` | `true` |

## 四区与数据绑定（scope=developer）

| 区（`data-dev-zone`） | 数据源 | 缺席词形 |
|---|---|---|
| `pipeline` 开发流水线 | snapshot.runs（在途=非终态）/ snapshot.sessions（`/v1/sessions` 心跳行） | 「没有在途 run 或会话 · developer-loop 未在跑——零计数不代表流水线健康。」 |
| `build` build 闸 | `GET /v1/metrics/query`（build-gate.last=1 达标 / build-gate.fail=0 达标 / push-receipt.last=1 达标） | 「暂无样本」——零样本不冒充常绿 |
| `version` 产物版本 | `GET /v1/version`（#107 构建注入） | 「版本未注入」——不编造版本号 |
| `deliver` 待审交付 | snapshot.deliveries（status=accepted 未收尾行） | 「没有待审交付 · accepted 未收尾的交付为零——不代表交付闸无事发生。」 |

指标词形与阈值见 `spec.concepts.metrics`：`build-gate.last`（1=最近一次 build/vet/test 全绿）、
`build-gate.fail`（失败计数）、`push-receipt.last`（1=分支已 push origin）、
`delivery-verdict.last`（done=交付闸通过）。样本生产随开发者 loop 的 build/push/deliver
动作落数据面（declared-deferred：声明面在册、生产者在册动作接通前查询投影=诚实空态）。

## 读面契约

- URL 由 `metricsQueryUrl(spec)` / `metricsListUrl()` 生成，`scope` 恒带 `developer`；
  后端 `/v1/metrics*` 当前不解析 scope 参，前端仅声明归属，不假装后端已做域过滤。
- `normalizeQueryResult`：数值 0 是真实样本（ok）；404/无投影/非数值=empty；其他失败=error。
- `gateReadOf`：期望值命中=ok 徽标、不命中=warn 徽标——颜色只作展示区分，不改原值不造状态机。
- run/会话/交付/版本读数各自成态互不补值；首屏骨架先行（`skeletonRows`），hash 戳防串屏。

## 空态与失败（诚实，#138 口径）

- 零实现纪律文案上屏：空态词形直陈「零计数不代表健康/不代表无事发生」；失败态显示
  「读取失败 HTTP <status>」，不显示成正常；单项失败不拖垮其余三区。
- 本页只读，不提供批准/驳回控件，不自建审批节点（交付审批走既有审批中心）。

## 验收

- `cd W/web && npm test`：新增 issue139-dev 9 例通过，全量 571 例零回归。
- `#/dev-overview` 路由可达；顶栏 tabs 出现 dev 工作台，点击切换侧栏与页面；
  品牌行副标题三态轮转 sys→devops→dev。
- 上屏事实：四区齐备顺序固定；空数据/失败/未注入均有诚实注记；页面无审批动作。
