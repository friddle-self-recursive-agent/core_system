---
name: verify-vlm-report
docType: Rule
scope: builtin-developer-system
ownerRefs: [{kind: ServiceDesc, name: builtin-developer-system}]
---
# Rule — 验收报告 AcceptanceDoc 词形与数据链（R-VLM-7/8）

> 承接 `verify-vlm-frontend.md` R-VLM-4/5（issue #69）。本文件给验收报告的**落库正文格式**与 run 卡点击的**数据面契约**；规则 ID 连续、稳定。

## R-VLM-7 AcceptanceDoc 正文格式（运行时临时文档）

1. kind/scope/name 固定：`AcceptanceDoc / global / acceptance-run<N>`（N=触发该次 verify 的 run 号，同名幂等防重）；labels 写在正文 metadata 上：`core/origin: workflow-engine`、`run: <N>`。
2. 正文为 YAML（doc 渲染视图可读 markdown 段）——最小字段集：

   ```yaml
   apiVersion: core/v1
   kind: AcceptanceDoc
   metadata:
     name: acceptance-run<N>
     scope: global
     labels: {core/origin: workflow-engine, run: <N>}
   spec:
     workflow: <wf-name>
     run: <N>
     changed:                       # R-VLM-1 判别出的改动清单（逐条）
       - {id: c1, paths: [web/src/screens/<x>.js], kind: frontend}
     screenshots:                   # R-VLM-2 真截图证据（逐屏）
       - {id: s1, changeId: c1, url: '#/<route>', src: <截图引用>, size: <尺寸>, at: <RFC3339>}
     verdicts:                      # R-VLM-3 逐条判定（一条改动一条结论）
       - {id: v1, changeId: c1, result: ok|fail, reason: <人话理由>, evidence: [s1]}
     summary: {ok: <n>, fail: <n>, decision: pass|blocked, at: <RFC3339>}
     retentionDays: 14              # run 终态归档后保留期（GC 面后续定）
   ```

3. `result` 只取 `ok|fail`，不允许 `unknown`/空值冒充通过；`fail` 必带 reason 和 evidence。汇总 `decision: blocked` 与 verify gate `OK=false` 必须一致，不允许报告写 pass 而 run 走 retry-develop。
4. 报告只引用**本次 run**的截图与判定；跨 run 复用需显式标注来源 run，不得静默混用。

## R-VLM-8 数据面契约：run 卡 → 验收 doc 深链

1. 查询面沿用既有对象 GET 词形（不新增后端路由）：
   - 列：`GET /v1/objects/AcceptanceDoc?scope=global` → `{count, kind, scope, objects: [{kind, scope, name, resourceVersion}]}`；
   - 读：`GET /v1/objects/AcceptanceDoc/acceptance-run<N>?scope=global` → `{kind, name, scope, resourceVersion, content}`（content=上节 YAML 正文）。
2. 过滤判据：对象名等于 `acceptance-run<N>` ∧ 正文 `metadata.labels['core/origin'] === 'workflow-engine'` ∧ `String(labels.run) === String(N)`；三者缺一即不可点（显式空态，不拿别的 run 的报告顶替）。
3. 深链由既有 `docRoute(kind, scope, name)` 生成：`doc/AcceptanceDoc/global/acceptance-run<N>`，拼接成 `#/doc/AcceptanceDoc/global/acceptance-run<N>`，落在文档渲染视图（markdown + 截图内嵌）。
4. run 卡接线点=Feedback/终态相位（既有反馈/收束展示区）；只加链接 chip，不改相位机、不改 run 状态词形。web 屏文件本批被占用，测试以 `web/test/w4vlm_*.mjs` 锚定数据面；接线待屏文件释放后按本节实现。

## R-VLM-9 核心循环零污染校验

1. `AcceptanceDoc` 不出现在：workflow `entryPoints[].docTypes`、`regression.reports`、`doc-apply` 的 `refDocs`、发布导出 `includeRuntimeDocs` 面、mandatory docTypes 校验面。
2. scheme 注册词形严格等于 R-VLM-4 声明（optional/runtime/exportDefault=false/writers=[agent]/appliesTo=ServiceInstance/admission=normal）；**注册动作因 `D/core/scheme.yaml` 全局禁改不在本批**，未注册前不得声称验收报告已能在真实 GET 面落库。
3. 验收自检四问：①前端改动 verify 阶段是否有截图动作；②报告是否逐条 `ok|fail` + 证据；③VLM fail 是否真的卡 verify 并 retry-develop；④run 卡点击是否打开**本 run** 的 doc。四问全绿才算 R-VLM 生效。
