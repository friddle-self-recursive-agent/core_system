# Interface — builtin 系统能力契约

| 项 | 值 |
|---|---|
| Kind | Interface |
| 形态 | `systems/builtin/<s>/interfaces/<name>.yaml` |
| 作用域 | System（builtin 系统内） |
| 状态 | 定稿 |

## 1. 定义

Interface 是 **builtin-system 的内容**：内置系统创建并拥有能力契约（op 集+语义+版本）；core_system 调用 builtin 直接调接口；外部接入只需用 ops 实现同一契约（provides 版本化，ops 可多不可少）。

## 2. 契约要素与协议规则

<<<<<<< HEAD
调用方式形态 `invocation: cli|web|api`、依赖标注三态 `requires {level: must|optional|disable}`、实现标注 `implements`（ops 面 ⊇ interface.ops，Lint R1 对账）、代码协议 OpsProtocol（通道形态/回执 JSON/错误码）——**协议与类型完整性规则权威 = [../rule/ops-interface.md](../rule/ops-interface.md)**，本页只留概念边界，不复制规则。
=======
调用方式形态 `invocation: cli|web|api`、依赖标注三态 `requires {level: must|optional|disable}`、实现标注 `implements`（ops 面 ⊇ interface.ops，Lint R1 对账）、代码协议 OpsProtocol（通道形态/回执 JSON/错误码）——**协议与类型完整性规则权威 = [../rule/ops-interface.md](../rule/ops-interface.md)**，本页只留概念边界，不复制规则。

## 3. 标准契约登记：system-auth/v1（数据权限委托，2026-12-10 裁定）

非 builtin 系统的**Permission data 类委托标准契约**（权威概念=[Permission.md](Permission.md)）。实现了本契约的 system，其数据访问判定走两段链——core 三元组交集（①段）+ 本契约 authorize 委托（②段，行级/字段级归 system 自己维护）；未声明=①段交集即终判（向后兼容）。

```yaml
kind: Interface
metadata: {name: system-auth, scope: systems/<s>}
spec:
  contract: system-auth/v1
  ops:
    - op: authorize                     # 唯一必须 op
      params: {subject: string, entity: string, operator: string}
      result: {decision: allow|deny, rowScope?: string}
```

- **rowScope 语义**：行级过滤投影（system 自有语法），由 connectops 网关**服务侧注入**请求——契约字段 gateway-only（请求侧出现=400），客户端只能收窄不能放宽。
- **可达性档位**：声明但不可达/超时=fail-closed（缺口注记可见不静默）；拒绝结论是权威，留痕两段各记。
- **词表约束**：params.entity/operator 必须命中该 system `WorkService.spec.data.entities` 声明目录——越目录请求即协议违规（400），不等业务判定。
>>>>>>> origin/main
