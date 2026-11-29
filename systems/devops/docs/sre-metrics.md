---
name: devops-sre-metrics
docType: Metrics
scope: devops
ownerRefs: [{kind: ServiceDesc, name: devops}]
---
# Metrics — devops-sre 六指标与四区页面契约

> 数据契约权威=[devops-service-design.md](devops-service-design.md) §4；ServiceDesc 声明见 [../system.yaml](../system.yaml)；验收判据见 [../goal.md](../goal.md) A3/A6。本页只固化机读词形与映射，不新建执行机制。

## indicators

| 指标（scheme 词形） | 设计 §4 词形 | 页面区 | 取值/来源 | 判定语义 |
|---|---|---|---|---|
| `service-up` | `service-up` | 运行状态 | 服务实例 up 探针 / MetricsInfo | 拉起是否成功（B 路 up→watch 的输入） |
| `service-status` | `status` | 运行状态 | k8s phase（`Running/Pending/Failed/Unknown`） | **直接取 k8s phase，不另造状态机** |
| `service-runtime` | `runtime` | runtime | 运行时长/容器状态（MetricsInfo） | 会话/进程存续时长，配合 10min 宽限判据 |
| `service-cpu` | `cpu` | 资源占用 | cgroup/namespace CPU（MetricsInfo） | 资源阈值告警的输入 |
| `service-memory` | `memory` | 资源占用 | cgroup/namespace Memory（MetricsInfo） | 资源阈值告警的输入 |
| `service-abnormal` | `abnormal` | 异常告警 | 异常计数/告警聚合（MetricsInfo） | `MetricThreshold` / `ServiceAbnormal` 事件源，进 agent-judge |

- 六项同属 `scope: devops`，落 `MetricsInfo`（`core/scheme.yaml:78`：`{store: ref, queries: map}`）；数据面 `/v1/metrics`、`/v1/metrics/query` 已就位，当前为空（`{"metrics":[],"total":0}`），建 MetricsInfo 对象即可，零新机制。
- 页面 `devops-sre`：`kind: native`、`selfControlled: true`、`defaultOn: true`（安装 `builtin-deploy-service` 默认开启、可关）；四区 = 运行状态 / runtime / 异常告警 / 资源占用，与上表一一映射。
- `ServiceMetric` 为六指标的 kind 词形；`ServiceStatus` 为 k8s phase 的只读投影，二者均不入 `BusinessMetrics`（避免双源）。

## thresholds

| 阈值/规则 | 档位 | 触发 | 说明 |
|---|---|---|---|
| 10min 宽限 | 缺省 10min，可配 | cored ready 起算，session 未拉起不判异常 | 避开正常拉起、防与重启波冲突（设计 §3）；与 #90/#82 同一时钟 |
| watch 三连判 | 连续 3 次全 ok → finish | 任一不 ok | 回灌 agent-judge 六重闸复核，形成 `judge→up→watch→judge` 闭环 |
| judge 回灌上限 | N 轮（缺省 3），可配 | 达 N 仍不 ok | Escalate；history 去重锚防环，`maxParallel`/`order` 控交叉 |
| dedup 键 | `<workflow>:<reason>`（scheme.yaml:418） | 同因重复事件 | 刷新不新建；run 号进 payload 列表 |
| CPU / Memory | 由 MetricsInfo queries 声明（本层不定死数值） | 超阈 → `MetricThreshold` | 阈值数值属实例/运行档，本层只声明指标与入口 |
| abnormal | 非零即告警 | `ServiceAbnormal` / `MetricThreshold` | 进 `inspection-hang`(scope=devops) → agent-judge |

## acceptance（数据面判据）

- M1. `/v1/metrics` 返回六项指标对象（非空 `total`），每项可指认 `scope=devops` 与 `ServiceMetric` kind。
- M2. `devops-sre` 四区各自至少绑定一项上表指标，且 `Status` 显示 k8s phase 原值，无自定义状态机枚举。
- M3. 10min 宽限内不产生 `ServiceAbnormal` 判定；超时未拉起才进 judge；dedup 命中 `<workflow>:<reason>` 时不新建对象。
- M4. CPU/Memory/abnormal 超阈可触发对应 Event，事件链留痕可查（对应 goal.md A4/A5/A8）。
