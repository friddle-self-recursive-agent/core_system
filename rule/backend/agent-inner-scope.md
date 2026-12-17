---
name: rule-agent-inner-scope
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — agent.inner 需求路由边界

> 2026-12-17 用户裁定。`https://agent.inner.code27.cn/`（=cored 私有控制台实例入口）里提出的需求，按层次分流；底层概念与 scheme 需求**不在实例侧实现**。所属：[rule.md](../rule.md) 规则目录，后端分组。

## R-INNER-1 底层概念与 scheme 需求不落实例

从 agent.inner（cored 控制台实例）使用中产生的需求，先分层再动手：

| 需求层次 | 承载通路 | 禁止 |
|---|---|---|
| **底层概念 / 设计定义**（concepts/、core_design/、相位词汇、对象模型、规则语义） | **默认提交 GitHub issue**（core_system / core_design 仓），或直接修改 cored 源代码 | ❌ 在 agent.inner 实例侧（对话产物、实例文档、临时对象）"就地实现" |
<<<<<<< HEAD
| **scheme 需求**（spec 结构、runtime 段、形态、校验、admission） | **提交 GH issue 或直接改 cored 源代码**（scheme 契约+解析面+admission 同批），实例 scheme-runtime.yaml 只落**声明值**不落结构 | ❌ 只改实例 YAML 发明引擎没有的结构/形态 |
=======
| **scheme 需求**（spec 结构、runtime 段、形态、校验、admission） | **提交 GH issue 或直接改 cored 源代码**（scheme 契约+解析面+admission 同批），实例 scheme-runtime.yaml 只落**声明值**不落结构 | ❌ 只改实例 YAML 发明引擎没有的结构/形态 |
>>>>>>> origin/main
| **实例层配置与使用**（声明值调整、对象 CRUD、会话操作、页面操作） | agent.inner 控制台就地操作（既有通路不变） | — |

## R-INNER-2 判据与留痕

- 判据一句话：**改动若需要动引擎/设计文档才能生效=底层需求→GH 或 cored 源码；只改声明值/用现有能力即可生效=实例层→就地**。
<<<<<<< HEAD
- GH issue 提交带实例证据（run 号/页面形态/复现步骤），交付链=issue→判官分域→cored 源码/设计文档批次（issue-judge.md 同源）。
=======
- GH issue 提交带实例证据（run 号/页面形态/复现步骤），交付链=issue→判官分域→cored 源码/设计文档批次（issue-judge.md 同源）。
>>>>>>> origin/main
- 实例侧不得为绕开引擎缺口而在对话/临时文档里自建平行机制（发现缺口=提 issue，不是实例侧打补丁）。
