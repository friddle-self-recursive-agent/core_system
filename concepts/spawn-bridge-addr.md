# spawn 桥地址解析规则（R-BRIDGE-1，2026-12-04 事故后定）

## 事故
dsh 宿主重启后 **spawn 桥换端口**（40417 → 36767）。cored 启动脚本
`start-cored.sh` 的候选顺序是 **env → host → file**，而 `cored.env` 里还是旧端口，
且"探测失败"分支会**盲目导出旧 env** 并继续启动 → cored 永远连死端口：

```
bridge.reachable=false  dial tcp 127.0.0.1:40417: connection refused
service 节点全部 status=spawn-error failureEdge=spawn-unreachable
→ run 卡在 Verifying，等一个永远不会来的 ServiceSessionCompleted
```

## 规则（R-BRIDGE-1）
1. **文件即真相**：`~/.dsh/{service,task}-spawn.addr` 优先，其次宿主进程 environ，
   最后才是 `cored.env` 的 env。三者必须**逐个探活**，取第一个可达。
2. **不可达不得沿用**：三源全不可达时**不要导出陈旧 env**——留空让 cored fail-closed
   显式报「桥不可达」，并把三源现值打到 stderr。
3. **回写只在命中可达时**：把命中值回写 addr 文件与 `cored.env`（三源收敛）。
4. **cored 侧同序**：`cmd/cored/service_bridge.go addrCandidates()` 已是「文件优先、env 兜底」，
   与本规则一致——**两侧不允许再各说各话**。
5. **换端口必须伴随重启面**：dsh 宿主重启后，先确认 addr 文件已更新，再重启 cored；
   否则 cored 会拿旧值连到死端口。

## 验收
- dsh 重启后执行 `start-cored.sh`，日志应打印
  `CORE_SYSTEM_SERVICE_SPAWN_ADDR=…（探测命中；候选 env/host/file 三源可见）`；
- `GET /v1/workflows/service-spawns` 的 `bridge.reachable=true`；
- 新 service 节点记录 `status=spawned` 且带真实 pid（不是 spawn-error）。
