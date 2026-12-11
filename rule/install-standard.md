# 标准安装流程 — 概念模型（2026-12-09 定稿）

**裁决**：一切可安装单元（ConnectOps、nodeExecute 工具集、ChatMode 包、Provider）走同一条标准安装流程；禁止各自发明安装路径。实现手册与现行参数在 core_system_instance（runtime/install.md，互指）。

## 五相位
1. **构建**：产物为自包含可执行/包（connectops 二进制、声明 YAML 包）；构建入口在各自仓（Makefile/npm script），产物命名 `bin/<name>`。
2. **落位**：bin 落宿主标准目录（`~/bin/`），声明 YAML 备齐（objects/ 三件套：WorkService/ConnectorOps/Provider）。
3. **声明 apply**：经 apply 面（apply_doc.py 或 console）落 docsRoot——对象在册即被引擎按 scheme.dispatch 识别；零编译期依赖（解释器原则）。
4. **scheme 注册校验**：ConnectorOps 声明 implements 的 Interface 必须在册（rule/ops-interface.md 三元标注）；provides/op 集完整性 lint。
5. **探活**：requires 三型（rule/ops-interface.md §requires；#406 扩展 auth 型）逐项探活——cli/connectOps/interface/auth；任一未满足=显式未就绪词形（不假成功），对话式引导补齐（#406 通路：input-secret/install-cli/bind-connectOps）。

## 失败词形
- 任一相位失败=安装未完成，显式注记相位与缺口；禁止跳过探活标 converged。
- 卸载=逆序（摘声明→摘 bin），声明缺席即引擎不再路由（热生效）。

## 互指
- 实例手册：core_system_instance runtime/install.md
- 应用例：connectops-gh README、#438 拆仓体系（#439-442/#444/#445/#446）
