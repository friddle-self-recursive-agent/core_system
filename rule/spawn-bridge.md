# Spawn 桥与红线启动 — 概念模型（2026-12-09 定稿）

实现手册/现行拓扑：core_system_instance runtime/deploy-topology.md（互指）。

## 模型
- cored 是**客户端**：service/task 执行单元作业经 spawn 桥发往 dsh 宿主（监听方=node 进程）；桥地址为**易变资源**（宿主重启 rebind）。
- 三源探活选 址（start-cored.sh）：env 继承 → dsh 宿主 /proc env → `~/.dsh/cored.env` → addr 文件；取第一个 TCP 可连者，命中后回写收敛三源。
- **红线**：必须经 start-cored.sh（nohup）启动；绕过脚本直起=SPAWN_ADDR 缺席→ServiceSpawner 判缺席→全部 service run 显式失败（#174/#322 口径，不假收敛）。
- 看门狗：core-watchdog.sh 周期核验进程/桥/端口三要素。

## 失败词形
- `ServiceSpawner 未挂接（CORE_SYSTEM_SERVICE_SPAWN_ADDR 缺席）`——出现即查启动路径，禁止猜端口手补 env（rebind 后必错，#322 实录）。
