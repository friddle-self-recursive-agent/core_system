---
name: builtin-deploy-system-deploy-design
docType: DeployDesign
scope: builtin
labels: {domain: platform, aspect: deploy}
ownerRefs: [{kind: ServiceDesc, name: builtin-deploy-system}]
---
# DeployDesign — builtin-deploy-system 部署渠道声明（2026-11-29 补齐）

> 权威链：`goal.md` A1–A4（询问留痕/幂等/三段 undo/纳管登记）→ `desc.md`（本机执行器，非通用远程部署）→
> `system.yaml`（connectors=[dsh,gitfs]、install-workflow）→ I `impl/deploy-system.md` §5/§7。
>
> 这份文档只声明**渠道类型与 op 契约**，不含任何具体机器/集群/凭据绑定值——
> 依 2026-11-27 用户裁定「builtin deploy 就是本地启动，本体零部署锚点」，
> 具体绑定值属于部署侧实例仓（私域）。渠道可换=改 Ref 指向，不改业务声明。

## envs

四类渠道词表（泛化机制；声明面统一为「service + op + ConnectorOps Ref」，workflow 节点不写作业正文）：

| 渠道类 | 载体（泛化） | 执行 ConnectorOps op | 健康/版本 op（内置缺省） | 适用业务形态 |
|---|---|---|---|---|
| `local` | 本机 exec-local（builtin 缺省） | `deploy` / `restart`（I `examples/deploy-system/system.yaml` 作业面） | `healthprobe` / `version`（`connectors/deployhealth`） | 本机服务 |
| `kube` | 承载业务的集群（受限部署 SA） | get/patch deployment、rollout-status、pod-logs、events-watch | `healthprobe`（rollout-status 判据）+ `version`（image tag 回读） | 集群上的业务 |
| `ssh-host` | 入口宿主 SSH | docker ps/inspect/restart、compose up（比较后写） | `healthprobe`（容器健康命令）+ `version`（容器 image 回读） | 宿主 docker 基础设施类业务 |
| `scm-ci` | 既有 SCM/CI（只读 + 回写） | build-status 回写、gate-status 抽查、产物登记 | `healthprobe`（gate-status 判据）+ `version`（release tag 回读） | 已有 buildspec 的业务 |

```yaml
# 声明形状（值由部署侧绑定；builtin 只固定 op 词形与判据回路，不固定目标）
envs:
  - name: local
    default: true
    connector: dsh                 # 命令白名单 + ApprovalNeeded 人审闸（W connectors/dsh）
    probeConnector: deploy-healthprobe
    ops: [deploy, restart, healthprobe, version]
  - name: kube
    connectorRef: <部署侧 ConnectorOps Ref>
    probeConnector: deploy-healthprobe
    ops: [deploy, healthprobe, version]
    constraints: [受限 SA 无 create/delete, server-side dryRun 后写, 分批 + 健康门槛]
  - name: ssh-host
    connectorRef: <部署侧 ConnectorOps Ref>
    probeConnector: deploy-healthprobe
    ops: [restart, healthprobe, version]
    constraints: [每业务声明容器名 + 健康命令, SSH 断链=Event(warn)]
  - name: scm-ci
    connectorRef: <部署侧 ConnectorOps Ref>
    probeConnector: deploy-healthprobe
    ops: [healthprobe, version]
    constraints: [只读 + 回写, 无破坏面]
```

跨渠道一致验收：各渠道健康判据不同 → 每业务自带判据声明（本文件 envs + 部署侧绑定值），
验收统一走 Verifying 相位读 `healthprobe.result.checks[]`，**不靠渠道内置"常绿"自证**。

## rollout

| 条款 | 声明 | 机读落点 |
|---|---|---|
| 安装幂等 | 同模板重装=no-op（先 get 后 apply；版本命令回读一致即跳过换装） | `version` op + 部署侧去抖 |
| 失败回滚 | 镜像/配置/服务三段 undo；不可回滚项事前人审，不尝试回滚 | `rollback: {policy: auto\|ask, type: code\|irreversible, description}`（I `examples/deploy-system/system.yaml` 作业面 / W `internal/repository/h5_lint.go` 闸） |
| 健康门槛 | deploy/restart 后必须跑 `healthprobe`，任一 check `ok:false`=结论 `[decision:blocked]` | W `connectors/deployhealth`（`healthprobe` op） |
| 版本可见 | 部署结论必须携带回读版本，缺席=显式缺口不冒充 | W `connectors/deployhealth`（`version` op） |
| 询问留痕 | 白名单外命令 / TemplateFound→安装前询问，均产 ApprovalNeeded 且获确认才执行；与 issue#98 fork-bind 询问同族 | W `connectors/dsh`（ErrApprovalNeeded）+ 审批主干（见 I impl §8） |

```yaml
rollout:
  healthGate: {op: healthprobe, required: true, failDecision: blocked}
  versionGate: {op: version, required: true, missing: explicit-gap}
  idempotency: {op: version, compare: exact, hit: noop}
  askGate: {decision: ApprovalNeeded, sameFamilyAs: "issue#98 fork-bind ask"}
```
