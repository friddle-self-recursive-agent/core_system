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
4. **数据/操作域（Permission 两类，见 [Permission.md](Permission.md)）**：业务数据的授权=Role 持有 `{system, entity, operators}` 三元组（业务词入 Role，装载时按 system 数据目录校验）；判定=两段链——core 三元组交集（①段）+ `SystemAuthInterface` 委托（②段，行级归 system）。与对象写域（write×scope）分立，两域条目形不同、判定路径不同。
5. **Agent 权限判断不限死**：Agent 的动作权限=其绑定 role 的并集（ConnectorOps/Ref/Provider/文档域）；**由谁判定是灵活的**——可以是 agent 自治判定（auto 级）、role 权限表、或**上级 agent**（父级审批/裁剪）。**跨系统**：系统 A 的 agent 需要系统 B 的 agent 协助或询问时，**由 B 侧判定**（B 的 agent/role/上级 agent 任一合法判定方）——被请求方持有裁判权，A 侧不能自判通过。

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
---
# data 类条目形（Permission 数据类）：三元组直接存业务词
#  - {system: business-system, entity: order, operators: [read, export]}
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

数据/操作域（Permission.md：data 类两段链 / operator 类单段）；**上限收敛面=所在 workflow 的 scope**——节点 agent 有效权限=`agent.role ∩ workflow.scope`（workflow 不携带权限，只画围栏，workflow.md 契约第 6 项；两域条目形同受收窄）：core 三元组交集判定（①段，快照零 IO）
 → SystemAuthInterface 委托（②段，行级归 system 自己维护）→ 两段各留痕
 → 全程经 connectops 网关，主体恒执行链解析（请求声明零采纳）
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
6. **权限模式四态：auto / pass / deny / ask（Agent scheme 可配置）**（2026-12-10 用户裁定，取代原"权限双态"表述）：
   - **配置面=agent scheme**（每个 agent 各自配置，不是全局开关）：
     ```yaml
     permission:
       mode: auto        # auto | pass | deny | ask，缺省 auto
       authLevel: 1      # 敏感度档 1..5，缺省 1
     ```
   - **pass（全给）**：不判断——所有操作直接放行（跳过 role 查表与敏感度评估）；
   - **deny（全拒）**：所有操作都拒绝；
   - **ask（问人）**：按 `authLevel` 敏感度档判定动作——**满分 5=所有操作都敏感、大部分拒绝（几乎每个动作都问人）**；**1=绝大部分操作不敏感、大部分允许**（只有高敏动作升级问人）。问人动作走 ApprovalNeeded→审批链（既有闸锚复用），全程留痕；
   - **审批有效期（grantTtl，可配置）**（2026-12-10 用户裁定）：申请批准后**记录审批账**（approval_log grant 行+授权授予记录），同一键的后续请求按有效期免审——**申请对象=agent，申请内容=system 的 Permission 条目（详细字段），审批审的就是这个（2026-12-10 裁定）**：键=`申请方 agent × Permission 条目`——data 类=`agent×system×entity×operator`，operator 类=`agent×system×ops`。审批账记录申请方 agent 与条目全文（批什么授权啥，规则 9）；批的是哪条 system 权限、免审的就是哪条，键随条目形走——**三态**：`0`=一批一效（**每次都要审批**，不记忆）；`>0`=有效时长（如 `24h`——窗口内同键免审直接放行，过期重审）；`-1`=**永久**（仅人工吊销或对象 `resourceVersion` 变更失效）。**缺省=-1（授权一次即可，永久）**（2026-12-10 二次裁定）；配置面=agent scheme permission 配置（`approval.grantTtl`），Workflow/Task 可覆写；expiry 随审批账落列（可查"这条授权还剩多久"）；run 终态回写连败自动失效机制（#293 口径）在三态上叠加不变。
   - **auto（缺省）**：agent **完全自己判断**——按敏感度基准（缺省 `authLevel: 1`）自评动作、自判放行，自判不了的升级 ask；缺省组合（auto + 敏感度 1）即"权限默认不需要控制——所有权限直接给，agent 全部自己判断，大部分动作批准，日常零审批摩擦，不逐条拦"。agent 之间执行不设 sandbox 词形闸——dsh 系 agent 缺省即 danger-full-access（yolo 同款）；
   - **与 Role 并集的关系**：mode 是 agent 执行层的判定开关；Role 并集（P7）仍是授权面来源与审计口径——pass 即授权面全给、deny 即全拒；auto/ask 的判定结论仍落审计账（谁判的、敏感度评估，规则 3 留痕不变）；
   - **spawn 侧同口径**：调用 dsh agent 的权限档=**显式配置**（`default-dsh-agent/v1` 契约 spawn-agent 参数 `permissionMode`），不是宿主脚本隐式全权。**配置源=scheme**（`runtime.dshAgent.permissionMode/allowedModes`）；优先级=Task.spec.permissionMode 覆写 > agent scheme 缺省 > 契约声明；白名单外回落缺省（auto）。
