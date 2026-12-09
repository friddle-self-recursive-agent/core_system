# Permission — 权限系统

| 项 | 值 |
|---|---|
| K8s 对照 | RBAC（Role/RoleBinding/Group）+ 准入的权限部分 |
| 形态 | Kind：`Role`（global/roles/）、`Group`（global/groups/）；User 由 user-system 提供（人↔role 持有面） |
| 作用域 | Global |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义

权限系统是唯一的授权与准入机制（原 权限系统 概念删除）。四条骨架：

1. **权限域按 scope**：global 有 global 权限（管 global 起头的对象与全局动作）；**system 开头的有 system 权限**（各系统域内对象由该系统权限管）。对象落在哪个 scope，就受哪层权限管（scope.md 联动）。
2. **默认 `global/admin` 拥有所有权限**（内置 role，不可删、不可降权——锁死管理的最后一道门）。
2a. **登录的 builtin 最小实现（token）**：builtin 侧的 token 取自**启动环境变量**（部署侧 env 注入，不入库）；HTTP 入口支持 **`?token=xxx` 查询参数**——首个请求经 URL 携带 token，校验通过后服务端把 token 写入会话 **cookie**，后续请求一律凭 cookie 认证（URL 不再携带 token）。**SSO 模式走服务端会话校验（session cookie）**——不在 URL 传裸 token；user-system 提供一组 ConnectorOps 让登录非常方便（认证协议实现：login/me/token 交换）。本条是最小起步路径，不是永久形态。
2b. **builtinRoot 挂内置 `global/admin`**（默认内置绑定，不可更改：不可删/不可换绑/不可降权）——root **有权限标志、走统一权限管理**，无任何旁路；其"最高权限"来自该 role 的授权面，不是身份特权。
3. **一切只绑 role**：权限只授予 role；**用户绑 role**（user→role）、**用户绑 group**、**group 绑 role**（user→group→role）。**用户和 group 都不直接绑权限**——没有例外通道。
3b. **对象挂 role**（原 Bind 并入）：`Role.spec.on: [对象]`——哪个 Agent/系统挂了这个 role；持有者可处理该对象（与 root 双通道， 语义不变）。
4. **Agent 权限判断不限死**：Agent 的动作权限=其绑定 role 的并集（ConnectorOps/Ref/Provider/文档域）；**由谁判定是灵活的**——可以是 agent 自治判定（auto 级）、role 权限表、或**上级 agent**（父级审批/裁剪）。**跨系统**：系统 A 的 agent 需要系统 B 的 agent 协助或询问时，**由 B 侧判定**（B 的 agent/role/上级 agent 任一合法判定方）——被请求方持有裁判权，A 侧不能自判通过。

## 2. 边界

**是**：授权（谁能在哪个 scope 做什么）+ 准入的权限与风险部分（人审拦截）。

**不是**（原 权限系统 四职责的重新分工）：
- 不管结构校验（必填段/枚举）→ 归 Scheme/DocType；
- 不管一致性校验（owner 无环、引用存在）→ 归引擎；
- 不是审批流引擎（人审动作=ApprovalNeeded 事件+Notification 送达，无 SLA 机器）；
- 硬规则（builtinRoot 不可删等三条）是本系统**内置项**（代码级、不可配置放宽）。

## 3. 对象结构

```yaml
apiVersion: core/v1
kind: Role
metadata: {name: devtools-admin, scope: global}
spec:
 on: [agent/ci-repair-agent] # ：对象挂载（原 Bind.role/on 并入）
 permissions:
 - {scope: "systems/developer-system/*", actions: [read, write, approve]}
 - {scope: "ops/onedev-ci", actions: [call]}
---
apiVersion: core/v1
kind: Group
metadata: {name: devtools-team, scope: global}
spec:
 roles: [role/devtools-admin] # group 只绑 role，不绑权限
---
# User.spec 增补（user-system.md 联动）：
# roles: [role/devtools-admin] # 用户绑 role
# groups: [group/devtools-team] # 用户绑 group→role
# builtin: role/global-admin（全权限，不可删）
```

## 4. 判定流程（Agent 动作）

