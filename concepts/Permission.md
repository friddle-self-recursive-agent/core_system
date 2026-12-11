# Permission — 权限条目（data 数据类 + operator 操作类，两段判定）

| 项 | 值 |
|---|---|
| K8s 对照 | 资源访问授权（数据面+操作面；无直接单一对照） |
| 形态 | Role.spec.permissions 的**两类条目形**（不立新 kind）；委托契约=`Interface` kind 的 `system-auth/v1` 标准契约 |
| 作用域 | System（数据与操作归各 system 管）+ Global（Role 授权面） |
| 状态 | 定稿（终态制，rule/rule.md；2026-12-10 用户裁定） |

## 1. 定义

Permission 是 Role.spec.permissions 的**条目概念**，分两类（2026-12-10 用户裁定）：

| 类 | 条目形 | 回答的问题 | 声明目录 | 判定 |
|---|---|---|---|---|
| **data 数据类** | `{system, entity, operators}` | 这个主体能对这个系统的哪些**数据**做什么操作 | `WorkService.spec.data.entities`（实体 × 操作词汇） | 两段链：core 三元组交集（①段）+ `SystemAuthInterface` 委托（②段） |
| **operator 操作类** | `{system, ops}`（现状 `actions`/`call` 条目的正式化） | 这个主体能调用这个系统的哪些**工具/操作**（ConnectorOps 调用面） | `WorkService.spec.tools`（ops 集 + rollback 声明） | 单段：core 查表（ops ∈ role 并集 × system 声明 ops 交集） |

两类共同的三条机制组装：

1. **声明**：system 在 WorkService 自述目录（data.entities / tools.ops）——**业务语义只住在声明它的 system 里**，core 不理解"客户/订单"，只理解"该系统声明了什么"。
2. **授权**：Role 条目直接存业务词，装载时按 system 声明目录校验（不命中=准入拒绝）。
3. **判定**：按类分链——data 类两段（交集+委托），operator 类一段（查表交集）；行级/字段级细粒度归 system 自己维护（仅 data 类）。

**翻译是动态的、判定时的**：Role 授权面存业务词；装载时校验、判定时出结论——**不翻译运行时，只翻译装载与判定**。

## 2. 边界

**是**：数据访问的两段判定 + 交叉交集 + 委托契约——AUTH 词表（system/entity/operator）与 system 自有细粒度之间的正式翻译层。

**不是**：
- 不是行级权限引擎（实例内的行归属过滤=业务系统数据面自己的事，core 只经网关注入 rowScope、不做行过滤）；
- 不是新运行时组件（无独立判定器——①段用 permission snapshot，②段是 system 自己的 op）；
- 不含 tag（tag 池只服务 ctx 相关度计算，与权限零耦合——2026-12-10 用户裁定）；
- 不改对象写域（core 自管对象的 write×scope 准入仍是 permission.md 域一，两域分立）。

## 3. 对象结构

```yaml
# Role.spec.permissions 分两域条目形（scheme checker 按字段形区分，语义不混）
kind: Role
spec:
  permissions:
    # 域一：对象写域（现状不变——core 自管对象，apply 准入）
    - {scope: "systems/developer-system/*", actions: [read, write]}
    # 域二：数据域（新增——业务数据三元组）
    - {system: business-system, entity: order, operators: [read, export]}
    - {system: business-system, entity: customer, operators: [read]}
---
# system 侧数据目录（WorkService.spec.data.entities 扩列，见 workservice.md）
data:
  entities:
    - name: order
      store: ref/business-db
      access: via-connector
      operators: [read, create, update, export]   # 本实体操作词汇（数据域 operator 值域）
      rowOwnership: owner                          # 可选：行级归属字段（声明性，core 不执行）
---
# 委托契约（Interface kind，system-auth/v1 标准契约）
kind: Interface
metadata: {name: system-auth, scope: systems/business-system}
spec:
  contract: system-auth/v1
  ops:
    - op: authorize                     # 唯一必须 op
      params: {subject: string, entity: string, operator: string}
      result: {decision: allow|deny, rowScope?: string}
```

## 4. 判定流程

**data 类=两段链**：

```
主体（agent 会话执行链主体 / 登录用户）请求数据 op
 ① core 交叉判定（permission snapshot，零 IO）：
    主体 role 并集的三元组集合 ∋ (system, entity, operator)？ → 否=拒（fail-closed，留痕）
 ② SystemAuthInterface 委托（system 自己的细粒度）：
    authorize(subject, entity, operator) → {decision, rowScope?}
    → system 拒即拒；allow + rowScope → 网关注入行级过滤放行
 ③ 留痕两段各记：core 记三元组命中（快照 Gen 代次）；system 记业务判定（它自己的账）
```

