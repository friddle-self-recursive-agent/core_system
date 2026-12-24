# Permission · 一次请求凭什么被允许

授权需要同时知道主体、目标范围和请求动作。系统先在已装载的角色与组中找到主体持有的角色，再逐条检查范围和动作。跨系统调用由被请求方按目标范围作出判定。认证成功只能说明主体已被识别。

## 落地示范 · 复核员能看报告，为何发布失败

复核员直接拥有交付域的 read，并从值班组获得 approve。一次操作可能经过多次检查。

| 步骤 | 应核对的动作 | 缺少时的表现 |
| --- | --- | --- |
| 打开报告 | 对报告所在范围的 read | 无法读取目标 |
| 批准本次变更 | 对相应对象的 approve | 审批无法通过 |
| 修改设计 | 对目标范围的 write | 提交被拒 |
| 调用发布操作 | 操作调用路径上的 call 及目标侧要求 | 即使批准过也可能调用失败 |

排查时先展开直接角色和组角色，定位具体匹配条目。若调用使用 CheckFenced，再看工作流范围和被过滤的角色。空范围或全局流程走普通检查。需要区分“没有这个角色”“有角色但范围不符”“有范围但缺动作”。

## 变更后怎样复核

主体给出的角色名需要能在授权快照中找到对应对象。角色和组更新后要核对刷新是否成功。可用同一主体分别做范围内读取、范围外读取和缺失动作三次检查。仅凭一条成功结果无法确认权限边界。

## Agent 权限模式怎样影响决定

[CheckMode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/mode.go) 给出一次执行判定的结果。先看调用路径有没有使用该函数，再看返回的是允许、拒绝还是等待审批。

| 模式 | 这一步怎样判定 |
| --- | --- |
| auto | 先查角色。未通过且有效敏感度达到 4、authLevel 至少为 3 时转审批，否则拒绝 |
| ask | 有效敏感度达到 4 时请求批准，低于阈值时本次判定放行 |
| deny | 拒绝 |
| pass | 这一层直接放行 |

这里描述的是执行模式函数的返回值。其他调用路径可能直接检查角色、范围或目标服务条件。不能从一次模式判定倒推出所有路径都具备同样的权限。

## 系统对照与职责边界

与 [Kubernetes RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) 一样，可以从主体沿角色追溯允许的动作。这里还要核对工作流对执行者的范围限制，以及目标服务自己的判定。流程中需要人确认与系统允许执行是不同条件。

[用户体系](user-system.md) 识别主体，[角色](Role.md) 和 [权限条目](permission-entry.md) 表达授权，[Agent](agent.md) 的权限模式决定如何处理执行请求，[gate](workflow-nodes/gate.md) 处理流程决定。

[Role 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L396-L403) · [角色快照](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/objects.go) · [刷新](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/refresh.go) · [授权判定](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/permission.go) · [执行模式](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/mode.go) · [组与角色示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Group.md) · [概念索引](README.md)