```
动作请求（本系统内）
 → 判定方（灵活，声明在 Agent/Workflow，不限死）：
 a. agent 自治（autoLevel=auto/all，白名单内）
 b. role 权限表（查表：动作 ∈ role 并集）
 c. 上级 agent（父级审批；root 为终点）
 → 全部不过 = 拒绝 + 记审计；命中人审档 = ApprovalNeeded

人审档机读判定（首段，event.md 规则 9 联动）：**写路径权限准入拒绝 ∧ 被拒对象属授权面装载类（kind ∈ Role|Group——本系统装载进权威快照的对象即授权面本体）**。锚=规则 5/P7「改 role/绑定=改权限=高敏变更（人审）」：对授权面自身的写被拒，说明有主体在试图变更权限结构——这正是需要人知悉/人审的档位，写路径引擎据此自产 ApprovalNeeded（source=permission，主路 notification/* 送达 role 持有者）。两处边界：**hard rules 拒绝≠人审档**（代码级不可放宽=永不可批，只拒绝+记审计，不产事件）；**dry-run 零副作用不产事件**。对象类清单可扩（User/Provider/builtin scope 等人审类随声明面扩展入表），首段只收 Role|Group 与装载面同源。

跨系统（A 的 agent 请求 B 的 agent）
 → A 发请求（提案/询问），**B 侧判定**（B 的 agent/role/上级 agent）
 → B 判定留痕（SessionLog/审计）；A 无自判权
```

## 5. 与其他概念的关系

- User（用户系统）：用户↔role/group 的持有面。
- 对象挂载：Role.on 承担"对象↔role"挂载；Role.status.holders 由 user-system 投影回写。
- Scope：权限域划分依据（global/system）。
- Workflow §7 跨权限三出路中的"审批提升"，人审档位由本系统配置。
- Apply：写路径的准入环节调用本系统（权限+人审）；结构校验另走 Scheme。
- Event 发布面：`publish` 动作 × `events` 资源域（concepts/event.md 规则 8）——与对象写（write × 对象 scope）分立的权限域，两域不互为准入。

## 6. 设计规则

1. 权限只出现在 Role.spec；User/Group 出现权限字段即校验失败（防绕行）。
2. `global/admin` 内置全权限，任何显式 role 不得复制其不可删语义。
3. 判定方灵活但**判定必须留痕**（谁判的、依据什么、何时）——灵活性换可审计。
4. 跨系统裁判权永远在被请求方（B 侧）。
5. 原则 P7（权限随文档走）不变：改 role/绑定=改权限=高敏变更（人审）。
6. **权限双态：默认直给 + 越权弹窗**：
   - **默认直给态**：权限默认不需要控制——**所有权限直接给**（agent 日常动作零审批摩擦，不逐条拦）；
   - **越权弹窗态**：显式越权/升级请求**默认触发弹窗授权**（内建默认，不依赖配置开启）——工具调用声明升级权限级别（如 `sandbox_permissions: danger-full-access`）并附 `justification` 理由时，走 ApprovalNeeded→控制台**授权弹窗**（人批=放行，拒=记录），复用既有审批闸锚（headless 询问同款通路），全程留痕；
   - **同一 workflow 首次授权记忆**：弹窗授权可按 **`(workflow, permissionScope/action)` 键记忆**——批准一次后，同 workflow 对同 permissionScope/action 的后续升级请求免弹窗直接放行。记忆的失效只有两条：**人工吊销**（控制台授权账面撤销）或 **Workflow 对象的 `resourceVersion` 变更**（rv 变更=声明面已变，自动失效全部已记忆授权，重新弹窗）。是否启用记忆、记忆粒度在 **Workflow spec 可配置**（缺省启用）；
   - 两态并存不矛盾：直给是日常默认，弹窗是**升险动作的强制闸**——请求方自己声明要越界，就必须当面拿到授权；`justification` 随审计账留存。
   - **默认直给态的判定方缺省=对应 system 的 agent 自治判断（auto）**（2026-12-10 用户裁定）：日常动作由该系统自己的 agent 自判放行，零逐条审批；上级 agent/root 是升级终点，不是默认逐条拦的关卡。agent 之间执行不设 sandbox 词形闸——dsh 系 agent 缺省即 danger-full-access（yolo 同款），宿主侧的越权弹窗闸只锚**真实越权/危险动作声明**，不锚 agent 间普通调用。
   - **spawn 侧同口径**：调用 dsh agent 的权限档=**显式配置**（`default-dsh-agent/v1` 契约 spawn-agent 参数 `permissionMode`，builtin-connector interfaces/），不是宿主脚本隐式全权——缺省 danger-full-access 与默认直给态一致，覆写降档/升级声明都走契约参数显式传递。**配置源=scheme**（`runtime.dshAgent.permissionMode/allowedModes`，scheme 作为配置修改 dsh-agent 行为，改 scheme 零代码）；优先级=Task.spec.permissionMode 覆写 > scheme 缺省 > 契约声明；白名单外回落缺省。
