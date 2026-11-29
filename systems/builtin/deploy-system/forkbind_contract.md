---
name: builtin-deploy-system-forkbind-contract
docType: ForkBindContract
scope: builtin
labels: {domain: platform, aspect: deploy-forkbind}
ownerRefs: [{kind: ServiceDesc, name: builtin-deploy-system}]
issueRefs: [friddle-self-recursive-agent/core_system_workservice#98]
---
# ForkBindContract — 安装后 fork 询问与 rebind 契约（issue#98）

> 权威链：`goal.md` A1（TemplateFound→ApprovalNeeded 询问留痕）→ `system.yaml`（install-workflow，
> watch [InstallRequested, TemplateFound]）→ `deploy-design.md` §rollout `askGate.sameFamilyAs:
> "issue#98 fork-bind ask"` → I `impl/deploy-system.md` §8（同族判定）→ 本文件（专属契约词形）。
>
> 位置声明：本文件只声明**询问词形、fork→rebind 步骤契约、页面导入默认值、模板切换判据与台账字段**，
> 不含任何具体 GitHub org/repo、机器或凭据值。执行接线（W connectors / workflow 引擎）不在本文件范围，
> 落地状态见 §8。D/core/scheme.yaml 全局禁改，本文件对 scheme 的一切诉求记为交接项，不直接改。

## 1. 询问词形：TemplateFound → ApprovalNeeded（ask-fork）

安装动作收尾时（ServiceDesc 六面体骨架已 apply、服务健康探针通过），agent **主动发起一轮** fork 询问；
该询问不依赖用户记得主动请求。词形契约：

| 项 | 词形 | 说明 |
|---|---|---|
| 触发事件 | `TemplateFound` | scheme.yaml:427 已注册（source=connector，dedup=`<org>:<template>`，route=workflows/deploy-system-workflow） |
| 询问判定 | `ApprovalNeeded` | 复用 W `connectors/dsh` ErrApprovalNeeded 同族闸（deploy-design.md rollout.askGate）；询问先行留痕，不先执行后补记 |
| 询问载荷 | `ask-fork` 四元组 | `{template, sourceCommit, forkRepo, rebindTarget}`，语义见 §2 |
| 答复分支 | `fork` / `keep-builtin` | 二值；`fork`→§2 rebind 链，`keep-builtin`→§3 |
| 超时/拒绝 | 默认 `keep-builtin` | 未答复或拒绝不阻塞安装结果，builtin 绑定保持原状 |

四元组字段定义（值全部来自安装现场的观测，不允许猜测）：

- `template`：本次安装命中的 WorkServiceTemplate Ref（org/repo 形态的来源声明）。
- `sourceCommit`：安装当时模板仓解析到的 commit SHA（台账与未来 diff 的锚，缺 commit 的模板=显式缺口，不发询问）。
- `forkRepo`：询问里给用户的建议 fork 目标（用户目录下同名 repo）；用户可改名，以答复为准。
- `rebindTarget`：fork 落地后本机工作目录锚（gitfs 挂载路径词形，不含机器私域值）。

## 2. fork → rebind 步骤契约（答复=fork 时）

fork 与 rebind 是两个动作、两道边界：fork 是外部副作用（GitHub 侧），rebind 是本系统对象变更
（ServiceDesc Ref），各自独立留痕、独立可回退。

| 步 | 动作 | 边界与契约 | 失败口径 |
|---|---|---|---|
| F1 | fork 模板仓到用户 GitHub 账户 | 经 connectops-gh 执行（op 词形 `fork-repo`，**未接线**，见 §8）；凭据面只经既有 opsauth 通道，任何凭据值不入公开仓/文档/台账 | fork 失败=显式阻塞，**保留原绑定**，产 Event(warn) + 台账 `status: fork-failed`；不静默降级 |
| F2 | clone/挂载 fork 到 rebindTarget | 走既有 gitfs connector（🟢 在位）；workdir 隔离沿用 install 同款（每绑定一个独立目录） | 挂载失败同 F1：保留原绑定，显式阻塞 |
| F3 | rebind Apply：ServiceDesc 绑定锚改指用户 fork | 走既有 Apply + 审批闸（approval-gate 同族），不直接写库；变更对象=ServiceDesc 的 `origin`（新增可选声明，见下）与 `implementationRef`/`docs` 类 Ref 的来源锚 | Apply 被驳回=停在 AwaitingApproval→Failed，fork 仓保留但绑定不变（可重发或删除） |
| F4 | 重装一致性校验 | 对 fork 目标跑既有 `version`/`healthprobe` op（deploy-design.md rollout 门），确认新源可用后才把 run 收束为 Reporting | 校验 blocked=结论 `[decision:blocked]`，绑定回退判定见 §6 |

ServiceDesc 侧 rebind 声明形状（目标词形；`origin` 为可选字段，不声明=follow builtin 上游）：

```yaml
# ServiceDesc.spec 追加（示意，具体 apply 由审批闸驱动）：
origin:
  mode: fork                # builtin（默认，缺省字段）| fork
  repo: <用户 fork 仓 Ref>   # org/repo；实例私域值不入本文档
  commit: <fork 时基点 SHA>  # = 询问四元组 sourceCommit
  rebindTarget: <本机目录锚>  # gitfs 词形路径
  rebindRun: <本次 run id>    # 回溯到台账（§6）
```

## 3. keep-builtin 分支（答复=否 或 未答复）

- 绑定完全不变：`origin` 不声明（或保持 builtin），升级/重装继续 follow builtin 上游模板。
- fork 询问与答复照常进台账（§6），`status: keep-builtin`。
- 已装服务、页面导入状态均不受影响（页面导入由 §4 独立开关控制，与 fork 答复解耦）。

## 4. builtin-deploy-service 页面导入默认值

- 默认：安装 `builtin-deploy-service` 成功即**自动导入页面声明**（SRE 监控面：运行状态/runtime/异常/
  资源占用，scope=devops metrics），无需用户再单独申请挂载——同构于 common_bussiness_system 的
  system-import（导入即带页面）+ page-mount（挂载人审）两段，builtin 侧把两段合为安装内默认一步。
- 开关：`spec.pageImport: {default: on, overridable: true}` 词形——安装请求/ServiceDesc 可显式
  `pageImport: off` 关闭；未声明=on。关闭时不导入页面，其余安装动作照常。
- 页面导入动作仍产留痕（台账 `pageImport: applied|skipped(off)`），可单独回退（删页面对象）不影响服务本体。

## 5. stand-deploy-service 模板切换判据

未来以 `stand-deploy-service` 模板目录（k8s / docker 部署形态 + 各自文档）替代/并列 builtin 模板，
切换判据三条同时满足才切，任一不满足保持 builtin：

1. **scope 相同**：候选模板声明的 scope 与现行安装 scope 完全一致；
2. **模板可用**：候选模板仓可达且解析出有效 commit（同 §1 sourceCommit 口径，缺 commit 不切换）；
3. **切换留痕**：切换本身产 ApprovalNeeded（同族询问闸）+ 台账 `templateSwitch` 条目，
   记录 from/to 模板与两侧 commit，可按台账回退到 from。

同 scope 下多模板并存时以 stand 为默认来源（builtin 退为 fallback）；这是**未来切换点**，
当前安装源仍为 builtin（落地状态见 §8）。

## 6. 审计台账字段（forkbind 台账行）

每次 ask-fork 询问产生一行台账（ops DB，install 全程审计同一库），字段：

| 字段 | 内容 |
|---|---|
| `who` | 发起安装的用户/agent 身份（既有审批主体） |
| `when` | 询问与答复两个时间戳 |
| `template` / `sourceCommit` | 源模板 Ref 与安装时 commit（§1 口径） |
| `forkRepo` | 实际 fork 目标（答复=fork 才有） |
| `rebindTarget` / `rebindRun` | 新绑定目录锚与本次 run id |
| `status` | `asked` / `fork-ok` / `fork-failed` / `keep-builtin` / `rebind-rejected` |
| `pageImport` | `applied` / `skipped(off)` / `n/a` |

回退口径：`fork-ok` 且 rebind 已生效 → 回退=反向 Apply（origin 回 builtin，同走审批闸）+ fork 仓保留不删
（用户资产）；`templateSwitch` → 回退=按 from 模板重装（幂等闸复用 deploy-design.md rollout.idempotency）。

## 7. 与相邻机制的关系

- 与 goal A1 询问族：ask-fork 是 TemplateFound→ApprovalNeeded 同一闸的第二个应用点（第一个是安装确认本身）。
- 与 deploy-design.md §rollout `askGate.sameFamilyAs: "issue#98 fork-bind ask"`：本文件是该钩子的展开。
- 与 I `impl/deploy-system.md` §8：那边记同族判定与接线边界，本文件记契约词形；两侧以四元组/台账字段互引。
- 与 issue#96（三仓 submodule 拆分）：#96 解决仓的物理形态，本契约解决安装后的派生与绑定，互不替代。
- 与 system-import / page-mount（common_bussiness_system）：词形同构，builtin 侧默认合流（§4）。

## 8. 落地状态（诚实边界，2026-11-29）

| 条款 | 状态 | 证据/缺口 |
|---|---|---|
| TemplateFound/InstallRequested 事件注册 | 🟢 在位 | D/core/scheme.yaml:426-427,460-461 |
| 询问闸同族（ErrApprovalNeeded / 审批主干） | 🟢 在位 | W `connectors/dsh`、deploy-design.md rollout.askGate |
| gitfs 挂载 / healthprobe / version op | 🟢 在位 | W `connectors/gitfs`、`connectors/deployhealth`（impl §7 六例单测） |
| connectops-gh `fork-repo` op | 🔴 未接线 | W connectors 无 fork 词形；需 gh connector 侧扩 op（交主 agent） |
| ask-fork workflow 节点 + 四元组询问载荷 | 🔴 未接线 | install-workflow 对象本身未建（impl §0 审计行）；本文件只落词形 |
| ServiceDesc `origin` 字段 | 🔴 目标词形 | scheme.yaml 禁改，准入/校验交主 agent |
| 页面导入 default-on 开关 | 🔴 目标词形 | 依赖安装链 postInstall 自动登记（impl §0 🟡 项） |
| stand-deploy-service 模板目录 | 🔴 未建 | 未来切换点（§5 判据先行声明） |
| forkbind 台账行 | 🔴 未接线 | 字段词形已定（§6），落库点随 ask-fork 节点接线 |
