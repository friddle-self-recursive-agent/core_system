# ScopeSystem — Scope 单轨模型（可注册 Scheme 对象 / scope-service / 默认 Workflow 层级 / 软硬两级隔离）

| 项 | 值 |
|---|---|
| K8s 对照 | Namespace 之上的"租户域"：scope 即切片（`builtin`/`global`/`develop`/`devops`/`user`/`business`/…），无独立 Domain 层 |
| 形态 | `kind: Scope` 可注册 Scheme 对象（storage `core/scopes/<name>.yaml`，权威注册表=Scheme）+ 本文口径 + CBS 仓业务语义指针 |
| 作用域 | core_system（机制/契约权威）；CBS 仓（业务语义权威，指针回指本文） |
| 状态 | 定稿（scope 单轨：域=scope 第一段；Scope 注册进 Scheme；deploy 并入 devops） |

> 本文是 scope 域口径的**单一权威**。scope.md / session.md / workflow.md / servicedesc.md / interface.md / cli.md 只留指针，不复制正文。

## 1. 为什么有这一层

core_system 是机制底座；业务语义（关注项、业务指标、业务 workflow）不属于机制层。本层把"业务扩展"从"改 core"变成"**在 scope 里 Apply 一个 scope-service**"——机制零改造，概念/默认流程/规则/agent 全在业务层自包含。

## 2. Scope 单轨模型（可注册 Scheme 对象）

**Scope 是一等可注册对象（`kind: Scope`）**，注册表权威住在 **Scheme**——不是磁盘上的散文件：

- **权威=Scheme 注册**：`Scope` kind 注册于 `core/scheme.yaml`（spec: `{name, parent?, system?, bindings?, isolation?}`）；运行时注册表由 Scheme 装载。`core/scopes/<name>.yaml` 是 scheme 注册 scope 的**物化导出**（materialized export），不是权威源——散落文件不承载注册语义，改文件不等于注册。
- **域（Domain）不再是独立层级**：域 = scope 第一段。`scope = <域>` 或 `<域>/<实例>`；任意对象只回答一次"我属于哪块"——看 `metadata.scope` 第一段即可（原 Domain 双轨已收口删除，历史见 git）。
- **未注册 scope 默认归 `builtin`**：任何对象的 scope 未注册、且不是系统自有 scope（`builtin`/`global` 等系统保留词）时，**默认准入/归入 `builtin`**——不存在两段式默认（无"先拒后补"的第二段），缺省即 builtin 一次性落位。
- **isolation 两级隔离**：Scope 注册项新增 `isolation: soft | hard`（缺省 `soft`），承载事件与消费的分级隔离口径（见 §5.1；event.md 规则 19、agent.md 同账）。

**改名对照表（deploy 并入 devops，切片名统一）**：

| 旧 scope（=system 名） | 目标切片 | 切片语义 |
|---|---|---|
| `developer-system` | **`develop`** | 研发：拉码/分支/编辑/构建/提交/验收 |
| `deploy-system` | **`devops`**（**并入，不再独立**） | 部署/发布/运维/环境：deploy-system 的安装执行（deploy/安装执行）能力属 devops 域；deploy-metric 同样服务 devops SRE |
| `stand-user-system` | **`user`** | 用户/身份/绑定/通知通道 |
| `common-business-system` | **`business`** | 业务约束层（StateModel/Finance） |
| `builtin` / `global` | 不变 | 底座两层（出厂本体 / 跨切片共享） |
| （新增，未来） | `observe` | 可观测切片（指标/日志/告警） |

**N:1 宿主绑定**：**一个 scope 至多绑定一个宿主 system**（`spec.system`）；**一个 system 可以承载多个 scope**——多个 scope 指向同一宿主 system 是显式允许的形态（如 `develop` 与 `devops` 落在同一台宿主系统上，各自成切片）。绑定属性写在 scope 侧（`spec.system` 指回宿主），lint 强制同 scope 不出现第二个宿主。

