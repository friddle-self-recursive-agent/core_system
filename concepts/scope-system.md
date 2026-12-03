# ScopeSystem — 业务域层（scope-service / Concern / 默认 Workflow 层级 / 软隔离）

| 项 | 值 |
|---|---|
| K8s 对照 | Namespace 之上的"租户域"：与 builtin/global/system/instance 四层 scope 正交的**顶层域**（`core`/`business`/`shared`） |
| 形态 | 概念口径（本文）+ `core/scheme.yaml` 注册 + CBS 仓 `docs/concerns.md` / `specs/scope-domains.md` 业务语义 |
| 作用域 | core_system（机制/契约权威）；CBS 仓（业务语义权威，指针回指本文） |
| 状态 | 定稿（Concern→scope-service→域隔离→软隔离 session） |

> 本文是 scope 域口径的**单一权威**。scope.md / session.md / workflow.md / servicedesc.md / interface.md / cli.md 只留指针，不复制正文。

## 1. 为什么有这一层

core_system 是机制底座；业务语义（关注项、业务指标、业务 workflow）不属于机制层。本层把"业务扩展"从"改 core"变成"**在 scope 里 Apply 一个 scope-service**"——机制零改造，概念/默认流程/规则/agent 全在业务层自包含。

## 2. 域（Domain）：scope 的顶层切面

**目录即域+scope**（core 改目录、business 加目录）：

| 域 | 目录 | 覆盖 | 谁的视角 |
|---|---|---|---|
| `core/` | 现有 core 树改目录 | builtin、global 机制对象、`systems/builtin/*` | core 控制台 |
| `business/<system>/` | 新增物理目录 | business-system 自身 + 被导入系统（`origin.role=business`） | business 控制台 |
| `shared/` | 共用机制对象 | Event / Role / Provider / 底座 Workflow | 两台都可见（只读投影） |
| `devops/` | `systems/devops/`（第四域，域即目录） | devops 本体 scope-service（`scopeRole: scope-agent`、绑 `agent/devops-agent`，一 scope 一 service 一 agent）+ SRE workflow/页面/Metrics | devops 控制台（profile 默认 devops 域，shared 只读投影，`view=all` 过渡） |

- **各注册面统一加 `domains` + `defaultScope`**：`kinds` / `docTypes` / `eventTypes` / `metrics` / `workflow` / `Concern` 全部带域标注（scheme.yaml 机读）；
- **展示**：core 控制台默认 `view=core`（shared 折叠）、business 默认 `view=business`（shared 折叠）；`view=all` 过渡期默认，域标注齐后切分级默认；
- **隔离是切面、不是墙**：软隔离（见 §5），不硬拦跨切面信息。

## 3. scope-service（域的唯一接缝）

ServiceDesc 的可选角色字段 `scopeRole: scope-agent`：

```yaml
metadata: { name: <system>-scope, scope: business/<system> }
spec:
  scopeRole: scope-agent                # 新增字段；absent=普通 service
  agentBinding: agent/<system>-agent   # 双向唯一：一 scope 一 service 一 agent
  concepts:                             # 概念宿主（业务层定义）
    kinds: [Concern]
    metrics: [<biz-metric>@business]    # Metrics@business scope，不建 BusinessMetrics
  defaultWorkflows:                     # 默认 workflow（business-template）
    - {name: <biz>-reconcile, tier: business-template}
  provides:                             # 与 core 交互的唯一面
    - {interface: scope-contract, version: v1, impl: ops}
    - {interface: concern-contract, version: v1, impl: ops}
  rules:                                # 规则交互（R-TYPE）
    - {ruleId: R-BIZ-C1, type: lint, checker: concern-gate-check}
```

### 3.1 scope ↔ system 绑定（scope-management-system，2026-11-30 用户裁决）

- **一个 scope 只能绑定一个 system** 作为该 scope 底层「可自定义界面做解析」的宿主；绑定属性名 **`scope-management-system`**（指向 scope-management-system）。lint 强制：同 scope 出现第二个 `scope-management-system` 绑定 → 拒绝。
- **一个 system 可以绑定多个 scope**（system 是属性方）：如 deploy-system 同时被 devops（运维关注）与 business（商业关注）绑定——绑定写在 system 侧，scope 侧只有唯一指回。
- **UI 落地**：工作台切换=品牌行「系统工作台 ▼」下拉选择（不同 scope 不同工作台）；header 顶栏的「XX 工作台」tab 全部退场（#157 已实现下拉形态，本裁决把 tab 退场固化为规则）。
- 与既有三条 lint 并列：`scope-management-system` 绑定是第四条——scope 唯一宿主、system 多 scope 双向关系由 scheme 校验。

