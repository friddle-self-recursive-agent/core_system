# 标准 Service 设计使用规范（template —— 建新系统时复制本模板起步）

> 依据：concepts/servicedesc.md（ServiceDesc=意图全集，What/Why/约束，绝不回答 How）、doctypes/README.md（DocType 强制级别）、systems/builtin/*（自举样板）、ServiceDesc spec 口径（permissionRole/ops 作业面）。
> 落位：新系统=独立目录 `systems/<name>/`（一个目录=一个 ServiceDesc）+ 本仓 or 独立仓（业务系统按 common-business-system 的 system-import 标准格式接入）。

## 0. 什么时候建 Service（vs 只写 Workflow）

| 你要做的事 | 载体 |
|---|---|
| 一类持久能力（有目标/规则/实例/agent 长期运转） | **ServiceDesc 系统**（本模板） |
| 一次事件触发的流程编排 | Workflow 对象（standard-workflow.md 模板），在 systemBindings 里引用本系统 |

## 1. 系统清单骨架（目录形）

```
systems/<name>/
  system.yaml          # ServiceDesc 元数据+spec（下方骨架）
  goal.md              # Goal（required）：intent + acceptance（acceptance 必须可验证——Verifying 判据）
  desc.md              # Desc（required）：overview + boundaries（是什么/不是什么）
  rule/*.md            # Rule（default）：约束，ruleId 稳定编号；lint 型必须挂 checker
  workflow-design.md   # WorkflowDesign（optional）：给人看的功能流设计（非可执行）
  metrics.md           # Metrics（default）：指标+阈值
  deploy-design.md     # DeployDesign（optional）：envs + rollout
  code-design.md       # CodeDesign（optional）：modules
  interfaces/*.yaml    # Interface（optional）：能力契约（别系统可 ops 实现同一契约接入）
```

## 2. system.yaml 权威骨架（复制后逐段填）

```yaml
---
name: <name>                        # kebab-case；目录名=系统名
docType: ServiceDesc
scope: global                       # global（业务/平台系统）| builtin（自举最小集）
labels: {domain: <域>}
finalizers: [core/<清理钩子>]        # optional：删除前执行的外部清理
---
# <name> —— <一句话定位>

spec:
  goalRef: goal.md                  # 必须
  descRef: desc.md                  # 必须
  implementationRef: system://<instance-repo>/impl/<name>.md   # 设计（非实现）在 instance 仓
  codeRepoRef: ref/<code-repo-ref>  # optional：代码仓引用（按能力不点名）
  docs:                             # 其余按 DocType 注册表（doctypes/README.md 强制级别）
    - rule: <一句话硬约束>
  workserviceRefs:                  # 依赖的外部系统（Ref/WorkService 引用；builtin 零外部依赖则省）
    - {capabilities: scm, ci}       # 按能力引用，不点名实现
  connectors: [dsh, gitfs]          # 本系统 connectors（builtin 最小集；用法型驱动不进 builtin）
  interfaces:                       # optional：本系统提供的契约面（provides）
    - {interface: <contract>, version: v1, impl: builtin|ops}
  provides:                         # optional：能力声明
    - {interface: <contract>, version: v1, impl: builtin|ops}   # impl=builtin 进程内直调 | ops 外部接入
    - {ops: <ops-name>, provider: <provider>, workflow: simple-shot, note: "<一句话>"}
  permissionRole:                   # optional：执行单元作业面权限（P7 权限随文档授予）
    - role/<name>-ops
  instances:                        # 期望实例清单（像 replicas）
    - name: <instance-name>
      agentRefs: [agent/<agent>]    # service 内部 agent（session 驱动执行——workflow.md §1.3）
status: {}                          # 空。Desc 无 Status，Status 长在 Instance
```

## 3. goal.md / desc.md 骨架（样板=systems/builtin/developer-system/）

```markdown
---
name: <name>-goal
docType: Goal
scope: <name>
ownerRefs: [{kind: ServiceDesc, name: <name>}]
---
# Goal — <name>

## intent
<系统必须干什么——一句话使命+能力边界（如「builtin 零外部依赖，远端只是节点绑定变体」）>

## acceptance
- A1. <可验证判据：动作→预期，含量化词（p95/N%/可回溯）>
- A2. <红线判据：100% 执行/无旁路>
- A3. <产物判据：入库/命名/可追溯>
- A4. <失败判据：失败→Event→谁 5min 可达>
- A5. <闭环判据：「开始的循环」检查——commit→Event→Agent→…→Status>
```

desc.md 同构（`docType: Desc`，`## overview` + `## boundaries`——boundaries 用「是/不是」两栏）。

## 4. 设计规则（逐条硬约束）

1. **What/Why/约束 only**：Desc 只声明意图——不含 Status（长在 Instance）、不含实现说明（"我用 X 实现了它"= Instance 侧 ImplDoc）、不含外部系统本体（只有引用）；
2. **紧急不打折**：紧急变更时 ServiceInstance 与代码**同批落地**——不存在"只改声明不绑实现"；一致性由 Workflow 对账追平；
3. **未注册 DocType 拒收**：目录里不能随便加文件（Scheme 闸门）；新 DocType=先注册再用；
4. **acceptance 必须可验证**：Goal.acceptance 就是 Verifying 相位的判据来源——写了"系统应该稳定"这种不可验证句=打回；
5. **权限随文档授予**：`permissionRole` 绑 Role 文档（`Role.permissions` 以 `{scope, actions}` 条目声明），系统文档同步标注；
6. **一个 Service 一个 Agent**：instances[].agentRefs 挂负责 agent；service 内部 agent 执行载体=session（引擎为它开会话，contextPassing 传入上一轮上下文）；
7. **作业内容声明在 ops**：workflow unit=service 节点只声明 service+op，作业内容=ops[].job——develop=拉代码/分支/编辑/build/提交、deploy=部署/重启；
8. **系统树父子明确**：`spec.parent` 指向已登记上级系统，缺省为空表示根系统；子级由各系统声明反查，默认最多 6 层（`spec.runtime.systemTree.maxDepth` 可调）。资料、工作流作用域、规则与权限按系统子树继承；非法上级（未登记、自指、成环、超层）拒绝写入；
9. **generation 追赶**：spec 变更 `metadata.generation`+1，Instance `status.observedGeneration` 追它——收敛进度一眼可见；
10. **数据零编造**（R-ENG-9）：一切投影/统计只呈现真实账目源，空态诚实显示。

## 5. 执行单元作业面（与 workflow 的对接）

workflow 节点引用本系统时（unit=service）：

```yaml
# workflow 侧
- {name: develop, phase: Executing, unit: service, service: <name>, op: develop,
   contextPassing: {fields: [planItem, judge, issue]},    # 必传上一轮上下文
   permissionRole: role/<name>-ops}
```

| op | 作业内容（ops[].job） | 完成信号 |
|---|---|---|
| develop | 拉代码/建分支（agent/ 前缀）/编辑/build/提交 | ServiceSessionCompleted（心跳终结） |
| acceptance | 逐条解释执行 verification.conditions 验收清单 | 同上（结论带 decision 形态可驱动判断边） |
| deploy | 按 DeployDesign.envs 升序发布/重启 | 同上 |

**执行链规范**：apply 触发后先 plan session（PlanDoc+设计文档，可见可下钻）→ service 节点执行 → verify → 反馈——参照 standard-workflow.md §2/§4。

## 6. 设计检查清单（apply 前逐条过）

- [ ] goal.md 有 acceptance 且每条可验证（探针/命令/查询形态）
- [ ] desc.md boundaries 写了「不是什么」（概念边界清晰）
- [ ] Rule 条目带 ruleId；lint 型规则挂了 checker（lint/*.sh 在册）
- [ ] instances[].agentRefs 挂了负责 agent；agent spec.mode 与用途匹配（执行=headless）
- [ ] workserviceRefs 按能力引用不点名；connectors 最小集
- [ ] permissionRole 绑定的 Role 对象已在册（scope/actions 条目完整）
- [ ] interfaces 声明的契约有 impl 标注（builtin 进程内 | ops 外部接入）
- [ ] 目录内全部文件 docType 已注册；metadatainfo 侧车随行（R-DOC-6）
- [ ] instance 仓有对应 impl/<name>.md（设计↔实现 1:N trace，R-DOC-9）
- [ ] status: {} 留空（Status 是 Instance 的事，手填=R-BIZ-2 反模式）

## 7. 反模式清单（出现即打回）

| 反模式 | 违反 |
|---|---|
| Desc 里写实现说明（"用 gitlab CI 实现"） | §3.1：实现=ImplDoc（Instance 侧） |
| 紧急修复只改声明不改实现 | §3.2：声明与实现同批落地 |
| Goal.acceptance 写不可验证的形容词 | §3.4：Verifying 判据无锚 |
| 目录里塞未注册 DocType 文件 | Scheme 闸门拒收 |
| Status 手填进 ServiceDesc | P2：Status 长在 Instance；R-BIZ-2 手填现状 |
| 用平铺分组代替系统树，或上级指向未登记/成环系统 | §3.8：parent/child 系统树，默认 6 层可调 |
| 凭据明文进 docs | provider.md：auth.secret 引用式，公开仓只见引用 |
| 数据/统计手编 | R-ENG-9：零编造，只从账目源推导 |