**三条 lint**（scheme 校验）：① `scopeRole=scope-agent` 的 scope 必须带域前缀；② 每个 scope 至多一个 scope-service；③ 一个 scope-service 至多绑一个 agent（**per-scope 唯一**：唯一性在 scope-service ↔ agent 之间成立，**不是**跨 scope 的全局双向唯一——多 scope 共宿主正是靠这条放开）。

**注册到 core（零 core 改动）**：`provides` 指向在册契约 → Interface Lint（op 集 ⊇ 契约）→ Rule checker 验 gate → 进入 scheme 域视图 → 控制台按域过滤。core 只需预有 `scope-contract` / `concern-contract` 两个 Interface；core 不知道 Concern 内部结构。

## 3. scope-service（域的唯一接缝）

ServiceDesc 的可选角色字段 `scopeRole: scope-agent`：

```yaml
metadata: { name: <切片>-scope, scope: <切片> }
spec:
  scopeRole: scope-agent                # absent=普通 service
  agentBinding: agent/<切片>-agent      # per-scope 唯一：一 scope 至多一个 scope-service，一个 scope-service 至多绑一个 agent
  concepts:                             # 概念宿主（业务层定义）
    kinds: [Concern]
    metrics: [<biz-metric>@<切片>]
  defaultWorkflows:                     # 默认 workflow（business-template）
    - {name: <biz>-reconcile, tier: business-template}
  provides:                             # 与 core 交互的唯一面
    - {interface: scope-contract, version: v1, impl: ops}
    - {interface: concern-contract, version: v1, impl: ops}
  rules:
    - {ruleId: R-BIZ-C1, type: lint, checker: concern-gate-check}
```

**UI 落地**：工作台切换=品牌行「系统工作台 ▼」下拉选择（不同 scope 不同工作台）；header 顶栏的「XX 工作台」tab 全部退场。

## 4. 默认 Workflow 层级 + Concern

**层级**：`builtin-default`（core 出厂，immutableNodes 不动）→ `business-template`（scope-service 的 `defaultWorkflows`，导入即带）→ `instance`（fork 副本，只改绑定值/审批档）。core 只认默认实现+契约。

**Concern（关注项）**：业务形态的 Monitor+AgentRun 声明，**只声明不执行**。概念权威已移入 CBS 仓（common-business-system）`docs/concerns.md`——定义/schema/编译映射/规则/场景全在该文件；core 侧只留 `core/scheme.yaml` kind=Concern 机读契约与 `concern-contract` Interface。机制承载方式（底层概念如何托起 scope 的 docType）见 [doctype-scope.md](doctype-scope.md)。

**BusinessMetrics 不建**：Metrics 已 appliesTo ServiceDesc（业务系统也是 ServiceDesc），业务指标 = Metrics@business scope；再建即双源。

## 5. 软隔离 session（同一 agent，两种形态）

scope-service 绑的 agent 跑两种 session 形态，差异只在注入：

| 切面 | 咨询态（人与文档，三段式） | 执行态（引擎与系统，workflow service 节点） |
|---|---|---|
| `sessionScheme` | `business-consult` | `business-exec` |
| `llmPrompt` | 业务形态 | **机制形态——必须了解 core 怎么实现** |
| `docsPolicy.read`（ref define） | `business/<scope>/*` + `shared/*` | 再加 `core/*` |
| `docsPolicy.onDemand` | `true`（可下钻） | `true` |
| `eventScopes` | 全域（不硬拦） | 全域 |
| 工具面 | global 只读集 | 本 scope ops（含写） |
| 产出 | **只有 draft**（人 apply 才生效） | op 执行结果（run 续行） |

- **隔离的是"默认看多少"，不是"能看到多少"**：默认 read 范围收敛减噪声，`onDemand=true` + 全域 `eventScopes` 保证随时下钻同一语境（soft 域）；
- **文档不做硬隔离**：涉及 service 的 agent 必须了解 core 实现（session/workflow/interface/event 机制面），只给业务视角不够；
- 对话回合规范见 session.md §4.1（读→答→盘→问→PLAN→确认→draft+中文小结→可改→apply→属性回整→对账）。