**三条 lint**（scheme 校验）：① `scopeRole=scope-agent` 的 scope 必须带域前缀；② 每个 scope 至多一个 scope-service；③ 一个 agent 至多绑一个 scope-service（双向唯一）。

**注册到 core（零 core 改动）**：`provides` 指向在册契约 → Interface Lint（op 集 ⊇ 契约）→ Rule checker 验 gate → 进入 scheme 域视图 → 控制台按域过滤。core 只需预有 `scope-contract` / `concern-contract` 两个 Interface；core 不知道 Concern 内部结构。

## 4. 默认 Workflow 层级 + Concern

**层级**：`builtin-default`（core 出厂，immutableNodes 不动）→ `business-template`（scope-service 的 `defaultWorkflows`，导入即带）→ `instance`（fork 副本，只改绑定值/审批档）。core 只认默认实现+契约。

**Concern（关注项）**：业务词形的 Monitor+AgentRun 声明，**只声明不执行**。概念权威已移入 CBS 仓（common_bussiness_system）`docs/concerns.md`（2026-11-30 用户裁决：Concern 概念归业务侧仓库）——定义/schema/编译映射/规则/场景全在该文件；core 侧只留 `core/scheme.yaml` kind=Concern 机读契约与 `concern-contract` Interface。机制承载方式（底层概念如何托起 scope 的 docType）见 [doctype-scope.md](doctype-scope.md)。

**BusinessMetrics 不建**：Metrics 已 appliesTo ServiceDesc（业务系统也是 ServiceDesc），业务指标 = Metrics@business scope；再建即双源。

## 5. 软隔离 session（同一 agent，两种形态）

scope-service 绑的 agent 跑两种 session 形态，差异只在注入：

| 切面 | 咨询态（人与文档，三段式） | 执行态（引擎与系统，workflow service 节点） |
|---|---|---|
| `sessionScheme` | `business-consult` | `business-exec` |
| `llmPrompt` | 业务词形 | **机制词形——必须了解 core 怎么实现** |
| `docsPolicy.read`（ref define） | `business/<scope>/*` + `shared/*` | 再加 `core/*` |
| `docsPolicy.onDemand` | `true`（可下钻） | `true` |
| `eventScopes` | 全域（不硬拦） | 全域 |
| 工具面 | global 只读集 | 本 scope ops（含写） |
| 产出 | **只有 draft**（人 apply 才生效） | op 执行结果（run 续行） |

- **隔离的是"默认看多少"，不是"能看到多少"**：默认 read 范围收敛减噪声，`onDemand=true` + 全域 `eventScopes` 保证随时下钻同一语境；
- **文档不做硬隔离**：涉及 service 的 agent 必须了解 core 实现（session/workflow/interface/event 机制面），只给业务视角不够；
- 对话回合规范见 session.md §4.1（读→答→盘→问→PLAN→确认→draft+中文小结→可改→apply→属性回整→对账）。

## 6. 与其他概念的关系

- **scope.md**：四层归属不变，本文加顶层域切面；
- **session.md**：两种 session 形态的机制层共用，铁律 1 只对咨询态适用；
- **workflow.md**：默认 workflow 层级 + Concern 执行落点（developer-loop 入口形态）；
- **interface.md**：`scope-contract` / `concern-contract` 两个 builtin 契约（归 core 系统所有，业务用 ops 实现）；
- **cli.md**：`--view core|business|all` 域过滤 + `get Concern` / `get ServiceDesc --scope business/<s>`（CLI 同源投影）；
- **CBS 仓**：`docs/concerns.md`（Concern 权威）、`specs/scope-domains.md`（域规范）、`docs/rules.md`（R-BIZ-13）、`docs/knowledge.md`（K-7/K-8）。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 域目录改造成本 | ⚠️ 中 | core 改目录/business 加目录 | storage 模板按域前缀解析；过渡期 view=all 不阻塞 |
| 双向唯一约束过死 | ⚠️ 低 | 一 scope 一 agent 限制并行 | 并行靠 scope 内 Task/workflow，不靠多 agent |
| 软隔离被误用为硬隔离 | ⚠️ 中 | 有人拿 eventScopes 硬拦 | 本文明确 eventScopes 全域；隔离只靠 docsPolicy.read 默认范围 |
| Concern 声明与执行劈叉 | ⚠️ 中 | 声明在业务层、执行在 core workflow | 编译映射表入 scheme，对账 BIZ-WF-5 加域一致态 |

