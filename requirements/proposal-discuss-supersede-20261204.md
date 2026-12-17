# 需求：提案第三条动线（对话修改）+ 同 anchor 草稿作废（2026-12-04）

> 载体=`Task/global/req-proposal-discuss-and-reapply`。本存档记录原始需求、裁决边界与落点；
> 代码落点=workservice 仓 `internal/{draft,apply,apiserver}` + `cmd/cored` + `web/`，插件落点=
> `core_system_dsh_plugin/plugin` 的 `/core-console/drafts/supersede` 代理。

## R17.1 提案卡第三条动线

**原文**：

> 提案卡除批准/驳回外要有「对话修改」：去对象工作台会话改稿，改完先作废同 anchor 其他未终态草稿，再重新 apply；作废需要写面 supersede 端点。

**裁决**：

1. 提案卡（submitted/pending）除批准/驳回外提供「对话修改」，入口=对象工作台
   `#/obj/Proposal/<scope>/<name>` 的修改意图会话；改稿产物仍走既有 diff→人审→Apply。
2. 同一来源锚（`anchor`，如 `Proposal/<scope>/<name>`）下允许多份未终态改稿；重新 apply 前
   必须收敛为一份：写面 `POST /v1/drafts/supersede {anchor, keep}` 保留 keep，其余标
   `supersededBy=keep`（物理保留、读面显式「已作废」）。
3. apply 硬约束：stale 稿 `fromDraft` apply → 409；kept 稿成功入库后，写路径自动作废同 anchor
   其余稿——同源多稿只可能一份生效，不依赖 UI 自觉。
4. 读面必须可审计：草稿单条/清单回显 `anchor/stale/supersededBy/supersededAt/supersedeBy/
   supersedeReason`；提案卡显示真实草稿 summary 与 stale 形态（无草稿=空态，不编造 diff）。

## R17.2 非目标

- 不改 apply 的「唯一写路径」语义：supersede 只处置草稿缓存，不触碰文档面、不发 DocApplied。
- 不物理删除 stale 稿（审计需要）；也不引入第二写入口。
- 不把 pending 提案直接标 approved/landed；重新 apply 仍是普通 Apply（rv 乐观锁 + 审批链）。

## R17.3 验收

- 同一 anchor 三份草稿：supersede 后仅 keep 可 apply；另两份 `stale:true` 且 apply 409。
- kept 稿 apply 后同 anchor 其余稿自动 stale；文件面只出现一次落地。
- 提案卡可见改稿 summary；stale 稿显示「已作废（superseded by X）」。
- workservice go test / web test；plugin 草稿代理测试——三处机械判据在册。

## R17.4 落点

- `core_system_workservice/internal/draft`：`Anchor`/`SupersededBy`/`SupersededAt`/
  `SupersedeReason`/`SupersedeBy` + `Store.Supersede` + `ErrSuperseded`/`ErrAnchor`。
- `internal/apply`：`ApplyDraft` 拒绝 stale；入库成功后同 anchor 自动作废。
- `internal/apiserver`：`POST /v1/drafts/supersede`、草稿读面新字段、409 映射。
- `internal/opslog` + `cmd/cored`：draft 表升列（anchor/superseded_*）与写穿/恢复映射。
- `web/src/core/draft-apply.js` + `api.js` + `screens/{objects,doc-chat,misc}.js`：
  写入→supersede→fromDraft 编排、旧后端回退、提案卡 summary/stale。
- `core_system_dsh_plugin/plugin`：`POST /core-console/drafts/supersede` 代理。