### 5.1 两级隔离：`isolation: soft | hard`

Scope 注册项的 `isolation` 字段承载**事件订阅与跨 scope 消费**的最终口径（缺省 `soft`；event.md 规则 19、agent.md 同账）：

| 级别 | 适用域 | eventScopes 语义 | 跨 scope 内部消费 | 缺声明后果 |
|---|---|---|---|---|
| **soft**（缺省） | `builtin` / `global` / `develop` / `devops` 内部控制面域 | **订阅路由 + 默认视图过滤**——只决定派发路由与默认看什么 | **允许**：跨 scope 内部消费不拦，无硬墙 | 缺 `eventScopes` 声明**不得**打断告警/审批链（链路照常，缺口可见不静默） |
| **hard** | `business` / 租户 / 敏感域 | **派发+消费双闸门**：AgentScopeGate 强制 `matchScope(event.scope, agent.eventScopes)`——不在范围内的事件严禁派发、严禁越界拉取或处理 | 不允许（越界命中记审计并转 `escalate: root` 或死信） | 告警必须**可见**（不静默丢弃）：越界路由与死信计数在观测面亮灯 |

判据：内部控制面域之间互通是常态（巡检→处置→告警链路横跨 builtin/global/develop/devops），硬拦会打断对账与审批闭环；business/租户/敏感域的边界是合规要求，必须机械强制。实现锚=`internal/flowbind/scope.go`（AgentScopeGate 双闸门），该行为即 hard 级语义的权威实现。

## 6. 与其他概念的关系

- **scope.md**：四层归属与名字解析不变，scope 注册面以本文 §2 为权威；
- **session.md**：两种 session 形态的机制层共用，铁律 1 只对咨询态适用；
- **workflow.md**：默认 workflow 层级 + Concern 执行落点（developer-loop 入口形态）；
- **interface.md**：`scope-contract` / `concern-contract` 两个 builtin 契约（归 core 系统所有，业务用 ops 实现）；
- **cli.md**：`--view core|business|all` 域过滤 + `get Concern` / `get ServiceDesc --scope business/<s>`（CLI 同源投影）；
- **CBS 仓**：`docs/concerns.md`（Concern 权威）、`specs/scope-domains.md`（域规范）、`docs/rules.md`（R-BIZ-13）、`docs/knowledge.md`（K-7/K-8）。

## 7. 可行性分析

| 风险 | 级别 | 说明 | 缓解 |
|---|---|---|---|
| scope 注册漂移（改文件不改 Scheme） | ⚠️ 中 | 散文件被误当权威 | Scheme=唯一权威；`core/scopes/` 只读物化导出；lint 对账注册表与导出一致 |
| 未注册 scope 落 builtin 被滥用 | ⚠️ 低 | 借缺省逃进 builtin | R-SCOPE-1 形态准入已拦路径形/拼形；builtin 落位留审计 |
| 双向唯一约束过死 | ⚠️ 低 | 一 scope 一 agent 限制并行 | per-scope 唯一（§2 三条 lint）；并行靠 scope 内 Task/workflow |
| 软硬隔离误配 | ⚠️ 中 | 敏感域误配 soft | isolation 属注册声明，改动走 Apply；hard 域越界必可见（观测面亮灯） |
| Concern 声明与执行劈叉 | ⚠️ 中 | 声明在业务层、执行在 core workflow | 编译映射表入 scheme，对账 BIZ-WF-5 加域一致态 |

**结论：可行。业务扩展=Apply 一个 scope-service；scope 注册进 Scheme 单轨管理；软硬两级隔离各安其位。**

## 8. 作用域形态准入（R-SCOPE-1）

### 8.1 误形成因（闸门缺一类形态）

