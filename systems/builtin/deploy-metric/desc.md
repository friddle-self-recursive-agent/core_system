# desc：builtin-deploy-metric

- **范围**：本机（cored 所在机器）资源指标；跨机/集群指标留后续（需 agent 上报）。
- **不做**：不做告警阈值（属 metric-system 的 rules 面）、不存历史（先做现读，样本库接入留后续）。
- **数据源**：`/proc/stat`、`/proc/meminfo`、`/proc/net/dev`、`/proc/loadavg`、`/proc/uptime`。
- **呈现**：不做独立路由页，挂 `#/devops-sre`「资源占用」区（四格：CPU / 内存 / 网络 / 运行时长，
  10 秒刷新）；与「服务样本」分行显示，未读数前显「现读…」，读失败/501 各自成态。
