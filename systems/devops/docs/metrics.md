---
name: devops-metrics
docType: Metrics
scope: devops
labels: {domain: devops, aspect: metrics, audit: 20261129}
ownerRefs: [{kind: ServiceDesc, name: devops}]
---
# devops 域 MetricsInfo 契约（SRE 数据面声明）

> 权威：[devops-service-design.md](devops-service-design.md) §4 / `core/scheme.yaml` 的 `ServiceInstance.fields.metricsInfo` adapter / `eventTypes.Escalate.dedup`。
> 本文件是**声明侧契约**：只定义 scope=devops 的 MetricsInfo 对象与判定词形；数据面装配在 W/internal（占用区），由主 agent 后续落点（见 §装配落点 notes），本文件不改任何 Go/web 代码。

## indicators

### 1. MetricsInfo 对象（单对象，六项 query）

scope=devops 建**一个** MetricsInfo 对象，字段格式严格对齐 `scheme.yaml` 的 `ServiceInstance.fields.metricsInfo: "{store: ref, queries: map}"`，并与 I 仓已导入样例同形（`instance.yaml:24` / `examples/developer-system/instances/ci/instance.yaml:13`：`store: tsdb/prometheus-main` + `queries: {<name>: <expr>}`）：

```yaml
metricsInfo:
  store: tsdb/prometheus-main   # 与 I 仓既有实例样例同 ref；读面=/v1/metrics、/v1/metrics/query
  queries:
    service-up:      'max(devops_service_up{scope="devops"})'
    service-status:  'max(devops_service_status{scope="devops"})'
    service-runtime: 'time() - min(devops_service_start_time_seconds{scope="devops"})'
    service-cpu:     'sum(rate(container_cpu_usage_seconds_total{scope="devops"}[5m]))'
    service-memory:  'sum(container_memory_working_set_bytes{scope="devops"})'
    service-abnormal: 'sum(devops_service_abnormal{scope="devops"})'
```

- query key 与 `systems/devops/system.yaml:17` 的 `spec.concepts.metrics` 六项**一字不差**（`service-up` / `service-status` / `service-runtime` / `service-cpu` / `service-memory` / `service-abnormal`）；设计文档 §4 的短写 `status/runtime/cpu/memory/abnormal` 是这六个 key 的简写，非另一套词表。
- 样本标签集（六项共有）：`scope="devops"`（恒值）、`service`（`<namespace>/<name>`）、`namespace`、`pod`；仅 `service-abnormal` 额外带 `reason`（见 §thresholds 闭集）。
- 数据本体不落文档：原始序列在 store，`metricsInfo` 只存查询入口声明（concepts/serviceinstance.md §3 规则 3）。

### 2. 六项指标逐项定义

| key | 名称 | SRE 区 | 类型/单位 | 采集源（connector op 语义） | 值语义 |
|---|---|---|---|---|---|
| `service-up` | 服务存活 | 运行状态 | gauge 0/1 | k8s deployment readiness / pod Ready | 1=存活，0=不存活（宽限内 0 不判异常） |
| `service-status` | 运行状态 | 运行状态 | gauge + `phase` label | k8s pod `.status.phase` | 权威值=`phase` label（四相位）；数值 0/1/2/3 仅作图与阈值投影，见下表 |
| `service-runtime` | 运行时长 | runtime | gauge 秒 | pod `.status.startTime` | `time() - start_time_seconds`；宽限锚另见 §#90 |
| `service-cpu` | CPU 占用 | 资源占用 | gauge 核 | k8s metrics-server `container_cpu_usage_seconds_total` | 5m rate 求和，单位核 |
| `service-memory` | 内存占用 | 资源占用 | gauge 字节 | k8s metrics-server `container_memory_working_set_bytes` | working set 求和，单位 byte |
| `service-abnormal` | 异常告警 | 异常告警 | gauge 0/1 + `reason` label | 阈值桥/判定结果投影 | 1=当前异常，`reason` 取闭集；0=健康 |