7. **授权与审批语义分立（Authorization/Grant ≠ Approval）**：**授权（Authorization/Grant）=权限面**——回答"这个主体能不能做这个动作"（越权弹窗=授权放行：人批的是权限升级，数据模型=权限授予记录，键=主体×permissionScope/action，可记忆、可吊销）；**审批（Approval）=内容审计面**——回答"这份变更内容该不该通过"（`ApprovalNeeded` 是内容审计：审的是 diff/提案/变更本身，数据模型=待审内容对象+判决留痕，一批一效不记忆）。两者是**不同的流程、不同的数据模型**：控制台必须分面渲染——**审批页**（内容审计队列：diff 预览、批准/驳回）与**授权弹窗**（权限放行：升级声明+justification，批的是能力不是内容）不得混用同一个视图与交互；同一动作可能先授权（拿到能力）再审批（内容过审），两闸串联但账面分立。
8. **认证（Authentication）与授权（Authorization）分立——证书只做传输完整性，与权限系统无关**（2026-12-10 用户裁定，2 次收敛）：
   - **证书=防中间人/防窜改的内部通信机制**：agent 或 system 持自己的 id + 证书签名，接收方验签确认"这是内部系统、消息没被窜改"——它保护的是**通信链路**，不进入权限判定。
   - **`X-Core-Subject` 主体头机制删除**（2026-12-10 二次裁定）：不存在"把证书映射成 subject/roles 注入头"的面——证书映射出权限断言=把认证当成了授权系统，整体撤销。主体（谁在请求）=对应 agent/system 的 id 本身，由引擎/调用链按执行主体携带，不经 HTTP 头声明。
   - **授权只由文档面 Role/Group 授予**：主体 id 能做什么走 role 并集判定（§4）；证书验签通过≠拥有任何权限，两者零耦合。
   - **`global/admin`=默认创建的内置 Role 对象**（2026-12-10 裁定：admin 的 role 默认创建和内置一个）：每代快照装载时自动 seed 该对象（permissions=`*/*`，`core/origin: builtin`），与普通 Role 同面——同装载、同查询、同硬规则保护（deny delete/disable）、同审计投影；判定走快照命中，**无字面量短路**。root 的全权限来自该内置对象的授权面（规则 2b 绑定），不是判定函数里的魔法字符串。
9. **审批面信息完整性（规则 7 分面渲染的落地面约束）**：审批页/授权弹窗必须标注**申请方**（subject/agent、source 来源）、**授权键**（permissionScope/action 或审批对象 target）、**justification 理由**与**裁决方**（谁在批）——只有待批对象没有申请方与内容说明的审批面=不合规实现（2026-12-10 用户裁定：批什么、谁申请、授权啥都没写=没法批）。
- 终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](../rule/rule.md)）。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 判定灵活→不可预测 | ⚠️ 中 | 同一动作不同判定方结论不同 | 规则 3 强制留痕+判定方声明化（Agent/Workflow 里写清楚谁判） |
| role 爆炸 | ⚠️ 低 | 每 system 一套 role | role 模板（builtin 常用集）+ group 聚合 |
| admin 滥用 | ⚠️ 低 | 全权限兜底被日常滥用 | admin 动作全量审计+观测面亮灯 |

**结论：可行。标准 RBAC 骨架 + 灵活判定层；复杂度与原 权限系统 相当但边界更清。**

## 8. 待决问题

见 open-questions.md#permission