**交叉语义**：主体最终有效的数据权限 = **Role 并集三元组 ∩ system 声明目录**——system 没声明的，Role 写了无效（装载即拒）；Role 没授的，system 内部允许也不行。**两边都是必要条件，谁也不能单方面放大权限**（scope.md"就近遮蔽只许收敛"在数据域的投影）。

**operator 类=单段查表**：ops 调用经 connectops 网关，`ops ∈ role 并集 ∩ system 声明 tools.ops` 即放行（现状 `call` 动作的正式化，rollback.type: irreversible 的 op 每次人审规则不变）。

**data 类委托判定语义分档**：

| system 声明情况 | 判定链 |
|---|---|
| 声明了 system-auth 且实例可达 | 两段判定；system 拒即拒（被请求方持终审权——permission.md 规则 4 同构） |
| 声明了但不可达/超时 | **fail-closed**（宁拒不降级），缺口注记可见不静默 |
| 未声明 system-auth | ①段交集即终判（向后兼容：小系统/内部系统不必实现委托） |

## 5. 强制手段（代码级四闸——提示词不在信任链上）

授权面再准，agent 越不过去才是硬约束。四道闸各堵一条逃逸路径，全部机械强制：

| # | 闸 | 机制 | 堵死的逃逸路径 |
|---|---|---|---|
| 1 | **工具面投影** | session 拉起时 tools=system 声明 ops ∩（operator 类条目 ∪ data 类三元组覆盖面）——越权 op **不在工具清单里**，词法上不存在 | 提示词诱导调用未授权功能 |
| 2 | **网关双段判定** | 数据 op 必经 connectops 网关（唯一通道）：主体由网关按执行链解析（请求声明的 subject 一律忽略），过 ①段交集 + ②段委托 | 伪造身份 / 声明越权主体 |
| 3 | **rowScope 服务侧注入** | 网关把 ②段返回的 rowScope 注入请求，Interface 契约声明 auth/rowScope 字段 gateway-only（请求侧出现=400）；业务数据面合并强制 `clientFilter AND rowScope`——客户端只能收窄不能放宽 | 合法工具 + 越权宽参数 |
| 4 | **语义 op 卫生** | operators 必须语义化；scheme checker lint：query/exec/sql 等通配数据通道词 = 准入拒绝；原始语句不接受客户端拼接 | 万能 op 后门 |

**通道铁律（物理强制底座）**：system 沟通**默认全部走 connectops**——业务系统凭据只住 cored secrets DB（引用式取值，provider.md 规则 2），**agent 运行时零凭据**，绕过网关直连=物理无路径。connectops 通道保留后续由 agent 提供部分动态性的扩展位（动态 op 经同网关同判定链，零旁路）。

## 6. 与其他概念的关系

- **permission.md**：Permission 两类=Role.spec.permissions 的两条目形；data 类两段链的①段即其 §4 判定流程的数据域分支；operator 类即其 actions/call 域的正式化；规则 4（裁判权在被请求方）的自然延伸。
- **workservice.md**：data.entities=data 类目录（operators/rowOwnership 列）；tools.ops=operator 类目录；Ref 解析与 DataMetrics 消费忽略权限列。
- **Interface.md**：system-auth/v1=委托契约的登记处。
- **mode 四态（permission.md 规则 6）**：数据域判定是执行层判定输入——auto 模式 agent 判"拒"后按 mode 决定升级 ask 还是直接拒。
- **两账分立**：Role 撤销=①段立即失效（快照热装载）；system 内部行级授权是它自己的账，core 不越权清理——各撤各的（与规则 7 授权/审批分立同精神）。

## 7. 设计规则

1. 业务语义只住 system：entity/operator 词表=system 声明目录，core 零业务词内置；Role 条目不命中目录=准入拒绝。
2. 判定按类分链：data 类两段缺一不可（声明了 system-auth 的系统）——①段拒=拒，②段拒=拒，双 allow=放行；operator 类单段查表交集。
3. 行级归 system，core 只透传 rowScope 且只许收窄（gateway-only 注入）。
4. 数据 op 通道唯一=connectops 网关，主体解析恒执行链侧（请求声明零采纳）。
5. 判定全程留痕两段各记（谁判的、依据什么——permission.md 规则 3 数据域落点）。
6. tag 与本机制零耦合。
7. 两类条目形不同、判定链不同，scheme checker 按字段形区分——同一 Role.spec.permissions 下混存，语义不混。
8. **workflow scope=上限收敛面**（2026-12-10 裁定）：workflow 不携带/继承权限——节点 agent 有效权限=`agent.role ∩ workflow.scope`，两类条目同受收窄（scope.md 就近遮蔽复用；创建 UI 预填创建人 role=纯语法糖，机制层无创建人概念）。

## 8. 待决问题

- ②段委托的缓存 TTL 与快照代次联动口径（初版：快照 Gen 变更即失效，无独立 TTL）。
- system-auth 不可达缺口的观测面（告警档位）随 event.md 内部源扩展顺延。