**结论：可行。业务扩展=Apply 一个 scope-service；core 零硬编码、零新执行逻辑；软隔离保同语境理解总体。**

## 8. 作用域实测梳理（2026-12-03 用户令「作用域梳理下」）

### 8.1 实测清单（运行期快照，scope × kind）

| scope | 在册对象 | 判定 |
|---|---|---|
| `global` | Agent 1 · ConnectorOps 8 · DocumentDiff 1223 · Group 1 · Proposal 2 · Provider 6 · Role 1 · Template 3 · WorkService 6 · Workflow 8 · WorkflowPlan 164 | ✅ 跨系统共享运行期对象 |
| `builtin` | Scheme 1（`Scheme/default`） | ✅ core 出厂本体（暂只住 Scheme，偏少） |
| `self-recursive-core` | ServiceDesc 1 · ServiceInstance/headless 1 · ConnectorOps/dev-delivery 1 · **Task 8** | ❌ 用户裁决「这个作用域不存在」→ 系统对象进 `builtin`、Task 进 `global` |
| `stand-user-system` | ServiceDesc 1 | ✅ 系统自有作用域 |
| `systems/stand-user-system` | ConnectorOps 3（feishu/ldap/mail） | ❌ **路径形**：storage 模板路径被当成 scope 写进对象 |
| `developer-system` / `deploy-system` / `common-business-system` | ServiceDesc 各 1 | ✅ 系统自有作用域 |
| `core_system/default` | （文档面） | ⚠️ 两段合法，但系统段名与 ServiceDesc 名（self-recursive-core）不一致，目标态需统一 |

### 8.2 成因（不是「有人写错」，是闸门缺一类词形）

- **路径形**：`system.yaml` 里把 `storage: systems/<s>/connector-ops/<name>.yaml` 的**路径前缀**抄进了 `scope:`。安装器按字面落库，于是同一系统的对象分居两个 scope——按 scope 过滤永远漏一半。
- **拼形**：`builtin-<s>`（如 `builtin-self-recursive-core`）把「层级」和「名字」拼成一个词；层级本该是 scope 第一段，不该长在名字里。
- 根因：`internal/apply/scope_admit.go` 原文明确「metadata.scope 四层物化词不在此判（那是寻址键）」——只判了 `spec.scopeRef`/`domains` 的域注册，**从不判 scope 本人词形**。

### 8.3 R-SCOPE-1 scope 词形准入（已落代码）

`apply.ValidateScopeForm`（`internal/apply/scope_admit.go`，测试 `scope_form_test.go`）在 apply 准入段拦：

- 放行：`builtin` / `global` / `<system>` / `<system>/<instance>`（以及存量 `core_system/default` 这类在册词——只收口确定的误形，不半翻转）；
- 拒绝：`systems/...`（路径形）、`builtin-...`（拼形）、段数 >2、空 scope；
- 报错给**正确词形建议**（`systems/stand-user-system` → 提示应为 `stand-user-system`）。

### 8.4 迁移（三步，第 2 步当前被权限挡住）

1. ✅ 声明面修正（本轮已做）：`stand-user-system` 仓 `system.yaml` + 3 份 connector-ops 的 `scope:` 去路径前缀；instance 仓 `impl/feedback-workflow.md` 的 `builtin-self-recursive-core` → `builtin`。
2. ⛔ **运行期搬 scope**：需要在正确 scope 建新对象再删旧对象。匿名写面 apply 可过、**DELETE 恒 403**（`permission: denied write on global (subject=anonymous)`），所以现在只能建重不能删旧 → 会留重复。
3. ⛔ `self-recursive-core` 的 8 个 Task 迁 `global`、系统三件（ServiceDesc/ServiceInstance/ConnectorOps）迁 `builtin`——同被第 2 步挡住。

**结论**：闸门已补齐（新写入不会再产生这两类误形），但**存量搬移缺一个能力**——建议加 `POST /v1/objects/{kind}/{name}/rehome?from=<scope>&to=<scope>`：一次事务搬 scope（乐观锁 + apply_log 留痕 + DocApplied 事件），比「删了重建」安全得多，也是以后作用域治理的常规工具。缺它时本节的第 2/3 步无法闭环。

## 9. scope 命名规则：scope = 系统切片，不是 system 名（2026-12-03 用户裁决）

> 用户原话：「其中 scope 也有规则。作用域名字都不对。作用域名字应该是类比整个系统切片。比如 deploy-system 应该是 devops，develop-system 是 develop，stand-user-system 改成 user，以此类推。有更好的名字可以提案。」

