# Core Agent 的 Codex 执行与只读检查

工作流以 openai-cli 调用 connectops-codex。core-codex-developer 通过 core-development-codex 引用独立授权。workflow-executor-machine 使用固定的 SSH 主机公钥，按镜像摘要运行隔离会话。授权只经 ConnectorOps 私有运行参数传入。聊天的 HTTP 模型与执行凭据分开。

core-agent-codex-check 仅允许手动触发。它用 codex-prompt 发送固定测试语句，禁止调用工具及写入文件。检查者核对实际会话回执、CORE_CODEX_OK 和 advance。授权、网络或执行故障保留失败记录，不触发开发和发布。

计划和开发节点使用 codex-exec，沿用原有审批、验收及交付约束。提交需可核验，缺代码、权限或上下文时返回 blocked，禁止据此关闭 issue。