- **路径形**：`system.yaml` 里把 `storage: systems/<s>/connector-ops/<name>.yaml` 的**路径前缀**抄进了 `scope:`。安装器按字面入库，于是同一系统的对象分居两个 scope——按 scope 过滤永远漏一半。
- **拼形**：`builtin-<s>`（如 `builtin-self-recursive-core`）把「层级」和「名字」拼成一个词；层级本该是 scope 第一段，不该长在名字里。
- 根因：`internal/apply/scope_admit.go` 原文明确「metadata.scope 四层物化词不在此判（那是寻址键）」——只判了 `spec.scopeRef`/`domains` 的域注册，**从不判 scope 本人形态**。

### 8.2 R-SCOPE-1 scope 形态准入（已落代码）

`apply.ValidateScopeForm`（`internal/apply/scope_admit.go`，测试 `scope_form_test.go`）在 apply 准入段拦：

- 放行：`builtin` / `global` / `<system>` / `<system>/<instance>`（以及存量 `core_system/default` 这类在册词——只收口确定的误形，不半翻转）；
- 拒绝：`systems/...`（路径形）、`builtin-...`（拼形）、段数 >2、空 scope；
- 报错给**正确形态建议**（`systems/stand-user-system` → 提示应为 `stand-user-system`）。

### 8.3 存量搬移与 rehome（缺该端点时挂起登记）

运行期搬 scope 需要在正确 scope 建新对象再删旧对象；匿名写面 apply 可过、**DELETE 恒 403**（`permission: denied write on global (subject=anonymous)`），只能建重不能删旧 → 会留重复（`self-recursive-core` 的 Task 迁 `global`、系统三件迁 `builtin` 同被挡住）。

**结论**：闸门已补齐（新写入不会再产生这两类误形），但**存量搬移缺一个能力**——加 `POST /v1/objects/{kind}/{name}/rehome?from=<scope>&to=<scope>`：一次事务搬 scope（乐观锁 + apply_log 留痕 + DocApplied 事件），比「删了重建」安全得多，也是以后作用域治理的常规工具。缺它时存量搬移无法闭环。

## 9. scope 命名规则（R-SCOPE-2 / R-SCOPE-3）

**R-SCOPE-2：scope 是切片名，不是实现体名字**。scope 回答「这是哪一块业务/职责的切片」，不回答「这是哪个系统」。system（ServiceDesc）是该切片的实现体，可以换实现（install/import/替换供应商）而切片名不变。推论：

1. scope 里**不出现 `-system` 后缀**（那是实现体的名字后缀）；
2. 一个切片可以有多个实现体（`deploy-system` 与未来的 `argocd-system` 都住 `devops`）——所以 scope 不能等于 system 名；
3. 切片名是**业务词**（develop/devops/user/business），不是技术词（system/service/agent）。

**R-SCOPE-3：域并入 scope，单轨收口**。域不再是独立层级，域 = scope 第一段：

```
scope = <域>            // builtin | global | develop | devops | user | business | observe …
      | <域>/<实例>      // 例：core_system/default、devops/prod
```

- `core` 域拆成 `builtin`（出厂本体）+ `global`（跨切片共享）；`shared` 就是 `global`，删词；
- 新增切片=新增一个 scope 词（注册进 Scheme，§2），不走「域 + system」两套登记；
- 判据：任意对象只回答一次「我属于哪块」——看 `metadata.scope` 第一段即可。

**命名与闸门的关系**：`R-SCOPE-1`（§8，已落代码）管形态（拒路径形/拼形）；`R-SCOPE-2` 管语义（名字对不对）——机判先做「scope 末段不得以 `-system` 结尾」这一条 lint，「是不是好切片名」仍需人审（切片划分是业务决策）。改名安全序：①先建新 scope 的对象（apply）→ ②`rehome` 搬旧对象（§8.3 缺该端点时挂起登记）→ ③删旧 scope 残留 → ④更新所有声明面（system.yaml / connector-ops / instance / 文档）。改名映射表见 §2。
