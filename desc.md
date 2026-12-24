---
name: desc
docType: Desc
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Core System 功能

系统维护目标、设计和对象之间的关系。使用者可以查阅概念，选择对话或工作方案，提交带基线的变更，并按运行编号核对处理结果。

1. [声明](concepts/scheme.md)规定可识别对象、字段和引用。无效组合在提交或解析时给出原因。
2. [会话](concepts/session.md)按实际选中的方案组织输入。回答、草稿、任务派发和已提交变更在交互中分别展示。
3. [流程](concepts/workflow.md)按授权受理事件。等待审批时保留当前相位，失败后保存证据和可恢复位置。
4. [变更](concepts/apply.md)按基线提交。冲突时保留原内容并重新核对。变更事实供下一轮核验。

系统也管理自身的设计和执行方案。内置文档、当前配置、运行快照分别读写，见[架构](architecture.md)。
