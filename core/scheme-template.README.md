# core/scheme-template 公开模板说明（T-PUB-01）

`core/scheme.yaml` 即公开仓发布的**脱敏 scheme 模板**（desensitized public template）。
运行态配置不在本仓，归部署侧（user ruling 2026-12-04）。

## 本文件已脱敏的内容

- `runtime.hostPrograms`：真实 IP / 端口 / `/home/<user>/` 路径 → `<CONSOLE_URL>` / `<HOST_BIN>` / `<HOST_LOGS>` 占位符。
- `runtime.providerResolution.defaultOrg` → `<DEFAULT_ORG>` 占位符。
- 运行期业务事件/派发行（部署侧实例工作流行）已注释并带 `# [runtime-only] 部署侧事件行，公开模板不含（见部署侧 scheme 覆盖）` 标记。
- 机械校验：`core_system_instance:tools/docs-lint/personal-info.sh`（R-PUB-1）对 `core/scheme.yaml` 必须零命中。

## 部署侧如何覆盖（overlay 顺序）

1. 以本仓 `core/scheme.yaml` 为底（template）。
2. 部署侧 scheme patch/merge：深合并 `runtime`（hostPrograms 真实端点、providerResolution defaultOrg、
   ghIssueWatch repos/seenPath 等真实路径）。
3. 部署侧追加业务 dispatch/eventTypes 行（被注释的 `[runtime-only]` 行按需恢复）。
4. 合并顺序恒为 **template → 部署侧覆盖**，运行态真实值只住部署侧，永不回写本仓。