7. **授权与审批语义分立（Authorization/Grant ≠ Approval）**：**授权（Authorization/Grant）=权限面**——回答"这个主体能不能做这个动作"（越权弹窗=授权放行：人批的是权限升级，数据模型=权限授予记录，键=申请方 agent × Permission 条目（data：`agent×system×entity×operator`；operator：`agent×system×ops`——申请的是 system 的权限，非笼统 workflow/action），**带 expiry 有效期三态：0 一批一效 / >0 时长窗口 / -1 永久（仅吊销与 rv 变更失效）**，可记忆、可吊销——见规则 6 审批有效期）；**审批（Approval）=内容审计面**——回答"这份变更内容该不该通过"（`ApprovalNeeded` 是内容审计：审的是 diff/提案/变更本身，数据模型=待审内容对象+判决留痕，一批一效不记忆）。两者是**不同的流程、不同的数据模型**：控制台必须分面渲染——**审批页**（内容审计队列：diff 预览、批准/驳回）与**授权弹窗**（权限放行：升级声明+justification，批的是能力不是内容）不得混用同一个视图与交互；同一动作可能先授权（拿到能力）再审批（内容过审），两闸串联但账面分立。
8. **认证（Authentication）与授权（Authorization）分立——证书只做传输完整性，与权限系统无关**（2026-12-10 用户裁定，2 次收敛）：
   - **证书=防中间人/防窜改的内部通信机制**：agent 或 system 持自己的 id + 证书签名，接收方验签确认"这是内部系统、消息没被窜改"——它保护的是**通信链路**，不进入权限判定。
   - **`X-Core-Subject` 主体头机制删除**（2026-12-10 二次裁定）：不存在"把证书映射成 subject/roles 注入头"的面——证书映射出权限断言=把认证当成了授权系统，整体撤销。主体（谁在请求）=对应 agent/system 的 id 本身，由引擎/调用链按执行主体携带，不经 HTTP 头声明。
   - **授权只由文档面 Role/Group 授予**：主体 id 能做什么走 role 并集判定（§4）；证书验签通过≠拥有任何权限，两者零耦合。
   - **`global/admin`=默认创建的内置 Role 对象**（2026-12-10 裁定：admin 的 role 默认创建和内置一个）：每代快照装载时自动 seed 该对象（permissions=`*/*`，`core/origin: builtin`），与普通 Role 同面——同装载、同查询、同硬规则保护（deny delete/disable）、同审计投影；判定走快照命中，**无字面量短路**。root 的全权限来自该内置对象的授权面（规则 2b 绑定），不是判定函数里的魔法字符串。**root 无任何授权档需要审批**（2026-12-10 裁定）：root token→绑定 `global/admin`，①段内置 role 命中即全放行——ask/autoLevel/越权审批对 root 不适用，root 的判定方就是自己（autoLevel 语义对 root 恒等价 auto）。**env-token 会话同口径**（#463，2026-12-11 裁定）：builtin env-token（`CORE_SYSTEM_AUTH_TOKEN`，Bearer/`core_token` cookie/`?token=` 三通道）认证在账=全权会话——认证层在 `withSessionSubject` 投影合成主体 `user/global/env-token`（roles=`[global/admin]`，与 `/v1/users/me` 的 `envTokenMeAccount` 同源词形），落 `X-Core-Subject` 并标注来源 session；usersys 会话票在场时优先。无此投影则 token 请求过认证闸却拿不到角色，权限闸对 `core/design-docs`/`global` 等写面全线拒判（审批落稿与 workflow 停用两闸不一致）。**不搞全开**：无 token/错 token=匿名照判拒绝（fail-closed 不变）。
9. **审批面信息完整性（规则 7 分面渲染的落地面约束）**：审批页/授权弹窗必须标注**申请方**（subject/agent、source 来源）、**授权键**（permissionScope/action 或审批对象 target）、**justification 理由**与**裁决方**（谁在批）——只有待批对象没有申请方与内容说明的审批面=不合规实现（2026-12-10 用户裁定：批什么、谁申请、授权啥都没写=没法批）。
10. **数据/操作域强制四闸（代码级，提示词不在信任链上）**（2026-12-10 用户裁定）：
   - **工具面投影**：session tools=system 声明 ops ∩ 主体三元组集合——越权 op 不在工具清单，词法上不存在；
   - **网关双段判定**：数据 op 必经 connectops 网关（唯一通道），主体恒执行链解析，过①段交集+②段委托；
   - **rowScope 服务侧注入**：网关注入行级过滤，契约字段 gateway-only（请求侧出现=400），客户端只能收窄不能放宽；
   - **语义 op 卫生**：operators 通配数据通道词（query/exec/sql）= 准入拒绝，原始语句不接受客户端拼接。
   - 物理底座：**system 沟通默认全走 connectops**——agent 运行时零业务凭据（secrets 引用式取值，provider.md 规则 2），绕过网关=物理无路径；connectops 保留 agent 提供部分动态性的扩展位（动态 op 经同网关同判定链，零旁路）。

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
