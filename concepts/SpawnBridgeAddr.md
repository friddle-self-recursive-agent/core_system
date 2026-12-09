# spawn 桥地址解析（R-BRIDGE-1）

## 定义

cored 与 dsh 宿主之间的 spawn 桥是 TCP 连接，宿主重启后端口会变。地址解析必须按固定优先级逐源探活，取第一个可达者；不可达的源不得沿用。

## 地址源与优先级

1. **地址文件即真相**：`~/.dsh/{service,task}-spawn.addr` 最优先；
2. **宿主进程 environ** 次之；
3. **`cored.env` 的 env 兜底**。

三个候选源必须**逐个做 TCP liveness 探活**，交付前取第一个 `dial` 成功的值；不是取第一个「存在」的值。

## 规则

1. **不可达不得沿用**：三源全不可达时不导出陈旧 env——留空让 cored fail-closed 显式报「桥不可达」，并把三源现值打到 stderr。
2. **回写只在命中可达时**：命中值回写地址文件与 `cored.env`，三源收敛。
3. **两侧同序**：cored 侧（`cmd/cored/service_bridge.go addrCandidates()`）与启动脚本侧均为「文件优先、env 兜底」+逐源探活，两侧不允许各说各话。
4. **换端口必须伴随重启面**：宿主重启后，先确认地址文件已更新，再重启 cored；否则 cored 拿旧值连死端口。

## 验收

- 启动脚本日志打印 `CORE_SYSTEM_SERVICE_SPAWN_ADDR=…（探测命中；候选 file/host/env 三源可见）`；
- `GET /v1/workflows/service-spawns` 的 `bridge.reachable=true`；
- 新 service 节点 `status=spawned` 且带真实 pid（不是 spawn-error）。

## 待决问题

见 open-questions.md。
