---
name: design-five-laws
docType: Concept
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# 设计五律（scheme 驱动设计的统一方法）

> 规则面锚：[R-ENG-22](/rule/rule_eng.md)。任何设计（新功能/新产物/新连接）必经五步；本文是该律的展开与先例索引。

## 律一：先有内置设计文档

设计先落 builtin 设计文档（本仓 Doc/Concept），写清问题、判据、词形。判据：没有文档的代码不带进主干。

## 律二：文档配 scheme

设计文档必须有对应 scheme 描述：kind 注册 + 字段词形 + 校验词形。文档与 scheme 一一对应，改一必改二。scheme 注册闸（未注册=400 词形）是这条律的机读执行者。

## 律三：代码 = scheme 的翻译器

实现层不发明第二词形。代码只把 scheme 声明翻译成行为；词形冲突时 scheme 是唯一权威（判定边界见 R-ENG-4）。反例：前端手抄终态闭合集 3 份已漂移（#396）。

## 律四：连接走 scheme + 固定机制

模块间连接（事件/触发/产物引用/渲染分发）不经点对点硬编码——统一经 scheme 声明 + 固定机制完成。固定机制目前四个：adapter registry（#394 RenderAdapter）、capability 矩阵、事件总线词形（dedup 语义键声明化）、关闭判据面（#395）。点对点私约一律立案。

## 律五：脚本也 ref

凡可执行件——哪怕 builtin 自带脚本/内联命令——一律以 ref（对象引用/仓库路径+digest）声明与引用，禁止内联裸串。builtin 无豁免（对齐 R-ENG-3：每次变更必定提交，不存在「运行时改代码」）。

## 先例索引

- #394：产物消费面 RenderAdapter（律三/律四 直接受益者）
- #395：统一性缺口八处盘点（律四 violated 清单）
- #396：全仓硬编码扫描（律五 violated 清单——裸串即未 ref）
