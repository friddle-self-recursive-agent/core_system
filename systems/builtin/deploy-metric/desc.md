# desc：builtin-deploy-metric

- **范围**：本机（cored 所在机器）资源指标；跨机/集群指标留后续（需 agent 上报）。
- **不做**：不做告警阈值（属 metric-system 的 rules 面）、不存历史（先做现读，样本库接入留后续）。
- **数据源**：`/proc/stat`、`/proc/meminfo`、`/proc/net/dev`、`/proc/loadavg`、`/proc/uptime`。