四区映射：运行状态=`service-up`+`service-status`；runtime=`service-runtime`；资源占用=`service-cpu`+`service-memory`；异常告警=`service-abnormal`。

## thresholds

### 1. status 取 k8s phase 的映射规则

**Status 直接取 k8s phase（Running/Pending/Failed/Unknown），不另造状态机**（设计文档 §4）。映射表：

| k8s `.status.phase` | `service-status` 的 `phase` label | 数值投影 | 判异常 | 说明 |
|---|---|---|---|---|
| `Running` | `Running` | 0 | 否 | 仍由 `service-up`/`service-runtime` 交叉确认；phase 本身不判异常 |
| `Pending` | `Pending` | 1 | 宽限期内否；超时是 | 见 §#90；超时 reason=`session-not-started-after-grace` |
| `Failed` | `Failed` | 2 | 是 | reason=`phase-failed` |
| `Unknown` | `Unknown` | 3 | 是 | reason=`phase-unknown` |
| 无 pod / 无 deployment（取不到 phase） | `Pending`（缺省），超时转 `Unknown` | 1 → 3 | 宽限期内否；超时是 | 不新增第五个 phase；只复用既有四值 |

- 数值投影（0/1/2/3）只服务于 PromQL 数值比较与阈值桥；**权威字段是 `phase` label**，页面与 judge 读 label 不读 code。
- phase 变化不改 `system.yaml` 的 Status 词表（InSync/Drifting/… 属 ServiceInstance 收敛态，与 k8s phase 是两层，不混用）。

### 2. 异常告警 reason 词形（闭集）

`service-abnormal` 的 `reason` label 与 Escalate 的 `<reason>` **共用同一闭集**，词形为 kebab-case 小写、无空格、跨 run 稳定（与 I 仓既有 `bootstrap-not-run` / `workservice-skeleton-only` 同词形）：

| reason | 触发条件 | 关联指标 | Escalate dedup key |
|---|---|---|---|
| `phase-failed` | phase=Failed | service-status | `builtin-devops-core:phase-failed` |
| `phase-unknown` | phase=Unknown | service-status | `builtin-devops-core:phase-unknown` |
| `service-down` | up=0 且已过 10min 宽限 | service-up | `builtin-devops-core:service-down` |
| `cpu-saturation` | cpu 5m rate 越限（阈值见下表） | service-cpu | `builtin-devops-core:cpu-saturation` |
| `memory-saturation` | memory working set 越限 | service-memory | `builtin-devops-core:memory-saturation` |
| `session-not-started-after-grace` | cored ready 后 10min 未拉起 session | service-runtime / service-status | `builtin-devops-core:session-not-started-after-grace` |
| `runtime-stale` | runtime 时间戳陈旧（心跳断） | service-runtime | `builtin-devops-core:runtime-stale` |

阈值桥判定谓词（声明面，不写进数据载荷）：

| 指标 | 阈值 | 窗口 | reason |
|---|---|---|---|
| service-up | `== 0` 且过宽限 | 10m | `service-down` |
| service-status | `phase ∈ {Failed, Unknown}` | 即时 | `phase-failed` / `phase-unknown` |
| service-cpu | `> 0.85`（核配额比） | 5m | `cpu-saturation` |
| service-memory | `> 0.90`（limit 比） | 5m | `memory-saturation` |
| service-runtime | `> 600s` 且 session 未拉起 | 10m | `session-not-started-after-grace` |
| service-runtime | 心跳陈旧 `> 120s` | 2m | `runtime-stale` |
| service-abnormal | `== 1` | 即时 | `reason` label 原值透传，不二次改写 |

### 3. 与 #88 dedup 稳定键的对齐