### 9.1 R-SCOPE-2：scope 是切片名，不是实现体名字

**scope 回答「这是哪一块业务/职责的切片」，不回答「这是哪个系统」**。system（ServiceDesc）是**该切片的实现体**，可以换实现（install/import/替换供应商）而切片名不变——这正是 scope 存在的理由：切片稳定，实现可换。

推论：
1. scope 里**不出现 `-system` 后缀**（那是实现体的名字后缀）；
2. 一个切片可以有多个实现体（`deploy-system` / 未来 `argocd-system` 都住 `devops`）——所以 scope 不能等于 system 名；
3. 切片名是**业务词**（devops/develop/user/business），不是技术词（system/service/agent）。

### 9.2 改名对照表（本轮裁决 + 提案）

| 现 scope（=system 名） | 目标切片 | 备选提案 | 切片语义 |
|---|---|---|---|
| `deploy-system` | **`devops`** | `ops`（更短，但丢掉「dev」一半语义） | 部署/发布/运维/环境 |
| `developer-system` | **`develop`** | `dev`（最短）、`build`（只覆盖构建，太窄） | 研发：拉码/分支/编辑/构建/提交/验收 |
| `stand-user-system` | **`user`** | `identity`（更准但偏认证，用户域还含绑定/通知） | 用户/身份/绑定/通知通道 |
| `common-business-system` | **`business`** | `biz`（最短） | 业务约束层（StateModel/Finance） |
| `self-recursive-core` | —（本体不是切片） | — | 按 §8 裁决拆到 `builtin`（系统本体）+ `global`（Task） |
| `builtin` / `global` | 不变 | — | 底座两层（出厂本体 / 跨切片共享） |
| （新增，未来） | `observe` | `metrics` / `sre` | 可观测切片（指标/日志/告警），现在这些能力散在 devops 里 |

**我的推荐取舍**：`devops` / `develop` / `user` / `business` 四个全写——它们既是业务词又不歧义；`dev` 和 `biz` 省两个字母但和变量名/缩写混在一起时更难读，不建议为短而短。

### 9.3 命名与现有闸门的关系

- `R-SCOPE-1`（词形，已落代码）：管**长得像不像 scope**（拒路径形/拼形）。
- `R-SCOPE-2`（本节的语义，尚未可机判）：管**名字对不对**——`deploy-system` 词形合法但语义错（它是实现体名）。机判形态先做「scope 末段不得以 `-system` 结尾」这一条（可 lint），「是不是好切片名」仍需人审（切片划分是业务决策）。
- 改名顺序（安全序）：①先建新 scope 的对象（apply）→ ②`rehome` 搬旧对象（缺该端点，见 §8.4）→ ③删旧 scope 残留 → ④更新所有声明面（system.yaml / connector-ops / instance / 文档）。

### 9.4 由此收口一个概念矛盾：**「域（Domain）」并入 scope，取消双轨**

本文 §2 现存两级分类是**并行双轨**，这是真正需要优化的不合理处：

| 轨 | 取值 | 用途 | 问题 |
|---|---|---|---|
| 域 Domain | `core` / `business` / `shared` | 顶层切片（谁管什么） | 只有三档，粗到无法承载 devops/develop/user 这类切片；且与 scope 无映射规则 |
| scope | `builtin` / `global` / `<system>` / `<system>/<instance>` | 物化寻址键（对象住哪） | 用 system 名当切片名（§9.1 已判错） |

两级各自成体系、又都声称自己描述「切片」，结果：`deploy-system` 既是 system 名又是 scope 值，而它属于哪个「域」没有任何机读声明——**同一个问题有两套答案，且两套都不完整**。

**收口口径（R-SCOPE-3）**：`域` 不再作为独立层级存在，**域 = scope 第一段**：

```
scope = <域>            // builtin | global | develop | devops | user | business | observe …
      | <域>/<实例>      // 例：core_system/default、devops/prod
```

- `core` 域 → 拆成 `builtin`（出厂本体）+ `global`（跨切片共享）；`shared` → 就是 `global`，删词。
- `business` 域 → 就是 scope `business`（原 common-business-system 的切片）。
- 新增切片（devops/develop/user/observe）= **新增一个 scope 词**，不再走「域 + system」两套登记。
- 判据：任意对象只回答一次「我属于哪块」——看 `metadata.scope` 第一段即可，不再需要「域」字段二次声明。

这样 §2 那张「域 / 目录 / 覆盖 / 谁的视角」表可以退休（历史保留在 git），scope 一张表说完全部。
