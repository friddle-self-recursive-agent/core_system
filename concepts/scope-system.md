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

## 8. 引擎级落地（#170 C1-C4）

> 本节是 scope 引擎面的落地锚（C1 Scope 一等对象 → C2 kind 按 scope 绑定 → C3 system 安装翻译器 → C4 wake 声明化）；概念口径以 §1-§5 为准。

### 8.1 C1 Scope 命名空间注册表（已落：scheme.scope_registry + kind=Scope）

- **声明面**：`Scheme.spec.scopes: []ScopeDecl{name, parent?, system?, bindings?}`——`system`=宿主绑定（§3.1 **scope-management-system** 同词形，一个 scope 至多一个宿主；一 system 多 scope 合法）。
- **对象面**：builtin kind `Scope`（storage `core/scopes/<name>.yaml`，scope=builtin）把域 namespace 物化为可查询对象；五个内置域对象随 docsRoot 种子导入（`core/scopes/*.yaml`）。
- **自注册**：builtin 五域 `core/business/shared/devops/develop` 启动即在册（声明缺席也在册——域 namespace 不是「声明了才存在」的词表，是引擎既有事实的显式化）；`dev` 是 `develop` 的声明别名（developer-system 既有词形）。声明同名词形覆盖内置缺省。
- **判定面**（单点导出）：`Scheme.LookupScope` / `ScopeRegistered` / `ValidateScopeRegistered`；`RegisterScope` 供安装翻译器运行期注册（声明面优先，动态注册不覆盖权威声明）。空词=不涉域恒放行。
- **admission 接线（已落 apply ③c）**：`ServiceDesc.spec.scopeRef` / `spec.domains` 与 `Agent.spec.eventScopes` 的域 namespace 未注册=写路径拒绝并列出在册域（`internal/apply/scope_admit.go`）。`metadata.scope` 四层物化词（builtin/global/`<system>`/`<instance>`）不在此判——那是「目录即 scope」的寻址键，与顶层域 namespace 正交（误判会把存量系统 scope 全部拦死）。
- **热刷新**：声明域随 `Scheme.Replace` 原子生效；动态注册由安装翻译器在启动/apply 后重放。

### 8.2 C2 KindView（`(scope,kind)` 字段视图/必填闭集）

- **声明面**：`ScopeDecl.bindings: []ScopeBinding{kind, required[], defaults}`——kind 全局唯一（Metrics/ServiceDesc/Workflow…），按 scope 绑定字段视图；不是 kind 繁殖（BussinessMetrics 不建）。
- **继承**：子域未声明该 kind 时沿 `parent` 逐级向上找（子域声明=覆盖/加严；至多 8 层防环）。
- **写路径**：apply ③c 按 `(scope,kind)` 查绑定——`required[]` 字段（点号路径）缺席/空值=admission 拒绝并列出全部缺字段；`defaults` 只在声明面显式给出时注入（零声明零字节翻转）。读面 `/v1/scheme` 直出 `spec.scopes` 绑定声明，控制台按域投影。
- **兼容**：零绑定=既有行为面零翻转；存量对象首次写回时按绑定校验。

### 8.3 C3 system 安装翻译器（`cmd/cored/system_translate.go`）

- **输入**：`ServiceDesc`（`systems/<s>/system.yaml`，即安装清单）+ 安装模板目录（`CORE_SYSTEM_INSTANCE_ROOT`；缺省取 docsRoot 同级 `core_system_instance`）。
- **翻译**：① system 自带 `scope`/`domains`/`scopeRef` → 运行时 Scope 注册表；② `spec.defaultWorkflows[]` → Workflow 对象物化（缺对象才写，模板 `examples/workflows/<name>.yaml` 或 `workflows/<name>.yaml`，全走 apply 同一闸门）；③ pages 已是 ServiceDesc 读面既有投影（`/v1/objects` + 控制台域过滤），无需二次物化。
- **幂等/失败语义**：已存在同名 Workflow=跳过不覆盖；单 system 失败只记 skipped、不阻塞启动。启动翻译早于 flowbind 存量枚举，新对象随即可被 materializer 看到。
- **闭环**：#166 的 `builtin-devops-core` 缺席由本翻译器在启动时补齐；#165 的重启自循环拉起依赖 C4 声明表 + wake 桥。

### 8.4 C4 wake/escalate 声明化（`EventType.wake`）

- 事件注册行新增 `wake: bool`：`Escalate` / `LoopRequested` 在核心 scheme 声明 `wake: true`；`cmd/cored/wake_bridge.go` 按声明决定是否 `POST /wake/spawn`，不再是硬编码类型白名单。
- 部署面 `CORE_SYSTEM_WAKE_TYPES` 显式清单仍优先（逃生阀）；事件未注册/scheme 缺席时回退既有两型（纯投影/测试零翻转）。
- 拉起结果回填 wake 投影 sessionId/status 的既有链路不变（#49 回执）。

### 8.5 验收映射

1. Scope 对象可注册/查询 + 未注册引用被拒 → §8.1（kind=Scope 对象 + apply ③c）。
2. system.yaml apply 后 workflows/scope 绑定物化 → §8.3（启动翻译；apply 热路径复用同一函数）。
3. 按 scope 绑定的必填闭集拒绝并列出缺字段 → §8.2。
4. devops 工作台 workflow 页 → builtin-devops-core 对象由 §8.3 物化，页面走既有 workflows 模块。
5. Escalate 按声明拉起 + wake 投影回填 → §8.4。
6. 契约测试 → `internal/scheme/scope_binding_test.go`、`internal/apply/scope_admit_test.go`、`cmd/cored/system_translate_test.go`、`cmd/cored/wake_bridge_test.go`。