- `Escalate` dedup 契约=`"<workflow>:<reason>"`（`scheme.yaml eventTypes.Escalate.dedup`；设计文档所标行号以类型名为准，并发改动会漂移）：workflow 固定 `builtin-devops-core`，reason 取 §2 闭集词形 → 例 `builtin-devops-core:phase-failed`。
- **同因刷新不新建**：dedup 命中时只刷新既有 run 的 payload（把新 run 号追加进 payload 列表），不新建 run——解 #88 的「同因反复新建 run」；run 号进 payload 列表是本契约的稳定行为。
- 分层去重：`MetricThreshold` dedup=`<metric>:<window>`（`scheme.yaml eventTypes.MetricThreshold.dedup`，设计文档所标行号以类型名为准；同指标同窗口聚合防风暴）在数据面→信号面桥上先聚合；升级到 `Escalate` 再按 `<workflow>:<reason>` 聚合。两层不互相替代：前者挡样本风暴，后者挡跨指标同因 run 风暴。
- 词形稳定性是 dedup 有效的前提：reason 词形一旦漂移，dedup key 就变，同因会新建 run——闭集只增不改（新增词形走本文档版本推进，不改既有词形）。

### 4. 与 #90 10min 宽限的对齐

- **时钟锚 T0 = cored ready（重启完成）时刻**，取自 sessionliveness / runtimestore 的 ready 事实，非 agent 自报、非 metrics 样本时间；与 #90/#82 batch 挂死根因（重启丢 service 会话 + 缺 lazy 恢复）同一时钟。
- `T0 ≤ t < T0+10min`：session 未拉起 → `service-status.phase=Pending`、`service-up=0` 均**不判异常**，不发 `service-abnormal`，不进 judge；避开正常拉起窗口，防与拉起动作冲突。
- `t ≥ T0+10min` 仍未拉起 → `service-abnormal=1` 且 `reason=session-not-started-after-grace` → judge 六重闸复核 → 走 A/B 分支；dedup 按 `<workflow>:<reason>`（§3）。
- 与 #88 同锚：dedup 刷新也以 T0 为周期起点；重启后新周期不继承旧周期的 dedup 命中，避免旧记录误伤新窗口（重启即新 T0）。
- 宽限只豁免「session 未拉起」这一类；`phase=Failed`/`phase=Unknown` 不受宽限豁免，即时判异常（避免把真故障藏进宽限期）。

## 装配落点 notes（交主 agent；本文件不执行）

以下均为 W/internal 占用区，本轮只列落点、不改代码：

1. `W/internal/metricsinfo/`：注册 scope=devops 的 MetricsInfo 对象（`store: tsdb/prometheus-main` + §indicators 六个 query），使 `/v1/metrics` 不再返回空 `{"metrics":[],"total":0}`；读面 `/v1/metrics/query` 按 query key 可查。
2. `W/internal/metricsrc/` + `W/internal/watchsrc/`：按 §indicators「采集源」列接入 k8s phase / readiness / startTime / metrics-server 采样，写 `scope=devops` 与 `service/namespace/pod` 标签；`service-status` 同时写 `phase` label 与数值投影。
3. `W/internal/eventbus/`（MetricThreshold 桥）：从 §thresholds 阈值表读谓词，dedup 按 `<metric>:<window>`；判定在服务侧完成，数据面只产样本不带判定。
4. `W/internal/patrol/` + `W/internal/workflow/`（builtin-devops-core judge）：读 `service-abnormal.reason` 闭集，按 `<workflow>:<reason>` 发 Escalate 并同因刷新 payload（#88）；10min 宽限锚取 cored ready（#90）。
5. `W/internal/scheme/`：若需把 `metricsInfo` adapter 的 `store` ref 解析到 devops scope，按 §indicators 的 ref 值绑定；不改 `core/scheme.yaml`（全局禁改）。
6. `W/internal/apiserver/`：确认 `/v1/metrics` 与 `/v1/metrics/query` 对 scope=devops 过滤生效。
7. `D/systems/devops/system.yaml`（本轮未获授权修改）：`docs:` 段需追加 `docs/metrics.md`，使本契约进入 DocIndex / Apply 范围。
8. `W/web/src/screens/` 下 devops SRE 页（G1/G6 占用区，仅 notes）：四区分别绑定 §indicators 六项 query key；页面 `defaultOn: true` 已在 `system.yaml:26` 声明。
