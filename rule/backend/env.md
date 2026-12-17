---
name: rule-env
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — env 与配置承载（后端）

> 2026-12-17 用户裁定（runGovernance env 兜底关闭实证后固化）。所属：[rule.md](../rule.md) 规则目录，后端分组。规则 ID 全局稳定，拆分不改号。

## R-ENV-1 没有 env 不读 env

<<<<<<< HEAD
**后端代码一律不读环境变量承载配置**；env 形态一律作废，不设「兼容窗口」「兜底降级」：
=======
**后端代码一律不读环境变量承载配置**；env 形态一律作废，不设「兼容窗口」「兜底降级」：
>>>>>>> origin/main

| 项 | 口径 |
|---|---|
| 读点 | 业务/行为代码零 `os.Getenv`/`LookupEnv` 配置读点（凭据与部署事实见 R-ENV-3 例外） |
<<<<<<< HEAD
| 迁移 | 既有 env 形态（如 `CORE_SYSTEM_RUN_SWEEP_APPLY`、`CORE_SYSTEM_INNER_JUDGE_TIMEOUT`）已全部迁入 scheme 声明面，代码侧读点删除（2026-12-17 批次：runGovernance/notifyfaces/approvaldiff/pageaudit/workflow debug 全量收口） |
=======
| 迁移 | 既有 env 形态（如 `CORE_SYSTEM_RUN_SWEEP_APPLY`、`CORE_SYSTEM_INNER_JUDGE_TIMEOUT`）已全部迁入 scheme 声明面，代码侧读点删除（2026-12-17 批次：runGovernance/notifyfaces/approvaldiff/pageaudit/workflow debug 全量收口） |
>>>>>>> origin/main
| 残缺 | 声明残缺=落缺省或 fail-open（见 R-ENV-2），**不**留 env 二次兜底；双源=缺口 |

## R-ENV-2 只有最基础的启动命令才是 flag

| 层 | 承载 | 例 |
|---|---|---|
| 启动项 | **flag**（env 可作 flag 缺省值——部署事实注入） | `--addr` / `--scheme` / `--docs` / `--ops-db` / `--db-dsn` / `--media-root` / `--skills-dir` / `--allow-apply` |
| 行为参数 | **scheme 声明**（`spec.runtime.*`；可调叶走 tunable 白名单读写面） | `runGovernance.*` / `pageAudit.*` / `notify.*` / `connectops.run` / `nodeExecute.run` / `innerJudge.*` / `taskScheduler.*` |
| 判据 | 凡影响**行为**（阈值/开关/预算/可见性）的值一律 scheme；只有**进程能起不来**的锚（监听地址/声明文件/DB 路径）才允许 flag | 诊断开关也是行为——走声明面（如 `runGovernance.debug.*`），不走 env |

行为值改动通路：scheme 文件 / `POST /v1/scheme/tunable`（热刷新叶零重启）；控制台权威清单在 **system 页「运行配置」段**（三层口径：flag 启动项 / scheme 必要声明+活值 / 保留 env）。

## R-ENV-3 保留 env（凭据与部署事实）

秘密与部署事实**不进 scheme/git**，保留 env 注入：

- 凭据：`CORE_SYSTEM_AUTH_TOKEN` / `AUTH_GRANTS_FILE` / `GH_TOKEN` / `MAGPIE_GATEWAY_KEY` / `FEISHU_*`
- 秘密锚：`CORE_SECRETS_DB`（secretRef 解析单点）
- 启动接线：spawn 桥地址族（`SERVICE_SPAWN_ADDR*` / `SELFHEAL_ADDR` / `WAKE_ADDR`——start-cored.sh 三源探活回写）、`CORE_SYSTEM_SINGLE_INSTANCE`（排障绕过）

新增保留 env 必须先在本条登记（登记了才允许存在读点；未登记的 env 读点=违反 R-ENV-1）。

## 违例判定（checker 契约口径，type: lint）

<<<<<<< HEAD
- `os.Getenv`/`LookupEnv` 出现在 `internal/`、`cmd/`（核心域）且变量名属 `CORE_SYSTEM_*` 行为形态 → 红（R-ENV-1/2）。
=======
- `os.Getenv`/`LookupEnv` 出现在 `internal/`、`cmd/`（核心域）且变量名属 `CORE_SYSTEM_*` 行为形态 → 红（R-ENV-1/2）。
>>>>>>> origin/main
- 白名单=上表 R-ENV-3 登记词 + flag 缺省值表达式（flags.go/main.go 启动装配）。
